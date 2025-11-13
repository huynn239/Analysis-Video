from flask import Flask, request, jsonify
import yt_dlp
import os
import subprocess
import requests

app = Flask(__name__)

@app.route('/extract', methods=['POST'])
def extract():
    url = request.json.get('url')
    
    try:
        video_id = url.split('v=')[1].split('&')[0]
        
        # Bước 1: Thử lấy subtitle
        subtitle_data = try_get_subtitle(url, video_id)
        
        if subtitle_data:
            # Tạo clean text từ subtitles
            clean_text = ' '.join([s['text'] for s in subtitle_data if s['text']])
            
            return jsonify({
                'success': True,
                'video_id': video_id,
                'has_subtitle': True,
                'raw_subtitles': subtitle_data,
                'clean_text': clean_text,
                'method': 'subtitle'
            })
        
        # Bước 2: Không có subtitle → download audio
        audio_path = download_audio(url, video_id)
        
        return jsonify({
            'success': True,
            'video_id': video_id,
            'has_subtitle': False,
            'audio_path': audio_path,
            'method': 'audio'
        })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def clean_text(text):
    """Làm sạch text"""
    import re
    text = text.replace('♪', '').replace('♫', '')
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    return text.strip()

def try_get_subtitle(url, video_id):
    """Thử lấy subtitle từ YouTube"""
    import json
    import re
    
    try:
        ydl_opts = {
            'skip_download': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['vi', 'en'],
            'quiet': True,
            'extractor_args': {'youtube': {'player_client': ['android']}}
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
                                
                                # Parse JSON3 format với timestamp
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
                                
                                # Parse VTT format với timestamp
                                if 'vtt' in sub_format.get('ext', ''):
                                    lines = response.text.split('\n')
                                    segments = []
                                    i = 0
                                    while i < len(lines):
                                        line = lines[i].strip()
                                        if '-->' in line:
                                            time_match = re.match(r'(\d{2}:\d{2}:\d{2}\.\d{3})\s*-->\s*\d{2}:\d{2}:\d{2}\.\d{3}', line)
                                            if time_match and i + 1 < len(lines):
                                                timestamp = time_match.group(1)[:5]
                                                raw_text = lines[i + 1].strip()
                                                raw_text = re.sub(r'<[^>]+>', '', raw_text)
                                                clean = clean_text(raw_text)
                                                if clean:
                                                    segments.append({
                                                        'time': timestamp,
                                                        'text': clean,
                                                        'raw_text': raw_text
                                                    })
                                                i += 2
                                            else:
                                                i += 1
                                        else:
                                            i += 1
                                    if segments:
                                        return segments
                            except:
                                continue
        
        return None
    except:
        return None

def download_audio(url, video_id):
    """Download audio từ video"""
    audio_path = f'/tmp/{video_id}.mp3'
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
        }],
        'outtmpl': audio_path.replace('.mp3', '.%(ext)s'),
        'quiet': True,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}}
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    
    return audio_path

@app.route('/speech-to-text', methods=['POST'])
def speech_to_text():
    """Chuyển audio thành text bằng Whisper API"""
    audio_path = request.json.get('audio_path')
    openai_key = request.json.get('openai_key')
    
    try:
        import openai
        openai.api_key = openai_key
        
        with open(audio_path, 'rb') as audio_file:
            transcript = openai.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
        
        # Làm sạch text
        raw_transcript = transcript.strip()
        cleaned = clean_text(raw_transcript)
        
        return jsonify({
            'success': True,
            'raw_text': raw_transcript,
            'clean_text': cleaned,
            'audio_path': audio_path
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
