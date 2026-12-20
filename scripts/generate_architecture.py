
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# Output directory
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "images" / "wistia_architecture.png"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

# Canvas
fig, ax = plt.subplots(figsize=(20, 12))
fig.patch.set_facecolor("#F8FAFC")
ax.set_facecolor("#F8FAFC")
ax.set_xlim(0, 20)
ax.set_ylim(0, 12)
ax.axis("off")

# Color palette
BLUE = "#2563EB"
ORANGE = "#D97706"
GREEN = "#15803D"
PURPLE = "#7C3AED"
TEAL = "#0F766E"
NAVY = "#0F172A"
GRAY = "#64748B"

# Title
ax.text(
    10, 11.45,
    "WISTIA VIDEO ANALYTICS",
    ha="center", fontsize=30,
    fontweight="bold", color=NAVY
)

ax.text(
    10, 10.95,
    "End-to-End AWS Cloud Data Engineering Pipeline",
    ha="center", fontsize=17, color=GRAY
)

# Reusable architecture component
def box(x, y, title, subtitle, color, w=3.5, h=1.25):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.15",
        facecolor=color,
        edgecolor="none",
        zorder=3
    )
    ax.add_patch(patch)

    ax.text(
        x + w / 2, y + h * 0.65,
        title, ha="center", va="center",
        fontsize=13, fontweight="bold",
        color="white", zorder=4
    )

    ax.text(
        x + w / 2, y + h * 0.29,
        subtitle, ha="center", va="center",
        fontsize=10, color="white", zorder=4
    )

def arrow(x1, y1, x2, y2, dashed=False):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>",
            color=GRAY,
            lw=2,
            linestyle="--" if dashed else "-",
            mutation_scale=18
        ),
        zorder=2
    )

def heading(x, y, text):
    ax.text(
        x, y, text,
        ha="center",
        fontsize=12,
        fontweight="bold",
        color=NAVY
    )

# Stage headings
heading(2.5, 10.15, "01  DATA SOURCE")
heading(7.5, 10.15, "02  INGESTION")
heading(12.5, 10.15, "03  RAW STORAGE")
heading(17.5, 10.15, "04  TRANSFORMATION")

# First row
box(0.75, 8.3, "Wistia REST API",
    "Media and visitor statistics", BLUE)

box(5.75, 8.3, "AWS Lambda",
    "Python | Incremental extraction", ORANGE)

box(10.75, 8.3, "Amazon S3",
    "Raw JSON data lake", GREEN)

box(15.75, 8.3, "AWS Glue",
    "PySpark | ETL processing", PURPLE)

arrow(4.25, 8.925, 5.75, 8.925)
arrow(9.25, 8.925, 10.75, 8.925)
arrow(14.25, 8.925, 15.75, 8.925)

# Scheduling and state management
box(0.75, 6.35, "Amazon EventBridge",
    "Automated daily scheduling", PURPLE)

box(5.75, 6.35, "Manifests & Watermark",
    "Execution state and traceability", GREEN)

box(10.75, 6.35, "AWS Glue Data Catalog",
    "Table metadata and schemas", PURPLE)

box(15.75, 6.35, "Amazon S3",
    "Processed Parquet datasets", GREEN)

arrow(4.25, 6.975, 5.75, 8.45)
arrow(7.5, 8.3, 7.5, 7.6)
arrow(17.5, 8.3, 17.5, 7.6)
arrow(15.75, 6.975, 14.25, 6.975)

# Analytics layer
heading(10, 5.75, "05  ANALYTICS & BUSINESS INTELLIGENCE")

box(0.75, 3.95, "Streamlit Dashboard",
    "Interactive business insights", TEAL)

box(5.75, 3.95, "SQL Analytical Views",
    "KPIs and business metrics", BLUE)

box(10.75, 3.95, "Amazon Athena",
    "Serverless SQL analytics", PURPLE)

box(15.75, 3.95, "Dimensional Model",
    "Fact and dimension datasets", BLUE)

arrow(12.5, 6.35, 12.5, 5.2, dashed=True)
arrow(17.5, 6.35, 17.5, 5.2)
arrow(15.75, 4.575, 14.25, 4.575)
arrow(10.75, 4.575, 9.25, 4.575)
arrow(5.75, 4.575, 4.25, 4.575)

# Monitoring and validation
heading(10, 3.35, "06  MONITORING & DATA QUALITY")

box(0.75, 1.65, "Amazon CloudWatch",
    "Execution logs and errors", ORANGE)

box(5.75, 1.65, "Python Verification",
    "Manifest and watermark checks", TEAL)

box(10.75, 1.65, "Athena Validation",
    "Record counts and duplicate keys", TEAL)

box(15.75, 1.65, "Production Evidence",
    "Execution history and reports", NAVY)

# Production validation highlights
ax.text(
    10, 1.0,
    "8 Consecutive Days  |  "
    "40/40 Manifest Checks Passed  |  "
    "0 Duplicate Key Groups",
    ha="center", fontsize=15,
    fontweight="bold", color=GREEN
)

ax.text(
    10, 0.42,
    "Designed and Developed by Melkamu Teshome",
    ha="center", fontsize=12, color=GRAY
)

# Save high-resolution PNG
plt.savefig(
    OUTPUT,
    dpi=200,
    bbox_inches="tight",
    facecolor=fig.get_facecolor()
)

plt.close(fig)

print("=" * 65)
print("Architecture diagram generated successfully!")
print(f"Saved to: {OUTPUT}")
print("=" * 65)
