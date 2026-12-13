# Wistia Video Analytics — End-to-End Data Engineering Project

## 1. Project Overview

This project implements an end-to-end, cloud-native data engineering pipeline for collecting, processing, analyzing, and visualizing video engagement data from the Wistia Stats API.

The solution leverages AWS serverless services, Python, PySpark, SQL, dimensional data modeling, and Streamlit to transform raw video analytics data into actionable business insights.

## 2. Business Objectives

- Automate media-level and visitor-level data collection.
- Monitor video performance and audience engagement.
- Analyze geographical audience distribution.
- Identify device and browser usage patterns.
- Evaluate video engagement and retention.
- Support data-driven marketing decisions.
- Reduce manual reporting through automated data pipelines.

## 3. System Architecture

```mermaid
flowchart TD
    A[Amazon EventBridge Scheduler] --> B[AWS Lambda]
    S[AWS Secrets Manager] --> B
    W[Wistia Stats API] <--> B
    B --> C[Amazon S3 Raw Data]
    B --> D[AWS Glue PySpark ETL]
    C --> D
    D --> E[Data Quality Validation]
    E --> F[Amazon S3 Processed Parquet]
    F --> G[Amazon Athena]
    H[AWS Glue Data Catalog] --> G
    G --> I[Streamlit Dashboards]
    B --> J[Amazon CloudWatch]
    D --> J
    K[GitHub Actions CI/CD] -. Deployment .-> B
    K -. Script Deployment .-> L[S3 ETL Scripts]
    L --> D
```

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | API integration and ingestion |
| Wistia Stats API | Video analytics data source |
| AWS Lambda | Serverless data ingestion |
| Amazon S3 | Raw and processed data storage |
| AWS Glue | Distributed PySpark ETL |
| PySpark | Data transformation and validation |
| Apache Parquet | Columnar analytical storage |
| AWS Glue Data Catalog | Table metadata management |
| Amazon Athena | Serverless SQL analytics |
| SQL | Business metrics and analytical views |
| Streamlit | Interactive business dashboards |
| Plotly | Interactive visualizations |
| EventBridge Scheduler | Automated daily execution |
| AWS Secrets Manager | Secure API credential storage |
| AWS IAM | Access control |
| Amazon CloudWatch | Logging and monitoring |
| GitHub Actions | CI/CD automation |
| OpenID Connect | Temporary AWS authentication |
| Bandit | Python static security analysis |
| Git and GitHub | Version control |

## 5. Data Ingestion

The ingestion layer retrieves data from the Wistia API using a reusable Python API client.

### Data Sources

- Media metadata
- Media statistics
- Daily statistics
- Viewing events
- Visitor information

### Ingestion Features

- REST API authentication
- Pagination
- Incremental data extraction
- Watermark-based processing
- Initial historical data extraction
- Two-day overlap for incremental extraction
- API retry handling
- Exponential backoff
- Unique execution identifiers
- Execution manifests
- Secure credential retrieval

Raw data is stored in Amazon S3 using ingestion-date and execution-ID partitions.

## 6. Data Transformation

AWS Glue executes a PySpark ETL job that transforms raw JSON data into structured analytical datasets.

The transformation process includes:

1. Reading successful ingestion batches.
2. Schema processing.
3. Data type conversion.
4. Data cleaning.
5. Duplicate removal.
6. Dimension and fact table creation.
7. Data quality validation.
8. Writing processed datasets in Parquet format.

## 7. Dimensional Data Model

The analytical layer consists of two dimension tables and three fact tables.

| Table | Type | Description |
|---|---|---|
| dim_media | Dimension | Video metadata |
| dim_visitor | Dimension | Visitor attributes |
| fact_daily_statistics | Fact | Daily video performance |
| fact_media_statistics | Fact | Historical media statistics snapshots |
| fact_viewing_events | Fact | Individual viewing events |

## 8. Data Quality

The pipeline implements validation rules to improve data reliability.

- Primary key uniqueness
- Null key detection
- Duplicate detection
- Referential integrity
- Successful ingestion manifest filtering
- Execution logging
- Failure detection

Data quality checks are performed before processed datasets are written.

### Initial Validation Results

| Table | Records | Duplicate Key Groups |
|---|---:|---:|
| dim_media | 2 | 0 |
| dim_visitor | 23 | 0 |
| fact_daily_statistics | 62 | 0 |
| fact_media_statistics | 8 | 0 |
| fact_viewing_events | 23 | 0 |
| Total | 118 | 0 |

These results represent initial development validation and will be updated following production execution.

## 9. Amazon Athena Analytics

The analytical database is:

`wistia_analytics_db`

Seven analytical views support business reporting:

- vw_daily_engagement
- vw_device_browser_analysis
- vw_geographical_performance
- vw_latest_media_statistics
- vw_video_engagement_retention
- vw_video_performance
- vw_visitor_engagement

These views provide reusable SQL-based business metrics for the dashboard layer.

## 10. Interactive Dashboards

The Streamlit application provides seven analytical pages:

1. Executive Overview
2. Daily Engagement
3. Visitor Engagement
4. Geographical Performance
5. Device and Browser Analysis
6. Engagement and Retention
7. Latest Media Statistics

The dashboards support interactive exploration of video performance and audience behavior.

## 11. Preliminary Business Insights

Initial development data indicates:

