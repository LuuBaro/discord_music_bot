# Discord Music Bot

Bot Discord phát nhạc trong voice channel từ YouTube: link, tìm kiếm từ khóa, playlist cấu hình sẵn theo tên người.

## Tính năng

- **Phát từ link YouTube** hoặc **tìm kiếm theo từ khóa**
- **Playlist theo người:** `/nolan`, `/liam`, `/all` (cấu hình trong `playlists.py`)
- **Lệnh:** `/play`, `/skip`, `/stop`, `/queue`, `/leave`
- Queue theo từng server (guild), tự phát bài tiếp theo khi bài hiện tại kết thúc

## Yêu cầu

- **Python 3.10+** (khuyến nghị 3.11)
- **FFmpeg** (phải cài và có trong PATH)
- **Discord Bot Token** (tạo tại [Discord Developer Portal](https://discord.com/developers/applications))

**Lưu ý:** Nên dùng **virtual environment (venv)** để tránh ảnh hưởng Python global. Project này hướng dẫn chạy bằng venv.

## Cài đặt

### 1. Cài Python

- Tải và cài [Python](https://www.python.org/downloads/) (chọn **"Add Python to PATH"**).
- Kiểm tra: `py --version` hoặc `python --version`.

### 2. Cài FFmpeg

- **Windows:** Tải [FFmpeg](https://ffmpeg.org/download.html) (build Windows), giải nén và thêm thư mục `bin` vào biến môi trường **PATH**.
- **macOS:** `brew install ffmpeg`
- **Linux:** `sudo apt install ffmpeg` (Ubuntu/Debian) hoặc tương đương.

Kiểm tra: `ffmpeg -version`.

### 3. Tạo venv và cài dependency (bắt buộc nếu dùng Python global)

Mở terminal trong thư mục **discord_music_bot**, chạy lần lượt:

**Windows (CMD hoặc PowerShell):**

```cmd
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Windows (PowerShell - nếu bị chặn execution policy):**

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Sau khi kích hoạt venv, đầu dòng sẽ có `(venv)` — lúc đó mọi lệnh `pip`/`python` chỉ dùng trong venv, không đụng Python global.

**Windows — cách nhanh:** Double-click `setup_venv.bat` (một lần để tạo venv + cài package), sau đó dùng `run.bat` để chạy bot.

### 4. Cấu hình Bot Discord

1. Vào [Discord Developer Portal](https://discord.com/developers/applications) → **New Application** → đặt tên.
2. Vào **Bot** → **Add Bot**.
3. **Reset Token** và copy token (chỉ hiện một lần).
4. Bật **Privileged Gateway Intents** (nếu cần):
   - **SERVER MEMBERS INTENT** (tùy chọn)
   - **MESSAGE CONTENT INTENT** (nên bật nếu dùng thêm lệnh text)
5. **OAuth2** → **URL Generator**:
   - Scopes: `bot`, `applications.commands`
   - Bot Permissions: **Connect**, **Speak**, **Use Application Commands** (và **View Channels** nếu chưa có).
6. Mở URL tạo ra, chọn server và mời bot vào.

### 5. File .env

Tạo file `.env` trong thư mục project (hoặc copy từ `.env.example`):

```env
DISCORD_TOKEN=your_bot_token_here
```

Thay `your_bot_token_here` bằng token đã copy.

## Chạy bot

**Luôn kích hoạt venv trước khi chạy:**

**Windows:**

```cmd
venv\Scripts\activate
python bot.py
```

**macOS / Linux:**

```bash
source venv/bin/activate
python bot.py
```

Khi chạy thành công sẽ thấy log kiểu: `Bot đã đăng nhập với tên: ...` và `Đã đồng bộ N slash command(s).`

**Windows:** Có thể double-click `run.bat` — script tự kích hoạt venv rồi chạy `python bot.py`.

## Cấu hình playlist

Chỉnh file **`playlists.py`**:

```python
PLAYLISTS = {
    "nolan": [
        "https://www.youtube.com/watch?v=...",
        "https://www.youtube.com/watch?v=...",
    ],
    "liam": [
        "https://www.youtube.com/watch?v=...",
    ],
    "all": []  # Tự gộp từ các list trên (không cần sửa)
}
```

- Thêm key mới (ví dụ `"minh"`) → bot sẽ có lệnh `/minh` tương ứng.
- `all` được tự động gộp từ các playlist khác (trừ key `"all"`).

## Lệnh (Slash commands)

### Lệnh cơ bản

| Lệnh | Mô tả |
|------|--------|
| `/play <link hoặc từ khóa>` | Phát một bài (link YouTube hoặc tìm kiếm) |
| `/skip` | Chuyển sang bài tiếp theo |
| `/stop` | Dừng và xóa toàn bộ queue |
| `/queue` | Xem danh sách đang phát / queue |
| `/leave` | Bot rời voice channel |

### Playlist cố định (cấu hình trong `playlists.py`)

| Lệnh | Mô tả |
|------|--------|
| `/nolan` | Phát playlist Nolan (ví dụ) |
| `/liam` | Phát playlist Liam (ví dụ) |
| `/all` | Phát tất cả playlist đã cấu hình |

### Playlist cá nhân (mỗi người có playlist riêng)

| Lệnh | Mô tả |
|------|--------|
| `/add <link hoặc từ khóa>` | Thêm bài vào playlist của bạn và phát ngay |
| `/myplaylist` | Phát playlist của bạn |
| `/mylist` | Xem danh sách bài trong playlist của bạn |
| `/playlist <tên>` | Phát playlist của người khác (ví dụ: `/playlist pyo`) |
| `/remove <url>` | Xóa một bài khỏi playlist của bạn |

**Ví dụ sử dụng playlist cá nhân:**
- Bạn tên "pyo" muốn tạo playlist: dùng `/add <link>` nhiều lần để thêm bài vào playlist của bạn
- Xem playlist của bạn: `/mylist`
- Phát playlist của bạn: `/myplaylist`
- Người khác muốn phát playlist của bạn: `/playlist pyo` (tìm theo tên)

**Lưu ý:** 
- Người gọi lệnh phải đang ở trong một voice channel; bot sẽ tự join vào channel đó (hoặc move nếu đang ở channel khác).
- Playlist cá nhân được lưu trong file `user_playlists.json` (tự động tạo).

## Deploy local

- Chạy trên máy cá nhân: làm theo các bước cài đặt trên, sau đó `python bot.py`.
- Chạy nền (Linux/macOS): dùng `nohup python bot.py &` hoặc `screen`/`tmux`, hoặc tạo service (systemd) tùy nhu cầu.

## Cấu trúc project

```
discord_music_bot/
├── venv/                # Virtual environment (tạo bằng py -m venv venv)
├── bot.py              # Điểm vào, slash commands
├── music_player.py     # Queue theo guild, yt-dlp, FFmpeg
├── playlists.py        # Cấu hình PLAYLISTS cố định
├── user_playlists.py   # Quản lý playlist theo user (lưu JSON)
├── config.py           # TOKEN, FFMPEG_OPTIONS, YDL_OPTIONS
├── requirements.txt
├── .env                # Token (không commit)
├── .env.example        # Mẫu .env
├── user_playlists.json # Playlist cá nhân (tự động tạo, không commit)
├── .gitignore
└── README.md
```

## Xử lý lỗi thường gặp

- **"Không tìm thấy video / link không hợp lệ"**: Kiểm tra link YouTube hoặc thử từ khóa khác; một số video có giới hạn vùng/embed.
- **Bot không vào được voice**: Kiểm tra quyền **Connect** và **Speak** của bot trong server/kênh.
- **Không thấy lệnh slash**: Đợi vài phút sau khi chạy bot; đảm bảo đã mời bot với scope `applications.commands`.
- **Lỗi FFmpeg**: Đảm bảo FFmpeg đã cài và nằm trong PATH (`ffmpeg -version`).
