# Wistia Video Analytics — Serverless AWS Data Engineering Pipeline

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

## Project Overview

A serverless AWS data engineering pipeline that automates the ingestion, transformation, validation, and analysis of video engagement data from Wistia REST APIs.

The pipeline uses Amazon EventBridge for scheduled execution, AWS Lambda for incremental API ingestion, Amazon S3 for raw and processed data storage, and AWS Glue with PySpark for distributed data transformation.

Persistent watermarks, overlapping extraction windows, execution manifests, and downstream deduplication support incremental processing, delayed source updates, and recovery from interrupted workflows.

The analytical layer consists of **two dimension tables, three fact tables, and seven analytical SQL views** accessible through Amazon Athena.

The pipeline completed **eight consecutive days of production validation**, with **40/40 dataset checks passing**, **35 automated tests passing**, and **zero duplicate key groups detected**.

A Streamlit dashboard provides seven interactive analytical modules covering video performance, audience behavior, engagement, and retention. The public demonstration uses simulated data to protect production data privacy.

## Key Project Metrics

| Category | Metric | Result |
|---|---|---:|
| **Production Validation** | Consecutive ingestion days validated | 8 |
| **Production Validation** | Dataset count checks passed | 40/40 |
| **Production Validation** | Failed dataset checks | 0 |
| **Data Ingestion** | Raw records reconciled | 142 |
| **Data Transformation** | Analytical snapshot records | 154 |
| **Data Modeling** | Dimension tables | 2 |
| **Data Modeling** | Fact tables | 3 |
| **Analytics Engineering** | Analytical SQL views | 7 |
| **Data Quality** | Duplicate key groups detected | 0 |
| **Data Quality** | Watermark validation | Passed |
| **Automated Testing** | Tests passed | 35 |
| **Code Coverage** | Ingestion modules (statement and branch) | 100% |
| **Business Intelligence** | Interactive dashboard modules | 7 |

### Production Validation Scope

Production ingestion was validated over eight consecutive days, from **December 12–19, 2026**.

All 40 dataset count checks passed, with zero duplicate key groups detected in the validated analytical datasets.

Raw and analytical record counts represent different processing scopes and should not be interpreted as a direct source-to-target reconciliation.

The reported 100% statement and branch coverage applies specifically to the two tested ingestion modules.

---

## Business Challenge

Video engagement data is distributed across multiple Wistia REST API endpoints, making it difficult to maintain consistent historical reporting, evaluate content performance, and understand audience behavior.

Manual data extraction introduces operational overhead, reporting delays, duplicate records, and limited visibility into ingestion failures.

The project addresses the following engineering challenges:

- Integrating fragmented API data into a centralized analytical platform.
- Handling API pagination and incremental data extraction.
- Capturing delayed source updates without introducing duplicate analytical records.
- Preserving execution state and supporting recovery from interrupted workflows.
- Transforming semi-structured JSON into dimensional analytical datasets.
- Monitoring pipeline execution and validating data completeness.
- Providing reusable SQL analytics and interactive business intelligence.

## Project Objectives

| Objective | Engineering Approach |
|---|---|
| Automated Ingestion | Scheduled AWS Lambda execution through Amazon EventBridge |
| Incremental Processing | Persistent watermarks and overlapping extraction windows |
| Data Reliability | Execution manifests, record count validation, and deduplication |
| Distributed Processing | AWS Glue and PySpark transformations |
| Analytical Modeling | Fact and dimension tables supporting reusable business metrics |
| Storage Efficiency | Apache Parquet and Amazon S3 |
| Business Intelligence | Amazon Athena SQL views and Streamlit dashboards |
| Observability | Amazon CloudWatch execution logs and monitoring |
| Software Quality | Automated testing, code coverage, and GitHub Actions CI/CD |

---

## Solution Architecture

The platform implements a serverless, scheduled batch processing architecture that integrates API ingestion, incremental data extraction, distributed data transformation, dimensional modeling, and analytical reporting.

The architecture separates ingestion, storage, processing, and consumption layers to support independent resource management, operational reliability, and cost-efficient processing.

