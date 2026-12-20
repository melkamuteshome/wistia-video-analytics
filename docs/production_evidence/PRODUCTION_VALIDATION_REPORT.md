# Wistia Video Analytics — Production Validation Report

## 1. Executive Summary

The Wistia Video Analytics Data Pipeline was deployed on AWS
and monitored over eight consecutive calendar days, from
December 12 through December 19, 2026.

The validation assessed incremental API ingestion, raw data
storage, manifest reconciliation, watermark management,
ETL execution, processed data availability, and duplicate
key prevention.

The pipeline demonstrated successful daily ingestion across
all eight validation days, exceeding the minimum seven-day
operational requirement.

## 2. Production Validation Overview

| Metric | Result |
|---|---:|
| Validation start date | December 12, 2026 |
| Validation end date | December 19, 2026 |
| Required production days | 7 |
| Validated production days | 8 |
| Production days validated successfully | 8/8 |
| Datasets per ingestion run | 5 |
| Expected dataset reconciliation checks | 40 |
| Passed reconciliation checks | 40 |
| Failed reconciliation checks | 0 |
| Reconciliation pass rate | 100% |
| Raw records validated | 142 |
| Processed Athena records | 154 |
| Duplicate keys detected | 0 |
| Watermark validation | PASS |
| Automated ingestion validation | PASS |

## 3. Production Architecture

The pipeline uses the following AWS services and technologies:

- Wistia Stats API: Source data extraction
- Amazon EventBridge: Scheduled execution
- AWS Lambda: Incremental API ingestion
- Amazon S3: Raw data, processed data, and pipeline state
- AWS Glue and PySpark: Data transformation
- AWS Glue Data Catalog: Metadata management
- Amazon Athena: SQL analytics and data validation
- Amazon CloudWatch: Execution monitoring and logging
- Streamlit: Business intelligence and visualization

### Data Flow

Wistia Stats API
→ AWS Lambda
→ Amazon S3 Raw Layer
→ AWS Glue / PySpark
→ Amazon S3 Processed Layer
→ Amazon Athena
→ Streamlit Dashboard

## 4. Daily Ingestion Validation

One production ingestion run per day was selected for
manifest-to-record reconciliation.

| Ingestion Date | Datasets Checked | Raw Records | Status |
|---|---:|---:|---|
| 2026-12-12 | 5 | 16 | PASS |
| 2026-12-13 | 5 | 14 | PASS |
| 2026-12-14 | 5 | 16 | PASS |
| 2026-12-15 | 5 | 18 | PASS |
| 2026-12-16 | 5 | 20 | PASS |
| 2026-12-17 | 5 | 20 | PASS |
| 2026-12-18 | 5 | 20 | PASS |
| 2026-12-19 | 5 | 18 | PASS |
| **Total** | **40** | **142** | **PASS** |

All selected ingestion manifests reported SUCCESS.
Actual raw record counts matched the expected manifest
record counts for all 40 dataset-level checks.

## 5. Raw Dataset Reconciliation

The following five datasets were validated:

| Dataset | Validated Raw Records | Status |
|---|---:|---|
| media_metadata | 16 | PASS |
| media_statistics | 16 | PASS |
| daily_statistics | 60 | PASS |
| viewing_events | 25 | PASS |
| visitors | 25 | PASS |
| **Total** | **142** | **PASS** |

Evidence:

[Manifest reconciliation results](03_manifest_reconciliation.csv)

## 6. CloudWatch Execution Monitoring

Amazon CloudWatch was used to monitor ingestion execution,
successful completion messages, errors, and timeouts.

The exported CloudWatch query returned 13 matching log
messages, including 11 successful ingestion completion
messages and two error messages associated with an initial
S3 access failure.

Successful scheduled ingestion was observed on all eight
validation days.

Evidence:

[CloudWatch execution history](01_cloudwatch_execution_history.csv)

## 7. Amazon S3 Raw Layer Validation

The S3 raw layer contained ingestion-date partitions for
all eight validation days.

Each selected ingestion run included a manifest containing
execution metadata and expected dataset record counts.

Eleven manifest files were identified, including additional
executions outside the eight selected daily validation runs.

Evidence:

[S3 manifest listing](02_s3_manifest_listing.txt)

## 8. Incremental Loading and Watermark Validation

The pipeline maintains a persistent watermark in Amazon S3
to track the last successfully processed extraction date.

Final watermark:

- Last successful extraction date: 2026-12-18
- Latest validated ingestion date: 2026-12-19
- Watermark validation: PASS

The extraction date precedes the ingestion date because
the pipeline processes data through the previous day.

The extraction windows overlap across consecutive runs.
This approach supports reprocessing of recent data and
requires downstream deduplication to prevent duplicate keys.

Evidence:

[Watermark validation](04_watermark_validation.json)

## 9. AWS Glue ETL Execution Validation

AWS Glue was used to transform raw data into structured
analytics-ready Parquet datasets.

The Glue execution history demonstrated seven consecutive
daily successful executions from December 13 through
December 19, 2026.

