# Technology Selection and Architecture Justification

## Wistia Video Analytics — End-to-End Data Engineering Project

**Author:** Melkamu Mengistnew Teshome, Ph.D.

## 1. Introduction

The objective of this document is to explain the engineering decisions behind the Wistia Video Analytics pipeline, including why each technology was selected, alternatives considered, benefits, and limitations.

The architecture prioritizes automation, scalability, security, cost efficiency, data quality, and maintainability.

## 2. Architecture Design Principles

The following principles guided the system design:

- Serverless infrastructure where practical.
- Separation of ingestion, transformation, storage, and analytics.
- Incremental data ingestion.
- Secure credential management.
- Automated and repeatable execution.
- Data quality and integrity.
- Cost-efficient resource utilization.
- Reproducible software deployment.
- Scalability as data volumes increase.

## 3. Technology Selection and Justification

### 3.1 Wistia Stats API

**Purpose:** Source of video performance and visitor analytics.

**Why selected:**

- Provides direct access to video analytics data.
- Supports automated programmatic extraction.
- Provides media-level and visitor-level information.
- Eliminates dependency on manual report downloads.
- Supports the business objective of monitoring video engagement.

**Alternative:** Manual CSV exports.

**Trade-off:** API integration requires authentication, pagination, rate-limit handling, and monitoring for API changes.

### 3.2 Python

**Purpose:** API integration, ingestion, automation, and application development.

**Why selected:**

- Strong ecosystem for data engineering.
- Native integration with AWS through Boto3.
- Excellent support for REST APIs and JSON processing.
- Readable and maintainable syntax.
- Compatibility with PySpark and Streamlit.

**Alternatives:** Java, Scala, and JavaScript.

**Trade-off:** Python is less suitable than some compiled languages for certain CPU-intensive workloads.

### 3.3 Requests and urllib3

**Purpose:** REST API communication and retry management.

**Why selected:**

- Simplifies HTTP requests.
- Supports authentication headers and query parameters.
- Enables reusable HTTP sessions.
- Supports retry strategies and exponential backoff.
- Handles temporary API failures and rate limiting.

**Alternatives:** HTTPX and Python urllib.

**Trade-off:** Synchronous requests can limit throughput when extracting very large numbers of visitor records.

### 3.4 Boto3

**Purpose:** Programmatic interaction with AWS services.

**Why selected:**

- Official AWS SDK for Python.
- Provides integration with Amazon S3, Secrets Manager, and AWS Glue.
- Supports IAM-based authentication.
- Enables automated service interaction without manual console operations.

**Alternatives:** AWS CLI and direct AWS REST API calls.

**Trade-off:** Requires careful exception handling and IAM permission configuration.

### 3.5 AWS Lambda

**Purpose:** Serverless API data ingestion.

**Why selected:**

- Eliminates the need to maintain dedicated servers.
- Supports event-driven execution.
- Integrates with EventBridge Scheduler.
- Provides automatic infrastructure management.
- Charges primarily according to requests and execution duration.
- Can retrieve credentials securely from Secrets Manager.
- Can initiate the Glue transformation job after ingestion.

**Alternatives:** Amazon EC2, Amazon ECS, and Apache Airflow.

**Why not EC2:** A continuously running server is unnecessary for a short daily ingestion workload.

**Why not Airflow:** The current workflow is relatively simple and does not justify the operational complexity of a dedicated orchestration environment.

**Trade-off:** Lambda has execution-time and deployment-package limits. Larger workloads may require distributed ingestion or container-based processing.

### 3.6 Amazon S3

**Purpose:** Raw and processed data lake storage.

**Why selected:**

- Durable and scalable object storage.
- Separates storage from computing resources.
- Supports JSON and Parquet data formats.
- Integrates directly with Lambda, Glue, and Athena.
- Preserves historical ingestion batches.
- Supports reprocessing and auditing.
- Avoids maintaining a dedicated database server for raw data.

**Alternatives:** Amazon RDS, Amazon EFS, and local storage.

**Trade-off:** S3 does not provide traditional relational transactions. Dataset consistency must be managed by the pipeline.

### 3.7 JSON

**Purpose:** Raw API data storage.

**Why selected:**

- Preserves the original API response structure.
- Supports nested and semi-structured data.
- Simplifies debugging and historical reprocessing.
- Avoids premature transformation of source records.

**Alternatives:** CSV, Avro, and Parquet.

