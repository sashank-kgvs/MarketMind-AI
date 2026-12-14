
from pathlib import Path
import json

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models" / "lead_scoring_model.pkl"
SEGMENT_MODEL_PATH = BASE_DIR / "models" / "customer_segmentation_model.pkl"

DATASET_PATH = BASE_DIR / "dataset" / "bank-additional-full-separated.csv"

METRICS_PATH = BASE_DIR / "reports" / "model_evaluation.json"
IMPORTANCE_PATH = BASE_DIR / "reports" / "feature_importance.csv"
SEGMENT_SUMMARY_PATH = BASE_DIR / "reports" / "segment_summary.json"


# --------------------------------------------------
# 2. FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)
CORS(app)


# --------------------------------------------------
# 3. LOAD MACHINE LEARNING MODELS
# --------------------------------------------------

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Lead scoring model not found: {MODEL_PATH}"
    )

lead_model = joblib.load(MODEL_PATH)

segmentation_model = None

if SEGMENT_MODEL_PATH.exists():
    segmentation_model = joblib.load(SEGMENT_MODEL_PATH)

FEATURE_COLUMNS = list(lead_model.feature_names_in_)

SEGMENT_FEATURES = [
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


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def read_json_file(file_path):
    if not file_path.exists():
        return None

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_lead_category(probability):
    if probability >= 0.65:
        return "High Potential"

    elif probability >= 0.35:
        return "Medium Potential"

    return "Low Potential"


def get_recommendation(category):
    recommendations = {
        "High Potential":
            "Prioritize this customer with a personalized offer and timely follow-up.",

        "Medium Potential":
            "Use targeted marketing campaigns and regular follow-ups to improve engagement.",

        "Low Potential":
            "Use a longer-term engagement strategy to build interest."
    }

    return recommendations.get(category, "Continue monitoring this customer.")


# --------------------------------------------------
# 5. HEALTH CHECK API
# --------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "success",
        "message": "MarketMind AI backend is running!",
        "lead_scoring_model": "loaded",
        "segmentation_model": (
            "loaded" if segmentation_model is not None else "not available"
        )
    })


# --------------------------------------------------
# 6. LEAD SCORING API
# --------------------------------------------------

@app.route("/api/predict", methods=["POST"])
def predict():

    try:
        customer_data = request.get_json()

        if not customer_data:
            return jsonify({
                "status": "error",
                "message": "Customer information is required."
            }), 400

        missing_features = [
            feature for feature in FEATURE_COLUMNS
            if feature not in customer_data
        ]

        if missing_features:
            return jsonify({
                "status": "error",
                "message": "Some required customer features are missing.",
                "missing_features": missing_features
            }), 400

        input_data = pd.DataFrame(
            [[customer_data[feature] for feature in FEATURE_COLUMNS]],
            columns=FEATURE_COLUMNS
        )

        probability = float(
            lead_model.predict_proba(input_data)[0][1]
        )

        category = get_lead_category(probability)

        prediction = (
            "Likely to Subscribe"
            if probability >= 0.5
            else "Unlikely to Subscribe"
        )

        return jsonify({
            "status": "success",
            "prediction": prediction,
            "conversion_probability": round(probability * 100, 2),
            "lead_category": category,
            "recommendation": get_recommendation(category)
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# --------------------------------------------------
# 7. BUSINESS ANALYTICS API
# --------------------------------------------------

@app.route("/api/analytics", methods=["GET"])
def analytics():

    try:
        metrics = read_json_file(METRICS_PATH) or {}

        dataset_info = {
            "total_customers": 0,
            "subscribed": 0,
            "not_subscribed": 0,
            "subscription_rate": 0
        }

        if DATASET_PATH.exists():

            df = pd.read_csv(DATASET_PATH, sep=None, engine="python")

            total = len(df)
            subscribed = int(
                (df["y"].astype(str).str.lower() == "yes").sum()
            )
            not_subscribed = total - subscribed

            dataset_info = {
                "total_customers": total,
                "subscribed": subscribed,
                "not_subscribed": not_subscribed,
                "subscription_rate": round(
                    (subscribed / total) * 100, 2
                ) if total else 0
            }

        top_features = []

        if IMPORTANCE_PATH.exists():

            importance_df = pd.read_csv(IMPORTANCE_PATH)

            if {"Feature", "Importance"}.issubset(
                importance_df.columns
            ):

                importance_df = importance_df.sort_values(
                    by="Importance",
                    ascending=False
                ).head(10)

                top_features = importance_df.to_dict(
                    orient="records"
                )

        return jsonify({
            "status": "success",
            "model_metrics": metrics,
            "dataset": dataset_info,
            "top_features": top_features
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# --------------------------------------------------
# 8. CUSTOMER SEGMENTATION API
# --------------------------------------------------

@app.route("/api/segments", methods=["GET"])
def get_segments():

    try:

        if not SEGMENT_SUMMARY_PATH.exists():

            return jsonify({
                "status": "error",
                "message": "Customer segment summary not found. Run segment_customers.py first."
            }), 404

        segments = read_json_file(SEGMENT_SUMMARY_PATH)

        total_customers = sum(
            segment["customers"] for segment in segments
        )

        return jsonify({
            "status": "success",
            "total_customers": total_customers,
            "number_of_segments": len(segments),
            "segments": segments
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# --------------------------------------------------
# 9. CUSTOMER SEGMENT PREDICTION API
# --------------------------------------------------

@app.route("/api/segment-predict", methods=["POST"])
def predict_segment():

    try:

        if segmentation_model is None:

            return jsonify({
                "status": "error",
                "message": "Customer segmentation model is not available."
            }), 503

        customer_data = request.get_json()

        if not customer_data:

            return jsonify({
                "status": "error",
                "message": "Customer information is required."
            }), 400

        missing_features = [
            feature for feature in SEGMENT_FEATURES
            if feature not in customer_data
        ]

        if missing_features:

            return jsonify({
                "status": "error",
                "message": "Some segmentation features are missing.",
                "missing_features": missing_features
            }), 400

        input_data = pd.DataFrame(
            [[customer_data[feature] for feature in SEGMENT_FEATURES]],
            columns=SEGMENT_FEATURES
        )

        segment_id = int(
            segmentation_model.predict(input_data)[0]
        )

        segments = read_json_file(SEGMENT_SUMMARY_PATH) or []

        segment_details = next(
            (
                segment for segment in segments
                if int(segment["segment"]) == segment_id
            ),
            None
        )

        return jsonify({
            "status": "success",
            "customer_segment": segment_id,
            "segment_details": segment_details
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# --------------------------------------------------
# 10. MODEL FEATURES API
# --------------------------------------------------

@app.route("/api/features", methods=["GET"])
def features():

    return jsonify({
        "status": "success",
        "features": FEATURE_COLUMNS
    })


# --------------------------------------------------
# 11. RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    print("\n========================================")
    print("       MARKETMIND AI BACKEND")
    print("========================================")
    print("Lead Scoring Model: Loaded")
    print(
        "Customer Segmentation Model:",
        "Loaded" if segmentation_model is not None else "Not Available"
    )
    print("Server: http://127.0.0.1:5000")
    print("========================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