| Metric | Result |
|---|---|
| Consecutive successful daily ETL runs | 7 |
| Failed runs during December 13–19 | 0 |
| Glue version | 5.0 |
| Worker type | G.1X |
| Allocated capacity | 2 DPUs |
| Execution duration range | 2m 19s – 3m 5s |

Additional successful and failed executions were recorded
on December 12 during the initial deployment period.

Evidence:

[Glue execution history](05_glue_execution_history.png)

## 10. Processed Data Validation

Five processed Parquet objects were verified in Amazon S3.

| Processed Dataset | Format | Status |
|---|---|---|
| dim_media | Parquet | Available |
| dim_visitor | Parquet | Available |
| fact_daily_statistics | Parquet | Available |
| fact_media_statistics | Parquet | Available |
| fact_viewing_events | Parquet | Available |

Total processed storage: approximately 23.2 KiB.

All five objects were updated following the December 19
ETL execution.

Evidence:

[Processed Parquet verification](06_processed_parquet_verification.txt)

## 11. Athena Record Count Validation

Amazon Athena was used to verify the availability and
record counts of the processed analytical tables.

| Table | Record Count |
|---|---:|
| dim_media | 2 |
| dim_visitor | 28 |
| fact_daily_statistics | 74 |
| fact_media_statistics | 22 |
| fact_viewing_events | 28 |
| **Total** | **154** |

The processed record counts represent the analytical
tables available at the time of validation.

The 142 raw records represent eight selected ingestion
runs, whereas the processed tables may include additional
historical and deployment-period executions.

Because the raw and processed datasets have different
validation scopes and transformation rules, their totals
are not directly comparable.

A complete source-to-target reconciliation across all
11 ingestion manifests would be required to establish
the exact explanation for the difference.

Evidence:

[Athena record counts](07_athena_record_counts.csv)

## 12. Duplicate Key Validation

Duplicate key checks were performed across all five
analytical tables using Amazon Athena.

| Table | Duplicate Keys | Status |
|---|---:|---|
| dim_media | 0 | PASS |
| dim_visitor | 0 | PASS |
| fact_daily_statistics | 0 | PASS |
| fact_media_statistics | 0 | PASS |
| fact_viewing_events | 0 | PASS |
| **Total** | **0** | **PASS** |

No duplicate key groups were detected using the
configured validation keys.

Evidence:

[Athena duplicate validation](08_athena_duplicate_validation.csv)

## 13. Initial Deployment Issues and Recovery

Initial deployment issues included:

- An AWS Lambda S3 PutObject permission failure.
- Three unsuccessful AWS Glue executions on December 12.
- Restricted Glue inspection permissions for the local
  AWS CLI identity.

Subsequent Lambda executions completed successfully,
and the Glue job demonstrated seven consecutive
successful daily executions.

Glue execution evidence was collected through the AWS
Management Console because the local CLI identity lacked
Glue inspection permissions.

The precise root causes of the initial Glue failures
were not independently established in this validation.

These incidents were retained as part of the operational
history rather than excluded from the evidence.

## 14. Automated Validation Script

A Python-based validation script was developed using
Boto3 to automate production verification.

Script location:

`../../scripts/verify_production.py`

The script performs:

- S3 ingestion partition verification
- Manifest status validation
- Expected versus actual record reconciliation
- Dataset-level validation
- Watermark verification
- CSV evidence generation
- JSON summary generation

Run from the project root:

```bash
python scripts/verify_production.py
```

The automated validation completed with an overall
status of PASS.

## 15. Evidence Inventory

| File | Description |
|---|---|
| 01_cloudwatch_execution_history.csv | Lambda execution history |
| 02_s3_manifest_listing.txt | Raw ingestion manifests |
| 03_manifest_reconciliation.csv | Dataset reconciliation results |
| 04_watermark_validation.json | Incremental ingestion state |
| 05_glue_execution_history.png | Glue execution history |
| 06_processed_parquet_verification.txt | Processed S3 objects |
| 07_athena_record_counts.csv | Analytical table record counts |
| 08_athena_duplicate_validation.csv | Duplicate key checks |
| production_summary.json | Automated validation summary |

## 16. Conclusion

The Wistia Video Analytics Data Pipeline demonstrated:

- Eight consecutive days of successful daily ingestion.
- Seven consecutive successful daily Glue ETL executions.
- A 100% manifest reconciliation pass rate.
- Successful incremental watermark validation.
- Five available analytical Parquet datasets.
- Five queryable Athena tables containing 154 records.
- Zero duplicate key groups across the validated tables.
- Recovery from initial deployment failures.
- Automated production verification and evidence generation.

The minimum seven-day ingestion requirement was exceeded.

The automated ingestion validation passed, and the
observed ETL and duplicate validation results support
successful pipeline operation during the validation period.

Full source-to-target reconciliation, additional data
quality checks, and CI/CD verification remain separate
from the scope of this production validation report.

---

**Project:** Wistia Video Analytics Data Pipeline

**Author:** Melkamu Mengistnew Teshome

**Validation period:** December 12–19, 2026

**Report date:** December 20, 2026

**AWS Region:** us-east-1

**Production ingestion validation:** PASS
