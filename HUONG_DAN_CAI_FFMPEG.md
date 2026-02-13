# Hướng dẫn cài FFmpeg cho Windows

Bot cần FFmpeg để phát nhạc. Nếu bạn thấy lỗi "ffmpeg was not found", làm theo các bước sau:

## Cách 1: Tải và cài thủ công (Khuyến nghị)

### Bước 1: Tải FFmpeg
1. Vào https://www.gyan.dev/ffmpeg/builds/ (hoặc https://ffmpeg.org/download.html)
2. Tải file **ffmpeg-release-essentials.zip** (Windows builds)
3. Giải nén vào thư mục nào đó, ví dụ: `C:\ffmpeg`

### Bước 2: Thêm vào PATH
1. Mở **System Properties**:
   - Nhấn `Win + R`
   - Gõ `sysdm.cpl` và Enter
   - Hoặc: Settings → System → About → Advanced system settings

2. Vào tab **Advanced** → Click **Environment Variables**

3. Trong **System variables**, tìm biến **Path** → Click **Edit**

4. Click **New** → Thêm đường dẫn đến thư mục `bin` của FFmpeg:
   ```
   C:\ffmpeg\bin
   ```
   (Thay `C:\ffmpeg` bằng đường dẫn bạn đã giải nén)

5. Click **OK** để lưu

6. **Khởi động lại terminal/PowerShell** (quan trọng!)

### Bước 3: Kiểm tra
Mở terminal mới và chạy:
```cmd
ffmpeg -version
```

Nếu thấy thông tin version → ✅ Đã cài thành công!

---

## Cách 2: Dùng Chocolatey (Nếu đã cài Chocolatey)

```powershell
choco install ffmpeg
```

Sau đó khởi động lại terminal.

---

## Cách 3: Dùng winget (Windows 10/11)

```cmd
winget install ffmpeg
```

Sau đó khởi động lại terminal.

---

## Sau khi cài xong

1. **Đóng tất cả terminal/PowerShell đang mở**
2. Mở terminal mới
3. Chạy lại bot: `python bot.py`
4. Bot sẽ tự động kiểm tra FFmpeg khi khởi động

---

## Kiểm tra nhanh

Trong terminal, chạy:
```cmd
ffmpeg -version
```

Nếu thấy output → FFmpeg đã sẵn sàng!
Nếu thấy "not recognized" → Chưa cài hoặc chưa thêm vào PATH.
