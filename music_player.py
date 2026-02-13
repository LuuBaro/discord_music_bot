"""
Quản lý queue và phát nhạc theo từng guild (server).
Sử dụng yt-dlp để lấy stream, FFmpeg để phát.
"""
import asyncio
import logging
from typing import Optional

import discord
import yt_dlp
from discord import FFmpegOpusAudio

from config import FFMPEG_OPTIONS, FFMPEG_EXECUTABLE, YDL_OPTIONS

logger = logging.getLogger(__name__)


def get_audio_info(url_or_query: str) -> Optional[dict]:
    """
    Lấy thông tin và URL stream từ link YouTube hoặc từ khóa tìm kiếm.
    Trả về dict với 'title', 'url' (stream URL) hoặc None nếu lỗi.
    """
    opts = {**YDL_OPTIONS}
    # Nếu không phải URL thì coi là từ khóa tìm kiếm
    if not url_or_query.strip().startswith(("http://", "https://", "www.")):
        url_or_query = f"ytsearch1:{url_or_query}"

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url_or_query, download=False)
            if info is None:
                return None
            # Nếu là danh sách (tìm kiếm), lấy entry đầu
            if "entries" in info and info["entries"]:
                entry = info["entries"][0]
            else:
                entry = info
            if not entry:
                return None
            # Lấy URL stream audio từ entry hoặc từ formats
            # Ưu tiên: audio-only format > best format > first available
            format_url = None
            formats = entry.get("formats") or []
            
            # Tìm audio-only format (không có video)
            for f in formats:
                if f.get("vcodec") == "none" and f.get("acodec") != "none" and f.get("url"):
                    format_url = f["url"]
                    logger.debug("Tìm thấy audio-only format: %s", f.get("format_id"))
                    break
            
            # Nếu không có audio-only, thử tìm bestaudio
            if not format_url:
                for f in formats:
                    if f.get("format_id") == "bestaudio" or ("audio" in f.get("format", "").lower() and f.get("url")):
                        format_url = f["url"]
                        logger.debug("Tìm thấy bestaudio format: %s", f.get("format_id"))
                        break
            
            # Fallback: dùng URL từ entry hoặc format đầu tiên
            if not format_url:
                format_url = entry.get("url")
                if not format_url and formats:
                    # Chọn format có bitrate cao nhất
                    formats_with_url = [f for f in formats if f.get("url")]
                    if formats_with_url:
                        format_url = max(formats_with_url, key=lambda x: x.get("abr", 0) or 0).get("url")
            
            if not format_url:
                logger.error("Không tìm thấy stream URL cho video: %s", entry.get("title"))
                return None
            
            logger.debug("Stream URL: %s", format_url[:100] if format_url else "None")
            return {
                "title": entry.get("title") or "Unknown",
                "url": format_url,
                "duration": entry.get("duration"),
            }
    except Exception as e:
        logger.exception("yt-dlp error: %s", e)
        return None


def get_audio_info_batch(urls: list[str]) -> list[dict]:
    """Lấy thông tin nhiều URL (cho playlist). Bỏ qua bài lỗi."""
    results = []
    for url in urls:
        info = get_audio_info(url)
        if info:
            results.append(info)
    return results


class GuildMusicState:
    """Trạng thái phát nhạc của một guild."""

    def __init__(self):
        self.queue: list[dict] = []  # [{title, url, requested_by}, ...]
        self.now_playing: Optional[dict] = None
        self.voice_client: Optional[discord.VoiceClient] = None
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        self.lock = asyncio.Lock()

    def clear(self):
        self.queue.clear()
        self.now_playing = None


