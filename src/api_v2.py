from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp
import requests
import hashlib
import os
import sys

app = Flask(__name__)
CORS(app)

# Force flush output for real-time logging
sys.stdout.flush()
sys.stderr.flush()

@app.route('/src/<path:filename>')
def serve_static(filename):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return send_from_directory(base_dir, filename)

@app.route('/extract', methods=['POST'])
def extract():
    import os
    url = request.json.get('url')
    groq_key = request.json.get('groq_key') or os.getenv('GROQ_KEY', '')
    youtube_api_key = request.json.get('youtube_api_key') or os.getenv('YOUTUBE_API_KEY', '')
    force_stt = request.json.get('force_stt', False)  # Option để force STT
    
    if not url:
        return jsonify({'success': False, 'error': 'URL is required'}), 400
    
    try:
        # Extract metadata and info
        metadata, info = extract_metadata(url)
        video_id = metadata['video_id']
        
        # Thử lấy subtitle (trừ khi force_stt=True)
        subtitle_data = None if force_stt else try_get_subtitle_from_info(info)
        
        if subtitle_data:
            clean_text = ' '.join([s['text'] for s in subtitle_data if s['text']])
            
            # Detect language
            lang = detect_language(clean_text)
            
            # LLM Analysis (chỉ phân tích 4000 chars đầu)
            analysis = None
            if groq_key and clean_text:
                llm_result = analyze_with_llm(clean_text[:4000], metadata.get('title', ''), groq_key)
                if llm_result['success']:
                    analysis = llm_result['analysis']
            
            return jsonify({
                'success': True,
                'video_id': video_id,
                'has_subtitle': True,
                'raw_subtitles': subtitle_data,
                'clean_text': clean_text,
                'subtitle_language': lang,
                'method': 'subtitle',
                'metadata': metadata,
                'analysis': analysis
            })
        
        # Không có subtitle → Download audio → STT
        audio_path = download_audio(url, video_id)
        
        if groq_key:
            # Gọi Groq STT
            stt_result = groq_speech_to_text(audio_path, groq_key)
            if stt_result['success']:
                clean_text = stt_result['clean_text']
                
                # LLM Analysis
                analysis = None
                if clean_text:
                    llm_result = analyze_with_llm(clean_text, metadata.get('title', ''), groq_key)
                    if llm_result['success']:
                        analysis = llm_result['analysis']
                
                return jsonify({
                    'success': True,
                    'video_id': video_id,
                    'has_subtitle': False,
                    'raw_text': stt_result['raw_text'],
                    'clean_text': clean_text,
                    'method': 'speech_to_text',
                    'metadata': metadata,
                    'analysis': analysis
                })
        
        # Không có Groq key → Trả về audio_path
        return jsonify({
            'success': True,
            'video_id': video_id,
            'has_subtitle': False,
            'audio_path': audio_path,
            'method': 'audio',
            'metadata': metadata
        })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def extract_metadata(url):
    try:
        ydl_opts = {'skip_download': True, 'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if 'youtube.com' in url or 'youtu.be' in url:
                video_id = info.get('id', '')
            else:
                video_id = hashlib.md5(url.encode()).hexdigest()[:12]
            
            channel_id = info.get('channel_id', '')
            
            # Lấy avatar và description nếu có API key
            import os
            youtube_api_key = request.json.get('youtube_api_key') or os.getenv('YOUTUBE_API_KEY', '') if request else ''
            tiktok_api_key = request.json.get('tiktok_api_key') or os.getenv('TIKTOK_API_KEY', '') if request else ''
            
            channel_avatar = ''
            channel_description = ''
            
            if 'youtube' in url and youtube_api_key and channel_id:
                yt_info = get_youtube_channel_info(channel_id, youtube_api_key)
                channel_avatar = yt_info['avatar']
                channel_description = yt_info['description']
            elif 'tiktok' in url and tiktok_api_key:
                username = info.get('uploader', '')
                if username:
                    channel_avatar = get_tiktok_avatar(username, tiktok_api_key)
            
            metadata = {
                'video_id': video_id,
                'title': info.get('title', ''),
                'description': info.get('description', ''),
                'duration': info.get('duration', 0),
                'view_count': info.get('view_count', 0),
                'like_count': info.get('like_count', 0),
                'comment_count': info.get('comment_count', 0),
                'uploader': info.get('uploader', ''),
                'uploader_id': info.get('uploader_id', ''),
                'uploader_url': info.get('uploader_url', ''),
                'channel': info.get('channel', ''),
                'channel_id': channel_id,
                'channel_url': info.get('channel_url', ''),
                'channel_avatar': channel_avatar,
                'channel_description': channel_description,
                'channel_follower_count': info.get('channel_follower_count', 0),
                'upload_date': info.get('upload_date', ''),
                'thumbnail': info.get('thumbnail', '')
            }
            return metadata, info
    except:
        vid = hashlib.md5(url.encode()).hexdigest()[:12]
        return {'video_id': vid}, None

def try_get_subtitle_from_info(info):
    if not info:
        return None
    
    import json
    try:
        # Ưu tiên: subtitle tiếng Việt > auto-caption tiếng Việt > subtitle tiếng Anh
        subtitles = info.get('subtitles', {})
        auto_captions = info.get('automatic_captions', {})
        
        # Thử subtitle tiếng Việt trước
        if 'vi' in subtitles:
            subs = subtitles
            lang = 'vi'
        # Thử auto-caption tiếng Việt (YouTube tự động dịch)
        elif 'vi' in auto_captions:
            subs = auto_captions
            lang = 'vi'
        # Thử subtitle tiếng Anh
        elif 'en' in subtitles:
            subs = subtitles
            lang = 'en'
        # Cuối cùng mới dùng auto-caption tiếng Anh
        elif 'en' in auto_captions:
            subs = auto_captions
            lang = 'en'
        else:
            return None
        
        for lang in [lang]:  # Chỉ lấy ngôn ngữ đã chọn
            if lang in subs:
                for sub_format in subs[lang]:
                    sub_url = sub_format.get('url')
                    if not sub_url:
                        continue
                    
                    try:
                        response = requests.get(sub_url, timeout=10)
                        if response.status_code != 200:
                            continue
                        
                        if 'json3' in sub_format.get('ext', ''):
                            try:
                                data = json.loads(response.text)
                                if 'events' in data:
                                    segments = []
                                    for event in data['events']:
                                        if 'segs' in event and 'tStartMs' in event:
                                            timestamp_ms = event['tStartMs']
                                            timestamp = f"{timestamp_ms // 60000:02d}:{(timestamp_ms % 60000) // 1000:02d}"
                                            text_parts = []
                                            for seg in event['segs']:
                                                if 'utf8' in seg:
                                                    text_parts.append(seg['utf8'])
                                            raw_text = ' '.join(text_parts).replace('\n', ' ').strip()
                                            clean = clean_text(raw_text)
                                            if clean:
                                                segments.append({
                                                    'time': timestamp,
                                                    'text': clean,
                                                    'raw_text': raw_text
                                                })
                                    if segments:
                                        return segments
                            except:
                                pass
                    except:
                        continue
        return None
    except:
        return None

def get_youtube_channel_info(channel_id, api_key):
    try:
        url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet&id={channel_id}&key={api_key}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'items' in data and len(data['items']) > 0:
                snippet = data['items'][0]['snippet']
                thumbnails = snippet.get('thumbnails', {})
                
                avatar = ''
                for quality in ['high', 'medium', 'default']:
                    if quality in thumbnails:
                        avatar = thumbnails[quality]['url']
                        break
                
                return {
                    'avatar': avatar,
                    'description': snippet.get('description', '')
                }
    except:
        pass
    return {'avatar': '', 'description': ''}

def get_tiktok_avatar(username, api_key):
    try:
        # TikTok API endpoint (cần đăng ký tại https://developers.tiktok.com/)
        url = f"https://open.tiktokapis.com/v2/user/info/?fields=avatar_url"
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'data' in data and 'user' in data['data']:
                return data['data']['user'].get('avatar_url', '')
    except:
        pass
    return ''

def clean_text(text):
    import re
    text = text.replace('♪', '').replace('♫', '')
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    return text.strip()

def try_get_subtitle(url, video_id):
    import json
    import re
    
    try:
        ydl_opts = {
            'skip_download': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['vi', 'en'],
            'quiet': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            subs = info.get('subtitles') or info.get('automatic_captions')
            
            if subs:
                for lang in ['vi', 'en']:
                    if lang in subs:
                        for sub_format in subs[lang]:
                            sub_url = sub_format.get('url')
                            if not sub_url:
                                continue
                            
                            try:
                                response = requests.get(sub_url, timeout=10)
                                if response.status_code != 200:
                                    continue
                                
                                if 'json3' in sub_format.get('ext', ''):
                                    try:
                                        data = json.loads(response.text)
                                        if 'events' in data:
                                            segments = []
                                            for event in data['events']:
                                                if 'segs' in event and 'tStartMs' in event:
                                                    timestamp_ms = event['tStartMs']
                                                    timestamp = f"{timestamp_ms // 60000:02d}:{(timestamp_ms % 60000) // 1000:02d}"
                                                    text_parts = []
                                                    for seg in event['segs']:
                                                        if 'utf8' in seg:
                                                            text_parts.append(seg['utf8'])
                                                    raw_text = ' '.join(text_parts).replace('\n', ' ').strip()
                                                    clean = clean_text(raw_text)
                                                    if clean:
                                                        segments.append({
                                                            'time': timestamp,
                                                            'text': clean,
                                                            'raw_text': raw_text
                                                        })
                                            if segments:
                                                return segments
                                    except:
                                        pass
                            except:
                                continue
        return None
    except:
        return None

def download_audio(url, video_id):
    audio_path = f'/tmp/{video_id}.mp3'
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
        'outtmpl': audio_path.replace('.mp3', '.%(ext)s'),
        'quiet': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return audio_path

def detect_language(text):
    """Detect if text is Vietnamese or English"""
    vietnamese_chars = 'àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ'
    sample = text[:500].lower()
    viet_count = sum(1 for c in sample if c in vietnamese_chars)
    return 'vi' if viet_count > 10 else 'en'

def translate_to_vietnamese(text, groq_key):
    """Translate English text to Vietnamese in chunks"""
    try:
        from groq import Groq
        client = Groq(api_key=groq_key)
        
        # Chia nhỏ text thành chunks 4000 ký tự
        chunk_size = 4000
        chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        
        translated_chunks = []
        for chunk in chunks[:10]:  # Giới hạn 10 chunks (~40k chars)
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": f"Dịch sang tiếng Việt tự nhiên, không giải thích:\n\n{chunk}"}],
                temperature=0.3,
                max_tokens=3000
            )
            translated_chunks.append(response.choices[0].message.content.strip())
        
        return ' '.join(translated_chunks)
    except:
        return text

def analyze_with_llm(text, title, groq_key):
    try:
        from groq import Groq
        import json
        import re
        
        client = Groq(api_key=groq_key)
        
        # Detect language and translate if needed
        lang = detect_language(text)
        analysis_text = text
        if lang == 'en':
            analysis_text = translate_to_vietnamese(text, groq_key)
        
        prompt = f"""Phân tích video sau đây:

Tiêu đề: {title}

Nội dung: {analysis_text[:4000]}

Hãy phân tích và trả về JSON với format:
{{
  "summary": "Tóm tắt ngắn gọn nội dung video (2-3 câu)",
  "main_points": ["Điểm chính 1", "Điểm chính 2", "Điểm chính 3"],
  "topics": ["Chủ đề 1", "Chủ đề 2"],
  "keywords": ["từ khóa 1", "từ khóa 2", "từ khóa 3"],
  "sentiment": "positive/negative/neutral",
  "category": "Thể loại video (giáo dục, giải trí, tin tức, ...)",
  "language": "{lang}"
}}

Chỉ trả về JSON, không thêm text khác."""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1000
        )
        
        content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        content = re.sub(r'^```json\s*', '', content)
        content = re.sub(r'^```\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
        content = content.strip()
        
        analysis = json.loads(content)
        return {'success': True, 'analysis': analysis, 'translated': lang == 'en'}
    except Exception as e:
        print(f"LLM Analysis Error: {e}")
        return {'success': False, 'error': str(e)}

def groq_speech_to_text(audio_path, groq_key):
    try:
        from groq import Groq
        client = Groq(api_key=groq_key)
        
        with open(audio_path, 'rb') as file:
            transcription = client.audio.transcriptions.create(
                file=file,
                model="whisper-large-v3",
                response_format="text"
            )
        
        raw_text = transcription.strip()
        cleaned = clean_text(raw_text)
        
        return {
            'success': True,
            'raw_text': raw_text,
            'clean_text': cleaned
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}

def analyze_comment_timestamps(video_id, youtube_api_key):
    """Phân tích comments để tìm timestamps được mention nhiều"""
    if not youtube_api_key:
        return []
    
    try:
        import re
        from collections import Counter
        
        url = f"https://www.googleapis.com/youtube/v3/commentThreads"
        params = {
            'part': 'snippet',
            'videoId': video_id,
            'maxResults': 100,
            'order': 'relevance',
            'key': youtube_api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code != 200:
            return []
        
        data = response.json()
        timestamps = []
        
        for item in data.get('items', []):
            comment = item['snippet']['topLevelComment']['snippet']['textDisplay']
            
            # Tìm timestamps trong comment (vd: 2:30, 1:23:45)
            matches = re.findall(r'(\d{1,2}):(\d{2})(?::(\d{2}))?', comment)
            for match in matches:
                hours = int(match[2]) if match[2] else 0
                minutes = int(match[0])
                seconds = int(match[1])
                
                total_seconds = hours * 3600 + minutes * 60 + seconds
                timestamps.append(total_seconds)
        
        # Count mentions
        counter = Counter(timestamps)
        
        return [{'time': ts, 'mentions': count, 'score': min(count, 10)} 
                for ts, count in counter.most_common(10)]
    except:
        return []

@app.route('/restructure', methods=['POST'])
def restructure_content():
    import os
    text = request.json.get('text', '')
    title = request.json.get('title', '')
    mode = request.json.get('mode', 'toc')  # 'toc' hoặc 'expand'
    section_id = request.json.get('section_id', 0)  # Cho mode='expand'
    groq_key = request.json.get('groq_key') or os.getenv('GROQ_KEY', '')
    
    print(f"[DEBUG] Mode: {mode}, Section ID: {section_id}, Text length: {len(text)}", flush=True)
    
    if not text or not groq_key:
        return jsonify({'success': False, 'error': 'text required and GROQ_KEY must be set'}), 400
    
    try:
        from groq import Groq
        import json
        import re
        
        client = Groq(api_key=groq_key)
        
        if mode == 'toc':
            # Giảm text xuống 15000 chars (~3750 tokens) để tránh vượt limit
            prompt = f"""Tạo mục lục (TOC) cho video. CHỈ tạo danh sách các phần với tiêu đề và tóm tắt ngắn.

Tiêu đề: {title}
Nội dung: {text[:15000]}

Trả về JSON:
{{
  "overview": "Tóm tắt tổng quan toàn bộ video (3-4 câu, bao quát nội dung chính)",
  "sections": [
    {{"id": 0, "title": "Tiêu đề phần", "summary": "Tóm tắt 1-2 câu", "start_time": "00:00"}}
  ]
}}

Chỉ trả JSON."""
            max_tokens = 2000
        else:  # mode == 'expand'
            # Chia text thành chunks và lấy chunk tương ứng với section_id
            total_sections = 10  # Mặc định 10 phần
            chunk_size = len(text) // total_sections
            if chunk_size == 0:
                chunk_size = len(text)
            start = section_id * chunk_size
            end = min(start + chunk_size, len(text))
            chunk = text[start:end]
            print(f"[DEBUG] Chunk: start={start}, end={end}, chunk_len={len(chunk)}", flush=True)
            
            if not chunk or len(chunk) < 10:
                return jsonify({'success': True, 'restructured': {'content': 'Không có nội dung', 'key_points': []}})
            
            # Giảm chunk xuống 4000 chars (~1000 tokens)
            prompt = f"""Sửa và cải thiện nội dung sau:

{chunk[:4000]}

Yêu cầu:
1. Thêm dấu câu đúng vị trí
2. Sửa lỗi subtitle
3. Chia đoạn văn logic
4. GIỮ NGUYÊN ý chính
5. Tạo tóm tắt giá trị cốt lõi thành 1 đoạn văn liền mạch (2-3 câu), KHÔNG thêm prefix

Trả về JSON:
{{"content": "Nội dung đã sửa", "summary": "Đoạn văn tóm tắt giá trị cốt lõi (KHÔNG có prefix 'Tóm tắt' hay 'Giá trị cốt lõi')" }}

Chỉ trả JSON."""
            max_tokens = 8000
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Model nhỏ hơn, tiết kiệm tokens
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=max_tokens
        )
        
        content = response.choices[0].message.content.strip()
        print(f"[DEBUG] Raw LLM response length: {len(content)}", flush=True)
        
        content = re.sub(r'^```json\s*', '', content)
        content = re.sub(r'^```\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
        content = content.strip()
        
        # Nếu không phải JSON hợp lệ, trả về fallback
        if not content or content[0] != '{':
            print(f"[ERROR] Invalid JSON format, returning fallback", flush=True)
            if mode == 'toc':
                return jsonify({'success': True, 'restructured': {'sections': [{'id': 0, 'title': 'Nội dung video', 'summary': 'Xem nội dung đầy đủ bên dưới', 'start_time': '00:00'}]}})
            else:
                return jsonify({'success': True, 'restructured': {'content': text[:1000], 'key_points': []}})
        
        # Parse JSON với strict=False để cho phép control characters
        try:
            result = json.loads(content, strict=False)
        except json.JSONDecodeError as e:
            print(f"[ERROR] JSON parse failed: {e}, using fallback", flush=True)
            if mode == 'toc':
                return jsonify({'success': True, 'restructured': {'sections': [{'id': 0, 'title': 'Nội dung video', 'summary': 'Xem nội dung đầy đủ bên dưới', 'start_time': '00:00'}]}})
            else:
                return jsonify({'success': True, 'restructured': {'content': text[:1000], 'key_points': []}})
        print(f"[DEBUG] Result keys: {list(result.keys())}", flush=True)
        return jsonify({'success': True, 'restructured': result})
    except Exception as e:
        print(f"[ERROR] {str(e)}", flush=True)
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        
        # Xử lý rate limit error
        error_msg = str(e)
        if 'rate_limit' in error_msg.lower() or '429' in error_msg:
            return jsonify({'success': False, 'error': 'Groq API rate limit exceeded. Vui lòng đợi 1 giờ hoặc upgrade tier.'}), 429
        
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/generate-clips', methods=['POST'])
def generate_clips():
    import os
    import subprocess
    import json
    
    url = request.json.get('url')
    groq_key = request.json.get('groq_key') or os.getenv('GROQ_KEY', '')
    
    if not url or not groq_key:
        return jsonify({'success': False, 'error': 'url and GROQ_KEY required'}), 400
    
    try:
        # 1. Get transcript with timestamps
        metadata, info = extract_metadata(url)
        video_id = metadata['video_id']
        subtitle_data = try_get_subtitle_from_info(info)
        
        if not subtitle_data:
            return jsonify({'success': False, 'error': 'No subtitles available'}), 400
        
        # 2. Detect golden moments with AI
        from groq import Groq
        client = Groq(api_key=groq_key)
        
        # Analyze comment timestamps (most mentioned moments)
        comment_moments = analyze_comment_timestamps(video_id, os.getenv('YOUTUBE_API_KEY', ''))
        
        # Format transcript for AI (giảm xuống 150 để tiết kiệm tokens)
        transcript_text = "\n".join([f"[{s['time']}] {s['text']}" for s in subtitle_data[:150]])
        
        # Add comment insights to prompt
        comment_hints = ""
        if comment_moments:
            comment_hints = "\n\nĐoạn được mention nhiều trong comments:\n" + "\n".join(
                [f"- {m['time']}s ({m['mentions']} mentions)" for m in comment_moments[:5]]
            )
        
        prompt = f"""Tìm 5 đoạn VIRAL nhất từ video để cắt thành Reels/Shorts.

Tiêu đề: {metadata['title']}
Transcript: {transcript_text}{comment_hints}

Tiêu chí:
- Hook mạnh (câu hỏi, số liệu, câu chuyện)
- Độ dài: 15-90 giây (TÙY NỘI DUNG - nếu đoạn hay thì cắt đủ, đừng cắt ngang câu)
- Nội dung HOÀN CHỈNH: có setup → climax → ending tự nhiên
- TRÁNH intro/outro (30s đầu và 30s cuối video)
- Ưu tiên đoạn có nhiều mentions trong comments
- Kết thúc tại điểm TỰ NHIÊN (hết câu, hết ý, có pause)

Quy tắc quan trọng:
- Nếu moment hay nhưng dài (60-90s) thì GIỮ NGUYÊN, đừng cắt ngắn
- Nếu moment ngắn (15-30s) nhưng đủ ý thì OK
- KHÔNG cắt ngang giữa câu hoặc giữa ý
- Nếu đoạn cần context từ intro để hiểu → đánh dấu needs_intro=true
- Nếu đoạn độc lập, tự giải thích được → needs_intro=false

Trả về JSON:
{{
  "intro_segment": {{"start": 0, "end": 25, "text": "Phần intro giới thiệu"}},
  "moments": [
    {{"start": 120, "end": 185, "text": "Nội dung đầy đủ", "hook": "Câu mở đầu", "score": 9.5, "needs_intro": false, "reason": "Tại sao chọn"}}
  ]
}}

Chỉ JSON."""
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=3000
        )
        
        import re
        content = response.choices[0].message.content.strip()
        print(f"[DEBUG] LLM response: {content[:500]}", flush=True)
        
        content = re.sub(r'^```json\s*', '', content)
        content = re.sub(r'^```\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
        
        if not content or content[0] != '{':
            print(f"[ERROR] Invalid JSON from LLM, using fallback", flush=True)
            intro_segment = {'start': 0, 'end': 20, 'text': 'Intro'}
            moments = [
                {'start': 10, 'end': 40, 'text': 'Clip 1', 'hook': 'Intro', 'score': 8.0, 'needs_intro': False},
                {'start': 60, 'end': 90, 'text': 'Clip 2', 'hook': 'Main point', 'score': 7.5, 'needs_intro': False}
            ]
        else:
            try:
                # Try to extract JSON even if response is incomplete
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                if json_start != -1 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    result = json.loads(json_str, strict=False)
                else:
                    result = json.loads(content.strip(), strict=False)
                intro_segment = result.get('intro_segment', {'start': 0, 'end': 20, 'text': 'Intro'})
                moments = result.get('moments', [])[:5]
            except json.JSONDecodeError as e:
                print(f"[ERROR] JSON parse error: {e}, using fallback", flush=True)
                intro_segment = {'start': 0, 'end': 20, 'text': 'Intro'}
                moments = [
                    {'start': 10, 'end': 40, 'text': 'Clip 1', 'hook': 'Intro', 'score': 8.0, 'needs_intro': False},
                    {'start': 60, 'end': 90, 'text': 'Clip 2', 'hook': 'Main point', 'score': 7.5, 'needs_intro': False}
                ]
        
        # 3. Download video
        video_path = f'/tmp/{video_id}.mp4'
        
        # Xóa file cũ nếu tồn tại để tránh lỗi resume
        if os.path.exists(video_path):
            os.remove(video_path)
        
        ydl_opts = {
            'format': 'best[height<=480]/best[height<=720]/best',
            'outtmpl': video_path,
            'quiet': False,
            'no_warnings': False,
            'http_chunk_size': 10485760,
            'retries': 10,
            'fragment_retries': 10,
            'concurrent_fragment_downloads': 1
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # 4. Cut clips with smart intro + overlap
        clips = []
        for i, moment in enumerate(moments):
            clip_path = f'/tmp/{video_id}_clip_{i+1}.mp4'
            
            # Add 5s overlap from previous content for smooth transition
            overlap = 5
            actual_start = max(0, moment['start'] - overlap)
            
            # If needs intro, prepend intro segment
            needs_intro = moment.get('needs_intro', False)
            if needs_intro and intro_segment:
                # Create temp files
                intro_path = f'/tmp/{video_id}_intro.mp4'
                main_path = f'/tmp/{video_id}_main_{i+1}.mp4'
                
                # Cut intro
                subprocess.run([
                    'ffmpeg', '-i', video_path,
                    '-ss', str(intro_segment['start']),
                    '-t', str(intro_segment['end'] - intro_segment['start']),
                    '-c:v', 'libx264', '-c:a', 'aac',
                    '-y', intro_path
                ], check=True, capture_output=True)
                
                # Cut main content
                duration = moment['end'] - actual_start
                subprocess.run([
                    'ffmpeg', '-i', video_path,
                    '-ss', str(actual_start),
                    '-t', str(duration),
                    '-c:v', 'libx264', '-c:a', 'aac',
                    '-y', main_path
                ], check=True, capture_output=True)
                
                # Concat intro + main
                concat_file = f'/tmp/{video_id}_concat_{i+1}.txt'
                with open(concat_file, 'w') as f:
                    f.write(f"file '{intro_path}'\n")
                    f.write(f"file '{main_path}'\n")
                
                subprocess.run([
                    'ffmpeg', '-f', 'concat', '-safe', '0',
                    '-i', concat_file,
                    '-c', 'copy', '-y', clip_path
                ], check=True, capture_output=True)
                
                total_duration = (intro_segment['end'] - intro_segment['start']) + duration
            else:
                # No intro needed, just cut with overlap
                duration = moment['end'] - actual_start
                subprocess.run([
                    'ffmpeg', '-i', video_path,
                    '-ss', str(actual_start),
                    '-t', str(duration),
                    '-c:v', 'libx264', '-c:a', 'aac',
                    '-y', clip_path
                ], check=True, capture_output=True)
                total_duration = duration
            
            clips.append({
                'clip_id': i+1,
                'path': clip_path,
                'start': actual_start,
                'end': moment['end'],
                'duration': total_duration,
                'text': moment['text'],
                'hook': moment.get('hook', ''),
                'score': moment.get('score', 0),
                'has_intro': needs_intro
            })
        
        return jsonify({
            'success': True,
            'video_id': video_id,
            'clips': clips,
            'total_clips': len(clips)
        })
        
    except Exception as e:
        print(f"[ERROR] generate-clips: {str(e)}", flush=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/download-clip/<video_id>/<int:clip_id>', methods=['GET'])
def download_clip(video_id, clip_id):
    """Download clip file"""
    import os
    from flask import send_file
    
    clip_path = f'/tmp/{video_id}_clip_{clip_id}.mp4'
    
    if os.path.exists(clip_path):
        return send_file(
            clip_path,
            as_attachment=True,
            download_name=f'{video_id}_clip_{clip_id}.mp4',
            mimetype='video/mp4'
        )
    else:
        return jsonify({'error': 'Clip not found'}), 404

@app.route('/config', methods=['GET'])
def get_config():
    import os
    return jsonify({
        'has_groq_key': bool(os.getenv('GROQ_KEY')),
        'has_youtube_key': bool(os.getenv('YOUTUBE_API_KEY'))
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.DEBUG)
    app.run(host='0.0.0.0', port=8080, debug=True)
