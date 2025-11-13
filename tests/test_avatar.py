import requests
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Paste YouTube API key của bạn vào đây
YOUTUBE_API_KEY = "AIzaSyCh1NBOeowjVp2-VPUXPUmsWr2Vo1uWlrM"

data = {
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "youtube_api_key": YOUTUBE_API_KEY
}

response = requests.post("http://localhost:8080/extract", json=data)
result = response.json()

if 'metadata' in result:
    meta = result['metadata']
    print(f"Channel: {meta['channel']}")
    print(f"Subscribers: {meta['channel_follower_count']:,}")
    print(f"Avatar: {meta['channel_avatar']}")
    print(f"\nChannel Description:")
    print(meta.get('channel_description', 'N/A')[:200] + '...')
    
    if meta['channel_avatar']:
        print("\n✅ Avatar & Description found!")
    else:
        print("\n❌ No avatar - need YouTube API key")
else:
    print(f"Error: {result}")
