from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp
import requests
import hashlib
import os

app = Flask(__name__)
CORS(app)

# Cache để lưu full text của video
video_cache = {}

@app.route('/generate-toc', methods=['POST'])
def generate_toc():
    """Bước 1: Tạo Table of Contents (mục lục) từ toàn bộ subtitle"""
    import os
    from groq import Groq
    import json
    import re
    
    text = request.json.get('text', '')
    title = request.json.get('title', '')
    video_id = request.json.get('video_id', '')
    groq_key = request.json.get('groq_key') or os.getenv('GROQ_KEY', '')
    
    if not text or not groq_key:
        return jsonify({'success': False, 'error': 'text and groq_key required'}), 400
    
    # Cache full text để dùng cho expand-section
    video_cache[video_id] = text
    
    try:
        client = Groq(api_key=groq_key)
        
        # Xử lý toàn bộ text (không giới hạn)
        prompt = f"""Tạo mục lục (Table of Contents) cho video. CHỈ tạo danh sách các phần, KHÔNG viết nội dung chi tiết.

Tiêu đề: {title}

Nội dung: {text[:100000]}

Yêu cầu:
1. Chia video thành 5-15 phần logic
2. Mỗi phần CHỈ có: id, title, summary (1 câu ngắn)
3. KHÔNG viết content, KHÔNG viết key_points
4. Ước tính start_time, end_time dựa vào vị trí trong text

JSON format:
{{
  "sections": [
    {{"id": 1, "title": "Mở đầu", "summary": "Giới thiệu chủ đề", "start_time": "00:00", "end_time": "03:20"}},
    {{"id": 2, "title": "Phần chính", "summary": "Nội dung chính", "start_time": "03:20", "end_time": "08:45"}}
  ],
  "total_sections": 10
}}

Chỉ JSON."""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=3000
        )
        
        content = response.choices[0].message.content.strip()
        content = re.sub(r'^```json\s*', '', content)
        content = re.sub(r'^```\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
        
        result = json.loads(content.strip())
        return jsonify({'success': True, 'toc': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/expand-section', methods=['POST'])
def expand_section():
    """Bước 2: Expand chi tiết 1 section khi user click"""
    import os
    from groq import Groq
    import json
    import re
    
    video_id = request.json.get('video_id', '')
    section_id = request.json.get('section_id', 0)
    title = request.json.get('title', '')
    section_title = request.json.get('section_title', '')
    groq_key = request.json.get('groq_key') or os.getenv('GROQ_KEY', '')
    
    if not video_id or not groq_key:
        return jsonify({'success': False, 'error': 'video_id and groq_key required'}), 400
    
    # Lấy full text từ cache
    full_text = video_cache.get(video_id, '')
    if not full_text:
        return jsonify({'success': False, 'error': 'Video not found in cache'}), 404
    
    try:
        client = Groq(api_key=groq_key)
        
        # Chia text thành chunks và lấy chunk tương ứng với section
        total_sections = request.json.get('total_sections', 10)
        chunk_size = len(full_text) // total_sections
        start_idx = (section_id - 1) * chunk_size
        end_idx = section_id * chunk_size if section_id < total_sections else len(full_text)
        section_text = full_text[start_idx:end_idx]
        
        prompt = f"""Viết chi tiết nội dung phần này của video. Giữ nguyên ngữ nghĩa.

Video: {title}
Phần: {section_title}

Nội dung gốc:
{section_text[:20000]}

Yêu cầu:
1. Thêm dấu câu đầy đủ
2. Sửa lỗi subtitle dựa ngữ cảnh
3. Bổ sung từ thiếu
4. Chia đoạn văn logic
5. GIỮ NGUYÊN ý chính

JSON:
{{
  "content": "Nội dung đầy đủ với dấu câu",
  "key_points": ["Điểm 1", "Điểm 2", ...]
}}

Chỉ JSON."""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=8000
        )
        
        content = response.choices[0].message.content.strip()
        content = re.sub(r'^```json\s*', '', content)
        content = re.sub(r'^```\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
        
        result = json.loads(content.strip())
        return jsonify({'success': True, 'section': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'cached_videos': len(video_cache)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081)
