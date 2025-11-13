# Cách gửi YouTube URL đến Webhook n8n

## 1. Dùng curl (Command Line)
```bash
curl -X POST https://n8n.cuvo.info/webhook-test/youtube-extract \
  -H "Content-Type: application/json" \
  -d "{\"youtube_url\":\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```

## 2. Dùng Python
```python
import requests

url = "https://n8n.cuvo.info/webhook-test/youtube-extract"
data = {
    "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}

response = requests.post(url, json=data)
print(response.json())
```

## 3. Dùng JavaScript/Node.js
```javascript
fetch('https://n8n.cuvo.info/webhook-test/youtube-extract', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    youtube_url: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
  })
})
.then(res => res.json())
.then(data => console.log(data));
```

## 4. Dùng Postman
- Method: **POST**
- URL: `https://n8n.cuvo.info/webhook-test/youtube-extract`
- Headers: 
  - Key: `Content-Type`
  - Value: `application/json`
- Body (raw JSON):
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

## 5. Dùng HTML Form
```html
<form id="youtubeForm">
  <input type="text" id="url" placeholder="YouTube URL" />
  <button type="submit">Extract</button>
</form>

<script>
document.getElementById('youtubeForm').onsubmit = async (e) => {
  e.preventDefault();
  const url = document.getElementById('url').value;
  
  const response = await fetch('https://n8n.cuvo.info/webhook-test/youtube-extract', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({youtube_url: url})
  });
  
  const result = await response.json();
  console.log(result);
};
</script>
```

## Cấu trúc Request
```
POST https://n8n.cuvo.info/webhook-test/youtube-extract
Content-Type: application/json

{
  "youtube_url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

## Cấu trúc Response
```json
{
  "success": true,
  "video_id": "dQw4w9WgXcQ",
  "has_subtitle": true,
  "subtitles": [
    {
      "time": "00:18",
      "text": "We're no strangers to love"
    }
  ],
  "method": "subtitle"
}
```
