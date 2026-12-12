from fastapi.testclient import TestClient

from app.main import app


def test_wechat_login_avatar_and_playlists():
    with TestClient(app) as client:
        # 1. WeChat Login
        login_res = client.post(
            "/api/v1/auth/wechat-login",
            json={"code": "dev-test-code", "nickname": "阿勇科学练"},
        )
        assert login_res.status_code == 200
        ldata = login_res.json()
        assert ldata["token"].startswith("wx_")
        assert ldata["user"]["nickname"] == "阿勇科学练"

        # 2. Avatar Upload (multipart)
        fake_png = b"\x89PNG\r\n\x1a\n" + b"0" * 64
        up_res = client.post(
            "/api/v1/profile/avatar",
            files={"file": ("my_avatar.png", fake_png, "image/png")},
        )
        assert up_res.status_code == 200
        assert "/uploads/avatars/" in up_res.json()["avatar_url"]

        # 3. Workout Playlists & Real Audio Track Upload
        initial = client.get("/api/v1/playlists").json()
        assert len(initial) >= 2
        assert len(initial[0]["tracks"]) >= 1
        assert "/uploads/audio/" in initial[0]["tracks"][0]["audio_url"]

        created = client.post(
            "/api/v1/playlists",
            json={
                "title": "酷狗深蹲燃爆歌单",
                "share_text": "分享歌单 https://t1.kugou.com/song.html?id=12345 来自酷狗音乐",
                "scene": "strength",
                "bpm_tag": "150 BPM",
                "is_default": True,
            },
        )
        assert created.status_code == 200
        cdata = created.json()
        assert cdata["platform"] == "kugou"
        assert len(cdata["tracks"]) >= 1

        # Upload a real MP3 file into the playlist
        up_track = client.post(
            f"/api/v1/playlists/{cdata['id']}/tracks/upload",
            files={"file": ("squat_pr_song.mp3", b"ID3" + b"\x00" * 128, "audio/mpeg")},
            data={"title": "深蹲冲刺战歌", "artist": "本地导入"},
        )
        assert up_track.status_code == 200
        assert "/uploads/audio/" in up_track.json()["audio_url"]
        assert up_track.json()["title"] == "深蹲冲刺战歌"

        # Rename playlist
        renamed = client.put(f"/api/v1/playlists/{cdata['id']}", json={"title": "酷狗PR终极战歌"})
        assert renamed.status_code == 200
        assert renamed.json()["title"] == "酷狗PR终极战歌"

        # Cleanup created test playlist
        del_res = client.delete(f"/api/v1/playlists/{cdata['id']}")
        assert del_res.status_code == 200
