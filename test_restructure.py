import requests
import json

# Test TOC mode
print("Testing TOC mode...")
response = requests.post('http://localhost:8080/restructure', json={
    'text': 'This is a test text. It should be split into sections. Each section has a title and summary.',
    'title': 'Test Video',
    'mode': 'toc'
})
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}\n")

# Test expand mode
print("Testing expand mode...")
response = requests.post('http://localhost:8080/restructure', json={
    'text': 'This is a test text. It should be split into sections. Each section has a title and summary. More content here to make it longer.',
    'title': 'Test Video',
    'mode': 'expand',
    'section_id': 0
})
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
