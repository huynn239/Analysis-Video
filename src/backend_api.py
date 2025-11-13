from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

N8N_WEBHOOK_URL = 'https://n8n.cuvo.info/webhook-test/process-videos-v2'

@app.route('/api/process-video', methods=['POST'])
def process_video():
    try:
        data = request.json
        url = data.get('url')
        groq_key = data.get('groq_key', '')
        youtube_api_key = data.get('youtube_api_key', '')

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        # Forward to n8n webhook
        response = requests.post(N8N_WEBHOOK_URL, json={
            'videos': [{'url': url}],
            'groq_key': groq_key,
            'youtube_api_key': youtube_api_key
        }, timeout=300)

        # Return result to frontend
        return jsonify(response.json())

    except Exception as e:
        return jsonify({
            'error': 'Processing failed',
            'message': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000)
