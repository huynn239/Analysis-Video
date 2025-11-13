#!/usr/bin/env python3
"""
Test script for /generate-clips endpoint
"""
import requests
import json
import os
import sys

API_URL = 'http://localhost:8080/generate-clips'

def test_generate_clips(video_url, groq_key=None):
    """Test generate clips endpoint"""
    
    print(f"[TEST] Testing /generate-clips endpoint")
    print(f"[VIDEO] URL: {video_url}")
    print(f"[INFO] Processing... (this may take 2-5 minutes)\n")
    
    payload = {
        'url': video_url
    }
    
    if groq_key:
        payload['groq_key'] = groq_key
    
    try:
        response = requests.post(API_URL, json=payload, timeout=600)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success'):
                print("[SUCCESS] Clips generated!\n")
                print(f"[RESULTS]")
                print(f"   Video ID: {data['video_id']}")
                print(f"   Total Clips: {data['total_clips']}\n")
                
                print("[CLIPS] Generated Clips:")
                for clip in data['clips']:
                    print(f"\n   Clip #{clip['clip_id']}:")
                    print(f"   ├─ Duration: {clip['duration']:.1f}s ({clip['start']:.1f}s - {clip['end']:.1f}s)")
                    print(f"   ├─ Score: {clip['score']}/10")
                    print(f"   ├─ Hook: {clip['hook'][:60]}...")
                    print(f"   ├─ Text: {clip['text'][:80]}...")
                    print(f"   └─ Path: {clip['path']}")
                
                print(f"\n[SAVED] Clips saved to: /tmp/{data['video_id']}_clip_*.mp4")
                return True
            else:
                print(f"[ERROR] API returned error: {data.get('error')}")
                return False
        else:
            print(f"[ERROR] HTTP Error {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("[ERROR] Request timeout (>10 minutes)")
        return False
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return False

if __name__ == '__main__':
    # Test với video ngắn (5-10 phút)
    test_videos = [
        'https://www.youtube.com/watch?v=dQw4w9WgXcQ',  # Example video
        # Thêm video test của bạn ở đây
    ]
    
    # Get GROQ_KEY from args or env
    groq_key = sys.argv[2] if len(sys.argv) > 2 else os.getenv('GROQ_KEY')
    
    if len(sys.argv) > 1:
        # Test với URL từ command line
        video_url = sys.argv[1]
        test_generate_clips(video_url, groq_key)
    else:
        # Test với danh sách videos
        print("Usage: python test_generate_clips.py <VIDEO_URL> [GROQ_KEY]")
        print("\nExample:")
        print("  python test_generate_clips.py https://youtube.com/watch?v=abc123")