Persistent watermarks, execution manifests, and overlapping extraction windows support recovery from interrupted workflows and capture delayed source updates. Downstream deduplication helps maintain analytical data integrity.

[View Detailed AWS Architecture Diagram](docs/images/wistia_architecture.png)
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

| Architecture Layer | Technology | Engineering Responsibility |
|---|---|---|
| Data Sources | Wistia REST APIs | Video metadata, viewing events, and audience engagement data |
| Workflow Scheduling | Amazon EventBridge | Automated execution of scheduled ingestion workflows |
| Data Ingestion | AWS Lambda, Python, Boto3 | Paginated API extraction and incremental ingestion |
| State Management | Amazon S3, Watermarks, Execution Manifests | Persistent processing state and ingestion recovery |
| Raw Data Storage | Amazon S3, JSON | Preservation of source records for validation and reprocessing |
| Distributed Processing | AWS Glue, PySpark | Data transformation, deduplication, and dimensional modeling |
| Analytical Storage | Amazon S3, Apache Parquet | Columnar storage for two dimension tables and three fact tables |
| Metadata Management | AWS Glue Data Catalog | Centralized analytical table definitions |
| Query Engine | Amazon Athena | Serverless SQL processing and seven analytical views |
| Data Quality | Python Validation Scripts | Record count reconciliation, ingestion coverage, and watermark validation |
| Monitoring | Amazon CloudWatch | Execution logging and operational troubleshooting |
| Security | AWS IAM | Resource permissions and access management |
| Business Intelligence | Streamlit | Seven interactive analytical modules |
| Automated Testing | Pytest, Coverage.py | Automated software testing and ingestion code coverage |
| DevOps & CI/CD | Git, GitHub Actions, AWS CLI | Version control, automated quality checks, and deployment workflows |

### Dashboard Data Privacy

The public Streamlit dashboard uses a simulated dataset to demonstrate analytical capabilities while protecting production data and allowing unrestricted access without AWS credentials.

Production ingestion, transformation, and validation results are documented separately through recorded execution evidence.

---

## Data Sources

The pipeline integrates five datasets from Wistia REST APIs to support video performance, audience segmentation, and engagement analytics.

| Source Dataset | Data Description | Analytical Application |
|---|---|---|
| `media_metadata` | Video identifiers and descriptive attributes | Content identification and classification |
| `media_statistics` | Aggregated video performance metrics | Video performance benchmarking |
| `daily_statistics` | Daily engagement measurements | Historical engagement and trend analysis |
| `viewing_events` | Individual viewing activities | Audience behavior and engagement analysis |
| `visitors` | Visitor identifiers and audience attributes | Audience segmentation and visitor analytics |

---

## Data Ingestion & Incremental Processing

### API Ingestion Workflow

AWS Lambda executes a Python-based ingestion workflow triggered by Amazon EventBridge. The ingestion process supports authenticated REST API requests, pagination, date-based extraction, and persistent execution tracking.

| Processing Stage | Implementation |
|---|---|
| Scheduling | Amazon EventBridge triggers scheduled ingestion |
| API Integration | Authenticated Wistia REST API requests |
| Pagination | Extraction of records across multiple API response pages |
| Incremental Extraction | Date-based extraction using persistent watermarks |
| Raw Data Persistence | JSON records stored in Amazon S3 |
| Execution Tracking | Unique execution identifiers and ingestion dates |
| Reconciliation | Execution manifests and dataset count verification |
| Monitoring | Amazon CloudWatch execution logs |

### Raw Data Organization

Raw datasets are organized by ingestion date and execution identifier to support traceability, validation, and reprocessing.

```text
raw/
└── ingestion_date=YYYY-MM-DD/
    └── run_id=<unique-id>/
        ├── media_metadata/
        ├── media_statistics/
        ├── daily_statistics/
        ├── viewing_events/
        ├── visitors/
        └── manifest.json
```

### Incremental Loading & Watermark Management

The pipeline maintains persistent ingestion state in Amazon S3 using `state/watermark.json`.

