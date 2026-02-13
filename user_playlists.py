"""
Quản lý playlist theo từng user (Discord user ID).
Lưu vào file JSON để persist giữa các lần chạy bot.
"""
import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

PLAYLISTS_FILE = Path("user_playlists.json")


def _load_playlists() -> dict[int, list[str]]:
    """Load playlists từ file JSON. Trả về dict {user_id: [urls]}."""
    if not PLAYLISTS_FILE.exists():
        return {}
    try:
        with open(PLAYLISTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Đảm bảo user_id là int
            return {int(k): v for k, v in data.items()}
    except Exception as e:
        logger.exception("Lỗi đọc user_playlists.json: %s", e)
        return {}


def _save_playlists(playlists: dict[int, list[str]]) -> None:
    """Lưu playlists vào file JSON."""
    try:
        with open(PLAYLISTS_FILE, "w", encoding="utf-8") as f:
            json.dump(playlists, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.exception("Lỗi ghi user_playlists.json: %s", e)


def get_user_playlist(user_id: int) -> list[str]:
    """Lấy playlist của một user. Trả về list rỗng nếu chưa có."""
    playlists = _load_playlists()
    return playlists.get(user_id, [])


def add_to_user_playlist(user_id: int, url: str) -> bool:
    """
    Thêm một URL vào playlist của user.
    Trả về True nếu thêm thành công, False nếu URL đã tồn tại.
    """
    playlists = _load_playlists()
    if user_id not in playlists:
        playlists[user_id] = []
    if url in playlists[user_id]:
        return False  # Đã tồn tại
    playlists[user_id].append(url)
    _save_playlists(playlists)
    return True


def remove_from_user_playlist(user_id: int, url: str) -> bool:
    """Xóa một URL khỏi playlist của user. Trả về True nếu xóa được."""
    playlists = _load_playlists()
    if user_id not in playlists:
        return False
    if url not in playlists[user_id]:
        return False
    playlists[user_id].remove(url)
    if not playlists[user_id]:  # Nếu list rỗng thì xóa key
        del playlists[user_id]
    _save_playlists(playlists)
    return True


def clear_user_playlist(user_id: int) -> bool:
    """Xóa toàn bộ playlist của user. Trả về True nếu có playlist để xóa."""
    playlists = _load_playlists()
    if user_id not in playlists:
        return False
    del playlists[user_id]
    _save_playlists(playlists)
    return True


def get_all_user_playlists() -> dict[int, list[str]]:
    """Lấy tất cả playlists (để admin xem)."""
    return _load_playlists()
