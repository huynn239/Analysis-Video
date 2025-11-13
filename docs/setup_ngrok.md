# Setup Ngrok để Expose API

## Bước 1: Download Ngrok
https://ngrok.com/download

## Bước 2: Chạy Ngrok
```bash
ngrok http 8080
```

## Bước 3: Copy URL
Ngrok sẽ hiển thị URL như: https://xxxx-xx-xx-xx-xx.ngrok-free.app

## Bước 4: Cập nhật n8n workflow
Thay `http://localhost:8080` thành URL ngrok

## Bước 5: Test
```bash
curl -X POST https://xxxx.ngrok-free.app/extract \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```
