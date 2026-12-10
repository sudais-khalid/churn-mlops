"""Send one prediction request to the API.

Usage:
    python -m scripts.send_request                         # local API on port 8000
    python -m scripts.send_request http://localhost:8080   # any other address
"""
import sys

import requests

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"

customer = {
    "gender": "Female",
    "senior_citizen": 0,
    "tenure_months": 3,
    "contract": "Month-to-month",
    "internet_service": "Fiber optic",
    "monthly_charges": 95.5,
    "total_charges": 286.5,
    "support_calls": 4,
}

print("Health:", requests.get(f"{URL}/health", timeout=5).json())
response = requests.post(f"{URL}/predict", json=customer, timeout=5)
print("Prediction:", response.json())
