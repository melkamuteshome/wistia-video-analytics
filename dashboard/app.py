import time

import boto3
import pandas as pd
import plotly.express as px
import streamlit as st

# 1. Configuration
REGION = "us-east-1"
DATABASE = "wistia_analytics_db"
WORKGROUP = "primary"
OUTPUT_LOCATION = (
    "s3://wistia-video-analytics-melkamu/athena-results/"
)

st.set_page_config(
    page_title="Wistia Video Analytics",
    page_icon="📊",
    layout="wide"
)

athena = boto3.client("athena", region_name=REGION)


# 2. Athena query function
@st.cache_data(ttl=900, show_spinner=False)
def run_query(sql):
    response = athena.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={
            "Database": DATABASE
        },
        ResultConfiguration={
            "OutputLocation": OUTPUT_LOCATION,
            "EncryptionConfiguration": {
                "EncryptionOption": "SSE_S3"
            }
        },
        WorkGroup=WORKGROUP
    )

    query_id = response["QueryExecutionId"]
    deadline = time.monotonic() + 120

    while True:
        execution = athena.get_query_execution(
            QueryExecutionId=query_id
        )

        status = execution["QueryExecution"]["Status"]
        state = status["State"]

        if state == "SUCCEEDED":
            break

        if state in ("FAILED", "CANCELLED"):
            raise RuntimeError(
                status.get("StateChangeReason", state)
            )

        if time.monotonic() > deadline:
            athena.stop_query_execution(
                QueryExecutionId=query_id
            )
            raise TimeoutError("Athena query timed out.")

        time.sleep(1)

    paginator = athena.get_paginator("get_query_results")

    rows = []
    columns = []
    first_page = True

    for page in paginator.paginate(
        QueryExecutionId=query_id
    ):
        result = page["ResultSet"]
        metadata = result["ResultSetMetadata"]["ColumnInfo"]

        columns = [col["Name"] for col in metadata]

        page_rows = result["Rows"]

        if first_page:
            page_rows = page_rows[1:]
            first_page = False

        for row in page_rows:
            values = [
                item.get("VarCharValue")
                for item in row["Data"]
            ]

            values += [None] * (len(columns) - len(values))
            rows.append(values)

    df = pd.DataFrame(rows, columns=columns)

    numeric_types = {
        "bigint", "integer", "double",
        "float", "real", "smallint", "tinyint"
    }

    for col in metadata:
        name = col["Name"]
        dtype = col["Type"].lower()

        if dtype in numeric_types or dtype.startswith("decimal"):
            df[name] = pd.to_numeric(
                df[name], errors="coerce"
            )

        elif dtype == "date" or dtype.startswith("timestamp"):
            df[name] = pd.to_datetime(
                df[name], errors="coerce"
            )

    return df


# 3. Dashboard navigation
st.title("Wistia Video Analytics Dashboard")
st.caption("Marketing Intelligence | AWS Data Engineering")

st.sidebar.header("Analytics Navigation")

pages = {
    "Executive Overview": "vw_video_performance",
    "Daily Engagement": "vw_daily_engagement",
    "Visitor Engagement": "vw_visitor_engagement",
    "Geographical Performance": "vw_geographical_performance",
    "Device and Browser Analysis": "vw_device_browser_analysis",
    "Engagement and Retention": "vw_video_engagement_retention",
    "Latest Media Statistics": "vw_latest_media_statistics"
}

# Static SQL allowlist: no user input is interpolated into SQL.
QUERIES = {
    "Executive Overview": "SELECT * FROM wistia_analytics_db.vw_video_performance",
    "Daily Engagement": "SELECT * FROM wistia_analytics_db.vw_daily_engagement",
    "Visitor Engagement": "SELECT * FROM wistia_analytics_db.vw_visitor_engagement",
    "Geographical Performance": "SELECT * FROM wistia_analytics_db.vw_geographical_performance",
    "Device and Browser Analysis": "SELECT * FROM wistia_analytics_db.vw_device_browser_analysis",
    "Engagement and Retention": "SELECT * FROM wistia_analytics_db.vw_video_engagement_retention",
    "Latest Media Statistics": "SELECT * FROM wistia_analytics_db.vw_latest_media_statistics",
}

page = st.sidebar.radio(
    "Select dashboard",
    list(pages.keys())
)

if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()
st.sidebar.write("Data source: Amazon Athena")
st.sidebar.write("Region: us-east-1")
st.sidebar.write("Refresh cache: 15 minutes")


# 4. Load selected view
try:
    with st.spinner("Loading analytics from Athena..."):
        df = run_query(QUERIES[page])
except Exception as error:
    st.error(f"Athena query failed: {error}")
    st.stop()

st.header(page)

if df.empty:
    st.warning("No records available.")
    st.stop()


