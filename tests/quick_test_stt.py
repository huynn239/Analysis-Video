import requests
import sys

def quick_test(video_url, groq_key):
    """Test nhanh STT cho video không có subtitle"""
    
    print(f"\nTesting: {video_url}\n")
    
    response = requests.post('http://localhost:5000/extract', json={
        'url': video_url,
        'groq_key': groq_key
    })
    
    if response.status_code == 200:
        data = response.json()
        
        if not data['success']:
            print(f"❌ Error: {data.get('error')}")
            return
        
        print(f"✓ Video ID: {data['video_id']}")
        print(f"✓ Title: {data['metadata']['title']}")
        print(f"✓ Method: {data['method']}")
        print(f"✓ Has subtitle: {data['has_subtitle']}")
        
        if data['method'] == 'speech_to_text':
            text = data.get('clean_text', '')
            print(f"\n{'='*60}")
            print("STT RESULT:")
            print('='*60)
            print(text)
            print('='*60)
            print(f"\nTotal: {len(text)} characters")
            print(f"Words: ~{len(text.split())} words")
        else:
            print(f"\n⚠️  Video có subtitle, không dùng STT")
            print(f"Subtitle text: {data.get('clean_text', '')[:200]}...")
    else:
        print(f"❌ HTTP Error: {response.status_code}")
        print(response.text)

if __name__ == '__main__':
    # Sử dụng: python quick_test_stt.py <video_url> <groq_key>
    
    if len(sys.argv) < 3:
        print("Usage: python quick_test_stt.py <video_url> <groq_key>")
        print("\nExample:")
        print("python quick_test_stt.py https://youtube.com/watch?v=xxx gsk_xxx")
        sys.exit(1)
    
    video_url = sys.argv[1]
    groq_key = sys.argv[2]
    
    quick_test(video_url, groq_key)
