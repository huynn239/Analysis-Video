import requests
import json

# URL webhook batch processor
WEBHOOK_URL = "https://n8n.cuvo.info/webhook-test/batch-process"

# Danh sách video cần xử lý
video_list = [
    {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "name": "Rick Astley"},
    {"url": "https://www.youtube.com/watch?v=aYeFmyetZQY", "name": "Peppa Pig"},
    {"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "name": "Me at the zoo"},
]

print("=" * 60)
print("Batch Processing YouTube Videos")
print("=" * 60)
print(f"Total videos: {len(video_list)}")
print("-" * 60)

# Gửi danh sách video
data = video_list

try:
    response = requests.post(WEBHOOK_URL, json=data, timeout=300)
    
    print(f"\n✅ Status: {response.status_code}")
    
    if response.status_code == 200:
        results = response.json()
        
        print(f"\n📊 Results Summary:")
        print("-" * 60)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Video ID: {result.get('video_id')}")
            print(f"   Status: {result.get('status')}")
            
            if result.get('status') == 'subtitle_extracted':
                print(f"   ✅ Subtitle Count: {result.get('subtitle_count')}")
            elif result.get('status') == 'need_speech_to_text':
                print(f"   🎵 Audio Path: {result.get('audio_path')}")
                print(f"   ⚠️  Need to process with Speech-to-Text")
        
        # Lưu kết quả
        with open('batch_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n💾 Full results saved to: batch_results.json")
    else:
        print(f"❌ Error: {response.text}")
        
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n" + "=" * 60)