| Engineering Mechanism | Purpose |
|---|---|
| Persistent Watermark | Tracks the last successful extraction date |
| Overlapping Extraction Windows | Captures delayed source updates |
| Unique Run Identifiers | Distinguishes individual pipeline executions |
| Downstream Deduplication | Prevents repeated records from distorting analytical results |
| Persistent Execution State | Supports recovery from interrupted ingestion workflows |

The December 19, 2026 ingestion run recorded December 18, 2026 as the last successful extraction date.

### Manifest-Based Reconciliation

Each ingestion execution generates a manifest containing expected dataset record counts. Python verification scripts compare these counts against actual records stored in Amazon S3.

The verification process evaluates:

- Expected versus actual dataset counts.
- Daily ingestion coverage.
- Execution status.
- Watermark consistency.
- Raw dataset completeness relative to execution manifests.

**Validation Result:** All 40 dataset count checks passed across eight consecutive ingestion days, with zero failed checks.

---

## Data Lake Architecture

Amazon S3 provides centralized storage for raw API responses, transformed analytical datasets, execution manifests, and incremental processing state.

### Storage Layers

| Storage Layer | Data Format | Engineering Purpose |
|---|---|---|
| Raw | JSON | Source data preservation, traceability, and reprocessing |
| Processed | Snappy-compressed Parquet | Structured analytical datasets and efficient SQL querying |
| State | JSON | Persistent watermark management and incremental processing |
| Execution Manifests | JSON | Record count reconciliation and ingestion verification |

### Amazon S3 Directory Structure

```text
Amazon S3/
├── raw/
│   └── ingestion_date=YYYY-MM-DD/
│       └── run_id=<unique-id>/
├── processed/
│   ├── dim_media/
│   ├── dim_visitor/
│   ├── fact_daily_statistics/
│   ├── fact_media_statistics/
│   └── fact_viewing_events/
└── state/
    └── watermark.json
```

Separating raw records, processed datasets, and execution state supports independent data validation, historical investigation, and recovery from interrupted workflows.

---

## Distributed Data Transformation

AWS Glue and PySpark transform semi-structured JSON records into structured analytical datasets using distributed batch processing.

### ETL Processing Workflow

| Transformation Stage | Engineering Responsibility |
|---|---|
| Data Extraction | Read raw JSON datasets from Amazon S3 |
| Data Normalization | Convert semi-structured API responses into structured records |
| Schema Alignment | Standardize field names and data types |
| Data Deduplication | Handle repeated records from overlapping ingestion windows |
| Dimensional Modeling | Generate analytical fact and dimension tables |
| Data Serialization | Write Snappy-compressed Apache Parquet datasets |
| Analytical Storage | Persist transformed datasets in the processed S3 layer |

### AWS Glue Execution Configuration

| Configuration | Recorded Value |
|---|---|
| AWS Glue Version | 5.0 |
| Processing Framework | Apache Spark / PySpark |
| Worker Type | G.1X |
| Processing Capacity | 2 DPUs |
| Storage Format | Apache Parquet |
| Compression | Snappy |
| AWS Region | us-east-1 |

---

## Dimensional Data Modeling

The analytical model consists of **two dimension tables and three fact tables** supporting video performance analysis, audience segmentation, and historical engagement reporting.

### Entity Relationship Diagram

```mermaid
erDiagram
    DIM_MEDIA ||--o{ FACT_DAILY_STATISTICS : describes
    DIM_MEDIA ||--o{ FACT_MEDIA_STATISTICS : describes
    DIM_MEDIA ||--o{ FACT_VIEWING_EVENTS : describes
    DIM_VISITOR ||--o{ FACT_VIEWING_EVENTS : generates
```

The diagram represents logical analytical relationships. Foreign key constraints are not physically enforced by the underlying S3 and Athena architecture.

### Analytical Fact and Dimension Tables

