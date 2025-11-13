# API Documentation - Frontend Integration

## Tổng quan

Frontend gửi 1 URL → n8n Webhook → Xử lý → Trả về kết quả đầy đủ

---

## Endpoint cho Frontend

### Production Webhook URL
```
POST https://n8n.cuvo.info/webhook/process-videos-v2
```

### Request Format

**Single Video:**
```json
{
  "videos": [
    {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
  ],
  "groq_key": "gsk_...",
  "youtube_api_key": "AIzaSy..."
}
```

**Multiple Videos:**
```json
{
  "videos": [
    {"url": "https://www.youtube.com/watch?v=VIDEO1"},
    {"url": "https://www.tiktok.com/@user/video/123"}
  ],
  "groq_key": "gsk_...",
  "youtube_api_key": "AIzaSy..."
}
```

### Response Format

```json
{
  "data": [
    {
      "success": true,
      "video_id": "dQw4w9WgXcQ",
      "method": "subtitle",
      "has_subtitle": true,
      "clean_text": "We're no strangers to love...",
      "raw_subtitles": [
        {
          "time": "00:18",
          "text": "We're no strangers to love",
          "raw_text": "♪ We're no strangers to love ♪"
        }
      ],
      "metadata": {
        "video_id": "dQw4w9WgXcQ",
        "title": "Rick Astley - Never Gonna Give You Up",
        "description": "The official video...",
        "duration": 213,
        "view_count": 1712018019,
        "like_count": 18631469,
        "comment_count": 2400000,
        "channel": "Rick Astley",
        "channel_id": "UCuAXFkgsw1L7xaCfnd5JJOw",
        "channel_url": "https://www.youtube.com/channel/UCuAXFkgsw1L7xaCfnd5JJOw",
        "channel_avatar": "https://yt3.ggpht.com/ytc/...",
        "channel_description": "The official Rick Astley YouTube channel...",
        "channel_follower_count": 4420000,
        "uploader": "Rick Astley",
        "uploader_id": "@RickAstleyYT",
        "uploader_url": "https://www.youtube.com/@RickAstleyYT",
        "upload_date": "20091025",
        "thumbnail": "https://i.ytimg.com/vi_webp/dQw4w9WgXcQ/maxresdefault.webp"
      }
    }
  ]
}
```

---

## Frontend Examples

### JavaScript (Vanilla)

```javascript
async function extractVideo(url) {
  const response = await fetch('https://n8n.cuvo.info/webhook/process-videos-v2', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      videos: [{url: url}],
      groq_key: 'gsk_...',
      youtube_api_key: 'AIzaSy...'
    })
  });
  
  const result = await response.json();
  const video = result.data[0];
  
  if (video.success) {
    console.log('Title:', video.metadata.title);
    console.log('Channel:', video.metadata.channel);
    console.log('Transcript:', video.clean_text);
  }
  
  return video;
}

// Sử dụng
extractVideo('https://www.youtube.com/watch?v=dQw4w9WgXcQ');
```

### React Component

```jsx
import { useState } from 'react';

function VideoExtractor() {
  const [url, setUrl] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleExtract = async () => {
    setLoading(true);
    
    try {
      const response = await fetch('https://n8n.cuvo.info/webhook/process-videos-v2', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          videos: [{url}],
          groq_key: process.env.REACT_APP_GROQ_KEY,
          youtube_api_key: process.env.REACT_APP_YOUTUBE_KEY
        })
      });
      
      const data = await response.json();
      setResult(data.data[0]);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="video-extractor">
      <input 
        type="text"
        value={url} 
        onChange={(e) => setUrl(e.target.value)}
        placeholder="Paste YouTube/TikTok URL"
      />
      <button onClick={handleExtract} disabled={loading}>
        {loading ? 'Processing...' : 'Extract'}
      </button>
      
      {result && result.success && (
        <div className="result">
          <img src={result.metadata.channel_avatar} alt="Avatar" />
          <h2>{result.metadata.title}</h2>
          <p>Channel: {result.metadata.channel}</p>
          <p>Subscribers: {result.metadata.channel_follower_count.toLocaleString()}</p>
          <p>Views: {result.metadata.view_count.toLocaleString()}</p>
          <div className="transcript">
            <h3>Transcript:</h3>
            <p>{result.clean_text}</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default VideoExtractor;
```

### Vue.js Component

```vue
<template>
  <div class="video-extractor">
    <input 
      v-model="url" 
      placeholder="Paste YouTube/TikTok URL"
    />
    <button @click="extractVideo" :disabled="loading">
      {{ loading ? 'Processing...' : 'Extract' }}
    </button>
    
    <div v-if="result && result.success" class="result">
      <img :src="result.metadata.channel_avatar" alt="Avatar" />
      <h2>{{ result.metadata.title }}</h2>
      <p>Channel: {{ result.metadata.channel }}</p>
      <p>Subscribers: {{ result.metadata.channel_follower_count.toLocaleString() }}</p>
      <p>Views: {{ result.metadata.view_count.toLocaleString() }}</p>
      <div class="transcript">
        <h3>Transcript:</h3>
        <p>{{ result.clean_text }}</p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      url: '',
      result: null,
      loading: false
    }
  },
  methods: {
    async extractVideo() {
      this.loading = true;
      
      try {
        const response = await fetch('https://n8n.cuvo.info/webhook/process-videos-v2', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            videos: [{url: this.url}],
            groq_key: process.env.VUE_APP_GROQ_KEY,
            youtube_api_key: process.env.VUE_APP_YOUTUBE_KEY
          })
        });
        
        const data = await response.json();
        this.result = data.data[0];
      } catch (error) {
        console.error('Error:', error);
      } finally {
        this.loading = false;
      }
    }
  }
}
</script>
```

---

## Environment Variables

**Frontend (.env)**
```env
REACT_APP_WEBHOOK_URL=https://n8n.cuvo.info/webhook/process-videos-v2
REACT_APP_GROQ_KEY=gsk_...
REACT_APP_YOUTUBE_KEY=AIzaSy...
```

---

## Error Handling

```javascript
async function extractVideoWithErrorHandling(url) {
  try {
    const response = await fetch('https://n8n.cuvo.info/webhook/process-videos-v2', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        videos: [{url}],
        groq_key: 'gsk_...',
        youtube_api_key: 'AIzaSy...'
      })
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    const video = data.data[0];
    
    if (!video.success) {
      throw new Error(video.error || 'Failed to extract video');
    }
    
    return video;
  } catch (error) {
    console.error('Error extracting video:', error);
    // Show error to user
    alert('Failed to extract video: ' + error.message);
    return null;
  }
}
```

---

## Testing

**Test với curl:**
```bash
curl -X POST https://n8n.cuvo.info/webhook/process-videos-v2 \
  -H "Content-Type: application/json" \
  -d '{
    "videos": [{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}],
    "groq_key": "gsk_...",
    "youtube_api_key": "AIzaSy..."
  }'
```

**Test với Python:**
```bash
python test_v2.py
```

---

## Notes

- **Timeout**: Request có thể mất 5-30 giây tùy video
- **Rate Limit**: YouTube API: 10K requests/day, Groq: ~30 phút audio/day
- **CORS**: n8n webhook tự động enable CORS
- **Security**: Không hardcode API keys trong frontend, dùng environment variables
- **Caching**: Nên cache kết quả để tránh gọi API nhiều lần cho cùng video
