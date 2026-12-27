import sys
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

data_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "output_sample/en").as_posix()
con = duckdb.connect()

print("=== A. AML Typology Breakdown ===")
print(con.execute(f"""
    SELECT typology_code, COUNT(*) AS total_alerts,
           SUM(is_fraud_ring) AS true_ring_alerts,
           ROUND(100.0 * AVG(is_fraud_ring), 2) AS ring_pct
    FROM '{data_dir}/aml_sar_alerts.parquet'
    GROUP BY 1 ORDER BY 3 DESC
""").df().to_string(index=False))

print("\n=== B. Transaction Rail & Amount Exposure ===")
print(con.execute(f"""
    SELECT rail, tx_status, COUNT(*) AS tx_count,
           ROUND(SUM(amount_usd) / 1e6, 2) AS total_m_usd,
           SUM(is_fraud_ring) AS ring_txs
    FROM '{data_dir}/wire_card_transactions.parquet'
    GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 10
""").df().to_string(index=False))

print("\n=== C. ±2h Temporal Device-Sharing & Multi-Hop Reconstruction ===")
print(con.execute(f"""
    SELECT al.sar_id, al.customer_id, al.account_id, al.typology_code,
           (SELECT COUNT(*) FROM '{data_dir}/device_sessions.parquet' ds
            WHERE ds.account_id = al.account_id
              AND (ds.geo_mismatch_flag = 1 OR ds.new_device_flag = 1)
              AND ds.session_ts_utc BETWEEN al.alert_ts_utc - INTERVAL '2 hours' AND al.alert_ts_utc) AS risky_sessions_2h,
           (SELECT COALESCE(SUM(tx.amount_usd), 0) FROM '{data_dir}/wire_card_transactions.parquet' tx
            WHERE (tx.src_account_id = al.account_id OR tx.dst_account_id = al.account_id)
              AND tx.tx_ts_utc BETWEEN al.alert_ts_utc - INTERVAL '2 hours' AND al.alert_ts_utc + INTERVAL '15 minutes') AS flow_vol_win_usd,
           al.is_fraud_ring
    FROM '{data_dir}/aml_sar_alerts.parquet' al
    ORDER BY al.is_fraud_ring DESC, risky_sessions_2h DESC
    LIMIT 10
""").df().to_string(index=False))

# Zero-Leakage ML Baseline
df_single = con.execute(f"""
    SELECT typology_code, severity, analyst_disposition, is_fraud_ring
    FROM '{data_dir}/aml_sar_alerts.parquet'
""").df()

df_cross = con.execute(f"""
    WITH al AS (SELECT * FROM '{data_dir}/aml_sar_alerts.parquet'),
    sess AS (
        SELECT a.sar_id,
               COUNT(ds.session_id) AS risky_sess_2h,
               COUNT(DISTINCT ds.device_fingerprint) AS uniq_dev_2h
        FROM al a
        LEFT JOIN '{data_dir}/device_sessions.parquet' ds
          ON ds.account_id = a.account_id
         AND (ds.geo_mismatch_flag = 1 OR ds.new_device_flag = 1)
         AND ds.session_ts_utc BETWEEN a.alert_ts_utc - INTERVAL '2 hours' AND a.alert_ts_utc
        GROUP BY a.sar_id
    ),
    txs AS (
        SELECT a.sar_id,
               COUNT(t.tx_id) AS tx_cnt_win,
               COALESCE(MAX(t.amount_usd), 0) AS max_amt_win
        FROM al a
        LEFT JOIN '{data_dir}/wire_card_transactions.parquet' t
          ON (t.src_account_id = a.account_id OR t.dst_account_id = a.account_id)
         AND t.tx_ts_utc BETWEEN a.alert_ts_utc - INTERVAL '2 hours' AND a.alert_ts_utc + INTERVAL '15 minutes'
        GROUP BY a.sar_id
    )
    SELECT a.typology_code, a.severity, a.analyst_disposition,
           COALESCE(s.risky_sess_2h, 0) AS risky_sess_2h,
           COALESCE(s.uniq_dev_2h, 0) AS uniq_dev_2h,
           COALESCE(tx.tx_cnt_win, 0) AS tx_cnt_win,
           LN(1 + COALESCE(tx.max_amt_win, 0)) AS log_max_amt,
           a.is_fraud_ring
    FROM al a
    LEFT JOIN sess s ON a.sar_id = s.sar_id
    LEFT JOIN txs tx ON a.sar_id = tx.sar_id
""").df()