- Mobile devices account for most observed visitor records.
- Audience activity spans multiple geographical regions.
- Video engagement varies significantly between media assets.
- Video loading activity does not necessarily translate into video plays.
- Engagement and retention metrics can support marketing optimization.

These findings are preliminary and should not be generalized beyond the available sample.

## 12. Pipeline Automation

Amazon EventBridge Scheduler automatically invokes the ingestion Lambda function.

The Lambda function retrieves API data, stores raw datasets in Amazon S3, and initiates the AWS Glue ETL job.

AWS Glue processes the accumulated successful ingestion batches and updates the analytical datasets.

The AWS ingestion and transformation pipeline operates independently of the local development computer.

The Streamlit dashboard runs locally unless separately deployed.

## 13. CI/CD Pipeline

GitHub Actions provides continuous integration and manually triggered continuous delivery.

### Continuous Integration

- Python syntax validation
- Bandit static security analysis

### Continuous Delivery

- Python environment configuration
- Lambda dependency installation
- Lambda ZIP package creation
- Deployment package validation
- AWS authentication using OIDC
- Glue ETL script deployment
- Lambda function deployment
- Deployment status verification

The CD workflow supports two execution modes:

- Validation only
- Production deployment

Validation-only execution completed successfully.

Actual automated production deployment remains pending verification.

## 14. Security

The project implements the following security measures:

- API credentials stored in AWS Secrets Manager.
- IAM roles for AWS service access.
- Temporary GitHub Actions credentials through OIDC.
- Environment variables for runtime configuration.
- Separation of development and deployment dependencies.
- Static Python security analysis.

Sensitive credentials and private visitor data must not be committed to the repository.

## 15. Production Execution

The pipeline is configured for seven consecutive days of scheduled execution.

| Parameter | Configuration |
|---|---|
| Start date | December 13, 2026 |
| Final scheduled run | December 19, 2026 |
| Frequency | Daily |
| Execution time | 6:00 AM EST |
| Scheduler | Amazon EventBridge Scheduler |
| Ingestion | AWS Lambda |
| Transformation | AWS Glue |

### Production Execution Tracking

| Day | Date | Ingestion | ETL | Validation |
|---|---|---|---|---|
| 1 | Dec 13 | Pending | Pending | Pending |
| 2 | Dec 14 | Pending | Pending | Pending |
| 3 | Dec 15 | Pending | Pending | Pending |
| 4 | Dec 16 | Pending | Pending | Pending |
| 5 | Dec 17 | Pending | Pending | Pending |
| 6 | Dec 18 | Pending | Pending | Pending |
| 7 | Dec 19 | Pending | Pending | Pending |

Execution results will be updated using actual AWS logs and data validation evidence.

## 16. Repository Structure

```text
wistia-video-analytics/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── cd.yml
├── dashboard/
│   └── app.py
├── docs/
├── src/
│   ├── ingestion/
│   │   ├── lambda_ingest.py
│   │   ├── wistia_client.py
│   │   ├── ingest.py
│   │   ├── explore_api.py
│   │   ├── explore_endpoints.py
│   │   ├── test_connection.py
│   │   └── validate_client.py
│   └── transformation/
│       ├── inspect_schema.py
│       ├── wistia_etl.py
│       └── wistia_glue_etl.py
├── requirements.txt
├── requirements-lambda.txt
├── .gitignore
└── README.md
```

## 17. Local Dashboard Execution

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dashboard dependencies:

```powershell
python -m pip install -r requirements.txt
python -m pip install streamlit pandas plotly pyarrow
```

Configure authorized AWS credentials and ensure access to Amazon Athena, Amazon S3, and the Glue Data Catalog.

Run the dashboard:

```powershell
streamlit run dashboard/app.py
```

## 18. Design Decisions

The architecture prioritizes:

- Serverless infrastructure
- Cost efficiency
- Incremental data ingestion
- Secure credential management
- Automated execution
- Reproducible deployment
- Data quality
- Maintainability
- Separation of ingestion, transformation, and analytics

## 19. Limitations and Future Improvements

- Expand the number of monitored videos.
- Implement automated failure notifications.
- Add stronger end-to-end integration tests.
- Introduce automated production data quality reporting.
- Improve incremental transformation efficiency.
- Implement atomic dataset publication.
- Add infrastructure as code.
- Deploy the dashboard to a managed cloud environment.
- Expand CI/CD deployment verification and rollback capabilities.

## 20. Project Status

- Architecture design: Completed
- API ingestion: Implemented and tested
- Cloud storage: Implemented
- PySpark ETL: Implemented and tested
- Data quality validation: Implemented
- SQL analytics: Implemented and tested
- Streamlit dashboards: Implemented and tested
- Automated scheduling: Configured
- CI/CD validation: Successful
- Actual CI/CD deployment: Pending verification
- Seven-day production execution: Pending
- Final production validation: Pending

## 21. Author

**Melkamu Mengistnew Teshome, Ph.D.**

Data Engineering | Data Science | Systems Engineering

GitHub: https://github.com/melkamuteshome

## 22. Conclusion

This project demonstrates the implementation of an end-to-end cloud data engineering solution integrating REST APIs, serverless ingestion, distributed data processing, dimensional modeling, analytical SQL, interactive dashboards, and secure CI/CD automation.

The solution establishes a foundation for automated video analytics and data-driven marketing decisions.
