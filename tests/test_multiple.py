import requests
import json

urls = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://www.youtube.com/watch?v=AC92ZXLFwJs",
]

for test_url in urls:
    print(f"\n{'='*60}")
    print(f"Testing: {test_url}")
    print('='*60)
    
    try:
        response = requests.post(
            "http://localhost:8080/extract",
            json={"url": test_url},
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        result = response.json()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        if result.get('has_subtitle'):
            print(f"\n✓ Có subtitle! Text preview: {result['text'][:100]}...")
        else:
            print(f"\n✗ Không có subtitle, đã download audio: {result.get('audio_path')}")
            
    except Exception as e:
        print(f"Error: {str(e)}")
