# Hướng dẫn lấy Avatar từ YouTube và TikTok

## 1. YouTube Data API v3

### Bước 1: Tạo API Key
1. Truy cập [Google Cloud Console](https://console.cloud.google.com/)
2. Tạo project mới hoặc chọn project có sẵn
3. Enable **YouTube Data API v3**
4. Tạo **API Key** trong Credentials
5. Copy API key

### Bước 2: Sử dụng
```python
import requests

data = {
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "youtube_api_key": "YOUR_YOUTUBE_API_KEY"
}

response = requests.post("http://localhost:8080/extract", json=data)
result = response.json()

print(result['metadata']['channel_avatar'])
# Output: https://yt3.ggpht.com/ytc/...
```

### Giới hạn
- **Free tier**: 10,000 requests/day
- **Cost**: $0 cho 10K requests đầu tiên

---

## 2. TikTok API

### Bước 1: Đăng ký Developer Account
1. Truy cập [TikTok for Developers](https://developers.tiktok.com/)
2. Đăng ký tài khoản developer
3. Tạo app mới
4. Request quyền truy cập **User Info**
5. Lấy **Access Token**

### Bước 2: Sử dụng
```python
import requests

data = {
    "url": "https://www.tiktok.com/@username/video/123456",
    "tiktok_api_key": "YOUR_TIKTOK_ACCESS_TOKEN"
}

response = requests.post("http://localhost:8080/extract", json=data)
result = response.json()

print(result['metadata']['channel_avatar'])
# Output: https://p16-sign-sg.tiktokcdn.com/...
```

### Giới hạn
- **Free tier**: Phụ thuộc vào app type
- **Yêu cầu**: App phải được TikTok approve

---

## 3. Sử dụng cả hai

```python
data = {
    "url": "https://www.youtube.com/watch?v=...",
    "groq_key": "YOUR_GROQ_KEY",
    "youtube_api_key": "YOUR_YOUTUBE_KEY",
    "tiktok_api_key": "YOUR_TIKTOK_KEY"
}

response = requests.post("http://localhost:8080/extract", json=data)
```

---

## 4. Không dùng API (Placeholder)

Nếu không có API key, `channel_avatar` sẽ trả về empty string `""`.

Frontend có thể hiển thị:
- First letter của channel name
- Default avatar icon
- Gradient background với initials

```javascript
// Frontend example
const avatar = metadata.channel_avatar || generatePlaceholder(metadata.channel);

function generatePlaceholder(channelName) {
  const initial = channelName.charAt(0).toUpperCase();
  return `https://ui-avatars.com/api/?name=${initial}&size=128`;
}
```

---

## 5. So sánh

| Platform | API Required | Free Tier | Approval | Difficulty |
|----------|-------------|-----------|----------|------------|
| YouTube  | ✅ Yes      | 10K/day   | ❌ No    | ⭐ Easy    |
| TikTok   | ✅ Yes      | Limited   | ✅ Yes   | ⭐⭐⭐ Hard |

**Khuyến nghị**: Chỉ dùng YouTube API, TikTok để trống hoặc dùng placeholder.
