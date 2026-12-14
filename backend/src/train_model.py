
import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix
)

# ==============================================
# MARKETMIND AI - RANDOM FOREST LEAD SCORING
# ==============================================

print("=" * 65)
print("       MARKETMIND AI - MODEL TRAINING")
print("=" * 65)

# Project directories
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

print("\n1. Loading dataset...")

df = pd.read_csv(
    DATASET_PATH,
    sep=None,
    engine="python",
    encoding="utf-8"
)

print("Dataset loaded:", df.shape)

# Remove duplicate records
df = df.drop_duplicates().copy()

print("After removing duplicates:", df.shape)

# ==============================================
# 2. PREPARE FEATURES AND TARGET
# ==============================================

print("\n2. Preparing training data...")

TARGET_COLUMN = "y"

# Remove target from input features
X = df.drop(columns=[TARGET_COLUMN, "duration"])

# Convert subscription target into numbers
y = df[TARGET_COLUMN].map({
    "no": 0,
    "yes": 1
})

if y.isnull().any():
    raise ValueError("Unexpected values found in target column.")

numerical_features = X.select_dtypes(
    include="number"
).columns.tolist()

categorical_features = X.select_dtypes(
    exclude="number"
).columns.tolist()

print("Numerical features:", len(numerical_features))
print("Categorical features:", len(categorical_features))
print("Total input features:", X.shape[1])

print("\nFeatures excluded:")
print("- duration: only available after the call")
print("- y: prediction target")

# ==============================================
# 3. SPLIT TRAINING AND TEST DATA
# ==============================================

print("\n3. Splitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# ==============================================
# 4. DATA PREPROCESSING
# ==============================================

print("\n4. Preparing preprocessing pipeline...")

numeric_transformer = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median")
        )
    ]
)

categorical_transformer = Pipeline(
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
            "numerical",
            numeric_transformer,
            numerical_features
        ),
        (
            "categorical",
            categorical_transformer,
            categorical_features
        )
    ]
)

# ==============================================
# 5. CREATE RANDOM FOREST MODEL
# ==============================================

print("\n5. Creating Random Forest Classifier...")

random_forest = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

# Combine preprocessing and model
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", random_forest)
    ]
)

# ==============================================
# 6. TRAIN MODEL
# ==============================================

print("\n6. Training model...")
print("Please wait. Training may take a little time.")

model.fit(X_train, y_train)

print("Model training completed successfully!")

# ==============================================
# 7. MAKE PREDICTIONS
# ==============================================

print("\n7. Making predictions...")

y_pred = model.predict(X_test)

y_probability = model.predict_proba(X_test)[:, 1]

# ==============================================
# 8. EVALUATE MODEL
# ==============================================

print("\n8. MODEL PERFORMANCE")
print("-" * 50)

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    zero_division=0
)

roc_auc = roc_auc_score(
    y_test,
    y_probability
)

metrics = {
    "accuracy": round(float(accuracy), 4),
    "precision": round(float(precision), 4),
    "recall": round(float(recall), 4),
    "f1_score": round(float(f1), 4),
    "roc_auc": round(float(roc_auc), 4),
    "training_records": int(len(X_train)),
    "testing_records": int(len(X_test)),
    "features_used": int(X.shape[1])
}

print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1 Score:  {f1:.4f}")
print(f"ROC-AUC:   {roc_auc:.4f}")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Not Subscribed", "Subscribed"],
        zero_division=0
    )
)

# ==============================================
# 9. CONFUSION MATRIX
# ==============================================

print("\n9. Creating confusion matrix...")

cm = confusion_matrix(y_test, y_pred)

plt.figure(figsize=(7, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Not Subscribed", "Subscribed"],
    yticklabels=["Not Subscribed", "Subscribed"]
)

plt.title("MarketMind AI - Confusion Matrix")
plt.xlabel("Predicted Result")
plt.ylabel("Actual Result")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "confusion_matrix.png",
    dpi=300
)

plt.close()

# ==============================================
# 10. FEATURE IMPORTANCE
# ==============================================

print("\n10. Calculating feature importance...")

trained_preprocessor = model.named_steps["preprocessor"]

feature_names = trained_preprocessor.get_feature_names_out()

feature_importances = (
    model.named_steps["classifier"].feature_importances_
)

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": feature_importances
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

importance_df.head(20).to_csv(
    REPORT_DIR / "feature_importance.csv",
    index=False
)

top_features = importance_df.head(20).sort_values(
    by="Importance",
    ascending=True
)

plt.figure(figsize=(10, 8))

plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.title("Top 20 Important Features")
plt.xlabel("Importance Score")
plt.ylabel("Features")

plt.tight_layout()

plt.savefig(
    PLOT_DIR / "feature_importance.png",
    dpi=300
)

plt.close()

# ==============================================
# 11. SAVE TRAINED MODEL
# ==============================================

print("\n11. Saving trained model...")

MODEL_PATH = MODEL_DIR / "lead_scoring_model.pkl"

joblib.dump(model, MODEL_PATH)

print("Model saved at:", MODEL_PATH)

# ==============================================
# 12. SAVE EVALUATION REPORT
# ==============================================

REPORT_PATH = REPORT_DIR / "model_evaluation.json"

with open(REPORT_PATH, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4)

print("\nEvaluation report saved:", REPORT_PATH)

# ==============================================
# 13. SAMPLE LEAD PREDICTION
# ==============================================

print("\n12. SAMPLE LEAD PREDICTION")
print("-" * 50)

sample_lead = X_test.iloc[[0]]

sample_probability = model.predict_proba(
    sample_lead
)[0][1]

sample_prediction = model.predict(
    sample_lead
)[0]

if sample_probability >= 0.65:
    lead_category = "High Potential"
elif sample_probability >= 0.35:
    lead_category = "Medium Potential"
else:
    lead_category = "Low Potential"

print("Predicted Subscription:", "Yes" if sample_prediction == 1 else "No")
print(f"Conversion Probability: {sample_probability * 100:.2f}%")
print("Lead Category:", lead_category)

# ==============================================
# COMPLETION
# ==============================================

print("\n" + "=" * 65)
print("       MARKETMIND AI MODEL TRAINING COMPLETED!")
print("=" * 65)

print("\nGenerated files:")
print("- models/lead_scoring_model.pkl")
print("- reports/model_evaluation.json")
print("- reports/feature_importance.csv")
print("- reports/plots/confusion_matrix.png")
print("- reports/plots/feature_importance.png")
