# YouTube Video Extractor API

API để trích xuất subtitle, metadata và phân tích video từ YouTube/TikTok.

## ⚙️ Setup

### 1. Cấu hình API Keys

Tạo file `.env` từ template:
```bash
cp .env.example .env
```

Sửa file `.env` và điền API keys:
```
GROQ_KEY=your_groq_api_key_here
YOUTUBE_API_KEY=your_youtube_api_key_here
```

## 📁 Cấu trúc Project

```
THWork/
├── src/                    # Source code
│   ├── api_v2.py          # Main API (Production)
│   ├── api.py             # API version cũ
│   ├── backend_api.py     # Backend Python
│   └── frontend_example.html
│
├── tests/                  # Test scripts
│   ├── test_stt_accuracy.py
│   ├── quick_test_stt.py
│   └── test_*.py
│
├── config/                 # Configuration files
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── Dockerfile_v2
│
├── docs/                   # Documentation
│   ├── README_API.md
│   ├── DEPLOY_GUIDE.md
│   └── *.md
│
├── scripts/                # Utility scripts
│   ├── compact_docker_final.ps1
│   └── deploy.sh
│
├── workflows/              # N8N workflows
│   └── n8n_workflow_*.json
│
└── outputs/                # Output files
    ├── *_results.json
    └── *.log

```

## 🚀 Quick Start

### 1. Cấu hình API Keys

```bash
cp .env.example .env
# Sửa file .env và điền API keys của bạn
```

### 2. Chạy với Docker

```bash
cd THWork
docker-compose -f config/docker-compose.yml up -d
```

### 3. Test API

```bash
python tests/test_stt_accuracy.py "VIDEO_URL" "GROQ_KEY"
```

### 4. Truy cập

- API: http://localhost:8080
- Health check: http://localhost:8080/health

## 📖 Documentation

Xem thêm trong thư mục `docs/`:
- [API Documentation](docs/README_API.md)
- [Deploy Guide](docs/DEPLOY_GUIDE.md)
- [N8N Workflow Guide](docs/n8n_workflow_guide.md)

## 🔧 Configuration

File config chính: `config/docker-compose.yml`

## 📝 License

MIT
