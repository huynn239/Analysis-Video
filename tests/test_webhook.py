import requests
import json

# URL webhook của bạn
WEBHOOK_URL = "https://n8n.cuvo.info/webhook-test/youtube-extract"

# Danh sách video để test
test_videos = [
   "https://www.youtube.com/watch?v=aYeFmyetZQY"
]

print("=" * 60)
print("Testing n8n Webhook")
print("=" * 60)

for video_url in test_videos:
    print(f"\n📹 Testing: {video_url}")
    print("-" * 60)
    
    # Gửi request
    data = {"youtube_url": video_url}
    
    try:
        response = requests.post(WEBHOOK_URL, json=data, timeout=60)
        
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Video ID: {result.get('video_id')}")
            print(f"Has Subtitle: {result.get('has_subtitle')}")
            
            if result.get('has_subtitle'):
                subtitles = result.get('subtitles', [])
                print(f"Subtitle Count: {len(subtitles)}")
                print(f"\nFirst 3 lines:")
                for sub in subtitles[:3]:
                    print(f"  [{sub['time']}] {sub['text']}")
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

print("\n" + "=" * 60)
print("Test completed!")
print("=" * 60)
