# Deployment and Operational Guide

## Wistia Video Analytics Pipeline

**Author:** Melkamu Mengistnew Teshome, Ph.D.

## 1. Purpose

This document describes the deployment configuration, automated execution, monitoring, troubleshooting, and operational maintenance of the Wistia Video Analytics pipeline.

## 2. Prerequisites

- AWS account
- Wistia API access token
- GitHub account
- Python 3.11
- AWS CLI
- Git
- Visual Studio Code
- Appropriate AWS IAM permissions

## 3. AWS Resource Configuration

| Resource | Configuration |
|---|---|
| AWS Region | us-east-1 |
| S3 Bucket | wistia-video-analytics-melkamu |
| Lambda Function | wistia-video-ingestion |
| Lambda Runtime | Python 3.11 |
| Lambda Memory | 512 MB |
| Lambda Timeout | 15 minutes |
| Glue Job | wistia-video-analytics-etl |
| Glue Version | 5.0 |
| Glue Worker Type | G.1X |
| Glue Workers | 2 |
| Glue Timeout | 15 minutes |
| Athena Database | wistia_analytics_db |
| Scheduler | wistia-daily-ingestion |
| Secret Name | wistia/api/credentials |

## 4. Amazon S3 Storage Structure

```text
wistia-video-analytics-melkamu/
├── raw/
│   └── ingestion_date=YYYY-MM-DD/
│       └── run_id=UNIQUE_RUN_ID/
│           ├── media_metadata.json
│           ├── media_statistics.json
│           ├── daily_statistics.json
│           ├── viewing_events.json
│           ├── visitors.json
│           └── manifest.json
├── processed/
│   ├── dim_media/
│   ├── dim_visitor/
│   ├── fact_daily_statistics/
│   ├── fact_media_statistics/
│   └── fact_viewing_events/
├── scripts/
│   └── wistia-video-analytics-etl.py
├── state/
│   └── watermark.json
└── temp/
```

## 5. Credential Management

Store the Wistia API token in AWS Secrets Manager.

Secret name:

`wistia/api/credentials`

Required secret field:

`WISTIA_API_TOKEN`

Never commit actual API tokens or AWS credentials to GitHub.

The Lambda execution role must have permission to retrieve the designated secret.

## 6. IAM Configuration

The pipeline uses separate IAM roles for each service.

| IAM Role | Responsibility |
|---|---|
| wistia-lambda-execution-role | API ingestion, S3 access, secret retrieval, Glue invocation, and logging |
| AWSGlueServiceRole-Wistia | ETL execution, S3 access, and logging |
| wistia-scheduler-execution-role | Lambda invocation |
| wistia-github-deployment-policy | GitHub Actions deployment |

Permissions should be restricted to the required resources and operations.

The GitHub deployment role uses OIDC authentication rather than permanent AWS access keys.

## 7. Lambda Configuration

Configure the following environment variables:

| Variable | Value |
|---|---|
| S3_BUCKET | wistia-video-analytics-melkamu |
| SECRET_NAME | wistia/api/credentials |
| GLUE_JOB_NAME | wistia-video-analytics-etl |
| WISTIA_MEDIA_IDS | Comma-separated authorized Wistia media IDs |

The AWS region is provided by the Lambda runtime.

Lambda handler:

`lambda_ingest.lambda_handler`

The deployment package must contain:

- lambda_ingest.py
- wistia_client.py
- boto3
- requests
- urllib3
- Required transitive dependencies

The function retrieves API credentials, extracts data, writes raw datasets, records execution metadata, updates the watermark, and initiates the Glue job.

## 8. AWS Glue Configuration

The Glue job executes:

`s3://wistia-video-analytics-melkamu/scripts/wistia-video-analytics-etl.py`

Job parameters:

| Parameter | Value |
|---|---|
| --RAW_PATH | s3://wistia-video-analytics-melkamu/raw/ |
| --OUTPUT_PATH | s3://wistia-video-analytics-melkamu/processed/ |

The Glue job reads successful ingestion batches, transforms the data, validates analytical keys, and writes five Parquet datasets.

The current implementation reprocesses successful historical ingestion batches.

## 9. Automated Scheduling

