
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

    return recommendations.get(
        category,
        "Continue monitoring this customer."
    )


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

            df = pd.read_csv(
                DATASET_PATH,
                sep=None,
                engine="python"
            )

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
# 11. MARKETING CONTENT GENERATOR
# --------------------------------------------------

@app.route("/api/generate-content", methods=["POST"])
def generate_content():

    try:
        data = request.get_json(silent=True) or {}

        product = str(
            data.get("product_or_service", "")
        ).strip()

        audience = str(
            data.get("audience_segment", "")
        ).strip()

        channel = str(
            data.get("channel", "email")
        ).strip().lower()

        objective = str(
            data.get("campaign_objective", "engagement")
        ).strip().lower()

        tone = str(
            data.get("tone", "professional")
        ).strip().lower()

        brand = str(
            data.get("brand_name", "Our Brand")
        ).strip()

        offer = str(
            data.get("offer", "")
        ).strip()

        custom_cta = str(
            data.get("call_to_action", "")
        ).strip()

        if not product or not audience:
            return jsonify({
                "status": "error",
                "message": "Product/service and audience segment are required."
            }), 400

        allowed_channels = [
            "email",
            "social_media",
            "sms",
            "advertisement"
        ]

        allowed_objectives = [
            "awareness",
            "engagement",
            "conversion",
            "retention"
        ]

        allowed_tones = [
            "professional",
            "friendly",
            "persuasive",
            "casual"
        ]

        if channel not in allowed_channels:
            return jsonify({
                "status": "error",
                "message": "Invalid channel. Choose email, social_media, sms or advertisement."
            }), 400

        if objective not in allowed_objectives:
            return jsonify({
                "status": "error",
                "message": "Invalid campaign objective."
            }), 400

        if tone not in allowed_tones:
            return jsonify({
                "status": "error",
                "message": "Invalid tone."
            }), 400

        if custom_cta:
            cta = custom_cta
        else:
            cta_options = {
                "awareness": "Discover more today",
                "engagement": "Explore what we offer",
                "conversion": "Get started today",
                "retention": "Continue your journey with us"
            }

            cta = cta_options[objective]

        greeting_options = {
            "professional": f"Hello {audience},",
            "friendly": f"Hi {audience}!",
            "persuasive": f"Dear {audience},",
            "casual": f"Hey {audience}!"
        }

        greeting = greeting_options[tone]

        objective_messages = {
            "awareness": (
                f"Discover {product} from {brand}. "
                "Learn how it can bring value to your needs."
            ),
            "engagement": (
                f"We would love to introduce you to {product}. "
                "Explore its features and discover what makes it useful."
            ),
            "conversion": (
                f"Take the next step with {product}. "
                "Find out how it can help you achieve your goals."
            ),
            "retention": (
                f"Thank you for being part of {brand}. "
                f"We invite you to continue exploring {product}."
            )
        }

        message = objective_messages[objective]

        if offer:
            message += f" Special offer: {offer}."

        if channel == "email":

            subject_options = {
                "awareness": f"Discover {product} today",
                "engagement": f"Something exciting for {audience}",
                "conversion": f"Your next step starts with {product}",
                "retention": f"Thank you for choosing {brand}"
            }

            subject = subject_options[objective]

            body = (
                f"{greeting}\n\n"
                f"{message}\n\n"
                f"{cta}.\n\n"
                f"Best regards,\n"
                f"{brand} Team"
            )

            title = subject
            content = body

        elif channel == "social_media":

            title = f"Discover {product}"

            content = (
                f"Looking for something valuable?\n\n"
                f"{message}\n\n"
                f"{cta}!"
            )

            hashtags = [
                "#Marketing",
                "#BusinessGrowth",
                "#CustomerEngagement",
                "#MarketMindAI"
            ]

            content += "\n\n" + " ".join(hashtags)

        elif channel == "sms":

            title = f"{brand} Customer Message"

            content = (
                f"{brand}: {message} "
                f"{cta}."
            )

            if len(content) > 320:
                content = content[:317] + "..."

        else:

            title = f"Discover {product}!"

            content = (
                f"{product} by {brand}\n\n"
                f"{message}\n\n"
                f"{cta}."
            )

        return jsonify({
            "status": "success",
            "generator_type": "rule_based_template",
            "channel": channel,
            "campaign_objective": objective,
            "audience_segment": audience,
            "title": title,
            "content": content,
            "call_to_action": cta,
            "message": "Marketing content generated successfully."
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# --------------------------------------------------
# 12. SMART FOLLOW-UP ASSISTANT
# --------------------------------------------------

@app.route("/api/generate-follow-up", methods=["POST"])
def generate_follow_up():

    try:
        data = request.get_json(silent=True) or {}

        customer_name = str(
            data.get("customer_name", "Customer")
        ).strip() or "Customer"

        product = str(
            data.get("product_or_service", "our product")
        ).strip() or "our product"

        category = str(
            data.get("lead_category", "Medium Potential")
        ).strip()

        channel = str(
            data.get("channel", "email")
        ).strip().lower()

        tone = str(
            data.get("tone", "friendly")
        ).strip().lower()

        context = str(
            data.get("context", "")
        ).strip()

        offer = str(
            data.get("offer", "")
        ).strip()

        custom_cta = str(
            data.get("call_to_action", "")
        ).strip()

        probability = data.get("conversion_probability")

        if probability is not None:
            try:
                probability = float(probability)
            except (TypeError, ValueError):
                return jsonify({
                    "status": "error",
                    "message": "Conversion probability must be a number."
                }), 400

            if probability < 0 or probability > 100:
                return jsonify({
                    "status": "error",
                    "message": "Conversion probability must be between 0 and 100."
                }), 400

            category = get_lead_category(probability / 100)

        allowed_categories = [
            "High Potential",
            "Medium Potential",
            "Low Potential"
        ]

        allowed_channels = [
            "email",
            "sms",
            "whatsapp"
        ]

        allowed_tones = [
            "professional",
            "friendly",
            "persuasive",
            "casual"
        ]

        if category not in allowed_categories:
            return jsonify({
                "status": "error",
                "message": "Invalid lead category."
            }), 400

        if channel not in allowed_channels:
            return jsonify({
                "status": "error",
                "message": "Choose email, sms or whatsapp."
            }), 400

        if tone not in allowed_tones:
            return jsonify({
                "status": "error",
                "message": "Invalid communication tone."
            }), 400

        # Follow-up timing and strategy

        follow_up_plans = {
            "High Potential": {
                "timing": "Within 24 hours",
                "priority": "High",
                "action": (
                    "Contact the customer personally, answer questions, "
                    "and present a relevant offer."
                ),
                "cta": "Would you be available for a quick discussion?"
            },
            "Medium Potential": {
                "timing": "Within 2 to 3 days",
                "priority": "Medium",
                "action": (
                    "Share useful product information, address possible "
                    "concerns, and check the customer's interest."
                ),
                "cta": "Would you like to know more?"
            },
            "Low Potential": {
                "timing": "After 5 to 7 days",
                "priority": "Low",
                "action": (
                    "Use a gentle reminder or informative content. "
                    "Avoid sending frequent promotional messages."
                ),
                "cta": "Feel free to explore more whenever convenient."
            }
        }

        plan = follow_up_plans[category]

        greeting_options = {
            "professional": f"Hello {customer_name},",
            "friendly": f"Hi {customer_name}!",
            "persuasive": f"Dear {customer_name},",
            "casual": f"Hey {customer_name}!"
        }

        greeting = greeting_options[tone]

        message_parts = [
            greeting,
            "",
            f"We wanted to follow up regarding {product}."
        ]

        if context:
            message_parts.append(context)

        message_parts.append(
            "We would be happy to help you understand how it "
            "could meet your requirements."
        )

        if offer:
            message_parts.append(f"We also have an offer for you: {offer}.")

        cta = custom_cta or plan["cta"]

        message_parts.extend([
            "",
            cta
        ])

        if channel == "email":
            message_parts.extend([
                "",
                "Best regards,",
                "MarketMind AI Team"
            ])

        message = "\n".join(message_parts)

        if channel in ["sms", "whatsapp"]:
            message = " ".join(
                part.strip()
                for part in message_parts
                if part.strip()
            )

        return jsonify({
            "status": "success",
            "generator_type": "rule_based_follow_up",
            "customer_name": customer_name,
            "lead_category": category,
            "conversion_probability": probability,
            "priority": plan["priority"],
            "recommended_timing": plan["timing"],
            "recommended_action": plan["action"],
            "channel": channel,
            "title": f"Follow-up for {customer_name}",
            "content": message,
            "call_to_action": cta,
            "message": "Smart follow-up generated successfully."
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# --------------------------------------------------
# 13. RUN APPLICATION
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
    print("Marketing Content Generator: Ready")
    print("Smart Follow-Up Assistant: Ready")
    print("Server: http://127.0.0.1:5000")
    print("========================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
