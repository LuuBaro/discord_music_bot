"""
Discord Music Bot - Điểm vào chính.
Slash commands: /play, /skip, /stop, /queue, /leave, /all
"""
import logging
import os

import discord
from discord import app_commands
from dotenv import load_dotenv

from config import TOKEN
from music_player import get_audio_info, get_audio_info_batch, player
from playlists import PLAYLISTS
from user_playlists import (
    add_to_user_playlist,
    get_user_playlist,
    remove_from_user_playlist,
    clear_user_playlist,
)

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("bot")

# Bot với quyền mặc định (đủ cho slash commands và voice)
# Không cần message_content intent vì chỉ dùng slash commands
intents = discord.Intents.default()

bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)


def get_voice_channel(interaction: discord.Interaction) -> discord.VoiceChannel | None:
    """Lấy voice channel của user đang gọi lệnh. None nếu không ở trong voice."""
    if not interaction.user or not isinstance(interaction.user, discord.Member):
        return None
    return interaction.user.voice.channel if interaction.user.voice else None


async def require_voice(interaction: discord.Interaction) -> bool:
    """Trả về True nếu user đang ở trong voice, ngược lại trả lời lỗi và trả về False."""
    channel = get_voice_channel(interaction)
    if channel is None:
        await interaction.response.send_message(
            "Bạn cần vào một voice channel trước khi dùng lệnh này.",
            ephemeral=True,
        )
        return False
    return True


# --- /play ---
@tree.command(name="play", description="Phát nhạc từ link YouTube hoặc tìm kiếm theo từ khóa")
@app_commands.describe(query="Link YouTube hoặc từ khóa tìm kiếm")
async def play(interaction: discord.Interaction, query: str) -> None:
    if not await require_voice(interaction):
        return
    channel = get_voice_channel(interaction)
    if not channel or not interaction.guild:
        return

    await interaction.response.defer(thinking=True)

    info = get_audio_info(query.strip())
    if not info:
        await interaction.followup.send("Không tìm thấy video hoặc link không hợp lệ.")
        return

    requested_by = interaction.user.display_name or "User"
    try:
        msg, _ = await player.ensure_voice_and_play(
            interaction.guild.id,
            channel,
            bot,
            [info],
            requested_by,
        )
        await interaction.followup.send(msg)
    except discord.ClientException as e:
        if "ffmpeg" in str(e).lower() or "not found" in str(e).lower():
            await interaction.followup.send(
                "❌ **Lỗi: FFmpeg không tìm thấy!**\n\n"
                "Bot cần FFmpeg để phát nhạc. Vui lòng:\n"
                "1. Tải FFmpeg từ https://ffmpeg.org/download.html\n"
                "2. Giải nén và thêm thư mục `bin` vào biến môi trường PATH\n"
                "3. Khởi động lại terminal và chạy lại bot\n"
                "4. Kiểm tra: `ffmpeg -version` trong terminal"
            )
        else:
            await interaction.followup.send(f"❌ Lỗi phát nhạc: {str(e)}")


