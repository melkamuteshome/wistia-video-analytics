# Wistia Video Analytics — End-to-End Cloud Data Engineering Pipeline

![Lambda](https://img.shields.io/badge/AWS_Lambda-Ingestion-FF9900)
![Python](https://img.shields.io/badge/Python-Automation-3776AB)
![PySpark](https://img.shields.io/badge/PySpark-Processing-E25A1C)
![Glue](https://img.shields.io/badge/AWS_Glue-ETL-8C4FFF)
![Athena](https://img.shields.io/badge/Athena-Analytics-4053D6)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)

![Tests](https://img.shields.io/badge/Tests-35_Passed-success)
![Coverage](https://img.shields.io/badge/Ingestion_Coverage-100%25-brightgreen)
![Validation](https://img.shields.io/badge/Validation-40%2F40-success)
![CI/CD](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF)

## 🚀 Live Interactive Dashboard

[![Streamlit Dashboard](https://img.shields.io/badge/Streamlit-Launch_Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://wistia-video-analytics.streamlit.app)

**[Explore the Live Dashboard](https://wistia-video-analytics.streamlit.app)**

An interactive marketing intelligence platform showcasing the analytical capabilities of an end-to-end AWS data engineering solution.

The dashboard provides seven analytical modules:

- Executive Overview
- Daily Engagement
- Visitor Engagement
- Geographical Performance
- Device and Browser Analysis
- Engagement and Retention
- Latest Media Statistics

Explore video performance, audience behavior, engagement trends, and actionable marketing insights through interactive visualizations and downloadable reports.

The public dashboard uses a simulated demonstration dataset to protect production data privacy and provide unrestricted access without AWS credentials.

## 1. Executive Summary

An end-to-end AWS data pipeline that extracts video and audience analytics from the Wistia REST API, preserves raw data, transforms it into dimensional analytical datasets, and supports interactive business intelligence. The project demonstrates incremental ingestion, operational monitoring, distributed transformation and reproducible production verification.

| Production metric | Result |
|---|---:|
| Consecutive ingestion dates validated | 8 |
| Dataset count checks passed | 40/40 |
| Failed dataset checks | 0 |
| Raw records reconciled | 142 |
| Analytical snapshot records | 154 |
| Dimension / fact tables | 2 / 3 |
| Analytical views | 7 |
| Duplicate key groups detected | 0 |
| Watermark validation | PASS |

**Validation period:** December 12–19, 2026. Raw and analytical counts cover different processing scopes and are not a direct source-to-target reconciliation.

## 2. Business Problem

Video analytics are distributed across API endpoints, making historical reporting, engagement analysis and audience segmentation difficult. Manual extraction introduces operational overhead, inconsistent reporting and duplicate-data risks.

## 3. Project Objectives

- Automate paginated API extraction and incremental ingestion.
- Preserve auditable raw data and persistent execution state.
- Transform semi-structured data into analytical fact and dimension tables.
- Provide reusable SQL analytics and dashboard capabilities.
- Verify operational reliability with reproducible evidence.

## 4. Solution Architecture

![Wistia Video Analytics Architecture](docs/images/wistia_architecture.png)

*Figure 1. End-to-end AWS cloud data engineering architecture for automated Wistia video analytics.*

### Data Pipeline & Processing Architecture

```mermaid
flowchart TD
    A["Wistia REST APIs"]
    B["Amazon EventBridge Scheduler"]
    C["AWS Lambda - Python Ingestion"]
    D["Amazon S3 - Raw JSON"]
    E["S3 - Manifests & Watermark"]
    F["AWS Glue - PySpark ETL"]
    G["Amazon S3 - Processed Parquet"]
    H["AWS Glue Data Catalog"]
    I["Amazon Athena - SQL Analytics"]
    J["7 Analytical SQL Views"]
    K["Streamlit - Public Dashboard"]
    L["Amazon CloudWatch"]
    M["Python - Data Validation"]
    N["Simulated Demo Dataset"]
    O["Video Performance"]
    P["Audience Segmentation"]
    Q["Engagement Analytics"]

    A --> C
    B --> C
    C --> D
    C --> E
    E -.-> C
    C -.-> L
    D --> F
    D --> M
    E --> M
    F --> G
    F -.-> L
    G -.-> H
    G --> I
    H --> I
    I --> J

    N --> K
    K --> O
    K --> P
    K --> Q

    classDef source fill:#4285F4,color:#fff,stroke:#174EA6
    classDef scheduler fill:#8C4FFF,color:#fff,stroke:#6030B5
    classDef aws fill:#FF9900,color:#000,stroke:#D97706
    classDef raw fill:#CD7F32,color:#000,stroke:#8B4513
    classDef storage fill:#3F8624,color:#fff,stroke:#276419
    classDef metadata fill:#8C4FFF,color:#fff,stroke:#6030B5
    classDef analytics fill:#4053D6,color:#fff,stroke:#283A9E
    classDef gold fill:#FFD700,color:#000,stroke:#D4A900
    classDef dashboard fill:#FF4B4B,color:#fff,stroke:#CC3333
    classDef monitoring fill:#24292E,color:#fff,stroke:#111827
    classDef quality fill:#00897B,color:#fff,stroke:#00695C
    classDef demo fill:#C0C0C0,color:#000,stroke:#808080

    class A source
    class B scheduler
    class C,F aws
    class D raw
    class E,G storage
    class H metadata
    class I analytics
    class J gold
    class K dashboard
    class L monitoring
    class M quality
    class N demo
    class O,P,Q gold
```

### Architectural Design

- **API Integration:** Python-based AWS Lambda functions extract video engagement data from Wistia REST APIs using pagination and incremental ingestion.
- **Workflow Scheduling:** Amazon EventBridge automates scheduled ingestion.
- **Incremental Processing:** Persistent watermarks and overlapping extraction windows accommodate delayed source updates.
- **Raw Data Storage:** Amazon S3 preserves extracted JSON records, execution manifests, and processing state.
- **Distributed Processing:** AWS Glue and PySpark perform data transformation, deduplication, and dimensional modeling.
- **Analytical Storage:** Apache Parquet provides columnar storage for two dimension tables and three fact tables.
- **Metadata Management:** AWS Glue Data Catalog maintains analytical table definitions.
- **SQL Analytics:** Amazon Athena exposes seven analytical views supporting video engagement analysis.
- **Data Quality:** Python verification scripts reconcile dataset counts, ingestion coverage, and watermark consistency.
- **Monitoring:** Amazon CloudWatch provides execution logs and operational visibility.
- **Business Intelligence:** Streamlit provides seven interactive analytical modules covering video performance, audience behavior, and engagement.

> **Dashboard Data Privacy:** The public Streamlit dashboard uses a simulated demonstration dataset to protect production data and support unrestricted access without AWS credentials.

---

## 5. Technology Stack

| Technology | Responsibility |
|---|---|
| Python, Boto3 | API ingestion and verification |
| AWS Lambda, EventBridge | Serverless ingestion and scheduling |
| Amazon S3 | Raw, processed and state storage |
| AWS Glue, PySpark | Distributed transformation |
| Apache Parquet | Compressed analytical storage |
| Glue Data Catalog, Athena | Metadata and serverless SQL |
| Streamlit | Interactive analytics |
| CloudWatch, IAM | Monitoring and access control |
| Git, GitHub, AWS CLI, VS Code | Development and operations |

## 6. Data Sources

| Dataset | Purpose |
|---|---|
| Media metadata | Video identifiers and attributes |
| Media statistics | Aggregated video performance |
| Daily statistics | Daily engagement measurements |
| Viewing events | Individual viewing activities |
| Visitors | Audience attributes |

## 7. Data Ingestion Pipeline

Python and AWS Lambda handle authenticated REST API requests, pagination, date-based extraction, raw JSON persistence, execution identifiers, manifest generation and operational logging.

```text
raw/ingestion_date=YYYY-MM-DD/run_id=<unique-id>/
    media_metadata
    media_statistics
    daily_statistics
    viewing_events
    visitors
    manifest.json
```

## 8. Incremental Loading and Watermark Management

Persistent state is maintained in `state/watermark.json`. The validated watermark recorded December 18, 2026 as the last successful extraction date, associated with the December 19 ingestion run. Overlapping extraction windows accommodate delayed source updates; downstream deduplication addresses repeated records.

## 9. Manifest-Based Reconciliation

Execution manifests record expected dataset counts. The verification script compares these counts against actual raw records in S3 and checks execution status, ingestion coverage and watermark consistency.

## 10. Data Lake Architecture

```text
Amazon S3/
├── raw/
├── processed/
│   ├── dim_media/
│   ├── dim_visitor/
│   ├── fact_daily_statistics/
│   ├── fact_media_statistics/
│   └── fact_viewing_events/
└── state/watermark.json
```

The raw layer preserves source evidence, the processed layer provides structured Parquet datasets, and the state layer maintains incremental extraction metadata.

## 11. AWS Glue and PySpark Transformation

Transformation responsibilities include normalization, type conversion, schema alignment, duplicate handling, dimensional modeling and Parquet serialization.

| Observed configuration | Value |
|---|---|
| Glue version | 5.0 |
| Worker type | G.1X |
| Capacity | 2 DPUs |
| Format | Snappy-compressed Parquet |
| Region | us-east-1 |

## 12. Dimensional Data Model

```mermaid
erDiagram
    DIM_MEDIA ||--o{ FACT_DAILY_STATISTICS : describes
    DIM_MEDIA ||--o{ FACT_MEDIA_STATISTICS : describes
    DIM_MEDIA ||--o{ FACT_VIEWING_EVENTS : describes
    DIM_VISITOR ||--o{ FACT_VIEWING_EVENTS : generates
```

These are conceptual analytical relationships, not physically enforced foreign keys.

## 13. Analytical Data Warehouse Layer

Athena queries the processed S3 datasets through Glue Data Catalog in `wistia_analytics_db`.

| Table | Records |
|---|---:|
| dim_media | 2 |
| dim_visitor | 28 |
| fact_daily_statistics | 74 |
| fact_media_statistics | 22 |
| fact_viewing_events | 28 |
| **Total** | **154** |

Snapshot observed December 20, 2026.

## 14. Business Intelligence and SQL Analytics

| View | Application |
|---|---|
| vw_daily_engagement | Engagement trends |
| vw_device_browser_analysis | Device and browser usage |
| vw_geographical_performance | Geographic audience distribution |
| vw_latest_media_statistics | Latest video metrics |
| vw_video_engagement_retention | Audience retention |
| vw_video_performance | Comparative video performance |
| vw_visitor_engagement | Visitor behavior |

```sql
SELECT * FROM wistia_analytics_db.vw_video_performance;
```

## 15. Interactive Analytics Dashboard

Streamlit provides a presentation layer for video performance, engagement trends, audience retention, visitor behavior, geographic distribution and device analysis. Dashboard implementation files reside in `dashboard/`.

## 16. Data Quality Framework

| Validation | Method |
|---|---|
| Ingestion coverage | Expected versus observed dates |
| Raw completeness | Manifest-to-record count checks |
| Incremental state | Watermark verification |
| Transformation | Glue execution history |
| Storage | S3 Parquet object verification |
| Analytical availability | Athena record counts |
| Key uniqueness | SQL duplicate-group checks |

Run the verification utility with authorized AWS access:

```bash
python scripts/verify_production.py
```

## 17. Eight-Day Production Validation

| Ingestion date | Checks | Status |
|---|---:|---|
| 2026-12-12 | 5/5 | PASS |
| 2026-12-13 | 5/5 | PASS |
| 2026-12-14 | 5/5 | PASS |
| 2026-12-15 | 5/5 | PASS |
| 2026-12-16 | 5/5 | PASS |
| 2026-12-17 | 5/5 | PASS |
| 2026-12-18 | 5/5 | PASS |
| 2026-12-19 | 5/5 | PASS |
| **Total** | **40/40** | **PASS** |

Eight consecutive ingestion dates exceed the seven-day observation requirement. Each selected successful execution reconciled with its manifest.
### 17.1 AWS Glue Production Execution History

The AWS Glue PySpark ETL pipeline successfully completed
processing across eight consecutive calendar days,
from December 12–19, 2026.

- **Successful executions displayed:** 9
- **Retries across displayed executions:** 0
- **AWS Glue version:** 5.0
- **Worker type:** G.1X
- **Processing capacity:** 2 DPUs
- **Average execution duration:** Approximately 2.6 minutes

![AWS Glue Production Execution History](docs/production_evidence/05_glue_execution_history.png)

The screenshot demonstrates successful production
execution on AWS. Earlier unsuccessful executions
are documented in the production validation report.

## 18. Duplicate Detection and Data Integrity

All five analytical tables returned zero duplicate groups for the evaluated keys. This does not establish comprehensive referential integrity, nullability, business-rule validation or full source-to-target reconciliation.

## 19. Monitoring and Observability

CloudWatch records ingestion outcomes and error messages. Glue execution history provides transformation status, duration and configuration. Early S3 permission errors and unsuccessful Glue executions were observed; subsequent runs succeeded. The evidence preserves this operational history rather than implying an error-free deployment.

## 20. Performance and Storage Efficiency

Five processed Parquet objects totaled approximately 23.2 KiB. Scheduled Glue runs from December 13–19 completed in roughly two to three minutes. These observations establish functional operation, not large-scale performance benchmarking. Serverless compute, incremental extraction and compressed storage support cost-conscious operation.

## 21. Security and Governance

The design uses authenticated API access and IAM-based AWS permissions. Credentials must remain outside version control. Review visitor data, account identifiers, logs and screenshots before publication. Least-privilege access, encryption and credential rotation should be enforced in deployment.

## 22. CI/CD and Deployment Strategy

Git and GitHub support version-controlled development. The intended CI/CD workflow includes automated testing, artifact generation, controlled deployment and post-deployment verification. Independent workflow-run evidence is required to establish successful CI/CD execution; ingestion validation alone does not establish it.

## 23. Repository Structure

```text
wistia-video-analytics/
├── dashboard/
├── data/
├── docs/
│   └── production_evidence/
├── infrastructure/
├── lambda_package/
├── scripts/verify_production.py
├── sql/
├── src/
├── tests/
├── requirements.txt
├── requirements-lambda.txt
├── .gitignore
└── README.md
```

## 24. Installation and Local Development

Prerequisites: Python 3.11, Git, AWS CLI, authorized AWS credentials and Wistia API access.

```bash
 git clone https://github.com/melkamuteshome/wistia-video-analytics.git
 cd wistia-video-analytics
 python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure authorized AWS and Wistia access according to the deployment guide. Never commit credentials.

## 25. Deployment and Operational Workflow

1. Configure AWS resources, IAM and API authentication.
2. Deploy Lambda and configure scheduling.
3. Extract and persist raw data, manifests and watermark state.
4. Execute Glue transformations and register analytical tables.
5. Query Athena views and consume dashboard results.
6. Monitor executions and run production verification.

## 26. Production Evidence and Documentation

| Evidence | Purpose |
|---|---|
| [Production validation report](docs/production_evidence/PRODUCTION_VALIDATION_REPORT.md) | Detailed findings |
| [Production summary](docs/production_evidence/production_summary.json) | Machine-readable results |
| [CloudWatch history](docs/production_evidence/01_cloudwatch_execution_history.csv) | Ingestion logs |
| [S3 manifests](docs/production_evidence/02_s3_manifest_listing.txt) | Execution inventory |
| [Manifest reconciliation](docs/production_evidence/03_manifest_reconciliation.csv) | Dataset checks |
| [Watermark](docs/production_evidence/04_watermark_validation.json) | Incremental state |
| [Glue history](docs/production_evidence/05_glue_execution_history.png) | Transformation runs |
| [Parquet verification](docs/production_evidence/06_processed_parquet_verification.txt) | Processed storage |
| [Athena counts](docs/production_evidence/07_athena_record_counts.csv) | Analytical availability |
| [Duplicate checks](docs/production_evidence/08_athena_duplicate_validation.csv) | Key uniqueness |
| [Deployment guide](docs/deployment_guide.md) | Deployment |
| [Data quality](docs/data_quality.md) | Validation methodology |
| [Technology justification](docs/technology_justification.md) | Design rationale |
| [Business insights](docs/business_insights.md) | Analytics applications |
| [Presentation](docs/wistia_video_analytics_presentation.pptx) | Project overview |

Review and sanitize evidence before publishing it.

## 27. Engineering Design Decisions

Lambda reduces infrastructure management; S3 separates raw, processed and state data; Glue and PySpark provide managed transformation; Parquet enables compressed columnar storage; Athena provides serverless SQL; manifests and watermarks support traceability and incremental processing.

## 28. Engineering Challenges and Solutions

| Challenge | Solution |
|---|---|
| Multiple API datasets | Modular extraction and pagination |
| Delayed updates | Overlapping extraction windows |
| Repeated records | Downstream deduplication |
| Ingestion completeness | Manifest reconciliation |
| Semi-structured data | PySpark normalization |
| Operational failures | CloudWatch and Glue troubleshooting |
| Analytical verification | Athena and Python validation |

## 29. Business Value

The platform supports centralized video analytics, consistent reporting, audience understanding, content optimization and reduced manual data collection. These are intended business benefits, not independently measured financial or productivity improvements.

## 30. Professional Skills Demonstrated

- **Data engineering:** API integration, ETL, incremental ingestion, data lakes, dimensional modeling, SQL and data quality.
- **Cloud engineering:** AWS serverless services, IAM integration, monitoring and troubleshooting.
- **Software engineering:** Python, modular development, Git, automated validation and technical documentation.
- **Analytics and systems engineering:** KPI modeling, business intelligence, system design and engineering trade-off analysis.

## 31. Project Status

| Component | Status |
|---|---|
| API ingestion and watermark | Validated |
| Glue transformations and Parquet storage | Verified |
| Athena tables and analytical views | Implemented |
| Manifest reconciliation | 40/40 passed |
| Evaluated duplicate keys | Zero duplicate groups |
| Operational monitoring | Verified |
| CI/CD execution | Independent evidence pending |
| Full source-to-target reconciliation | Not established by current evidence |

## 32. Conclusion

This project demonstrates the design, deployment and operational validation of an AWS data engineering solution integrating external APIs, serverless ingestion, distributed transformation, dimensional modeling and business intelligence. Eight consecutive validated ingestion dates and 40 successful dataset checks provide reproducible evidence of pipeline functionality.

## 33. About the Author

### Melkamu Teshome

**Data Engineering | Data Science | Machine Learning | Artificial Intelligence | Agentic AI | Generative AI | Industrial & Systems Engineering**

I am a multidisciplinary engineering and technology professional combining cloud data engineering, software development, advanced analytics, mathematical optimization and intelligent automation to build reliable data platforms, AI-driven solutions and optimized business systems. My background integrates academic research and practical engineering to address complex business and technical challenges.

**GitHub:** [github.com/melkamuteshome](https://github.com/melkamuteshome)

---

*Designed, developed, deployed and validated as an end-to-end cloud data engineering portfolio project.*



## Automated Testing and Code Quality

The ingestion layer is validated through automated unit tests using mocked HTTP responses and AWS service clients.

### Test Results

| Metric | Result |
|---|---|
| Automated tests | 35/35 passed |
| Failed tests | 0 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Executable statements covered | 139/139 |
| Branches covered | 30/30 |
| Test execution time | 2.34 seconds |
| CI coverage threshold | 90% |
| Bandit lines scanned | 1,588 |
| Low-severity security findings | 0 |
| Medium-severity security findings | 0 |
| High-severity security findings | 0 |
| Static security analysis | Passed |

### Testing Scope

- Wistia API authentication and request handling
- HTTP error handling and retry configuration
- API pagination and event deduplication
- Incremental data extraction
- Watermark management
- AWS Secrets Manager credential retrieval
- Amazon S3 JSON storage
- Manifest generation
- AWS Glue job submission
- Failure handling and connection cleanup

### Testing Technologies

| Technology | Purpose |
|---|---|
| Pytest | Automated unit testing |
| Pytest-cov | Statement and branch coverage |
| Responses | Mock HTTP API responses |
| unittest.mock | Mock AWS service interactions |
| Bandit | Python static security analysis |
| GitHub Actions | Continuous integration and deployment |

### Run Tests Locally

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Execute automated tests with coverage:

```bash
python -m pytest tests/ -v --cov=wistia_client --cov=lambda_ingest --cov-branch --cov-report=term-missing --cov-fail-under=90
```

Generate an HTML coverage report:

```bash
python -m pytest tests/ --cov=wistia_client --cov=lambda_ingest --cov-branch --cov-report=html
```

Run static security analysis:

```bash
python -m bandit -r src dashboard -ll
```

### CI/CD Quality Gates

The intended continuous integration workflow includes:

- Python dependency installation and validation
- Python syntax validation
- Automated unit testing
- Statement and branch coverage measurement
- Minimum 90% ingestion code coverage enforcement
- Bandit static security analysis
- HTML and XML coverage report generation
- JUnit test report generation
- GitHub Actions artifact storage

Production deployment is manually triggered and requires explicit deployment confirmation.

### Testing Limitations

The reported 100% statement and branch coverage applies specifically to the Wistia API client and Lambda ingestion modules, not the entire data pipeline.

AWS and HTTP operations are mocked during unit testing. Live pipeline execution is documented separately in the production validation evidence.

The pipeline maintains persistent ingestion watermarks to support incremental data extraction. Raw data is preserved in Amazon S3, enabling recovery and reprocessing if downstream AWS Glue job submission fails.
The local automated tests have passed successfully. Automated tests and GitHub Actions CI workflows have executed successfully. The interactive dashboard is deployed and accessible through Streamlit Community Cloud..
