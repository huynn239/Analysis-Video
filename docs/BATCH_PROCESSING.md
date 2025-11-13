# Batch Processing - Xử lý Danh sách Video

## Workflow Logic
```
Danh sách Video URLs
  ↓
Loop qua từng video
  ↓
Call Extract API
  ↓
Has Subtitle? (IF)
  ├─ YES → Process Subtitle → Lưu kết quả
  └─ NO  → Process Audio → Cần Speech-to-Text
```

## Input Format
```json
[
  {"url": "https://www.youtube.com/watch?v=VIDEO_ID_1"},
  {"url": "https://www.youtube.com/watch?v=VIDEO_ID_2"},
  {"url": "https://www.youtube.com/watch?v=VIDEO_ID_3"}
]
```

## Output Format
```json
[
  {
    "video_id": "VIDEO_ID_1",
    "status": "subtitle_extracted",
    "subtitle_count": 61,
    "subtitles": [...]
  },
  {
    "video_id": "VIDEO_ID_2",
    "status": "need_speech_to_text",
    "audio_path": "/tmp/VIDEO_ID_2.mp3",
    "message": "Audio downloaded, ready for speech-to-text"
  }
]
```

## Setup
1. Import `n8n_workflow_batch.json` vào n8n
2. Cập nhật URL ngrok trong node "Call Extract API"
3. Activate workflow

## Test
```bash
python test_batch.py
```

## Mở rộng - Thêm Speech-to-Text
Sau node "Process Audio", thêm:
- **HTTP Request** → Gọi Whisper API / Google Speech-to-Text
- **Code** → Parse kết quả transcription
- **Merge** → Gộp với kết quả subtitle

## Ví dụ với OpenAI Whisper
```javascript
// Node: Call Whisper API
{
  "method": "POST",
  "url": "https://api.openai.com/v1/audio/transcriptions",
  "headers": {
    "Authorization": "Bearer YOUR_OPENAI_KEY"
  },
  "body": {
    "file": "@/tmp/video_id.mp3",
    "model": "whisper-1"
  }
}
```
