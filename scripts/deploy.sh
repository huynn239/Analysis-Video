#!/bin/bash

# Script deploy lên server
SERVER_USER="your_user"
SERVER_IP="your_server_ip"
DEPLOY_PATH="/opt/ytdlp-api"

echo "=== Deploying yt-dlp API to server ==="

# 1. Copy files
echo "1. Copying files to server..."
scp api.py Dockerfile docker-compose.yml ${SERVER_USER}@${SERVER_IP}:${DEPLOY_PATH}/

# 2. SSH và deploy
echo "2. Building and starting container..."
ssh ${SERVER_USER}@${SERVER_IP} << 'EOF'
cd /opt/ytdlp-api
docker-compose down
docker-compose build
docker-compose up -d
echo "Waiting for API to start..."
sleep 5
docker-compose logs --tail=20
EOF

# 3. Test API
echo "3. Testing API..."
curl -X POST http://${SERVER_IP}:8080/extract \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'

echo ""
echo "=== Deploy completed ==="
