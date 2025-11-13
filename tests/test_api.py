import requests
import json
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

url = "http://localhost:8080/extract"
data = {"url": "https://www.youtube.com/watch?v=aYeFmyetZQY"}

response = requests.post(url, json=data, timeout=30)
result = response.json()

with open('subtitle_result.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("Da luu ket qua vao subtitle_result.json")
print(f"So luong subtitle: {len(result.get('subtitles', []))}")
