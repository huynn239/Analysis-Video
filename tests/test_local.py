import requests
import json

# Test API local
url = "http://localhost:8080/extract"
data = {"url": "https://www.youtube.com/watch?v=AC92ZXLFwJs"}

try:
    response = requests.post(url, json=data, timeout=30)
    print("Status:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2))
except Exception as e:
    print("Error:", str(e))
