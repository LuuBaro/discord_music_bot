# Hướng dẫn Debug - Bot không phát được nhạc

## Vấn đề: Bot báo "Đang phát" nhưng không nghe được tiếng

### Bước 1: Kiểm tra log trong terminal

Khi bạn dùng `/play` hoặc `/add`, xem log trong terminal có:

**✅ Nếu thấy:**
```
🎵 Bắt đầu phát: [tên bài]
✅ FFmpeg source đã tạo thành công
✅ Đã gọi voice_client.play() - bot đang phát nhạc
```

→ Bot đang cố phát nhạc, nhưng có thể có vấn đề với audio output.

**❌ Nếu thấy:**
```
❌ Lỗi phát nhạc trong FFmpeg: [lỗi]
❌ Lỗi khi gọi voice_client.play(): [lỗi]
```

→ Có lỗi trong quá trình phát, cần xem chi tiết lỗi.

---

### Bước 2: Kiểm tra trong Discord

1. **Bot có trong voice channel không?**
   - Xem bên trái Discord → Voice channel → Có "Yuemei bot" không?
   - Nếu không có → Bot chưa join, thử `/play` lại

2. **Bot có đang "nói" không?**
   - Khi bot phát nhạc, avatar bot sẽ có **vòng xanh** quanh (giống khi bạn nói)
   - Nếu không có vòng xanh → Bot không thực sự phát audio

3. **Kiểm tra volume:**
   - Chuột phải vào bot trong voice channel → **User Volume**
   - Đảm bảo **không phải 0%**
   - Thử kéo lên 100%

4. **Kiểm tra bạn có bị deafen không:**
   - Xem icon tai nghe của bạn → Nếu có gạch chéo → Bạn đang deafen
   - Click vào icon để unmute

---

### Bước 3: Test với bài đơn giản

Thử với bài này (bài test phổ biến):

```
/play https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

Nếu bài này cũng không nghe được → Vấn đề không phải ở video cụ thể.

---

### Bước 4: Kiểm tra FFmpeg

Chạy trong terminal:

```bash
ffmpeg -version
```

Nếu không thấy → FFmpeg chưa cài đúng.

---

### Bước 5: Kiểm tra queue

Dùng lệnh:

```
/queue
```

Xem có bài nào trong queue không. Nếu có nhưng không phát → Có thể bot đang stuck.

Thử:
```
/skip
```

Để chuyển bài và xem có phát được không.

---

## Các lỗi thường gặp

### 1. "This video is not available"
- Video bị chặn hoặc không còn tồn tại
- **Giải pháp:** Thử link khác

### 2. Bot join voice nhưng không phát
- Có thể URL stream không hợp lệ
- **Giải pháp:** Restart bot và thử lại

### 3. Bot không join voice
- Bot không có quyền **Connect** và **Speak**
- **Giải pháp:** Kiểm tra quyền bot trong server settings

### 4. Nghe được tiếng nhưng bị gián đoạn
- Có thể do mạng hoặc stream URL hết hạn
- **Giải pháp:** Bot sẽ tự reconnect, hoặc `/skip` sang bài khác

---

## Gửi log để debug

Nếu vẫn không được, copy log từ terminal (từ khi bạn chạy `/play` đến khi bot báo "Đang phát") và gửi lại.

Log cần có:
- Dòng có `🎵 Bắt đầu phát`
- Dòng có `✅` hoặc `❌`
- Bất kỳ dòng nào có `ERROR` hoặc `Exception`
