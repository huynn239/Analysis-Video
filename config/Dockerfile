FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir yt-dlp flask requests groq

WORKDIR /app
COPY api_v2.py api.py

EXPOSE 8080

CMD ["python", "api.py"]
