# Hướng dẫn Import Workflow vào n8n

## Bước 1: Import Workflow
1. Mở n8n (http://10.0.0.114:5678)
2. Click **"Add workflow"** hoặc **"+"**
3. Click menu **"..."** → **"Import from File"**
4. Chọn file `n8n_workflow_youtube_subtitle.json`

## Bước 2: Cấu hình
1. **QUAN TRỌNG**: Click toggle **"Active"** ở góc trên phải để activate workflow
2. Click vào node **"Webhook"** → Copy URL webhook (Production URL)
3. Đảm bảo API đang chạy: `docker ps` (kiểm tra container ytdlp-api)

## Bước 3: Test Workflow
### Cách 1: Dùng Python script
```bash
python test_n8n.py
```

### Cách 2: Dùng curl
```bash
curl -X POST http://10.0.0.114:5678/webhook/youtube-extract \
  -H "Content-Type: application/json" \
  -d "{\"youtube_url\":\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```

### Cách 3: Dùng Postman
- Method: POST
- URL: `http://10.0.0.114:5678/webhook/youtube-extract`
- Body (JSON):
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

## Workflow Flow
```
Webhook 
  → Call Extract API (POST http://localhost:8080/extract)
    → Has Subtitle? (IF node)
      → TRUE: Process Subtitle → Respond Success
      → FALSE: Process Audio → Respond Audio
```

## Response Format
### Có subtitle:
```json
{
  "video_id": "dQw4w9WgXcQ",
  "subtitle_count": 61,
  "full_text": "We're no strangers to love...",
  "subtitles": [
    {"time": "00:18", "text": "We're no strangers to love"},
    ...
  ]
}
```

### Không có subtitle:
```json
{
  "video_id": "xxx",
  "audio_path": "/tmp/xxx.mp3",
  "message": "No subtitle available, audio downloaded"
}
```

## Mở rộng
Bạn có thể thêm các node sau:
- **Google Sheets**: Lưu subtitle vào sheet
- **OpenAI**: Tóm tắt nội dung video
- **Telegram**: Gửi kết quả qua bot
- **Database**: Lưu vào PostgreSQL/MySQL
