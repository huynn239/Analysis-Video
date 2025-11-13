import requests
import json

# URL webhook từ n8n
N8N_WEBHOOK_URL = "https://n8n.cuvo.info/webhook-test/youtube-extract"

# Test data
data = {
    "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}

print(f"Testing n8n webhook: {N8N_WEBHOOK_URL}")
print(f"Request data: {json.dumps(data, indent=2)}")
print("-" * 50)

try:
    response = requests.post(N8N_WEBHOOK_URL, json=data, timeout=60)
    print(f"Status Code: {response.status_code}")
    print(f"Response:\n{json.dumps(response.json(), indent=2, ensure_ascii=False)}")
except Exception as e:
    print(f"Error: {e}")
