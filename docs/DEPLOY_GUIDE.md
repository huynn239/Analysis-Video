# Hướng dẫn Deploy chi tiết

## Bước 1: Test local trước (Windows)

### Cài Docker Desktop
Download: https://www.docker.com/products/docker-desktop/

### Chạy API local:
```bash
cd d:\THWork
docker-compose up
```

### Test (terminal khác):
```bash
python test_local.py
```

Hoặc dùng curl:
```bash
curl -X POST http://localhost:8080/extract -H "Content-Type: application/json" -d "{\"url\": \"https://www.youtube.com/watch?v=dQw4w9WgXcQ\"}"
```

**Nếu thấy response JSON → API hoạt động OK!**

---

## Bước 2: Deploy lên server

### Chuẩn bị server:
```bash
# SSH vào server
ssh user@your_server_ip

# Cài Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Cài Docker Compose
sudo apt install docker-compose -y

# Tạo thư mục
sudo mkdir -p /opt/ytdlp-api
sudo chown $USER:$USER /opt/ytdlp-api
```

### Copy files lên server:

**Từ Windows (PowerShell):**
```powershell
scp d:\THWork\api.py user@server_ip:/opt/ytdlp-api/
scp d:\THWork\Dockerfile user@server_ip:/opt/ytdlp-api/
scp d:\THWork\docker-compose.yml user@server_ip:/opt/ytdlp-api/
```

**Hoặc dùng WinSCP / FileZilla**

### Chạy trên server:
```bash
ssh user@server_ip
cd /opt/ytdlp-api
docker-compose up -d
```

### Kiểm tra:
```bash
# Xem logs
docker-compose logs -f

# Test API
curl -X POST http://localhost:8080/extract \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

**Nếu thấy JSON response → Deploy thành công!**

---

## Bước 3: Dùng trong n8n

### HTTP Request Node:
- Method: `POST`
- URL: `http://SERVER_IP:8080/extract`
- Body:
```json
{
  "url": "={{ $json.url }}"
}
```

### Response sẽ có:
```json
{
  "title": "Video title",
  "subtitle_url": "https://..." hoặc null,
  "audio_path": "/tmp/VIDEO_ID.mp3",
  "video_id": "VIDEO_ID"
}
```

---

## Troubleshooting

### API không chạy?
```bash
docker-compose logs
```

### Port 8080 bị chiếm?
Sửa `docker-compose.yml`:
```yaml
ports:
  - "9090:8080"  # Đổi port
```

### Firewall chặn?
```bash
sudo ufw allow 8080
```

### Test từ xa:
```bash
curl -X POST http://SERVER_IP:8080/extract \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```
