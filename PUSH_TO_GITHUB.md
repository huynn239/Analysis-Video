# Hướng dẫn đẩy code lên GitHub

## Bước 1: Tạo repository trên GitHub

1. Truy cập: https://github.com/new
2. Điền thông tin:
   - Repository name: `youtube-video-extractor-api`
   - Description: `API để trích xuất subtitle, metadata và phân tích video từ YouTube/TikTok`
   - Public hoặc Private (tùy chọn)
   - **KHÔNG** chọn "Initialize this repository with a README"
3. Click "Create repository"

## Bước 2: Push code lên GitHub

```bash
# Thêm remote
git remote add origin https://github.com/<YOUR_USERNAME>/youtube-video-extractor-api.git

# Push code
git push -u origin main
```

## Bước 3: Xác nhận

Truy cập: https://github.com/<YOUR_USERNAME>/youtube-video-extractor-api

✅ Done! Code đã được đẩy lên GitHub!

## Lưu ý

- Thay `<YOUR_USERNAME>` bằng username GitHub của bạn
- Nếu gặp lỗi authentication, cần tạo Personal Access Token:
  - Settings → Developer settings → Personal access tokens → Generate new token
  - Chọn scope: `repo`
  - Dùng token thay cho password khi push
