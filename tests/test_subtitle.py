import requests
import json

video_id = "aYeFmyetZQY"
sub_url = f'https://www.youtube.com/api/timedtext?v={video_id}&lang=vi'
response = requests.get(sub_url, timeout=10)

print("Status:", response.status_code)
print("First 500 chars:", response.text[:500])

try:
    data = json.loads(response.text)
    if 'events' in data:
        text_parts = []
        for event in data['events']:
            if 'segs' in event:
                for seg in event['segs']:
                    if 'utf8' in seg:
                        text_parts.append(seg['utf8'])
        text = ' '.join(text_parts).replace('\n', ' ').strip()
        print("\nParsed text:", text[:200])
except Exception as e:
    print("Error:", e)
