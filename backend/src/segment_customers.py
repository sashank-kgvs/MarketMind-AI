
import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

# ==============================================
# MARKETMIND AI - CUSTOMER SEGMENTATION
# ==============================================

print("=" * 60)
print("       MARKETMIND AI - CUSTOMER SEGMENTATION")
print("=" * 60)

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_DIR
    / "dataset"
    / "bank-additional-full-separated.csv"
)

MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"
PLOT_DIR = REPORT_DIR / "plots"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
PLOT_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================
# 1. LOAD DATASET
# ==============================================

print("\n1. Loading customer dataset...")

df = pd.read_csv(
    DATASET_PATH,
    sep=None,
    engine="python",
    encoding="utf-8"
)

df = df.drop_duplicates().copy()

print("Customer records:", len(df))

# ==============================================
# 2. SELECT SEGMENTATION FEATURES
# ==============================================

print("\n2. Selecting customer features...")

# Exclude outcome and post-call information
excluded_columns = ["y", "duration"]

X = df.drop(
    columns=excluded_columns,
    errors="ignore"
)

# Select a manageable set of customer characteristics
selected_features = [
    "age",
    "job",
    "marital",
    "education",
    "housing",
    "loan",
    "campaign",
    "pdays",
    "previous",
    "poutcome"
]

X = X[selected_features]

numerical_features = X.select_dtypes(
    include="number"
).columns.tolist()

categorical_features = X.select_dtypes(
    exclude="number"
).columns.tolist()

print("Numerical features:", numerical_features)
print("Categorical features:", categorical_features)

# ==============================================
# 3. PREPROCESS CUSTOMER DATA
# ==============================================

print("\n3. Preprocessing customer information...")

numeric_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        )
    ]
)

categorical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        )
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        (
            "numeric",
            numeric_pipeline,
            numerical_features
        ),
        (
            "categorical",
            categorical_pipeline,
            categorical_features
        )
    ]
)

X_processed = preprocessor.fit_transform(X)

# ==============================================
# 4. TRAIN K-MEANS MODEL
# ==============================================

print("\n4. Training K-Means clustering model...")

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

clusters = kmeans.fit_predict(X_processed)

df["customer_segment"] = clusters

print("Customer segmentation completed!")

# ==============================================
# 5. GENERATE SEGMENT SUMMARY
# ==============================================

print("\n5. Generating segment summaries...")

segment_summary = []

for segment in sorted(df["customer_segment"].unique()):

    segment_data = df[
        df["customer_segment"] == segment
    ]

    subscription_rate = (
        segment_data["y"].eq("yes").mean() * 100
    )

    summary = {
        "segment": int(segment) + 1,
        "customers": int(len(segment_data)),
        "average_age": round(
            float(segment_data["age"].mean()), 2
        ),
        "average_campaign_contacts": round(
            float(segment_data["campaign"].mean()), 2
        ),
        "average_previous_contacts": round(
            float(segment_data["previous"].mean()), 2
        ),
        "subscription_rate": round(
            float(subscription_rate), 2
        )
    }

    segment_summary.append(summary)

    print("\nSegment:", summary["segment"])
    print("Customers:", summary["customers"])
    print("Average Age:", summary["average_age"])
    print(
        "Average Campaign Contacts:",
        summary["average_campaign_contacts"]
    )
    print(
        "Subscription Rate:",
        summary["subscription_rate"],
        "%"
    )

# ==============================================
# 6. SAVE CUSTOMER SEGMENTS
# ==============================================

print("\n6. Saving segmented customer dataset...")

SEGMENT_DATA_PATH = (
    REPORT_DIR / "customer_segments.csv"
)

df.to_csv(
    SEGMENT_DATA_PATH,
    index=False
)

SUMMARY_PATH = (
    REPORT_DIR / "segment_summary.json"
)

with open(
    SUMMARY_PATH,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        segment_summary,
        file,
        indent=4
    )

# ==============================================
# 7. SAVE CLUSTERING PIPELINE
# ==============================================

print("\n7. Saving clustering model...")

segmentation_pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("kmeans", kmeans)
    ]
)

MODEL_PATH = (
    MODEL_DIR / "customer_segmentation_model.pkl"
)

joblib.dump(
    segmentation_pipeline,
    MODEL_PATH
)

print("Segmentation model saved:", MODEL_PATH)

# ==============================================
# 8. CREATE CUSTOMER SEGMENT CHART
# ==============================================

print("\n8. Creating segmentation visualization...")

plt.figure(figsize=(9, 5))

sns.countplot(
    data=df,
    x="customer_segment",
    hue="customer_segment",
    palette="Set2",
    legend=False
)

plt.title("Customer Distribution Across Segments")
plt.xlabel("Customer Segment")
plt.ylabel("Number of Customers")

plt.xticks(
    ticks=[0, 1, 2],
    labels=["Segment 1", "Segment 2", "Segment 3"]
)

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "customer_segments.png",
    dpi=300
)

plt.close()

# ==============================================
# 9. COMPLETION
# ==============================================

print("\n" + "=" * 60)
print("CUSTOMER SEGMENTATION COMPLETED SUCCESSFULLY!")
print("=" * 60)

print("\nGenerated files:")
print("- reports/customer_segments.csv")
print("- reports/segment_summary.json")
print("- models/customer_segmentation_model.pkl")
print("- reports/plots/customer_segments.png")