**Trade-off:** JSON is less storage-efficient and generally slower for analytical queries than columnar formats.

### 3.8 AWS Glue

**Purpose:** Managed ETL execution.

**Why selected:**

- Provides managed Apache Spark infrastructure.
- Integrates with Amazon S3 and the Glue Data Catalog.
- Supports distributed data transformation.
- Enables scheduled or programmatically triggered execution.
- Avoids maintaining a permanent Spark cluster.
- Provides execution logs and monitoring.

**Alternatives:** Amazon EMR, Databricks, AWS Lambda, and Pandas.

**Why not EMR:** A dedicated or separately managed cluster introduces additional complexity for this workload.

**Trade-off:** Glue startup time and minimum computing resources can be inefficient for very small datasets.

For the current data volume, Pandas or Lambda-based transformation could be cheaper. Glue was selected to demonstrate scalable data engineering and accommodate future workload growth.

### 3.9 PySpark

**Purpose:** Data cleaning, transformation, deduplication, and dimensional modeling.

**Why selected:**

- Supports distributed data processing.
- Provides DataFrame and SQL interfaces.
- Supports joins, aggregations, and window functions.
- Handles semi-structured data.
- Supports schema enforcement and data quality validation.
- Integrates with AWS Glue.

**Alternatives:** Pandas, Polars, and SQL-only transformations.

**Trade-off:** Spark introduces processing overhead and additional complexity for small datasets.

### 3.10 Apache Parquet

**Purpose:** Processed analytical data storage.

**Why selected:**

- Column-oriented storage format.
- Supports efficient compression.
- Allows analytical engines to read selected columns.
- Preserves data types and schema information.
- Integrates with Spark and Athena.
- Can reduce query scanning costs compared with JSON or CSV.

**Alternatives:** CSV, JSON, and Apache Avro.

**Trade-off:** Parquet is not directly human-readable and requires compatible processing tools.

### 3.11 AWS Glue Data Catalog

**Purpose:** Centralized analytical metadata management.

**Why selected:**

- Maintains table schemas and storage locations.
- Enables Athena to query S3 datasets as relational tables.
- Separates physical data storage from logical table definitions.
- Provides integration across AWS analytical services.

**Alternatives:** Apache Hive Metastore and external metadata platforms.

**Trade-off:** Schema changes must be coordinated between the ETL process and catalog definitions.

### 3.12 Amazon Athena

**Purpose:** Serverless SQL analytics.

**Why selected:**

- Queries data directly from Amazon S3.
- Eliminates the need to maintain a dedicated analytical database.
- Supports standard SQL-based analysis.
- Integrates with Parquet and the Glue Data Catalog.
- Charges primarily according to data scanned under on-demand SQL pricing.
- Supports reusable analytical views.

**Alternatives:** Amazon Redshift, Snowflake, and Amazon RDS.

**Why not Redshift or Snowflake:** The current analytical workload does not require a dedicated data warehouse.

**Trade-off:** Query performance depends on file organization, data format, and query design. Repeated queries can increase costs.

### 3.13 SQL

**Purpose:** Business metrics, analytical views, and reporting.

**Why selected:**

- Widely adopted analytical language.
- Supports joins, aggregations, and filtering.
- Makes business logic transparent and reusable.
- Separates analytical calculations from dashboard presentation.
- Enables independent validation of processed data.

**Alternatives:** PySpark-only calculations and Pandas.

**Trade-off:** Complex SQL requires careful optimization and documentation.

### 3.14 Dimensional Data Modeling

**Purpose:** Organizing analytical data into fact and dimension tables.

**Why selected:**

- Simplifies analytical queries.
- Separates descriptive attributes from measurable events.
- Supports consistent business metrics.
- Improves maintainability and reporting usability.
- Provides a foundation for future analytical expansion.

**Implemented dimensions:**

- dim_media
- dim_visitor

**Implemented facts:**

- fact_daily_statistics
- fact_media_statistics
- fact_viewing_events

**Alternatives:** Fully normalized relational models and a single denormalized table.

**Trade-off:** Dimensional modeling requires careful definition of table grain, keys, and historical behavior.

### 3.15 Streamlit

**Purpose:** Interactive business dashboards.

**Why selected:**

- Enables rapid dashboard development using Python.
- Integrates with Pandas and Plotly.
- Supports interactive filters and multiple analytical pages.
- Reduces frontend development complexity.
- Suitable for demonstrating analytical project results.

