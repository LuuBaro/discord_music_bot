"""
Script kiểm tra FFmpeg trong PATH.
Chạy: python test_ffmpeg.py
"""
import os
import shutil
from pathlib import Path

print("=" * 60)
print("KIỂM TRA FFMPEG TRONG PATH")
print("=" * 60)

# 1. Kiểm tra bằng shutil.which
ffmpeg_path = shutil.which("ffmpeg")
print(f"\n1. shutil.which('ffmpeg'): {ffmpeg_path or '❌ NOT FOUND'}")

# 2. Kiểm tra PATH environment variable
current_path = os.environ.get("PATH", "")
path_entries = current_path.split(os.pathsep)
print(f"\n2. Số lượng entries trong PATH: {len(path_entries)}")

# 3. Tìm các entry có chứa "ffmpeg"
ffmpeg_entries = [entry for entry in path_entries if "ffmpeg" in entry.lower()]
print(f"\n3. Các entry trong PATH chứa 'ffmpeg':")
if ffmpeg_entries:
    for entry in ffmpeg_entries:
        exists = Path(entry).exists()
        has_exe = Path(entry, "ffmpeg.exe").exists() if exists else False
        status = "✅" if has_exe else ("⚠️ (thư mục tồn tại nhưng không có ffmpeg.exe)" if exists else "❌ (thư mục không tồn tại)")
        print(f"   - {entry} {status}")
else:
    print("   ❌ Không tìm thấy entry nào chứa 'ffmpeg'")

# 4. Kiểm tra đường dẫn cụ thể từ hình ảnh
specific_path = Path("D:/BotDiscord/ffmpeg-8.0.1-essentials_build/bin")
print(f"\n4. Kiểm tra đường dẫn cụ thể:")
print(f"   {specific_path}")
print(f"   - Thư mục tồn tại: {'✅' if specific_path.exists() else '❌'}")
if specific_path.exists():
    ffmpeg_exe = specific_path / "ffmpeg.exe"
    print(f"   - ffmpeg.exe tồn tại: {'✅' if ffmpeg_exe.exists() else '❌'}")
    if ffmpeg_exe.exists():
        print(f"   - Đường dẫn đầy đủ: {ffmpeg_exe}")

# 5. Kiểm tra xem có trong PATH không
print(f"\n5. Đường dẫn cụ thể có trong PATH:")
in_path = str(specific_path) in path_entries or str(specific_path.resolve()) in path_entries
print(f"   {'✅ CÓ' if in_path else '❌ KHÔNG'}")

# 6. Kết luận
print("\n" + "=" * 60)
if ffmpeg_path:
    print("✅ FFMPEG ĐÃ ĐƯỢC TÌM THẤY!")
    print(f"   Đường dẫn: {ffmpeg_path}")
else:
    print("❌ FFMPEG KHÔNG TÌM THẤY!")
    print("\n💡 Giải pháp:")
    if ffmpeg_entries:
        print("   - PATH có chứa 'ffmpeg' nhưng executable không tìm thấy")
        print("   - Có thể cần RESTART VS CODE hoặc terminal")
    else:
        print("   - Chưa thêm FFmpeg vào PATH")
        print("   - Hoặc đã thêm nhưng chưa restart VS Code")
    print("\n   Thử:")
    print("   1. Đóng VS Code hoàn toàn")
    print("   2. Mở lại VS Code")
    print("   3. Mở terminal mới và chạy lại script này")
print("=" * 60)
