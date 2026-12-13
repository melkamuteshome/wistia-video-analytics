# Data Quality and Validation Report

## Wistia Video Analytics Pipeline

**Author:** Melkamu Mengistnew Teshome, Ph.D.

## 1. Objective

The data quality framework ensures that analytical datasets are reliable, consistent, and suitable for business reporting.

Validation is performed during AWS Glue transformation and independently through Amazon Athena.

## 2. Data Quality Dimensions

| Dimension | Validation Approach |
|---|---|
| Uniqueness | Detect duplicate analytical keys |
| Completeness | Detect missing primary keys |
| Integrity | Validate relationships between fact and dimension tables |
| Consistency | Apply standardized data types and schemas |
| Freshness | Monitor ingestion dates and watermarks |
| Reliability | Process successful ingestion batches |
| Traceability | Maintain execution IDs and manifests |

## 3. Ingestion Quality Controls

The ingestion layer implements:

- API authentication.
- HTTP retry handling.
- Exponential backoff.
- Pagination.
- Incremental extraction.
- Two-day overlap for late-arriving data.
- Unique execution identifiers.
- Successful execution manifests.
- Watermark management.

Raw data is preserved in Amazon S3 to support auditing and reprocessing.

## 4. Transformation Quality Controls

The AWS Glue PySpark job implements:

- Successful ingestion manifest filtering.
- Schema processing.
- Data type conversion.
- Deduplication.
- Null key validation.
- Primary key uniqueness validation.
- Referential integrity validation.

Validation checks are executed before processed datasets are written.

## 5. Referential Integrity

The following relationships are validated:

| Fact Table | Referenced Dimension |
|---|---|
| fact_daily_statistics | dim_media |
| fact_media_statistics | dim_media |
| fact_viewing_events | dim_media |
| fact_viewing_events | dim_visitor |

PySpark left-anti joins identify fact records without matching dimension records.

The ETL job raises an exception when orphan records are detected.

## 6. Initial Validation Results

The following results were obtained during development validation on December 12, 2026.

| Table | Record Count | Duplicate Key Groups |
|---|---:|---:|
| dim_media | 2 | 0 |
| dim_visitor | 23 | 0 |
| fact_daily_statistics | 62 | 0 |
| fact_media_statistics | 8 | 0 |
| fact_viewing_events | 23 | 0 |
| Total | 118 | 0 |

All five analytical tables passed the independent Athena duplicate-key validation.

These counts represent an initial development snapshot rather than final production results.

## 7. Independent Athena Validation

The following SQL query verifies analytical table availability and record counts.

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

Additional validation must confirm key uniqueness, referential integrity, source coverage, and successful daily processing.

## 8. Production Data Quality Tracking

| Date | Ingestion | ETL | Key Validation | Overall Status |
|---|---|---|---|---|
| Dec 13, 2026 | Pending | Pending | Pending | Pending |
| Dec 14, 2026 | Pending | Pending | Pending | Pending |
| Dec 15, 2026 | Pending | Pending | Pending | Pending |
| Dec 16, 2026 | Pending | Pending | Pending | Pending |
| Dec 17, 2026 | Pending | Pending | Pending | Pending |
| Dec 18, 2026 | Pending | Pending | Pending | Pending |
| Dec 19, 2026 | Pending | Pending | Pending | Pending |

Production results will be recorded after actual scheduled execution.

## 9. Acceptance Criteria

A production run is considered successful when:

- Lambda ingestion completes successfully.
- Expected raw datasets and manifests exist.
- AWS Glue transformation completes successfully.
- Analytical tables are accessible.
- Required analytical keys are not null.
- Duplicate key groups equal zero.
- Referential integrity checks pass.
- Source data coverage is consistent with the extraction window.

A successful run may legitimately contain no new viewing events.

## 10. Known Limitations

- The pipeline does not guarantee transactional exactly-once processing.
- Analytical tables are overwritten individually.
- Full historical reprocessing may become inefficient at scale.
- Automated data quality notifications are not implemented.
- Independent source-to-target reconciliation requires further testing.
- API pagination completeness requires continued verification.

## 11. Future Improvements

- Automated data quality reports.
- Great Expectations or AWS Glue Data Quality.
- Schema evolution monitoring.
- Automated anomaly detection.
- Source-to-target reconciliation.
- Data lineage tracking.
- Automated failure notifications.
- Transactional tables using Apache Iceberg.

## 12. Conclusion

Initial validation demonstrates that the analytical datasets are accessible and free from duplicate analytical keys.

The final data quality assessment will be completed following seven days of actual production execution.