**Alternatives:** Power BI, Tableau, Amazon QuickSight, and React.

**Trade-off:** Enterprise deployment, authentication, concurrency, and governance require additional configuration.

The current dashboard is executed locally and is not yet deployed as a managed cloud application.

### 3.16 Plotly

**Purpose:** Interactive data visualization.

**Why selected:**

- Supports interactive charts.
- Integrates directly with Streamlit.
- Provides hover information and zooming.
- Supports multiple analytical visualization types.

**Alternatives:** Matplotlib, Seaborn, and Altair.

**Trade-off:** Large interactive visualizations may require data aggregation to maintain responsiveness.

### 3.17 Amazon EventBridge Scheduler

**Purpose:** Automated daily pipeline execution.

**Why selected:**

- Provides managed time-based scheduling.
- Integrates directly with AWS Lambda.
- Supports time zones and cron expressions.
- Supports retry configuration.
- Operates independently of the local computer.
- Avoids maintaining a dedicated scheduling server.

**Alternatives:** Apache Airflow, AWS Step Functions, and operating-system cron.

**Trade-off:** Scheduler delivery does not independently guarantee successful completion of downstream Lambda and Glue processing.

The production pipeline is configured to execute daily at 6:00 AM EST from December 13 through December 19, 2026.

### 3.18 AWS Secrets Manager

**Purpose:** Secure storage of Wistia API credentials.

**Why selected:**

- Avoids hardcoding API tokens.
- Supports IAM-controlled secret retrieval.
- Separates credentials from application source code.
- Supports centralized secret management.
- Reduces the risk of credential exposure through GitHub.

**Alternatives:** AWS Systems Manager Parameter Store and encrypted environment variables.

**Trade-off:** Secrets Manager introduces recurring storage and API request costs.

### 3.19 AWS Identity and Access Management

**Purpose:** Authentication and authorization across AWS services.

**Why selected:**

- Enables role-based access control.
- Supports temporary credentials.
- Separates permissions by service responsibility.
- Allows resource-specific access policies.
- Supports the principle of least privilege.

**Implemented roles:**

- Lambda execution role.
- Glue execution role.
- EventBridge Scheduler execution role.
- GitHub deployment role.

**Trade-off:** Incorrect or overly restrictive IAM policies can cause execution failures. Permissions require careful testing and maintenance.

### 3.20 Amazon CloudWatch

**Purpose:** Logging, monitoring, and troubleshooting.

**Why selected:**

- Native integration with AWS Lambda and Glue.
- Provides execution logs and error information.
- Supports operational troubleshooting.
- Provides evidence of scheduled pipeline execution.
- Supports future alarm and notification configuration.

**Alternatives:** Datadog, Grafana, and external logging platforms.

**Trade-off:** Log ingestion and retention can generate additional costs.

Automated failure notifications remain a future enhancement.

### 3.21 Git and GitHub

**Purpose:** Source code management and project documentation.

**Why selected:**

- Tracks source code changes.
- Maintains version history.
- Supports reproducibility and collaboration.
- Integrates with automated CI/CD workflows.
- Provides a professional project portfolio.

**Alternatives:** GitLab, Bitbucket, and other version-control platforms.

**Trade-off:** Sensitive files must be excluded, and repository history must be protected against accidental credential exposure.

### 3.22 GitHub Actions

**Purpose:** Continuous integration and continuous delivery.

**Why selected:**

- Integrates directly with the GitHub repository.
- Automates Python syntax and security validation.
- Builds reproducible Lambda deployment packages.
- Supports AWS authentication through OIDC.
- Enables controlled deployment of Lambda and Glue code.
- Provides execution logs and deployment evidence.

**Alternatives:** AWS CodePipeline, Jenkins, and GitLab CI/CD.

**Trade-off:** Workflows require maintenance, dependency management, and careful permission configuration.

The validation-only workflow has successfully executed. Actual automated production deployment remains pending verification.

### 3.23 OpenID Connect (OIDC)

**Purpose:** Secure GitHub Actions authentication to AWS.

**Why selected:**

- Eliminates the need to store permanent AWS access keys in GitHub.
- Provides short-lived AWS credentials.
- Supports repository-specific and branch-specific trust conditions.
- Enables controlled deployment through an IAM role.

**Alternative:** Long-lived AWS IAM access keys stored as GitHub secrets.

