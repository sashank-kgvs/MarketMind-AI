
import pandas as pd
from pathlib import Path

# ==============================================
# MARKETMIND AI - DATASET EXPLORATION
# ==============================================

print("=" * 60)
print("          MARKETMIND AI - DATA ANALYSIS")
print("=" * 60)

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[2]

# Dataset location
DATASET_PATH = (
    PROJECT_DIR
    / "dataset"
    / "bank-additional-full-separated.csv"
)

# Reports directory
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(
    DATASET_PATH,
    sep=None,
    engine="python",
    encoding="utf-8"
)

# 1. Dataset overview
print("\n1. DATASET OVERVIEW")
print("-" * 40)

print("Number of Records:", df.shape[0])
print("Number of Features:", df.shape[1])

# 2. First five records
print("\n2. FIRST FIVE RECORDS")
print("-" * 40)

print(df.head())

# 3. Column information
print("\n3. COLUMN INFORMATION")
print("-" * 40)

df.info()

# 4. Missing values
print("\n4. MISSING VALUES")
print("-" * 40)

print(df.isnull().sum())

# 5. Statistical summary
print("\n5. STATISTICAL SUMMARY")
print("-" * 40)

print(df.describe(include="all").T)

# 6. Subscription distribution
print("\n6. CUSTOMER SUBSCRIPTION ANALYSIS")
print("-" * 40)

print(df["y"].value_counts())

print("\nSubscription Percentage:")

print(
    (df["y"].value_counts(normalize=True) * 100).round(2)
)

# 7. Feature types
print("\n7. FEATURE TYPES")
print("-" * 40)

numerical_columns = df.select_dtypes(
    include="number"
).columns.tolist()

categorical_columns = df.select_dtypes(
    exclude="number"
).columns.tolist()

print("Numerical Features:", numerical_columns)
print("Categorical Features:", categorical_columns)

# 8. Duplicate records
print("\n8. DUPLICATE RECORDS")
print("-" * 40)

duplicate_count = df.duplicated().sum()

print("Duplicate Rows:", duplicate_count)

# 9. Dataset summary report
REPORT_PATH = REPORT_DIR / "dataset_summary.txt"

with open(REPORT_PATH, "w", encoding="utf-8") as file:

    file.write("MARKETMIND AI - DATASET SUMMARY\n")
    file.write("=" * 45 + "\n")

    file.write(f"Total Records: {df.shape[0]}\n")
    file.write(f"Total Features: {df.shape[1]}\n")

    file.write(f"Duplicate Rows: {duplicate_count}\n")

    file.write("\nMissing Values:\n")
    file.write(df.isnull().sum().to_string())

    file.write("\n\nSubscription Distribution:\n")
    file.write(df["y"].value_counts().to_string())

    file.write("\n\nNumerical Features:\n")
    file.write(str(numerical_columns))

    file.write("\n\nCategorical Features:\n")
    file.write(str(categorical_columns))

print("\n" + "=" * 60)
print("DATASET ANALYSIS COMPLETED SUCCESSFULLY!")
print("Report saved in reports/dataset_summary.txt")
print("=" * 60)
