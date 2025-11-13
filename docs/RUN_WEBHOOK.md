# Cách Chạy Webhook

## Bước 1: Đảm bảo API đang chạy
```bash
docker ps
```
Phải thấy container `thwork-ytdlp-api-1` đang chạy

## Bước 2: Chạy ngrok (Terminal mới)
```bash
ngrok http 8080
```
Copy URL (vd: https://abc123.ngrok-free.app)

## Bước 3: Test API qua ngrok
```bash
curl -X POST https://abc123.ngrok-free.app/extract ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```

## Bước 4: Gọi webhook n8n
```bash
curl -X POST https://n8n.cuvo.info/webhook-test/youtube-extract ^
  -H "Content-Type: application/json" ^
  -d "{\"youtube_url\":\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```

## Hoặc dùng Python
```bash
python test_webhook.py
```

## Hoặc dùng Postman
- Method: POST
- URL: https://n8n.cuvo.info/webhook-test/youtube-extract
- Body (JSON):
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```