Amazon EventBridge Scheduler invokes the Lambda ingestion function daily.

| Parameter | Configuration |
|---|---|
| Schedule Name | wistia-daily-ingestion |
| Cron Expression | 0 6 * * ? * |
| Time Zone | America/New_York |
| Start Date | December 13, 2026 |
| Final Scheduled Run | December 19, 2026 |
| End Date | December 20, 2026 |
| Flexible Time Window | Disabled |
| Target | wistia-video-ingestion |

The scheduled AWS pipeline does not require the local computer to remain running.

## 10. Automated Execution Sequence

```mermaid
flowchart TD
    A[EventBridge Scheduler] --> B[Lambda Ingestion]
    B --> C[Retrieve API Credentials]
    C --> D[Extract Wistia Data]
    D --> E[Write Raw JSON to S3]
    E --> F[Write Success Manifest]
    F --> G[Update Watermark]
    G --> H[Start Glue Job]
    H --> I[Read Successful Batches]
    I --> J[Transform and Deduplicate]
    J --> K[Data Quality Validation]
    K --> L[Write Parquet Tables]
    L --> M[Athena Analytics]
    M --> N[Streamlit Dashboard]
```

## 11. GitHub CI/CD Deployment

The repository contains two GitHub Actions workflows:

- .github/workflows/ci.yml
- .github/workflows/cd.yml

### Continuous Integration

The CI workflow performs:

- Python syntax validation.
- Bandit static security analysis.

### Continuous Delivery

The CD workflow performs:

- Repository checkout.
- Python environment configuration.
- Syntax and security validation.
- Lambda deployment package creation.
- ZIP package validation.
- AWS authentication through OIDC.
- Optional Glue script deployment.
- Optional Lambda code deployment.
- Deployment status verification.

### Validation-Only Mode

1. Open GitHub Actions.
2. Select Wistia Pipeline CD.
3. Click Run workflow.
4. Select the main branch.
5. Leave the production deployment option unchecked.
6. Execute the workflow.

Validation-only mode does not modify AWS production code.

### Production Deployment Mode

1. Confirm that no production execution is active.
2. Preserve the existing working Lambda package and Glue script.
3. Review the proposed code changes.
4. Open the CD workflow.
5. Enable the production deployment option.
6. Execute the workflow.
7. Verify Lambda deployment status.
8. Verify the deployed Glue script.
9. Perform controlled end-to-end testing.

Actual automated deployment remains pending verification.

## 12. Monitoring and Daily Operations

Each scheduled production run must be verified independently.

### Lambda Monitoring

Review:

- Invocation status.
- Execution duration.
- Errors and exceptions.
- Ingestion record counts.
- Unique run identifier.
- Glue job run identifier.

CloudWatch log group:

`/aws/lambda/wistia-video-ingestion`

### Amazon S3 Monitoring

Verify:

- New ingestion-date partition.
- New execution-ID directory.
- Expected JSON datasets.
- Successful execution manifest.
- Updated watermark.

### AWS Glue Monitoring

Verify:

- Job run status.
- Start and completion timestamps.
- Execution duration.
- Data quality validation results.
- Error messages.
- Processed Parquet outputs.

A successful Lambda invocation does not guarantee successful Glue completion because the Glue job executes asynchronously.

### Athena Monitoring

Verify that all five analytical tables remain accessible.

```sql
SELECT 'dim_media' AS table_name, COUNT(*) AS row_count
FROM wistia_analytics_db.dim_media

UNION ALL

SELECT 'dim_visitor', COUNT(*)
FROM wistia_analytics_db.dim_visitor

UNION ALL

SELECT 'fact_daily_statistics', COUNT(*)
FROM wistia_analytics_db.fact_daily_statistics

UNION ALL

SELECT 'fact_media_statistics', COUNT(*)
FROM wistia_analytics_db.fact_media_statistics

UNION ALL

SELECT 'fact_viewing_events', COUNT(*)
FROM wistia_analytics_db.fact_viewing_events;
```

Record counts should be interpreted alongside ingestion dates, source activity, and deduplication results.

A successful daily run may legitimately contain no new viewing events.

## 13. Dashboard Execution

Activate the local Python environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Launch the dashboard:

