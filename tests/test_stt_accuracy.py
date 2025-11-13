import requests
from difflib import SequenceMatcher
import sys
import io

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def compare_subtitle_vs_stt(video_url, groq_key):
    """So sánh subtitle với STT để test độ chính xác"""
    
    print(f"\n{'='*60}")
    print(f"Testing: {video_url}")
    print(f"{'='*60}\n")
    
    # 1. Lấy subtitle
    print("1. Fetching subtitle...")
    sub_response = requests.post('http://localhost:8080/extract', json={
        'url': video_url,
        'groq_key': groq_key,
        'force_stt': False
    })
    
    if sub_response.status_code != 200:
        print(f"❌ Error: {sub_response.status_code}")
        return
    
    sub_data = sub_response.json()
    if not sub_data['success']:
        print(f"❌ Error: {sub_data.get('error')}")
        return
    
    if not sub_data.get('has_subtitle'):
        print("❌ Video không có subtitle, không thể so sánh!")
        return
    
    # Lấy raw subtitle (chưa dịch)
    raw_subtitle = ' '.join([s['text'] for s in sub_data.get('raw_subtitles', []) if s.get('text')])
    subtitle_text = sub_data.get('clean_text', '')  # Đã dịch nếu là tiếng Anh
    
    # Detect language
    is_english = detect_language(raw_subtitle) == 'en'
    
    print(f"✓ Subtitle: {len(subtitle_text)} chars")
    if is_english:
        print(f"  (Đã dịch từ tiếng Anh sang tiếng Việt)")
    
    # 2. Force STT
    print("\n2. Forcing STT...")
    stt_response = requests.post('http://localhost:8080/extract', json={
        'url': video_url,
        'groq_key': groq_key,
        'force_stt': True
    })
    
    if stt_response.status_code != 200:
        print(f"❌ Error: {stt_response.status_code}")
        return
    
    stt_data = stt_response.json()
    if not stt_data['success']:
        print(f"❌ Error: {stt_data.get('error')}")
        return
    
    stt_text = stt_data.get('clean_text', '')
    print(f"✓ STT: {len(stt_text)} chars")
    
    # 3. So sánh
    print(f"\n{'='*60}")
    print("COMPARISON RESULT")
    print(f"{'='*60}\n")
    
    similarity = SequenceMatcher(None, subtitle_text.lower(), stt_text.lower()).ratio()
    
    if is_english:
        print(f"Original English subtitle:")
        print("-" * 60)
        print(raw_subtitle[:500] + "..." if len(raw_subtitle) > 500 else raw_subtitle)
        print("\n")
    
    print(f"Subtitle text (Vietnamese):")
    print("-" * 60)
    print(subtitle_text)
    print()
    
    print(f"STT text (Vietnamese):")
    print("-" * 60)
    print(stt_text)
    print()
    
    print(f"Similarity: {similarity*100:.2f}%")
    
    if similarity > 0.9:
        print("✓ Excellent match!")
    elif similarity > 0.7:
        print("⚠️  Good match with some differences")
    else:
        print("❌ Poor match, STT may have issues")
    
    # Xuất ra file
    output_file = f"comparison_{video_url.split('=')[-1]}.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"VIDEO: {video_url}\n")
        f.write("="*80 + "\n\n")
        
        if is_english:
            f.write("ORIGINAL ENGLISH SUBTITLE:\n")
            f.write("-"*80 + "\n")
            f.write(raw_subtitle + "\n\n")
        
        f.write("SUBTITLE TEXT (Vietnamese):\n")
        f.write("-"*80 + "\n")
        f.write(subtitle_text + "\n\n")
        
        f.write("STT TEXT (Vietnamese):\n")
        f.write("-"*80 + "\n")
        f.write(stt_text + "\n\n")
        
        f.write(f"SIMILARITY: {similarity*100:.2f}%\n")
    
    print(f"\n✓ Đã xuất kết quả ra file: {output_file}")

def detect_language(text):
    """Detect if text is Vietnamese or English"""
    vietnamese_chars = 'àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ'
    sample = text[:500].lower()
    viet_count = sum(1 for c in sample if c in vietnamese_chars)
    return 'vi' if viet_count > 10 else 'en'

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python test_stt_accuracy.py <video_url> <groq_key>")
        print("\nVideo phải CÓ subtitle để so sánh!")
        sys.exit(1)
    
    video_url = sys.argv[1]
    groq_key = sys.argv[2]
    
    compare_subtitle_vs_stt(video_url, groq_key)
