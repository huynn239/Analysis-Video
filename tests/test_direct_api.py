import requests
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("Testing API with LLM Analysis...")
print("-" * 60)

import os

url = "http://localhost:8080/extract"
GROQ_KEY = os.getenv('GROQ_KEY', 'YOUR_GROQ_KEY_HERE')

data = {
    "url": "https://www.youtube.com/watch?v=StoEyXTg2V8",
    "groq_key": GROQ_KEY
}

try:
    response = requests.post(url, json=data, timeout=60)
    response.raise_for_status()
    result = response.json()
    
    print("\n=== Full Response ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    if 'metadata' in result:
        print("\n✓ Metadata found!")
        print(f"Title: {result['metadata'].get('title')}")
        view_count = result['metadata'].get('view_count')
        if view_count:
            print(f"Views: {view_count:,}")
    
    if 'analysis' in result and result['analysis']:
        print("\n=== AI Analysis ===")
        analysis = result['analysis']
        print(f"Summary: {analysis.get('summary')}")
        print(f"Topics: {', '.join(analysis.get('topics', []))}")
        print(f"Sentiment: {analysis.get('sentiment')}")
    else:
        print("\n✗ No analysis!")
        if 'error' in result:
            print(f"Error: {result['error']}")
        print(f"\nDebug - Keys in result: {list(result.keys())}")
        print(f"Analysis value: {result.get('analysis')}")
        
except requests.exceptions.RequestException as e:
    print(f"\n✗ Request failed: {e}")
except json.JSONDecodeError as e:
    print(f"\n✗ Invalid JSON response: {e}")
except Exception as e:
    print(f"\n✗ Error: {e}")
