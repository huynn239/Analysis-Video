import yt_dlp
import json

url = "https://www.tiktok.com/@tinhgia727/video/7570011701463043349"

ydl_opts = {'skip_download': True, 'quiet': True}
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(url, download=False)
    
    # Tìm tất cả fields liên quan đến follower/subscriber
    follower_fields = {k: v for k, v in info.items() if 'follow' in k.lower() or 'subscrib' in k.lower() or 'fan' in k.lower()}
    
    print("Follower/Subscriber fields:")
    print(json.dumps(follower_fields, indent=2, ensure_ascii=False))
    
    print("\n\nUploader fields:")
    uploader_fields = {k: v for k, v in info.items() if 'upload' in k.lower() or 'channel' in k.lower() or 'creator' in k.lower()}
    print(json.dumps(uploader_fields, indent=2, ensure_ascii=False))
    
    print("\n\nThumbnail/Avatar fields:")
    thumb_fields = {k: v for k, v in info.items() if 'thumb' in k.lower() or 'avatar' in k.lower() or 'image' in k.lower()}
    print(json.dumps(thumb_fields, indent=2, ensure_ascii=False))
