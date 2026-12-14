
import requests

API_URL = "http://127.0.0.1:5000/api/predict"

customer = {
    "age": 35,
    "job": "admin.",
    "marital": "married",
    "education": "university.degree",
    "default": "no",
    "housing": "yes",
    "loan": "no",
    "contact": "cellular",
    "month": "may",
    "day_of_week": "mon",
    "campaign": 1,
    "pdays": 999,
    "previous": 0,
    "poutcome": "nonexistent",
    "emp.var.rate": 1.1,
    "cons.price.idx": 93.994,
    "cons.conf.idx": -36.4,
    "euribor3m": 4.857,
    "nr.employed": 5191.0
}

try:
    response = requests.post(
        API_URL,
        json=customer,
        timeout=30
    )

    print("HTTP Status:", response.status_code)
    print("\nPrediction Result:")

    print(response.json())

except requests.exceptions.RequestException as error:
    print("API request failed:", error)