| Table | Type | Records | Analytical Purpose |
|---|---|---:|---|
| `dim_media` | Dimension | 2 | Video metadata and descriptive attributes |
| `dim_visitor` | Dimension | 28 | Visitor attributes and audience segmentation |
| `fact_daily_statistics` | Fact | 74 | Daily engagement and historical trend analysis |
| `fact_media_statistics` | Fact | 22 | Aggregated video performance metrics |
| `fact_viewing_events` | Fact | 28 | Individual viewing activities and engagement behavior |
| **Total** | | **154** | |

### Analytical Query Layer

Amazon Athena provides serverless SQL access to the processed Parquet datasets through the AWS Glue Data Catalog.

| Configuration | Value |
|---|---|
| Analytical Database | `wistia_analytics_db` |
| Dimension Tables | 2 |
| Fact Tables | 3 |
| Analytical SQL Views | 7 |
| Total Snapshot Records | 154 |
| Snapshot Date | December 20, 2026 |

Record counts represent the observed analytical snapshot on December 20, 2026.

---

## Business Intelligence & SQL Analytics

Amazon Athena provides a serverless SQL query layer over the analytical datasets stored in Amazon S3. Seven reusable SQL views support video performance analysis, audience engagement, retention, and content reporting.

| Analytical SQL View | Business Application |
|---|---|
| `vw_daily_engagement` | Daily engagement trends and activity monitoring |
| `vw_device_browser_analysis` | Device and browser usage analysis |
| `vw_geographical_performance` | Geographic audience distribution |
| `vw_latest_media_statistics` | Latest available video performance metrics |
| `vw_video_engagement_retention` | Audience retention analysis |
| `vw_video_performance` | Comparative video performance analysis |
| `vw_visitor_engagement` | Visitor behavior and engagement analysis |

### Example Analytical Query

```sql
SELECT *
FROM wistia_analytics_db.vw_video_performance
LIMIT 10;
```

---

## Interactive Analytics Dashboard

The Streamlit dashboard provides seven interactive analytical modules for exploring video performance and audience behavior.