class MusicPlayer:
    """Quản lý phát nhạc theo từng guild."""

    def __init__(self):
        self._guilds: dict[int, GuildMusicState] = {}

    def _get_state(self, guild_id: int) -> GuildMusicState:
        if guild_id not in self._guilds:
            self._guilds[guild_id] = GuildMusicState()
        return self._guilds[guild_id]

    def add_to_queue(
        self, guild_id: int, entries: list[dict], requested_by: str
    ) -> int:
        """
        Thêm các bài vào queue. Mỗi entry là {title, url, duration?}.
        Trả về số bài đã thêm.
        """
        state = self._get_state(guild_id)
        added = 0
        for e in entries:
            state.queue.append({
                **e,
                "requested_by": requested_by,
            })
            added += 1
        return added

    def get_queue(self, guild_id: int) -> tuple[Optional[dict], list[dict]]:
        """Trả về (now_playing, queue)."""
        state = self._get_state(guild_id)
        return state.now_playing, list(state.queue)

    def skip(self, guild_id: int) -> bool:
        """Dừng bài hiện tại để chuyển sang bài tiếp (nếu có). Trả về True nếu đã skip."""
        state = self._get_state(guild_id)
        if state.voice_client and state.voice_client.is_playing():
            state.voice_client.stop()
            return True
        return False

    def stop(self, guild_id: int) -> bool:
        """Dừng và xóa toàn bộ queue. Trả về True nếu đã dừng."""
        state = self._get_state(guild_id)
        state.clear()
        if state.voice_client:
            if state.voice_client.is_playing():
                state.voice_client.stop()
            return True
        return True

    def leave(self, guild_id: int) -> bool:
        """Ngắt kết nối voice và xóa state."""
        state = self._get_state(guild_id)
        state.clear()
        if state.voice_client:
            asyncio.create_task(state.voice_client.disconnect(force=True))
            state.voice_client = None
        if guild_id in self._guilds:
            del self._guilds[guild_id]
        return True

    async def play_next(self, guild_id: int):
        """Phát bài tiếp theo trong queue (gọi nội bộ sau khi bài kết thúc hoặc skip)."""
        state = self._get_state(guild_id)
        async with state.lock:
            if not state.queue:
                state.now_playing = None
                logger.info("⏸️ Queue rỗng - bot ở lại voice và chờ bài mới.")
                return
            next_track = state.queue.pop(0)
            state.now_playing = next_track
            if not state.voice_client or not state.voice_client.is_connected():
                return
            try:
                # Sử dụng FFmpeg executable từ config nếu có, nếu không thì dùng mặc định
                ffmpeg_kwargs = {**FFMPEG_OPTIONS}
                if FFMPEG_EXECUTABLE:
                    ffmpeg_kwargs['executable'] = FFMPEG_EXECUTABLE
                
                logger.info("🎵 Bắt đầu phát: %s", next_track.get("title"))
                logger.debug("URL stream: %s", next_track.get("url")[:100] if next_track.get("url") else "None")
                
                source = FFmpegOpusAudio(
                    next_track["url"],
                    **ffmpeg_kwargs,
                )
)
                logger.info("✅ FFmpeg source đã tạo thành công")
            except discord.ClientException as e:
                logger.error("❌ Lỗi tạo FFmpeg source: %s", e)
                if "ffmpeg" in str(e).lower() or "not found" in str(e).lower():
                    logger.error("FFmpeg không tìm thấy! Vui lòng cài FFmpeg và thêm vào PATH.")
                    raise
                raise
            except Exception as e:
                logger.exception("❌ Lỗi không mong đợi khi tạo source: %s", e)
                raise
            
            loop = state.loop or (state.voice_client.client.loop if state.voice_client else None)
            if loop:

                def _after(err):
                    if err:
                        logger.error("❌ Lỗi phát nhạc trong FFmpeg: %s", err)
                        logger.error("Track bị lỗi: %s", next_track.get("title"))
                    else:
                        logger.info("✅ Bài đã phát xong: %s", next_track.get("title"))
                    asyncio.run_coroutine_threadsafe(self.play_next(guild_id), loop)

                try:
                    state.voice_client.play(source, after=_after)
                    logger.info("✅ Đã gọi voice_client.play() - bot đang phát nhạc")
                except Exception as e:
                    logger.exception("❌ Lỗi khi gọi voice_client.play(): %s", e)
                    raise

    async def ensure_voice_and_play(
        self,
        guild_id: int,
        voice_channel: discord.VoiceChannel,
        bot: discord.Client,
        entries: list[dict],
        requested_by: str,
    ) -> tuple[str, int]:
        """
        Đảm bảo bot ở trong voice, thêm entries vào queue và bắt đầu phát nếu đang idle.
        Trả về (message, count_added).
        """
        state = self._get_state(guild_id)
        count = self.add_to_queue(guild_id, entries, requested_by)

        # Kết nối voice nếu chưa
        if state.voice_client is None or not state.voice_client.is_connected():
            logger.info("🔌 Đang kết nối vào voice channel: %s", voice_channel.name)
            state.voice_client = await voice_channel.connect(self_deaf=True)
            state.loop = bot.loop
            logger.info("✅ Đã kết nối vào voice channel thành công")
        elif state.voice_client.channel != voice_channel:
            await state.voice_client.move_to(voice_channel)
        if state.loop is None:
            state.loop = bot.loop

        # Nếu đang không phát gì thì bắt đầu phát
        if not state.voice_client.is_playing() and not state.voice_client.is_paused():
            await self.play_next(guild_id)

        if state.now_playing and state.now_playing.get("title") == entries[0].get("title"):
            msg = f"Đang phát: **{entries[0]['title']}**"
        else:
            msg = f"Đã thêm **{count}** bài vào queue."
        return msg, count

    def set_voice_client(self, guild_id: int, vc: Optional[discord.VoiceClient]):
        """Gán voice client (sau khi connect)."""
        state = self._get_state(guild_id)
        state.voice_client = vc


# Singleton
player = MusicPlayer()