# --- /skip ---
@tree.command(name="skip", description="Chuyển sang bài tiếp theo")
async def skip(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        return
    if not await require_voice(interaction):
        return

    skipped = player.skip(interaction.guild.id)
    if skipped:
        await interaction.response.send_message("Đã chuyển bài.")
    else:
        await interaction.response.send_message("Không có bài nào đang phát để skip.")


# --- /stop ---
@tree.command(name="stop", description="Dừng phát và xóa toàn bộ queue")
async def stop(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        return
    if not await require_voice(interaction):
        return

    player.stop(interaction.guild.id)
    await interaction.response.send_message("Đã dừng và xóa queue.")


# --- /queue ---
@tree.command(name="queue", description="Xem danh sách đang phát")
async def queue_cmd(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        return

    now_playing, q = player.get_queue(interaction.guild.id)
    lines = []
    if now_playing:
        lines.append(f"**Đang phát:** {now_playing.get('title', 'Unknown')}")
    if q:
        for i, t in enumerate(q[:15], 1):
            lines.append(f"{i}. {t.get('title', 'Unknown')}")
        if len(q) > 15:
            lines.append(f"... và {len(q) - 15} bài khác")
    if not lines:
        lines.append("Queue trống.")
    await interaction.response.send_message("\n".join(lines) or "Queue trống.")


# --- /leave ---
@tree.command(name="leave", description="Bot rời khỏi voice channel")
async def leave(interaction: discord.Interaction) -> None:
    if not interaction.guild:
        return
    if not await require_voice(interaction):
        return

    player.leave(interaction.guild.id)
    await interaction.response.send_message("Đã rời voice channel.")


# --- /add ---
@tree.command(name="add", description="Thêm bài vào playlist của bạn và phát ngay")
@app_commands.describe(query="Link YouTube hoặc từ khóa tìm kiếm")
async def add(interaction: discord.Interaction, query: str) -> None:
    if not interaction.user:
        return
    if not await require_voice(interaction):
        return
    channel = get_voice_channel(interaction)
    if not channel or not interaction.guild:
        return

    await interaction.response.defer(thinking=True)

    # Lấy thông tin bài hát
    info = get_audio_info(query.strip())
    if not info:
        await interaction.followup.send("Không tìm thấy video hoặc link không hợp lệ.")
        return

    user_id = interaction.user.id
    url = query.strip()

    # Thêm vào playlist của user (nếu là URL)
    if url.startswith(("http://", "https://", "www.")):
        # Normalize URL: loại bỏ www. và chuẩn hóa
        normalized_url = url.replace("www.", "").split("&list=")[0].split("&start_radio=")[0]
        added = add_to_user_playlist(user_id, normalized_url)
        if not added:
            playlist_msg = " ✅ (đã có trong playlist của bạn)"
        else:
            playlist_msg = " ✅ (đã thêm vào playlist của bạn - dùng `/myplaylist` để phát)"
    else:
        playlist_msg = " ⚠️ (từ khóa tìm kiếm không được lưu vào playlist, chỉ phát ngay)"

    # Thêm vào queue và phát
    requested_by = interaction.user.display_name or "User"
    try:
        msg, _ = await player.ensure_voice_and_play(
            interaction.guild.id,
            channel,
            bot,
            [info],
            requested_by,
        )
        await interaction.followup.send(f"{msg}{playlist_msg}")
    except discord.ClientException as e:
        if "ffmpeg" in str(e).lower() or "not found" in str(e).lower():
            await interaction.followup.send(
                "❌ **Lỗi: FFmpeg không tìm thấy!**\n\n"
                "Bot cần FFmpeg để phát nhạc. Vui lòng:\n"
                "1. Tải FFmpeg từ https://ffmpeg.org/download.html\n"
                "2. Giải nén và thêm thư mục `bin` vào biến môi trường PATH\n"
                "3. Khởi động lại terminal và chạy lại bot\n"
                "4. Kiểm tra: `ffmpeg -version` trong terminal\n\n"
                f"✅ Bài đã được thêm vào playlist của bạn.{playlist_msg}"
            )
        else:
            await interaction.followup.send(f"❌ Lỗi phát nhạc: {str(e)}\n\n{playlist_msg}")


# --- /myplaylist hoặc /playlist ---
@tree.command(name="myplaylist", description="Phát playlist của bạn")
async def myplaylist(interaction: discord.Interaction) -> None:
    if not interaction.user:
        return
    if not await require_voice(interaction):
        return
    channel = get_voice_channel(interaction)
    if not channel or not interaction.guild:
        return

    user_id = interaction.user.id
    urls = get_user_playlist(user_id)

    if not urls:
        await interaction.response.send_message(
            "❌ Playlist của bạn đang trống.\n\n"
            "**Cách thêm bài:**\n"
            "`/add https://youtube.com/watch?v=...`\n\n"
            "**Lưu ý:** Chỉ link YouTube mới được lưu vào playlist.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(thinking=True)

    entries = get_audio_info_batch(urls)
    if not entries:
        await interaction.followup.send(
            "Không lấy được bài nào từ playlist của bạn (link lỗi hoặc không hợp lệ)."
        )
        return

    requested_by = interaction.user.display_name or "User"
    try:
        msg, count = await player.ensure_voice_and_play(
            interaction.guild.id,
            channel,
            bot,
            entries,
            requested_by,
        )
        await interaction.followup.send(
            f"Đã thêm **{count}** bài từ playlist của bạn vào queue. {msg}"
        )
    except discord.ClientException as e:
        if "ffmpeg" in str(e).lower() or "not found" in str(e).lower():
            await interaction.followup.send(
                "❌ **Lỗi: FFmpeg không tìm thấy!**\n\n"
                "Bot cần FFmpeg để phát nhạc. Vui lòng:\n"
                "1. Tải FFmpeg từ https://ffmpeg.org/download.html\n"
                "2. Giải nén và thêm thư mục `bin` vào biến môi trường PATH\n"
                "3. Khởi động lại terminal và chạy lại bot\n"
                "4. Kiểm tra: `ffmpeg -version` trong terminal"
            )
        else:
            await interaction.followup.send(f"❌ Lỗi phát nhạc: {str(e)}")


# --- /mylist (xem playlist của mình) - đổi từ /list để tránh conflict với Discord built-in ---
@tree.command(name="mylist", description="Xem danh sách bài trong playlist của bạn")
async def list_playlist(interaction: discord.Interaction) -> None:
    if not interaction.user:
        return

    user_id = interaction.user.id
    urls = get_user_playlist(user_id)

    if not urls:
        await interaction.response.send_message(
            "❌ Playlist của bạn đang trống.\n\n"
            "**Cách thêm bài:**\n"
            "`/add https://youtube.com/watch?v=...`\n\n"
            "**Lưu ý:** Chỉ link YouTube mới được lưu vào playlist. "
            "Từ khóa tìm kiếm chỉ phát ngay, không lưu.",
            ephemeral=True,
        )
        return

    # Lấy title của từng bài (có thể chậm nếu nhiều bài)
    lines = [f"**📋 Playlist của {interaction.user.display_name}:** ({len(urls)} bài)\n"]
    for i, url in enumerate(urls[:20], 1):
        lines.append(f"{i}. {url}")
    if len(urls) > 20:
        lines.append(f"\n... và {len(urls) - 20} bài khác")
    lines.append(f"\n💡 Dùng `/myplaylist` để phát tất cả bài này.")

    await interaction.response.send_message("\n".join(lines), ephemeral=True)


# --- /remove (xóa bài khỏi playlist) ---
@tree.command(name="remove", description="Xóa một bài khỏi playlist của bạn")
@app_commands.describe(url="Link YouTube cần xóa")
async def remove(interaction: discord.Interaction, url: str) -> None:
    if not interaction.user:
        return

    user_id = interaction.user.id
    url = url.strip()

    removed = remove_from_user_playlist(user_id, url)
    if removed:
        await interaction.response.send_message(
            f"Đã xóa bài khỏi playlist của bạn.", ephemeral=True
        )
    else:
        await interaction.response.send_message(
            "Không tìm thấy bài này trong playlist của bạn.", ephemeral=True
        )


# --- /playlist <tên> (phát playlist của người khác) ---
@tree.command(name="playlist", description="Phát playlist của một người (theo tên)")
@app_commands.describe(name="Tên người (username hoặc display name)")
async def playlist_by_name(interaction: discord.Interaction, name: str) -> None:
    if not interaction.guild or not interaction.user:
        return
    if not await require_voice(interaction):
        return
    channel = get_voice_channel(interaction)
    if not channel:
        return

    name_lower = name.lower().strip()

    # Tìm user theo tên trong guild
    target_user = None
    for member in interaction.guild.members:
        if (
            name_lower in member.display_name.lower()
            or name_lower in (member.name or "").lower()
            or name_lower in (member.global_name or "").lower()
        ):
            target_user = member
            break

    if not target_user:
        await interaction.response.send_message(
            f"Không tìm thấy người tên '{name}' trong server này.", ephemeral=True
        )
        return

    user_id = target_user.id
    urls = get_user_playlist(user_id)

    if not urls:
        await interaction.response.send_message(
            f"Playlist của {target_user.display_name} đang trống.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(thinking=True)

    entries = get_audio_info_batch(urls)
    if not entries:
        await interaction.followup.send(
            f"Không lấy được bài nào từ playlist của {target_user.display_name} (link lỗi hoặc không hợp lệ)."
        )
        return

    requested_by = interaction.user.display_name or "User"
    try:
        msg, count = await player.ensure_voice_and_play(
            interaction.guild.id,
            channel,
            bot,
            entries,
            requested_by,
        )
        await interaction.followup.send(
            f"Đã thêm **{count}** bài từ playlist của **{target_user.display_name}** vào queue. {msg}"
        )
    except discord.ClientException as e:
        if "ffmpeg" in str(e).lower() or "not found" in str(e).lower():
            await interaction.followup.send(
                "❌ **Lỗi: FFmpeg không tìm thấy!**\n\n"
                "Bot cần FFmpeg để phát nhạc. Vui lòng:\n"
                "1. Tải FFmpeg từ https://ffmpeg.org/download.html\n"
                "2. Giải nén và thêm thư mục `bin` vào biến môi trường PATH\n"
                "3. Khởi động lại terminal và chạy lại bot\n"
                "4. Kiểm tra: `ffmpeg -version` trong terminal"
            )
        else:
            await interaction.followup.send(f"❌ Lỗi phát nhạc: {str(e)}")


# --- Helper: phát playlist theo tên ---
async def play_playlist(interaction: discord.Interaction, name: str) -> None:
    if not await require_voice(interaction):
        return
    channel = get_voice_channel(interaction)
    if not channel or not interaction.guild:
        return

    urls = PLAYLISTS.get(name)
    if not urls:
        await interaction.response.send_message(f"Không tìm thấy playlist '{name}'.", ephemeral=True)
        return

    await interaction.response.defer(thinking=True)

    entries = get_audio_info_batch(urls)
    if not entries:
        await interaction.followup.send("Không lấy được bài nào từ playlist (link lỗi hoặc không hợp lệ).")
        return

    requested_by = interaction.user.display_name or "User"
    try:
        msg, count = await player.ensure_voice_and_play(
            interaction.guild.id,
            channel,
            bot,
            entries,
            requested_by,
        )
        await interaction.followup.send(f"Đã thêm **{count}** bài từ playlist **{name}** vào queue. {msg}")
    except discord.ClientException as e:
        if "ffmpeg" in str(e).lower() or "not found" in str(e).lower():
            await interaction.followup.send(
                "❌ **Lỗi: FFmpeg không tìm thấy!**\n\n"
                "Bot cần FFmpeg để phát nhạc. Vui lòng:\n"
                "1. Tải FFmpeg từ https://ffmpeg.org/download.html\n"
                "2. Giải nén và thêm thư mục `bin` vào biến môi trường PATH\n"
                "3. Khởi động lại terminal và chạy lại bot\n"
                "4. Kiểm tra: `ffmpeg -version` trong terminal"
            )
        else:
            await interaction.followup.send(f"❌ Lỗi phát nhạc: {str(e)}")


# --- /nolan, /liam, /all (và mọi key trong PLAYLISTS) ---
def make_playlist_command(name: str):
    async def cmd(interaction: discord.Interaction) -> None:
        await play_playlist(interaction, name)
    cmd.__name__ = name
    cmd.__doc__ = f"Phát playlist {name}"
    return cmd


# Đăng ký lệnh cho từng playlist
for playlist_name in PLAYLISTS:
    tree.add_command(
        app_commands.Command(
            name=playlist_name,
            description=f"Phát playlist {playlist_name}",
            callback=make_playlist_command(playlist_name),
        )
    )


def check_ffmpeg() -> tuple[bool, str]:
    """
    Kiểm tra FFmpeg có trong PATH hoặc đường dẫn cụ thể không.
    Trả về (found: bool, debug_info: str)
    """
    from config import FFMPEG_EXECUTABLE
    import shutil
    import os
    
    # Kiểm tra từ config (đã tìm cả PATH và fallback)
    if FFMPEG_EXECUTABLE:
        debug_info = f"✅ FFmpeg tìm thấy tại: {FFMPEG_EXECUTABLE}\n"
        return True, debug_info
    
    # Nếu không tìm thấy
    ffmpeg_path = shutil.which("ffmpeg")
    current_path = os.environ.get("PATH", "")
    path_entries = current_path.split(os.pathsep)
    
    debug_info = f"FFmpeg path: {ffmpeg_path or 'NOT FOUND'}\n"
    debug_info += f"PATH entries count: {len(path_entries)}\n"
    
    # Kiểm tra xem có đường dẫn FFmpeg trong PATH không
    ffmpeg_in_path = any("ffmpeg" in entry.lower() for entry in path_entries)
    debug_info += f"FFmpeg folder in PATH: {ffmpeg_in_path}\n"
    
    if ffmpeg_in_path and not ffmpeg_path:
        debug_info += "⚠️ PATH có chứa 'ffmpeg' nhưng không tìm thấy executable. "
        debug_info += "Có thể cần restart VS Code/terminal để load PATH mới.\n"
    
    return False, debug_info


@bot.event
async def on_ready() -> None:
    logger.info("Bot đã đăng nhập với tên: %s", bot.user)
    
    # Kiểm tra FFmpeg
    ffmpeg_found, debug_info = check_ffmpeg()
    if not ffmpeg_found:
        logger.warning(
            "⚠️ FFmpeg không tìm thấy trong PATH! Bot sẽ không thể phát nhạc.\n"
            f"Debug info:\n{debug_info}\n"
            "💡 Giải pháp:\n"
            "1. Đảm bảo đã thêm FFmpeg vào System PATH\n"
            "2. ĐÓNG VS CODE HOÀN TOÀN và mở lại (quan trọng!)\n"
            "3. Hoặc đóng terminal hiện tại và mở terminal mới\n"
            "4. Kiểm tra lại: `ffmpeg -version` trong terminal mới"
        )
    else:
        logger.info("✅ FFmpeg đã được tìm thấy.")
    
    try:
        synced = await tree.sync()
        logger.info("Đã đồng bộ %s slash command(s).", len(synced))
        # Log tất cả commands đã sync để debug
        command_names = [cmd.name for cmd in synced]
        logger.info("Danh sách commands: %s", ", ".join(command_names))
    except Exception as e:
        logger.exception("Đồng bộ slash commands lỗi: %s", e)


def main() -> None:
    raw = os.getenv("DISCORD_TOKEN") or TOKEN
    token = (raw or "").strip().strip('"\'') if raw else ""
    if not token or token.lower() in ("your_bot_token_here", "your_discord_bot_token_here"):
        logger.error(
            "Chưa cấu hình DISCORD_TOKEN trong file .env. "
            "Mở .env, đặt DISCORD_TOKEN=<token_lấy_từ_Discord_Developer_Portal>"
        )
        return
    try:
        bot.run(token)
    except discord.LoginFailure:
        logger.error(
            "Token không hợp lệ (401 Unauthorized). "
            "Kiểm tra: .env có đúng token chưa? Token có thể đã bị reset. "
            "Vào https://discord.com/developers/applications -> chọn app -> Bot -> Reset Token, copy token mới vào .env"
        )
        raise


if __name__ == "__main__":
    main()