[![Launch Dashboard](https://img.shields.io/badge/Streamlit-Launch_Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://wistia-video-analytics.streamlit.app)

### Analytical Capabilities

- Video performance comparison
- Daily engagement trends
- Audience retention analysis
- Visitor behavior analysis
- Geographic audience distribution
- Device and browser usage
- Latest media statistics

The public dashboard uses simulated data to protect production information and allows visitors to explore the application without AWS credentials.

[View Dashboard Source Code](./dashboard/)

---

## Data Quality & Validation Framework

The pipeline implements validation checks across ingestion, incremental processing, transformation, storage, and analytical datasets.

| Validation Area | Validation Method | Purpose |
|---|---|---|
| Ingestion Coverage | Expected versus observed execution dates | Identify missing ingestion days |
| Raw Data Completeness | Manifest-to-record count reconciliation | Detect missing or unexpected records |
| Incremental Processing | Watermark verification | Confirm processing state consistency |
| ETL Execution | AWS Glue execution history | Verify transformation completion |
| Analytical Storage | S3 Parquet object verification | Confirm processed output availability |
| Analytical Availability | Amazon Athena record counts | Verify queryable analytical datasets |
| Key Uniqueness | SQL duplicate-group checks | Detect duplicate analytical keys |

### Automated Production Verification

The verification utility evaluates production evidence using authorized AWS access.

```powershell
python scripts/verify_production.py
```

[View Production Verification Script](./scripts/verify_production.py)

---

## Production Validation Results

The pipeline completed eight consecutive days of production ingestion validation from **December 12–19, 2026**, exceeding the original seven-day observation requirement.

### Daily Ingestion Validation

| Execution Date | Dataset Checks Passed | Status |
|---|---:|---|
| December 12, 2026 | 5/5 | ✅ Passed |
| December 13, 2026 | 5/5 | ✅ Passed |
| December 14, 2026 | 5/5 | ✅ Passed |
| December 15, 2026 | 5/5 | ✅ Passed |
| December 16, 2026 | 5/5 | ✅ Passed |
| December 17, 2026 | 5/5 | ✅ Passed |
| December 18, 2026 | 5/5 | ✅ Passed |
| December 19, 2026 | 5/5 | ✅ Passed |
| **Total** | **40/40** | **✅ 100% Passed** |

Each selected successful ingestion execution reconciled with its corresponding execution manifest.

### AWS Glue ETL Execution Performance

| Execution Metric | Observed Result |
|---|---:|
| Validation Period | December 12–19, 2026 |
| Successful Executions Displayed | 9 |
| Retries Across Displayed Executions | 0 |
| AWS Glue Version | 5.0 |
| Worker Type | G.1X |
| Processing Capacity | 2 DPUs |
| Average Execution Duration | Approximately 2.6 minutes |

### Production Execution Evidence

![AWS Glue Production Execution History](docs/production_evidence/05_glue_execution_history.png)

The execution history documents successful AWS Glue processing during the validation period. Earlier unsuccessful executions are documented separately in the production validation report.

---

## Duplicate Detection & Data Integrity

SQL-based uniqueness checks evaluated the designated keys across all five analytical tables.

| Analytical Table | Duplicate Key Groups | Status |
|---|---:|---|
| `dim_media` | 0 | ✅ Passed |
| `dim_visitor` | 0 | ✅ Passed |
| `fact_daily_statistics` | 0 | ✅ Passed |
| `fact_media_statistics` | 0 | ✅ Passed |
| `fact_viewing_events` | 0 | ✅ Passed |
| **Total** | **0** | **✅ Passed** |

### Validation Scope

The evaluated analytical keys contained zero duplicate groups. Additional validation would be required to establish comprehensive referential integrity, nullability compliance, business-rule accuracy, and full source-to-target reconciliation.

---

## Monitoring & Observability

The pipeline uses Amazon CloudWatch, AWS Glue execution history, and ingestion manifests to monitor operational health and investigate processing failures.

| Monitoring Component | Operational Purpose |
|---|---|
| Amazon CloudWatch | Lambda execution logs and error investigation |
| AWS Glue Job History | ETL execution status, duration, and resource utilization |
| Execution Manifests | Dataset counts and ingestion verification |
| Incremental Watermarks | Processing state and recovery tracking |
| Amazon Athena | Analytical record counts and duplicate detection |

### Operational Reliability

Initial deployment encountered Amazon S3 permission errors and unsuccessful AWS Glue executions. Subsequent executions completed successfully following corrective actions.

The production evidence preserves execution history to support troubleshooting and operational review.

---

## Performance & Storage Efficiency

The pipeline combines incremental extraction, serverless processing, and columnar storage to support efficient analytical workloads.

| Performance Metric | Observed Result |
|---|---:|
| Processed Parquet Objects | 5 |
| Total Processed Storage | Approximately 23.2 KiB |
| Scheduled Glue Execution Duration | 2–3 minutes |
| AWS Glue Processing Capacity | 2 DPUs |
| Storage Format | Apache Parquet |
| Query Engine | Amazon Athena |

### Engineering Optimization Strategies

- **Incremental Extraction** — Limits repeated retrieval of previously processed data.
- **Columnar Storage** — Supports selective column reads using Apache Parquet.
- **Serverless Processing** — Reduces the need for continuously provisioned compute infrastructure.
- **Distributed Transformation** — Uses AWS Glue and PySpark for data processing.
- **Reusable SQL Views** — Centralizes analytical logic and supports consistent reporting.

Performance measurements reflect the observed production workload. Large-scale benchmarking and load testing remain outside the validation scope.

---

## Security & Data Governance

The architecture uses authenticated API access and AWS Identity and Access Management (IAM) permissions to control access to cloud resources.

| Security Area | Implementation or Recommended Practice |
|---|---|
| API Authentication | Authenticated Wistia API requests |
| Access Management | IAM-based AWS resource permissions |
| Credential Management | Keep credentials and secrets outside version control |
| Data Privacy | Simulated datasets for public dashboard access |
| Data Integrity | Manifest reconciliation and duplicate detection |
| Operational Auditing | CloudWatch logs and execution history |
| Public Documentation | Review and sanitize production evidence before publication |

### Deployment Security Recommendations

- Apply least-privilege IAM permissions.
- Enable encryption for stored and transmitted data.
- Rotate API credentials and access keys regularly.
- Protect visitor identifiers and sensitive account information.
- Exclude credentials, private datasets, and sensitive logs from version control.

---

## Automated Testing & CI/CD

GitHub Actions supports automated software quality checks and deployment workflows for the data ingestion components.

### Automated Testing Results

| Quality Metric | Recorded Result |
|---|---:|
| Automated Tests Passed | 35 |
| Statement Coverage | 100% |
| Branch Coverage | 100% |
| Ingestion Modules Evaluated | 2 |
| Recorded CI Workflow Status | ✅ Successful |

The reported statement and branch coverage applies specifically to the two tested ingestion modules.

### Continuous Integration

The continuous integration workflow supports automated testing, code coverage reporting, and artifact generation.

### Continuous Deployment

The deployment workflow is designed to support controlled AWS deployment and post-deployment verification.

Successful continuous integration has been recorded. Live execution of the revised deployment workflow remains unverified.

### Run Automated Tests Locally

Install the development dependencies and execute the test suite from the repository root.

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

### Testing & Automation Resources

- [Automated Test Suite](./tests/)
- [GitHub Actions Workflows](./.github/workflows/)
- [Development Dependencies](./requirements-dev.txt)
- [Pytest Configuration](./pytest.ini)

---

## Repository Structure

| Directory or File | Purpose |
|---|---|
| [`.github/workflows/`](./.github/workflows/) | Continuous integration and deployment workflows |
| [`dashboard/`](./dashboard/) | Interactive Streamlit analytics application |
| [`docs/`](./docs/) | Technical documentation and architecture diagrams |
| [`docs/production_evidence/`](./docs/production_evidence/) | Production execution and validation evidence |
| [`scripts/`](./scripts/) | Operational verification utilities |
| [`src/`](./src/) | Data ingestion and processing implementation |
| [`tests/`](./tests/) | Automated unit tests |
| [`requirements.txt`](./requirements.txt) | Application dependencies |
| [`requirements-dev.txt`](./requirements-dev.txt) | Development and testing dependencies |
| [`requirements-lambda.txt`](./requirements-lambda.txt) | AWS Lambda dependencies |
| [`pytest.ini`](./pytest.ini) | Automated testing configuration |

---

## Installation & Local Development

### Prerequisites

- Python 3.11
- Git
- AWS CLI for cloud operations
- Authorized AWS credentials for production resources
- Wistia API access for live ingestion

### Clone the Repository

```powershell
git clone https://github.com/melkamuteshome/wistia-video-analytics.git
cd wistia-video-analytics
```

### Create a Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

### Run Automated Tests

```powershell
python -m pytest
```

Unit tests use mocked HTTP responses and AWS service clients to validate ingestion behavior independently of live production resources.

---

## Deployment & Operational Workflow

The production pipeline operates through the following stages.

| Step | Operational Activity | Technology |
|---:|---|---|
| 1 | Configure cloud resources and access permissions | AWS IAM, Secrets Manager |
| 2 | Schedule ingestion executions | Amazon EventBridge Scheduler |
| 3 | Extract video analytics data | AWS Lambda, Wistia REST APIs |
| 4 | Store raw data and execution manifests | Amazon S3 |
| 5 | Maintain incremental processing state | S3 Watermarks |
| 6 | Transform and deduplicate datasets | AWS Glue, PySpark |
| 7 | Store analytical datasets | Amazon S3, Apache Parquet |
| 8 | Register analytical metadata | AWS Glue Data Catalog |
| 9 | Execute analytical queries | Amazon Athena |
| 10 | Monitor and validate pipeline execution | CloudWatch, Python, SQL |

Persistent ingestion watermarks support incremental extraction. Retaining raw data in Amazon S3 enables downstream reprocessing when transformation jobs fail.

Production deployment requires authorized AWS access and explicit deployment confirmation.

---

## Engineering Challenges & Solutions

| Engineering Challenge | Implemented Solution |
|---|---|
| Multiple REST API endpoints | Modular extraction and pagination |
| Delayed source updates | Overlapping extraction windows |
| Repeated source records | Downstream deduplication |
| Incremental ingestion | Persistent processing watermarks |
| Ingestion completeness | Manifest-based record count reconciliation |
| Semi-structured JSON data | PySpark normalization and transformation |
| Transformation failures | Raw data preservation and reprocessing |
| Operational troubleshooting | CloudWatch logs and Glue execution history |
| Analytical data integrity | Athena SQL and Python validation |
| Production data privacy | Simulated public dashboard dataset |

---

## Production Evidence & Technical Documentation

The following resources document pipeline execution, data quality checks, and analytical validation.

### Production Validation Evidence

| Evidence | Verification Purpose |
|---|---|
| [Production Validation Report](./docs/production_evidence/PRODUCTION_VALIDATION_REPORT.md) | Consolidated production validation findings |
| [Production Summary](./docs/production_evidence/production_summary.json) | Machine-readable validation results |
| [CloudWatch Execution History](./docs/production_evidence/01_cloudwatch_execution_history.csv) | Ingestion execution monitoring |
| [Manifest Reconciliation](./docs/production_evidence/03_manifest_reconciliation.csv) | Dataset completeness verification |
| [Watermark Validation](./docs/production_evidence/04_watermark_validation.json) | Incremental processing state |
| [AWS Glue Execution History](./docs/production_evidence/05_glue_execution_history.png) | ETL execution evidence |
| [Athena Record Counts](./docs/production_evidence/07_athena_record_counts.csv) | Analytical dataset availability |
| [Duplicate Validation](./docs/production_evidence/08_athena_duplicate_validation.csv) | Analytical key uniqueness |
| [S3 Manifest Inventory](./docs/production_evidence/02_s3_manifest_listing.txt) | Raw ingestion execution inventory |
| [Parquet Storage Verification](./docs/production_evidence/06_processed_parquet_verification.txt) | Processed dataset storage verification |

### Technical Documentation

| Document | Description |
|---|---|
| [Architecture Diagram](./docs/images/wistia_architecture.png) | AWS architecture and data flow |
| [Deployment Guide](./docs/deployment_guide.md) | Cloud deployment instructions |
| [Data Quality Framework](./docs/data_quality.md) | Validation methodology |
| [Technology Justification](./docs/technology_justification.md) | Technology selection and design rationale |
| [Business Insights](./docs/business_insights.md) | Analytical applications and business questions |
| [Project Presentation](./docs/wistia_video_analytics_presentation.pptx) | End-to-end project and architecture overview |


---

## Business Value

The platform supports content and marketing teams in evaluating video performance through centralized engagement analytics.

- Compare video performance across content assets.
- Identify audience engagement and retention patterns.
- Analyze visitor behavior across devices and geographic regions.
- Monitor changes in engagement over time.
- Automate recurring data collection and analytical processing.
- Support consistent reporting through reusable SQL views.

These capabilities represent intended business benefits. Financial returns and productivity improvements have not been independently measured.

---

## Project Status

| Component | Status |
|---|---|
| REST API Integration | ✅ Implemented |
| Incremental Data Ingestion | ✅ Validated |
| AWS Lambda Scheduling | ✅ Operational during validation |
| AWS Glue ETL Processing | ✅ Verified |
| Apache Parquet Storage | ✅ Verified |
| Dimensional Data Modeling | ✅ Implemented |
| Athena Analytical Views | ✅ Implemented |
| Production Validation | ✅ 8 consecutive days |
| Manifest Reconciliation | ✅ 40/40 passed |
| Duplicate Key Validation | ✅ Zero duplicate groups |
| Automated Unit Testing | ✅ 35/35 passed |
| Ingestion Module Coverage | ✅ 100% statement and branch coverage |
| GitHub Actions CI | ✅ Successful recorded execution |
| Revised CD Workflow | Pending live verification |
| Streamlit Dashboard | ✅ Deployed with simulated data |

---

## Author

**Melkamu Teshome**

Data Engineer | Cloud Data Platforms | Analytics Engineering

[GitHub Profile](https://github.com/melkamuteshome)