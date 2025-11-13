@echo off
echo Starting frontend server on http://localhost:8000
echo Open browser and go to: http://localhost:8000/test_frontend.html
echo Press Ctrl+C to stop
cd /d "%~dp0src"
python -m http.server 8000
