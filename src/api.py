from flask import Flask, request, jsonify
import yt_dlp
import os
import time

app = Flask(__name__)

@app.route('/extract', methods=['POST'])
def extract():
    url = request.json.get('url')
    
    # Thử nhiều config khác nhau
    configs = [
        {'extractor_args': {'youtube': {'player_client': ['android', 'web']}}},
        {'extractor_args': {'youtube': {'player_client': ['ios', 'web']}}},
        {},
    ]
    
    for i, extra_opts in enumerate(configs):
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                }],
                'outtmpl': '/tmp/%(id)s.%(ext)s',
                'writesubtitles': True,
                'writeautomaticsub': True,
                'subtitleslangs': ['vi', 'en'],
                'quiet': True,
                'no_warnings': True,
                **extra_opts
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                subs = info.get('subtitles') or info.get('automatic_captions')
                subtitle_text = None
                
                if subs:
                    for lang in ['vi', 'en']:
                        if lang in subs:
                            subtitle_text = subs[lang][0].get('url')
                            break
                
                audio_path = None
                if not subtitle_text:
                    ydl.download([url])
                    audio_path = f"/tmp/{info['id']}.mp3"
                
                return jsonify({
                    'success': True,
                    'title': info['title'],
                    'subtitle_url': subtitle_text,
                    'audio_path': audio_path,
                    'video_id': info['id'],
                    'method': f'config_{i}'
                })
        except Exception as e:
            if i < len(configs) - 1:
                time.sleep(1)
                continue
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
