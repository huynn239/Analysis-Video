import requests
import json
import sys
import io
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

WEBHOOK_URL = "https://n8n.cuvo.info/webhook-test/process-videos-v2"
GROQ_KEY = os.getenv('GROQ_KEY', 'YOUR_GROQ_KEY_HERE')
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY', 'YOUR_YOUTUBE_API_KEY_HERE')

videos = [
    {"url": "https://www.youtube.com/watch?v=X3-R2QOITc4"}
]

data = {
    "videos": videos,
    "groq_key": GROQ_KEY,
    "youtube_api_key": YOUTUBE_API_KEY
}

print("Testing V2 Workflow...")
print("-" * 60)

try:
    response = requests.post(WEBHOOK_URL, json=data, timeout=300)
    
    if response.status_code == 200:
        results = response.json()
        
        with open('v2_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        # Handle nested data structure
        if isinstance(results, dict) and 'data' in results:
            items = results['data'] if isinstance(results['data'], list) else [results['data']]
        elif isinstance(results, list):
            items = results
        else:
            items = [results]
        
        for i, result in enumerate(items, 1):
            print(f"\n{i}. Video: {result.get('video_id', 'N/A')}")
            print(f"   Method: {result.get('method', 'N/A')}")
            print(f"   Has Subtitle: {'✓' if result.get('has_subtitle') else '✗'}")
            
            if 'metadata' in result:
                meta = result['metadata']
                print(f"\n   === Metadata ===")
                print(f"   Title: {meta.get('title', 'N/A')}")
                print(f"   Channel: {meta.get('channel', 'N/A')}")
                print(f"   Subscribers: {meta.get('channel_follower_count', 0):,}")
                print(f"   Views: {meta.get('view_count', 0):,}")
                print(f"   Likes: {meta.get('like_count', 0):,}")
                print(f"   Duration: {meta.get('duration', 0)}s")
                print(f"   Upload Date: {meta.get('upload_date', 'N/A')}")
                if meta.get('channel_avatar'):
                    print(f"   Avatar: {meta['channel_avatar'][:60]}...")
                if meta.get('channel_description'):
                    print(f"   Channel Desc: {meta['channel_description'][:80]}...")
            else:
                print("   ✗ No metadata found!")
            
            if 'analysis' in result and result['analysis']:
                analysis = result['analysis']
                print(f"\n   === AI Analysis ===")
                print(f"   Summary: {analysis.get('summary', 'N/A')}")
                print(f"   Topics: {', '.join(analysis.get('topics', []))}")
                print(f"   Keywords: {', '.join(analysis.get('keywords', []))}")
                print(f"   Sentiment: {analysis.get('sentiment', 'N/A')}")
                print(f"   Category: {analysis.get('category', 'N/A')}")
                if 'language' in analysis:
                    print(f"   Language: {analysis.get('language', 'N/A')}")
            else:
                print(f"\n   ✗ No analysis found!")
            
            clean_text = result.get('clean_text', '')
            if clean_text:
                print(f"\n   Text Preview: {clean_text[:100]}...")
                print(f"   Text Length: {len(clean_text)} characters")
            else:
                print(f"\n   ✗ No text content!")
            
            if result.get('raw_subtitles'):
                print(f"   Subtitle Segments: {len(result['raw_subtitles'])}")
        
        print(f"\n{'='*60}")
        print(f"✓ Results saved to v2_results.json")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Exception: {str(e)}")
