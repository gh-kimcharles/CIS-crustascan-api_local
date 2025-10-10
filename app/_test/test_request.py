import base64
import requests
import os

# API endpoint
url = "http://127.0.0.1:5000/predict"

# Path to test image
img_path = os.path.join(os.path.dirname(__file__), "test_images", "ws.jpg")

# Encode image as base64
with open(img_path, "rb") as f:
    img_base64 = base64.b64encode(f.read()).decode("utf-8")

# Send request
payload = {"image": img_base64}
response = requests.post(url, json=payload)

print("Status:", response.status_code)
try:
    print("Response:", response.json())
except Exception:
    print("Raw response:", response.text)
