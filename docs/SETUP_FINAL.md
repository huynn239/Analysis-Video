# Setup Hoàn Chỉnh - YouTube Subtitle Extractor

## Bước 1: Chạy Ngrok
```bash
ngrok http 8080
```

Bạn sẽ thấy output như:
```
Forwarding  https://abc123xyz.ngrok-free.app -> http://localhost:8080
```

Copy URL: `https://abc123xyz.ngrok-free.app`

## Bước 2: Import Workflow vào n8n
1. Mở n8n: https://n8n.cuvo.info
2. Click "Add workflow"
3. Click menu "..." → "Import from File"
4. Chọn file: `n8n_workflow_simple.json`

## Bước 3: Cập nhật URL trong Workflow
1. Click vào node "Call Extract API"
2. Thay `https://YOUR_NGROK_URL.ngrok-free.app/extract` 
   thành `https://abc123xyz.ngrok-free.app/extract` (URL ngrok của bạn)
3. Click "Save"

## Bước 4: Activate Workflow
1. Click toggle "Active" ở góc trên phải
2. Copy Production URL từ node Webhook

## Bước 5: Test
```bash
curl -X POST https://n8n.cuvo.info/webhook-test/youtube-extract \
  -H "Content-Type: application/json" \
  -d "{\"youtube_url\":\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```

Hoặc dùng Python:
```bash
python test_webhook.py
```

## Workflow Flow
```
Webhook (nhận youtube_url)
  ↓
Call Extract API (POST đến ngrok URL)
  ↓
Respond (trả về kết quả)
```

## Lưu ý
- Ngrok URL sẽ thay đổi mỗi khi restart (trừ khi dùng paid plan)
- Nếu restart ngrok, cần cập nhật lại URL trong workflow n8n
- API Docker container phải đang chạy: `docker ps`
