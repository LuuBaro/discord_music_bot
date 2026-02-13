
# Danh sách phát nhạc theo tên người
# Bạn có thể thêm hoặc sửa link YouTube tại đây

PLAYLISTS = {

    "all": [] # Will be populated automatically
}

# Tự động gộp tất cả bài hát vào playlist 'all'
all_songs = []
seen = set()

for key, songs in PLAYLISTS.items():
    if key != "all":
        for song in songs:
            if song not in seen:
                all_songs.append(song)
                seen.add(song)

PLAYLISTS["all"] = all_songs