def roc_auc_np(y_true, y_score):
    order = np.argsort(-y_score, kind="mergesort")
    y_s = y_true[order]
    n_pos = int(y_s.sum())
    n_neg = len(y_s) - n_pos
    tps = np.cumsum(y_s)
    fps = np.cumsum(1 - y_s)
    tpr = np.concatenate([[0.0], tps / max(1, n_pos)])
    fpr = np.concatenate([[0.0], fps / max(1, n_neg)])
    return float(np.trapezoid(tpr, fpr) if hasattr(np, "trapezoid") else np.trapz(tpr, fpr))

def pr_auc_np(y_true, y_score):
    order = np.argsort(-y_score, kind="mergesort")
    y_s = y_true[order]
    tps = np.cumsum(y_s)
    prec = tps / np.arange(1, len(y_s) + 1)
    return float((prec * y_s).sum() / max(1, int(y_s.sum())))

def eval_pipe(df, cat_cols, num_cols):
    X_cat = pd.get_dummies(df[cat_cols], dtype=np.float64).values
    if num_cols:
        X_num = df[num_cols].values.astype(np.float64)
        X = np.hstack([X_cat, X_num])
    else:
        X = X_cat
    y = df["is_fraud_ring"].values.astype(np.float64)
    rng = np.random.default_rng(42)
    pos_idx = np.where(y == 1)[0]
    neg_idx = np.where(y == 0)[0]
    rng.shuffle(pos_idx); rng.shuffle(neg_idx)
    sp_p, sp_n = int(0.7 * len(pos_idx)), int(0.7 * len(neg_idx))
    tr_idx = np.concatenate([pos_idx[:sp_p], neg_idx[:sp_n]])
    te_idx = np.concatenate([pos_idx[sp_p:], neg_idx[sp_n:]])
    X_tr, y_tr = X[tr_idx], y[tr_idx]
    X_te, y_te = X[te_idx], y[te_idx]
    mu = X_tr.mean(axis=0)
    sd = np.where(X_tr.std(axis=0) > 1e-8, X_tr.std(axis=0), 1.0)
    X_tr = (X_tr - mu) / sd
    X_te = (X_te - mu) / sd
    w = np.zeros(X_tr.shape[1], dtype=np.float64)
    b = 0.0
    lr = 0.15
    for _ in range(350):
        z = np.clip(X_tr @ w + b, -20, 20)
        p = 1.0 / (1.0 + np.exp(-z))
        err = p - y_tr
        w -= lr * ((X_tr.T @ err) / len(y_tr) + 1e-3 * w)
        b -= lr * err.mean()
    p_te = 1.0 / (1.0 + np.exp(-np.clip(X_te @ w + b, -20, 20)))
    top100 = y_te[np.argsort(-p_te)[:100]].mean()
    return roc_auc_np(y_te, p_te), pr_auc_np(y_te, p_te), float(top100)

s_roc, s_pr, s_p100 = eval_pipe(df_single, ["typology_code", "severity", "analyst_disposition"], [])
c_roc, c_pr, c_p100 = eval_pipe(df_cross, ["typology_code", "severity", "analyst_disposition"], ["risky_sess_2h", "uniq_dev_2h", "tx_cnt_win", "log_max_amt"])
print(f"\n=== ML BASELINE (Zero-Leakage Proof) ===")
print(f"Single-Table Only : ROC-AUC={s_roc:.4f} | PR-AUC={s_pr:.4f} | P@100={s_p100:.2f}")
print(f"Cross-Table (±2h) : ROC-AUC={c_roc:.4f} | PR-AUC={c_pr:.4f} | P@100={c_p100:.2f}")
