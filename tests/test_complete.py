import requests
import json

WEBHOOK_URL = "https://n8n.cuvo.info/webhook-test/complete-process"
OPENAI_KEY = "YOUR_OPENAI_API_KEY"  # Thay bằng key của bạn

videos = [
    {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
    {"url": "https://www.youtube.com/watch?v=VIDEO_NO_SUB"},  # Video không có sub
]

data = {
    "body": videos,
    "openai_key": OPENAI_KEY
}

print("Processing videos with Speech-to-Text...")
print("-" * 60)

try:
    response = requests.post(WEBHOOK_URL, json=data, timeout=600)
    
    if response.status_code == 200:
        results = response.json()
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Video: {result['video_id']}")
            print(f"   Method: {result['method']}")
            print(f"   Status: {result['status']}")
            print(f"   Text preview: {result['text'][:100]}...")
        
        with open('complete_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n✅ Saved to complete_results.json")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")
