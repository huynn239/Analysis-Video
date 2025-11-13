# 🚀 Quick Start Guide

## 1. Chạy API

```bash
# Từ thư mục gốc
docker-compose -f config/docker-compose.yml up -d
```

## 2. Test API

```bash
# Test subtitle extraction
python tests/test_stt_accuracy.py "https://youtube.com/watch?v=xxx" "your_groq_key"

# Quick test
python tests/quick_test_stt.py "https://youtube.com/watch?v=xxx" "your_groq_key"
```

## 3. API Endpoints

### Extract Video Data
```bash
POST http://localhost:8080/extract
Content-Type: application/json

{
  "url": "https://youtube.com/watch?v=xxx",
  "groq_key": "gsk_xxx",
  "force_stt": false
}
```

### Health Check
```bash
GET http://localhost:8080/health
```

## 4. Xem Logs

```bash
docker logs thwork-ytdlp-api-1 -f
```

## 5. Stop API

```bash
docker-compose -f config/docker-compose.yml down
```

## 📚 Thêm thông tin

- [API Documentation](docs/README_API.md)
- [Deploy Guide](docs/DEPLOY_GUIDE.md)
- [N8N Workflows](workflows/)
