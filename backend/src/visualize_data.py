
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# ==============================================
# MARKETMIND AI - DATA VISUALIZATION
# ==============================================

print("=" * 55)
print("       MARKETMIND AI - DATA VISUALIZATION")
print("=" * 55)

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_DIR
    / "dataset"
    / "bank-additional-full-separated.csv"
)

PLOT_DIR = PROJECT_DIR / "reports" / "plots"

PLOT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(
    DATASET_PATH,
    sep=None,
    engine="python",
    encoding="utf-8"
)

sns.set_theme(style="whitegrid")

print("\nDataset Loaded Successfully!")
print("Total Records:", len(df))

# ==============================================
# 1. SUBSCRIPTION DISTRIBUTION
# ==============================================

plt.figure(figsize=(8, 5))

sns.countplot(
    data=df,
    x="y",
    hue="y",
    palette="Set2",
    legend=False
)

plt.title("Customer Subscription Distribution")
plt.xlabel("Subscription Status")
plt.ylabel("Number of Customers")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "subscription_distribution.png",
    dpi=300
)

plt.close()

# ==============================================
# 2. CUSTOMER AGE DISTRIBUTION
# ==============================================

plt.figure(figsize=(9, 5))

sns.histplot(
    data=df,
    x="age",
    bins=30,
    kde=True,
    color="steelblue"
)

plt.title("Customer Age Distribution")
plt.xlabel("Age")
plt.ylabel("Number of Customers")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "age_distribution.png",
    dpi=300
)

plt.close()

# ==============================================
# 3. SUBSCRIPTION BY JOB
# ==============================================

plt.figure(figsize=(12, 6))

sns.countplot(
    data=df,
    x="job",
    hue="y",
    palette="Set2"
)

plt.title("Customer Subscription by Job")
plt.xlabel("Job Category")
plt.ylabel("Number of Customers")

plt.xticks(rotation=45, ha="right")

plt.legend(title="Subscription")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "subscription_by_job.png",
    dpi=300
)

plt.close()

# ==============================================
# 4. SUBSCRIPTION RATE BY PREVIOUS OUTCOME
# ==============================================

poutcome_rate = (
    df.groupby("poutcome", observed=True)["y"]
    .apply(lambda x: (x == "yes").mean() * 100)
    .reset_index(name="subscription_rate")
)

plt.figure(figsize=(8, 5))

sns.barplot(
    data=poutcome_rate,
    x="poutcome",
    y="subscription_rate",
    hue="poutcome",
    palette="viridis",
    legend=False
)

plt.title("Subscription Rate by Previous Campaign Outcome")
plt.xlabel("Previous Campaign Outcome")
plt.ylabel("Subscription Rate (%)")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "subscription_by_previous_outcome.png",
    dpi=300
)

plt.close()

# ==============================================
# 5. NUMERICAL FEATURE CORRELATION
# ==============================================

numerical_df = df.select_dtypes(include="number")

plt.figure(figsize=(12, 8))

sns.heatmap(
    numerical_df.corr(),
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5
)

plt.title("Numerical Feature Correlation Heatmap")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "correlation_heatmap.png",
    dpi=300
)

plt.close()

# ==============================================
# COMPLETION
# ==============================================

print("\nALL VISUALIZATIONS CREATED SUCCESSFULLY!")

print("\nGenerated Files:")

for file in sorted(PLOT_DIR.glob("*.png")):
    print(" -", file.name)

print("\nPlots Location:", PLOT_DIR)

print("\n" + "=" * 55)
print("VISUALIZATION PROCESS COMPLETED!")
print("=" * 55)
