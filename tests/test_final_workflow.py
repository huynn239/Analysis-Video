import requests
import json

# URL webhook n8n (thay bằng URL thực tế sau khi import workflow)
WEBHOOK_URL = "https://n8n.cuvo.info/webhook-test/process-videos"

# OpenAI API key (chỉ cần nếu có video không có subtitle)
OPENAI_KEY = "sk-YOUR_KEY_HERE"  # Thay bằng key thật nếu cần STT

# Danh sách video test
videos = [
    {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},  # Có subtitle
    {"url": "https://www.youtube.com/watch?v=aYeFmyetZQY"},  # Có subtitle
]

# Request data - gửi trực tiếp array
data = videos

print("=" * 60)
print("Testing Final Workflow")
print("=" * 60)
print(f"Total videos: {len(videos)}")
print("-" * 60)

try:
    response = requests.post(WEBHOOK_URL, json=data, timeout=300)
    
    print(f"\n✅ Status: {response.status_code}")
    
    if response.status_code == 200:
        results = response.json()
        
        print(f"\n📊 Results:")
        print("-" * 60)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Video ID: {result.get('video_id')}")
            print(f"   Method: {result.get('method')}")
            print(f"   Has Subtitle: {result.get('has_subtitle')}")
            
            if result.get('has_subtitle'):
                print(f"   Raw Subtitles: {len(result.get('raw_subtitles', []))} items")
            else:
                print(f"   Raw Text Length: {len(result.get('raw_text', ''))}")
            
            clean_text = result.get('clean_text', '')
            print(f"   Clean Text: {clean_text[:100]}...")
        
        # Lưu kết quả
        with open('final_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n💾 Saved to: final_results.json")
    else:
        print(f"❌ Error: {response.text}")
        
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n" + "=" * 60)
