import os
from dotenv import load_dotenv

load_dotenv()


def _clean_token(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip().strip('"\'')
    return value if value else None


TOKEN = _clean_token(os.getenv("DISCORD_TOKEN"))

# Tìm FFmpeg executable
def find_ffmpeg_executable() -> str | None:
    """Tìm FFmpeg executable, thử PATH trước, sau đó thử đường dẫn cụ thể."""
    import shutil
    from pathlib import Path
    
    # Thử tìm trong PATH
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return ffmpeg_path
    
    # Fallback: thử đường dẫn cụ thể thường gặp
    common_paths = [
        Path("D:/BotDiscord/ffmpeg-8.0.1-essentials_build/bin/ffmpeg.exe"),
        Path("C:/ffmpeg/bin/ffmpeg.exe"),
        Path("./ffmpeg/bin/ffmpeg.exe"),
    ]
    
    for path in common_paths:
        if path.exists():
            return str(path.resolve())
    
    return None

FFMPEG_EXECUTABLE = find_ffmpeg_executable()

# Options for FFmpeg to handle streaming effectively
FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -reconnect_at_eof 1",
    "options": "-vn -sn -dn"
}

# Options for yt-dlp
YDL_OPTIONS = {
    'format': 'bestaudio/best',
    'noplaylist': True,  # We handle playlist logic manually for better control
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0', # bind to ipv4 since ipv6 addresses cause issues sometimes
    'extract_flat': False, # Resolve URL when extracting
}