```powershell
streamlit run dashboard/app.py
```

Default local address:

http://localhost:8501

The dashboard requires authorized AWS access to Athena, the Glue Data Catalog, and the relevant S3 data and query-result locations.

The dashboard is currently hosted locally.

## 14. Troubleshooting Guide

| Issue | Possible Cause | Recommended Action |
|---|---|---|
| API authentication failure | Invalid or expired token | Verify Secrets Manager configuration |
| API rate limiting | Too many requests | Review retry and backoff behavior |
| Lambda timeout | Large API extraction | Review pagination and execution duration |
| S3 AccessDenied | Missing IAM permission | Review the specific denied S3 resource |
| Glue fails to start | Missing StartJobRun permission | Review Lambda execution role |
| Glue write failure | Missing S3 write permission | Review Glue execution role and folder-marker permissions |
| Glue validation failure | Invalid or duplicate analytical keys | Inspect raw batches and ETL logs |
| Athena query failure | Incorrect schema or S3 location | Review Glue Data Catalog |
| Dashboard permission error | Missing Athena, Glue, or S3 access | Review dashboard IAM permissions |
| OIDC authentication failure | Incorrect trust-policy conditions | Verify repository identity and branch claims |
| CD security failure | Bandit finding | Review and resolve the reported issue |

## 15. Recovery Strategy

If ingestion fails:

1. Inspect CloudWatch logs.
2. Identify the failed operation.
3. Review the execution manifest and watermark.
4. Correct the underlying issue.
5. Re-execute ingestion when appropriate.
6. Verify raw data and downstream transformation.

If Glue fails after successful ingestion:

1. Inspect Glue execution logs.
2. Confirm that raw data is available.
3. Correct the transformation or permission issue.
4. Re-execute the Glue job.
5. Validate processed tables using Athena.

Raw ingestion history supports reprocessing without necessarily repeating API extraction.

The current pipeline does not provide fully transactional exactly-once execution or atomic publication across all five tables.

## 16. Seven-Day Production Evidence

| Day | Date | Lambda | Glue | Athena Validation |
|---|---|---|---|---|
| 1 | Dec 13, 2026 | Pending | Pending | Pending |
| 2 | Dec 14, 2026 | Pending | Pending | Pending |
| 3 | Dec 15, 2026 | Pending | Pending | Pending |
| 4 | Dec 16, 2026 | Pending | Pending | Pending |
| 5 | Dec 17, 2026 | Pending | Pending | Pending |
| 6 | Dec 18, 2026 | Pending | Pending | Pending |
| 7 | Dec 19, 2026 | Pending | Pending | Pending |

For each day, preserve:

- Execution timestamp.
- Lambda run identifier.
- Glue job run identifier.
- Ingestion record counts.
- Data quality results.
- Source data coverage.
- Relevant screenshots or sanitized logs.

Do not mark a production day successful until ingestion and downstream transformation have been verified.

## 17. Cost Management and Resource Cleanup

After completing the production execution and collecting submission evidence:

1. Confirm all seven production runs.
2. Complete final data quality validation.
3. Preserve project source code and documentation.
4. Preserve required datasets and sanitized execution evidence.
5. Verify the scheduler has stopped triggering new runs.
6. Confirm no Glue jobs are running.
7. Remove unnecessary project-specific AWS resources.
8. Review Secrets Manager, CloudWatch, S3, and Athena-related storage costs.
9. Review AWS Billing and Cost Explorer.

Do not delete resources required by other projects.

Retained S3 objects, secrets, and CloudWatch logs may continue to incur charges.

## 18. Operational Limitations

- Downstream Glue completion is asynchronous.
- Full historical reprocessing may become inefficient as data grows.
- Automated failure notifications are not yet implemented.
- Multi-table publication is not atomic.
- Automated rollback is not yet implemented.
- The dashboard is locally hosted.
- Actual CI/CD deployment requires final verification.
- Seven-day production results remain pending.

## 19. Conclusion

The Wistia Video Analytics pipeline provides automated serverless ingestion, managed ETL, analytical storage, SQL reporting, and interactive dashboards.

This operational guide establishes procedures for deployment, monitoring, troubleshooting, recovery, validation, and cost management.
