# Data Dictionary — Synthetic Payment Fraud, AML & Mule-Ring Dataset (6 Tables)

Exact PyArrow / Parquet schema, primary/foreign keys, and invariant rules across all **6 tables** (`en`, `de`, `ar`, `es`, `multi`).

## Entity-Relationship Summary

```text
financial_institutions (institution_id PK)
   ├──< customers_kyc (customer_id PK, home_institution_id FK)
   │        └──< accounts (account_id PK, customer_id FK, institution_id FK)
   │                 ├──< device_sessions (session_id PK, customer_id FK, account_id FK, institution_id FK)
   │                 ├──< wire_card_transactions (tx_id PK, src_account_id FK, dst_account_id FK, institution_id FK)
   │                 └──< aml_sar_alerts (sar_id PK, customer_id FK, account_id FK, institution_id FK)
```

* **`financial_institutions.parquet`** *(Sample: 25 | Full: 200)*: `institution_id` (`int32 PK`), `region_code` (`string`), `locale_code` (`string`), `institution_name` (`string`), `tier` (`int8`), `swift_synth_bic` (`string`).
* **`customers_kyc.parquet`** *(Sample: 2,500 | Full: 100,000)*: `customer_id` (`int32 PK`), `home_institution_id` (`int32 FK`), `kyc_risk_tier` (`string`), `segment` (`string`), `account_tenure_days` (`int16`), `pep_flag` (`uint8`), `kyc_verified` (`uint8`).
* **`accounts.parquet`** *(Sample: 3,500 | Full: 150,000)*: `account_id` (`int32 PK`), `customer_id` (`int32 FK`), `institution_id` (`int32 FK`), `account_type` (`string`), `account_status` (`string`), `daily_limit_usd` (`float64`, strictly `<= 2500` when `kyc_verified = 0`).
* **`device_sessions.parquet`** *(Sample: 35,000 | Full: 8,500,000)*: `session_id` (`int64 PK`), `customer_id` (`int32 FK`), `account_id` (`int32 FK`), `institution_id` (`int32 FK`), `session_ts_utc` (`timestamp[ms, tz=UTC]`), `device_fingerprint` (`string`), `ip_synthetic` (`string`), `geo_mismatch_flag` (`uint8`), `new_device_flag` (`uint8`), `is_fraud_ring` (`uint8`).
* **`wire_card_transactions.parquet`** *(Sample: 45,000 | Full: 12,750,000)*: `tx_id` (`int64 PK`), `src_account_id` (`int32 FK`), `dst_account_id` (`int32 FK`, `!= src_account_id`), `institution_id` (`int32 FK`), `tx_ts_utc` (`timestamp[ms, tz=UTC]`), `rail` (`string`), `tx_status` (`string`), `amount_usd` (`float64`), `fee_usd` (`float64`, nullable ~1% telemetry drop), `is_fraud_ring` (`uint8`).
* **`aml_sar_alerts.parquet`** *(Sample: 14,000 | Full: 3,500,000)*: `sar_id` (`int64 PK`), `customer_id` (`int32 FK`), `account_id` (`int32 FK`), `institution_id` (`int32 FK`), `alert_ts_utc` (`timestamp[ms, tz=UTC]`), `typology_code` (`string`), `alert_title` (`string`), `severity` (`string`), `analyst_disposition` (`string`), `is_fraud_ring` (`uint8`).

## Modeling Scope & Trade-Offs
* **USD Normalization Across Locales:** All 5 language editions (`en`, `de`, `ar`, `es`, `multi`) normalize `amount_usd`, `fee_usd`, and `daily_limit_usd` to USD for cross-border ML/SQL comparability while localizing bank names, regions, statuses, and alert titles.
* **Closed-Loop Graph Topology:** `wire_card_transactions` routes between internal `accounts` (`src_account_id -> dst_account_id`) so every node carries full KYC and device-session features.
* **Alert-Enriched Density:** `aml_sar_alerts` is intentionally enriched (`~27–31%` alert-to-transaction ratio in sample, `~2.9%` true mule-ring rate) so alert-triage models have sufficient positive and false-positive volume.

## Author & Contact
* **Author / Creator:** Mohammad Taisir · **Email:** `oracleapix@gmail.com` · **WhatsApp / Phone:** `00962777437216`
