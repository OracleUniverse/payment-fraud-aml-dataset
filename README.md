# Payment Fraud, AML & Mule-Ring Twin + Agentic Evals (6 Tables)

> **Free 100K Sample** (`100,025` rows, 5 languages + 50-task Agentic Eval JSONL) is free to download below.  
> **Need Full 25,000,200-Row Scale (365-Day Graph/GNN + Commercial License + Instant Receipt)?**  
> [English 25M Pack ($49)](https://buy.polar.sh/polar_cl_o8IpO40yE7lmWXcnHZNlcQYeSztcHBWCwJRJQ4OvdCF) · [All-5 Languages Bundle ~125M Rows ($99)](https://buy.polar.sh/polar_cl_USPCLK1KFcp0ah8Kw7C7gW78kb5OYQJm0eXTC4Fr88B) · [Commercial + 1K Agentic Eval ($149)](https://buy.polar.sh/polar_cl_tqotNJoPq0Q9W9dxmzFiPZ6Q0oxMF4U92PMo20Nm2QY)

**100% Synthetic / Zero Real PII or PCI / GDPR & AML Safe**

This dataset models an end-to-end **Payment Fraud, Anti-Money Laundering (AML), and Mule-Ring Detection** pipeline across **6 linked Parquet tables** plus a **DuckDB-verified Agentic Text-to-SQL & Compliance Guardrail Eval (`JSONL`)** companion—designed for:
* **Multi-Hop Mule-Ring & GNN ("Graph Neural Network") Fraud Detection** (correlated `device_sessions` → `wire_card_transactions` → `aml_sar_alerts` with zero single-table target leakage)
* **Financial Crime & AML Rule Benchmarking** (realistic benign false-positive storms, structuring/smurfing, account takeover, and crypto on-ramp cash-outs)
* **Lakehouse & Data Engineering Stress Testing** (25M rows in ZSTD Parquet + `ground_truth.json` + SHA-256 checksums)
* **Agentic Text-to-SQL & Guardrail Evaluation** (`JSONL` SFT/Eval tasks with exact DuckDB SQL, verified answers, and PCI/AML compliance refusal tests)

---

## 1. Editions & Language Subfolders

| Locale Flag | Subfolder | Target Market & Banking Terminology |
| :--- | :--- | :--- |
| `--locale en` *(Default)* | `en/` | English (`en_US`, `en_GB`, `en_AU`, `en_CA`, `en_SG`) |
| `--locale de` | `de/` | German (`de_DE`, `de_AT`, `de_CH`) — DACH Banking |
| `--locale ar` | `ar/` | Arabic (`ar_JO`, `ar_SA`, `ar_AE`, `ar_QA`, `ar_KW`, `ar_BH`) — MENA / GCC |
| `--locale es` | `es/` | Spanish (`es_ES`, `es_MX`, `es_CO`, `es_CL`, `es_AR`, `es_PE`) — Spain & LatAm |
| `--locale multi` | `multi/` | Mixed UTF-8 Stress Edition (EN + DE + AR + ES combined) |

| Pack Size | Total Rows | Format | Availability |
| :--- | :--- | :--- | :--- |
| **Free 100K Sample (`sample`)** | **100,025 rows + 50 Eval Tasks** | Parquet (ZSTD) + `agentic_eval_sample_50.jsonl` + `csv_preview_1000/` | GitHub / Hugging Face / Kaggle |
| **Full Commercial Pack (`full`)** | **25,000,200 rows** | Parquet (ZSTD) + `ground_truth.json` + `sha256sums.txt` | **Polar.sh ($49 / $99)** — links below |
| **Commercial + Agentic Eval (`full + 1K`)** | **25,000,200 rows + 1,000 Eval Tasks** | Parquet (ZSTD) + `agentic_eval_full_1000.jsonl` | **Polar.sh ($149 / $59)** — links below |

### Full Commercial Pack — Instant Download (Polar.sh)
* **All-5 Languages Bundle (~125M total rows, $99):** https://buy.polar.sh/polar_cl_USPCLK1KFcp0ah8Kw7C7gW78kb5OYQJm0eXTC4Fr88B
* **English (`en`, 25M rows, $49):** https://buy.polar.sh/polar_cl_o8IpO40yE7lmWXcnHZNlcQYeSztcHBWCwJRJQ4OvdCF
* **Arabic (`ar` MENA/GCC, 25M rows, $49):** https://buy.polar.sh/polar_cl_J9AG3cMcqC2xNDC2y6i7yi99GW3pqnLYlVnyj3CmN9z
* **German (`de` DACH, 25M rows, $49):** https://buy.polar.sh/polar_cl_QrKTBQWbLWADzbGLIa5ZbZGwaHbGjbTqRtTJR2ClYyK
* **Spanish (`es`, 25M rows, $49):** https://buy.polar.sh/polar_cl_z64dP7tR5aX5tl5Lhs2kDM05ZjLchAG2hZSj30zggQS
* **Multi UTF-8 (`multi`, 25M rows, $49):** https://buy.polar.sh/polar_cl_w98bcgn2OiDldkQRTydiWa25RQmAAHGbAy1y43ZJa4x

### Commercial Startup + Agentic Text-to-SQL & Guardrail Eval Packs (Polar.sh)
* **Commercial + Agentic Eval Pack (25M English + 1,000 Verified JSONL Tasks, $149):** https://buy.polar.sh/polar_cl_tqotNJoPq0Q9W9dxmzFiPZ6Q0oxMF4U92PMo20Nm2QY
* **Agentic Eval Suite Only (1,000 Verified AML Tasks, $59):** https://buy.polar.sh/polar_cl_DFXo46goFYQNAvOuUWp3Fu16wqImwtp2uwKd308frCf

---

## 2. Schema Overview (6 Linked Tables)

1. **`financial_institutions.parquet`** — Synthetic clearing banks, regions, tiers (`1..3`), and `SYNTHBIC*` codes.
2. **`customers_kyc.parquet`** — Customer KYC risk tiers, segments, tenure, `pep_flag`, and `kyc_verified`.
3. **`accounts.parquet`** — Checking/Savings/Business/Merchant accounts with `daily_limit_usd` strictly gated by KYC status.
4. **`device_sessions.parquet`** — Device fingerprints (`FP-*`), `geo_mismatch_flag`, `new_device_flag`, RFC-1918/RFC-5737 synthetic IPs, and `is_fraud_ring`.
5. **`wire_card_transactions.parquet`** — Multi-rail transfers (`ACH`, `SWIFT`, `Card`, `Instant RTP`, `Crypto On-Ramp`), `amount_usd`, `fee_usd` (`~1%` intentional `NULL` telemetry drops), and `is_fraud_ring`.
6. **`aml_sar_alerts.parquet`** — AML typologies (`AML-STRUCT-01` through `AML-SMURF-06`), localized titles, `severity`, non-leaking `analyst_disposition`, and `is_fraud_ring`.

---

## Verified Engineering, Compliance, Behavioral Rules, Measurements & Glossary

### What This Dataset Solves
Multi-hop mule-ring detection across device sessions and payment rails, **AML** ("Anti-Money Laundering") / **SAR** ("Suspicious Activity Report") false-positive storm filtering, **KYC** ("Know Your Customer") invariant testing, and **Agentic Text-to-SQL** + compliance guardrail evaluation.

### Verified Engineering & Domain Rules (`0` Violations)
* **Relational & Integrity Invariants:** `0` orphan **FK** ("Foreign Key") references across all 6 tables (`100,025` sample rows / `25,000,200` full rows), exact **PK** ("Primary Key") uniqueness, and **SHA-256** ("Secure Hash Algorithm 256-bit") checksums in **ZSTD** ("Zstandard Compression") Parquet.
* **Banking & KYC Compliance Rules:** Unverified KYC accounts (`kyc_verified = 0`) strictly enforce `daily_limit_usd <= 2500` and short tenure (`<= 90` days); `pep_flag = 1` maps to `High` (`90%`) / `Medium` (`10%`) risk; `Retail` customers hold only `Checking`/`Savings`; `Frozen`, `Dormant`, and over-limit (`amount_usd > daily_limit_usd`) transfers are strictly `Held`/`Reversed` (`0` `Settled`); `0` self-loop transfers (`src_account_id != dst_account_id`); `0` alert-owner mismatches (`aml_sar_alerts.customer_id == accounts.customer_id`); rail-specific log-normal amounts & fee schedules (`~1%` intentional `NULL` drops on `fee_usd`).
* **Behavioral & Zero-Leakage Controls:** Zipfian high-volume account skew across both benign and ring entities, salted-hash `device_fingerprint` (`FP-xxxxxxxx`, `0.5207` single-feature AUC), benign false-positive storms, non-leaking `analyst_disposition`, and uniform random millisecond **UTC** ("Coordinated Universal Time") timestamps.

### Measured Zero-Leakage Benchmark
* **Single-Table Only (`aml_sar_alerts`):** **ROC-AUC** ("Receiver Operating Characteristic — Area Under the Curve") = **`0.7698`**, **PR-AUC** ("Precision-Recall Area Under the Curve") = **`0.1576`**, **Precision@100** ("Precision in Top 100 Ranked Alerts") = **`0.23`**
* **Temporal `±2h` Cross-Table Join (`aml_sar_alerts` + `device_sessions` + `wire_card_transactions`):** **ROC-AUC** = **`0.9894`**, **PR-AUC** = **`0.7168`**, **Precision@100** = **`0.73`** *(single-feature leakage audit: `device_fingerprint` = `0.5207`, `customer_id` = `0.5654`)*.

### Acronym & Technical Glossary
* **AML / SAR / KYC / PEP:** "Anti-Money Laundering" / "Suspicious Activity Report" / "Know Your Customer" / "Politically Exposed Person"
* **ACH / SWIFT / RTP:** "Automated Clearing House" / "Society for Worldwide Interbank Financial Telecommunication" / "Real-Time Payments"
* **GNN / SFT / Eval:** "Graph Neural Network" / "Supervised Fine-Tuning" / "Evaluation Suite"
* **ROC-AUC / PR-AUC:** "Receiver Operating Characteristic — Area Under the Curve" / "Precision-Recall Area Under the Curve"
* **PII / PCI / GDPR:** "Personally Identifiable Information" / "Payment Card Industry Data Security Standard" / "General Data Protection Regulation"
* **ZSTD / UTC / PK / FK / SHA-256:** "Zstandard Compression" / "Coordinated Universal Time" / "Primary Key" / "Foreign Key" / "Secure Hash Algorithm 256-bit"

---

## 3. Author, Custom B2B Orders & Contact
* **Author / Creator:** Mohammad Taisir · **Email:** `oracleapix@gmail.com` · **WhatsApp / Phone:** `00962777437216`
* **GitHub Docs & DuckDB Quickstart:** https://github.com/OracleUniverse/payment-fraud-aml-dataset