# 5. Executive Overview
if page == "Executive Overview":

    loads = df["total_loads"].sum()
    plays = df["total_plays"].sum()
    hours = df["total_hours_watched"].sum()
    play_rate = plays / loads * 100 if loads else 0

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Videos", df["media_id"].nunique())
    c2.metric("Total Loads", f"{loads:,.0f}")
    c3.metric("Total Plays", f"{plays:,.0f}")
    c4.metric("Hours Watched", f"{hours:,.2f}")
    c5.metric("Play Rate", f"{play_rate:.2f}%")

    left, right = st.columns(2)

    with left:
        st.plotly_chart(
            px.bar(
                df,
                x="media_name",
                y="total_plays",
                color="media_name",
                title="Video Plays"
            ),
            use_container_width=True
        )

    with right:
        st.plotly_chart(
            px.bar(
                df,
                x="media_name",
                y="play_rate_pct",
                color="media_name",
                title="Video Play Rate (%)"
            ),
            use_container_width=True
        )

    st.caption("Metrics reflect the reporting window of the video performance view.")


# 6. Daily Engagement
elif page == "Daily Engagement":

    df = df.sort_values("engagement_date")

    st.plotly_chart(
        px.line(
            df,
            x="engagement_date",
            y="total_loads",
            markers=True,
            title="Daily Video Loads"
        ),
        use_container_width=True
    )

    st.plotly_chart(
        px.line(
            df,
            x="engagement_date",
            y="total_plays",
            markers=True,
            title="Daily Video Plays"
        ),
        use_container_width=True
    )

    st.plotly_chart(
        px.line(
            df,
            x="engagement_date",
            y="play_rate_pct",
            title="Daily Play Rate (%)"
        ),
        use_container_width=True
    )


# 7. Visitor Engagement
elif page == "Visitor Engagement":

    c1, c2 = st.columns(2)

    c1.metric(
        "Unique Visitors",
        df["visitor_id"].nunique()
    )

    c2.metric(
        "Viewing Events",
        f"{df['viewing_events'].sum():,.0f}"
    )

    segments = (
        df.groupby("visitor_segment", dropna=False)
        .size()
        .reset_index(name="visitors")
    )

    st.plotly_chart(
        px.pie(
            segments,
            names="visitor_segment",
            values="visitors",
            title="Visitor Segmentation",
            hole=0.4
        ),
        use_container_width=True
    )

    # Avoid displaying individual visitor identifiers.
    df = segments


# 8. Geographical Performance
elif page == "Geographical Performance":

    df["location"] = (
        df["region"].fillna("Unknown")
        + ", "
        + df["country"].fillna("Unknown")
    )

    st.plotly_chart(
        px.bar(
            df.sort_values("unique_visitors"),
            x="unique_visitors",
            y="location",
            orientation="h",
            color="country",
            title="Unique Visitors by Region"
        ),
        use_container_width=True
    )


# 9. Device and Browser Analysis
elif page == "Device and Browser Analysis":

    device = (
        df.groupby("device_type", dropna=False)
        ["total_viewing_events"]
        .sum()
        .reset_index()
    )

    browser = (
        df.groupby("browser", dropna=False)
        ["total_viewing_events"]
        .sum()
        .reset_index()
    )

    left, right = st.columns(2)

    with left:
        st.plotly_chart(
            px.pie(
                device,
                names="device_type",
                values="total_viewing_events",
                title="Viewing Events by Device",
                hole=0.4
            ),
            use_container_width=True
        )

    with right:
        st.plotly_chart(
            px.bar(
                browser,
                x="browser",
                y="total_viewing_events",
                color="browser",
                title="Browser Usage"
            ),
            use_container_width=True
        )


# 10. Engagement and Retention
elif page == "Engagement and Retention":

    st.plotly_chart(
        px.bar(
            df,
            x="media_name",
            y="hours_watched",
            color="media_name",
            title="Total Hours Watched"
        ),
        use_container_width=True
    )

    st.plotly_chart(
        px.bar(
            df,
            x="media_name",
            y="play_rate_pct",
            color="media_name",
            title="Video Play Rate (%)"
        ),
        use_container_width=True
    )

    if "engagement_raw" in df.columns:
        df["engagement_pct"] = df["engagement_raw"] * 100

        st.plotly_chart(
            px.bar(
                df,
                x="media_name",
                y="engagement_pct",
                color="media_name",
                title="Average Engagement (%)"
            ),
            use_container_width=True
        )

    st.caption(
        "Aggregate engagement is not a second-by-second "
        "audience retention curve."
    )


# 11. Latest Media Statistics
elif page == "Latest Media Statistics":

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Loads",
        f"{df['load_count'].sum():,.0f}"
    )

    c2.metric(
        "Total Plays",
        f"{df['play_count'].sum():,.0f}"
    )

    c3.metric(
        "Hours Watched",
        f"{df['hours_watched'].sum():,.2f}"
    )

    st.plotly_chart(
        px.bar(
            df,
            x="media_id",
            y="play_count",
            color="media_id",
            title="Latest Cumulative Video Plays"
        ),
        use_container_width=True
    )

    st.caption(
        "Latest cumulative snapshots; not daily-period totals."
    )


# 12. Data table and export
st.subheader("Detailed Analytics")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    label="Download Report as CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name=f"{pages[page]}.csv",
    mime="text/csv"
)

st.divider()
st.caption(
    "Wistia Video Analytics | End-to-End Data Engineering Project"
)