**Trade-off:** OIDC trust policies must match the actual identity claims issued by GitHub.

### 3.24 Bandit

**Purpose:** Static Python security analysis.

**Why selected:**

- Detects common Python security weaknesses.
- Integrates easily with GitHub Actions.
- Provides automated security checks before deployment.
- Helps identify insecure coding patterns.

**Alternatives:** Semgrep, SonarQube, and other static analysis tools.

**Trade-off:** Static analysis cannot detect every vulnerability and does not replace secret scanning, dependency auditing, or integration testing.

## 4. Incremental Ingestion Strategy

The ingestion process uses a watermark-based approach with an initial historical lookback and a two-day overlap.

**Why selected:**

- Reduces unnecessary repeated API extraction.
- Supports recovery of late-arriving records.
- Reduces API requests compared with repeated full extraction.
- Preserves historical ingestion batches.
- Supports repeatable data processing.

Duplicate records introduced by overlapping extraction windows are handled during transformation.

**Limitation:** The current watermark and asynchronous Glue trigger do not provide a transactional exactly-once processing guarantee.

## 5. Data Quality Strategy

The transformation layer validates data before writing processed datasets.

Implemented checks include:

- Null key detection.
- Duplicate key detection.
- Referential integrity.
- Successful ingestion manifest filtering.

**Why selected:**

- Prevents invalid analytical records.
- Improves confidence in business metrics.
- Reduces downstream reporting errors.
- Supports operational troubleshooting.

Initial Athena validation identified zero duplicate key groups across all five analytical tables.

**Limitation:** The processed tables are overwritten individually rather than published as a single atomic transaction.

## 6. Cost Optimization Strategy

The architecture incorporates the following cost-control decisions:

- Use Lambda instead of continuously running ingestion servers.
- Execute Glue only when transformation is required.
- Store analytical datasets in compressed Parquet format.
- Use Athena instead of a dedicated analytical warehouse.
- Schedule the pipeline once daily.
- Limit scheduled production execution to seven days.
- Remove unnecessary cloud resources after project completion.
- Preserve source code, documentation, and required execution evidence.

Actual cost efficiency must be evaluated using AWS billing and measured workload execution.

## 7. Architecture Alternatives

| Layer | Selected Technology | Alternative | Selection Rationale |
|---|---|---|---|
| Ingestion | AWS Lambda | EC2 or ECS | Short event-driven workloads |
| Storage | Amazon S3 | Amazon RDS | Scalable object storage |
| Transformation | AWS Glue | EMR or Pandas | Managed distributed ETL |
| Processing | PySpark | Pandas | Scalability and structured transformations |
| File format | Parquet | CSV or JSON | Analytical query efficiency |
| Analytics | Athena | Redshift or Snowflake | Serverless SQL without a dedicated warehouse |
| Dashboard | Streamlit | Power BI or Tableau | Rapid Python-based development |
| Scheduling | EventBridge Scheduler | Airflow | Simple managed daily scheduling |
| Secrets | Secrets Manager | Parameter Store | Centralized credential management |
| CI/CD | GitHub Actions | Jenkins or CodePipeline | Repository-native automation |
| Authentication | OIDC | Permanent AWS keys | Short-lived deployment credentials |

## 8. Future Scalability and Improvements

Potential improvements include:

- Distributed API extraction for larger workloads.
- Incremental transformation instead of full historical reprocessing.
- Apache Iceberg for transactional analytical tables.
- AWS Step Functions for end-to-end orchestration.
- Automated failure notifications using Amazon SNS.
- Infrastructure as code using Terraform or AWS CDK.
- Automated integration and regression testing.
- Stronger secret and dependency scanning.
- Automated deployment rollback.
- Managed dashboard hosting.
- Enhanced visitor data privacy and retention controls.
- Automated data lineage and observability.

These technologies are proposed improvements and are not claimed as implemented components.

## 9. Conclusion

The selected technology stack provides a practical foundation for an automated, scalable, and secure video analytics pipeline.

AWS Lambda, Amazon S3, AWS Glue, Athena, and Streamlit establish a separation between ingestion, storage, transformation, analytics, and visualization.

EventBridge Scheduler provides automated execution, while GitHub Actions and OIDC support controlled and reproducible software delivery.

The architecture balances current business requirements with future scalability. Its remaining production validation, deployment verification, and operational improvements are explicitly documented.
