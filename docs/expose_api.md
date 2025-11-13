# Expose API ra Internet

## Cách 1: Dùng ngrok (Nhanh nhất)
```bash
# Download ngrok: https://ngrok.com/download
ngrok http 8080
```
Sau đó copy URL ngrok (vd: https://xxxx.ngrok.io) và thay vào workflow n8n

## Cách 2: Dùng Cloudflare Tunnel
```bash
# Download cloudflared
cloudflared tunnel --url http://localhost:8080
```

## Cách 3: Deploy API lên server n8n (10.0.0.114)
Copy toàn bộ folder THWork lên server và chạy docker-compose

## Cách 4: Tích hợp trực tiếp vào n8n (Không cần API)
Viết logic extract subtitle trực tiếp trong n8n bằng Code node
