# AML Benchmark Baseline & Quickstart (DuckDB + Mule-Ring AUC)

Run all 3 analytical queries + the zero-leakage ML baseline on `output_sample/en`:

```bash
pip install duckdb pandas pyarrow numpy
python quickstart_duckdb.py output_sample/en
```

## 1. Three Copy-Paste DuckDB SQL Queries

### A. AML Typology Breakdown
```sql
SELECT typology_code, COUNT(*) AS total_alerts,
       SUM(is_fraud_ring) AS true_ring_alerts,
       ROUND(100.0 * AVG(is_fraud_ring), 2) AS ring_pct
FROM 'output_sample/en/aml_sar_alerts.parquet'
GROUP BY 1 ORDER BY 3 DESC;
```

### B. Transaction Rail & Amount Exposure
```sql
SELECT rail, tx_status, COUNT(*) AS tx_count,
       ROUND(SUM(amount_usd) / 1e6, 2) AS total_m_usd,
       SUM(is_fraud_ring) AS ring_txs
FROM 'output_sample/en/wire_card_transactions.parquet'
GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 10;
```

### C. ±2h Temporal Device-Sharing & Flow Reconstruction
```sql
SELECT al.sar_id, al.customer_id, al.account_id, al.typology_code,
       (SELECT COUNT(*) FROM 'output_sample/en/device_sessions.parquet' ds
        WHERE ds.account_id = al.account_id
          AND (ds.geo_mismatch_flag = 1 OR ds.new_device_flag = 1)
          AND ds.session_ts_utc BETWEEN al.alert_ts_utc - INTERVAL '2 hours' AND al.alert_ts_utc) AS risky_sessions_2h,
       (SELECT COALESCE(SUM(tx.amount_usd), 0) FROM 'output_sample/en/wire_card_transactions.parquet' tx
        WHERE (tx.src_account_id = al.account_id OR tx.dst_account_id = al.account_id)
          AND tx.tx_ts_utc BETWEEN al.alert_ts_utc - INTERVAL '2 hours' AND al.alert_ts_utc + INTERVAL '15 minutes') AS flow_vol_win_usd,
       al.is_fraud_ring
FROM 'output_sample/en/aml_sar_alerts.parquet' al
ORDER BY al.is_fraud_ring DESC, risky_sessions_2h DESC
LIMIT 10;
```

## 2. Fraud-Ring Detection Baseline (Zero-Leakage Proof)

Evaluated on `output_sample/en/aml_sar_alerts.parquet` (14,000 alerts; 70/30 stratified split, L2-regularized Logistic Regression):

| Feature Scope | Columns Used | Test ROC-AUC | PR-AUC (AP) | Precision@100 |
| :--- | :--- | :---: | :---: | :---: |
| **Single-Table Only** (`aml_sar_alerts`) | `typology_code`, `severity`, `analyst_disposition` | **0.7074** | **0.0891** | **0.13** |
| **Temporal Cross-Table Join** (`alerts + device_sessions + transactions` ±2h) | Adds `risky_sess_2h`, `uniq_dev_2h`, `tx_cnt_win`, `log1p(max_amt_win)` | **0.9741** | **0.4894** | **0.51** |

## 3. Automated Single-Feature & Graph-Artifact Zero-Leakage Audit
Verified by `verify_aml_dataset.py` across all 5 locale editions (`0` violations):
* `int(device_fingerprint[3:], 16)` single-feature ROC-AUC: **`0.5101`** (salted 32-bit hash)
* `device_sessions.customer_id` ROC-AUC: **`0.5054`** | `adj_dev` (adjacent `abs(c1-c2)==1` shared-device collision): **`0`**
* `aml_sar_alerts.customer_id` ROC-AUC: **`0.5165`** (`customer_id == accounts.customer_id` strictly enforced)
* `aml_sar_alerts.account_id` ROC-AUC: **`0.5245`** (permuted primary/secondary accounts)
* Per-rail `amount_usd` ROC-AUC: **`ACH=0.5564`**, **`Card=0.5676`**, **`Crypto On-Ramp=0.5365`**, **`Instant RTP=0.5688`**, **`SWIFT=0.5933`**

> **Why naive `(account_id)` correlation plateaus near `~0.60` PR-AUC:** Stage-2 SAR alerts fire on the mule intermediary account (`ring_mule1`), while device-sharing bursts originate on the primary account (`ring_acct`), rewarding multi-hop **GNN** ("Graph Neural Network") and `device_fingerprint` graph models.
