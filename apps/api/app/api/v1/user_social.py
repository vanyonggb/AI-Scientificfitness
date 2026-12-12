"""WeChat Login, Avatar Upload, and Multi-Platform Workout Playlist APIs."""

from __future__ import annotations

import hashlib
import re
import time
from pathlib import Path
from typing import Any

import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.database import get_db
from app.models.models import PlaylistTrack, UserProfile, WorkoutPlaylist
from app.services.audio_seed import AUDIO_DIR, ensure_demo_audio_files
from app.services.seed_service import get_or_create_demo_user

router = APIRouter(prefix="/api/v1", tags=["Auth, Avatar & Workout Playlists"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent.parent / "uploads" / "avatars"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. WeChat Login (jscode2session with local dev fallback)
# ==============================================================================
class WeChatLoginIn(BaseModel):
    code: str = Field(default="dev-mock-code")
    nickname: str | None = None
    avatar_url: str | None = None


@router.post("/auth/wechat-login")
async def wechat_login(payload: WeChatLoginIn, db: Session = Depends(get_db)):
    settings = get_settings()
    openid = ""
    login_mode = "dev_mock"

    if settings.wechat_appid and settings.wechat_secret and payload.code and not payload.code.startswith("dev-"):
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    "https://api.weixin.qq.com/sns/jscode2session",
                    params={
                        "appid": settings.wechat_appid,
                        "secret": settings.wechat_secret,
                        "js_code": payload.code,
                        "grant_type": "authorization_code",
                    },
                )
                data = resp.json()
                if data.get("openid"):
                    openid = data["openid"]
                    login_mode = "wechat_official"
        except Exception:
            pass

    user = get_or_create_demo_user(db)
    if openid:
        user.openid = openid
    if payload.nickname and payload.nickname.strip():
        user.nickname = payload.nickname.strip()[:32]
    if payload.avatar_url and payload.avatar_url.strip():
        user.avatar_url = payload.avatar_url.strip()
    db.commit()
    db.refresh(user)

    token = hashlib.sha256(f"{user.openid}:{int(time.time() // 86400)}".encode()).hexdigest()[:32]
    return {
        "token": f"wx_{token}",
        "login_mode": login_mode,
        "user": {
            "id": user.id,
            "openid": user.openid,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url or "",
            "goal": user.goal,
            "weight_kg": user.weight_kg,
        },
    }


# ==============================================================================
# 2. Avatar Upload (multipart file upload + URL fallback)
# ==============================================================================
@router.post("/profile/avatar")
async def upload_avatar(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    ext = Path(file.filename or "avatar.jpg").suffix.lower()
    if ext not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
        ext = ".jpg"

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="头像文件不能超过 5MB")

    user = get_or_create_demo_user(db)
    filename = f"avatar_{user.id}_{int(time.time() * 1000)}{ext}"
    save_path = UPLOAD_DIR / filename
    save_path.write_bytes(content)

    base = str(request.base_url).rstrip("/")
    avatar_url = f"{base}/uploads/avatars/{filename}"
    user.avatar_url = avatar_url
    db.commit()
    db.refresh(user)
    return {"avatar_url": avatar_url, "nickname": user.nickname}


# ==============================================================================
# 3. Multi-Platform Workout Playlists (QQ Music / NetEase / Kugou / etc.)
# ==============================================================================
PLATFORM_LABELS = {
    "qq_music": "QQ音乐",
    "netease": "网易云音乐",
    "kugou": "酷狗音乐",
    "kuwo": "酷我音乐",
    "qishui": "汽水音乐",
    "apple": "Apple Music",
    "other": "自定义歌单",
}


def _detect_platform_and_url(raw_text: str, explicit_platform: str | None) -> tuple[str, str]:
    url_match = re.search(r"https?://[^\s\u4e00-\u9fff\"'<>]+", raw_text or "")
    url = url_match.group(0) if url_match else (raw_text or "").strip()
    lower = (raw_text or "").lower()

    detected = explicit_platform or "other"
    if "y.qq.com" in lower or "qq音乐" in lower or "qq.com" in lower:
        detected = "qq_music"
    elif "163.com" in lower or "163cn.tv" in lower or "网易云" in lower:
        detected = "netease"
    elif "kugou.com" in lower or "酷狗" in lower:
        detected = "kugou"
    elif "kuwo.cn" in lower or "酷我" in lower:
        detected = "kuwo"
    elif "qishui" in lower or "汽水" in lower:
        detected = "qishui"
    elif "music.apple.com" in lower:
        detected = "apple"
    return detected, url


def _ensure_seed_playlists(db: Session, user: UserProfile) -> None:
    audio_paths = ensure_demo_audio_files()
    existing = (
        db.query(WorkoutPlaylist)
        .options(joinedload(WorkoutPlaylist.tracks))
        .filter(WorkoutPlaylist.user_id == user.id)
        .all()
    )
    if not existing:
        p1 = WorkoutPlaylist(
            user_id=user.id,
            platform="netease",
            title="180BPM 步频燃脂慢跑电音",
            share_url="https://music.163.com/#/playlist?id=2829883282",
            scene="running",
            bpm_tag="175-185 BPM",
            notes="内置可直播 180BPM 节拍示范音轨，也支持上传你的 MP3/M4A 歌曲",
            is_default=True,
        )
        p2 = WorkoutPlaylist(
            user_id=user.id,
            platform="qq_music",
            title="力量举冲 PR 战歌 · 重节拍",
            share_url="https://y.qq.com/n/ryqq/playlist/8801234567",
            scene="strength",
            bpm_tag="135-155 BPM",
            notes="深蹲/卧推/硬拉冲重量专用，支持随时上传本地战歌",
            is_default=False,
        )
        db.add_all([p1, p2])
        db.flush()
        db.add_all([
            PlaylistTrack(
                playlist_id=p1.id,
                title="180BPM 燃脂步频节奏 (示范音轨)",
                artist="SciFit 内置运动节拍",
                audio_url=audio_paths["running_180bpm.wav"],
                duration_seconds=16,
                source_type="builtin",
            ),
            PlaylistTrack(
                playlist_id=p1.id,
                title="80BPM 跑后拉伸舒缓和弦",
                artist="SciFit 内置运动节拍",
                audio_url=audio_paths["yoga_80bpm.wav"],
                duration_seconds=16,
                source_type="builtin",
            ),
            PlaylistTrack(
                playlist_id=p2.id,
                title="140BPM 力量举冲 PR 鼓点 (示范音轨)",
                artist="SciFit 内置运动节拍",
                audio_url=audio_paths["strength_140bpm.wav"],
                duration_seconds=16,
                source_type="builtin",
            ),
        ])
        db.commit()
    else:
        # Backfill playable demo tracks if old seeded playlists have no tracks yet
        changed = False
        for pl in existing:
            if not pl.tracks:
                audio_key = "running_180bpm.wav" if pl.scene == "running" else "strength_140bpm.wav"
                db.add(
                    PlaylistTrack(
                        playlist_id=pl.id,
                        title=f"{pl.bpm_tag} 运动示范节拍",
                        artist="SciFit 内置运动节拍",
                        audio_url=audio_paths[audio_key],
                        duration_seconds=16,
                        source_type="builtin",
                    )
                )
                changed = True
        if changed:
            db.commit()


class PlaylistCreateIn(BaseModel):
    platform: str | None = None
    title: str = Field(min_length=1, max_length=128)
    share_text: str = ""  # Supports pasting full share text or raw URL
    scene: str = "strength"  # strength | running | hiit | yoga
    bpm_tag: str = "130-150 BPM"
    notes: str = ""
    is_default: bool = False


class PlaylistUpdateIn(BaseModel):
    title: str = Field(min_length=1, max_length=128)
    scene: str | None = None
    bpm_tag: str | None = None


class TrackCreateIn(BaseModel):
    title: str = Field(min_length=1, max_length=128)
    artist: str = "自定义直链"
    audio_url: str = Field(min_length=4, max_length=512)
    duration_seconds: int = 180


def _serialize_playlist(p: WorkoutPlaylist, base_url: str = "") -> dict[str, Any]:
    def _full(url: str) -> str:
        if not url:
            return ""
        if url.startswith("http://") or url.startswith("https://"):
            return url
        return f"{base_url.rstrip('/')}{url}" if base_url else url

    return {
        "id": p.id,
        "platform": p.platform,
        "platform_label": PLATFORM_LABELS.get(p.platform, "自定义歌单"),
        "title": p.title,
        "share_url": p.share_url,
        "scene": p.scene,
        "bpm_tag": p.bpm_tag,
        "notes": p.notes,
        "is_default": p.is_default,
        "created_at": p.created_at,
        "tracks": [
            {
                "id": t.id,
                "playlist_id": t.playlist_id,
                "title": t.title,
                "artist": t.artist,
                "audio_url": _full(t.audio_url),
                "duration_seconds": t.duration_seconds,
                "source_type": t.source_type,
            }
            for t in (p.tracks or [])
        ],
    }


@router.get("/playlists")
def list_playlists(request: Request, scene: str | None = None, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    _ensure_seed_playlists(db, user)
    q = db.query(WorkoutPlaylist).options(joinedload(WorkoutPlaylist.tracks)).filter(WorkoutPlaylist.user_id == user.id)
    if scene:
        q = q.filter(WorkoutPlaylist.scene == scene)
    rows = q.order_by(WorkoutPlaylist.is_default.desc(), WorkoutPlaylist.id.desc()).all()
    base = str(request.base_url).rstrip("/")
    return [_serialize_playlist(r, base) for r in rows]


@router.get("/playlists/{playlist_id}")
def get_playlist_detail(playlist_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    _ensure_seed_playlists(db, user)
    pl = (
        db.query(WorkoutPlaylist)
        .options(joinedload(WorkoutPlaylist.tracks))
        .filter(WorkoutPlaylist.id == playlist_id, WorkoutPlaylist.user_id == user.id)
        .first()
    )
    if not pl:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return _serialize_playlist(pl, str(request.base_url).rstrip("/"))


@router.post("/playlists")
def create_playlist(payload: PlaylistCreateIn, request: Request, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    platform, parsed_url = _detect_platform_and_url(payload.share_text, payload.platform)
    if payload.is_default:
        db.query(WorkoutPlaylist).filter(WorkoutPlaylist.user_id == user.id).update({"is_default": False})
    item = WorkoutPlaylist(
        user_id=user.id,
        platform=platform,
        title=payload.title.strip(),
        share_url=parsed_url,
        scene=payload.scene,
        bpm_tag=payload.bpm_tag,
        notes=payload.notes,
        is_default=payload.is_default,
    )
    db.add(item)
    db.flush()

    # If user pasted a direct playable audio URL, auto-add as first playable track!
    if re.search(r"\.(mp3|wav|m4a|aac|ogg)(\?.*)?$", parsed_url, re.IGNORECASE):
        db.add(
            PlaylistTrack(
                playlist_id=item.id,
                title=item.title,
                artist=PLATFORM_LABELS.get(platform, "直链音频"),
                audio_url=parsed_url,
                duration_seconds=180,
                source_type="direct_url",
            )
        )
    else:
        # Attach matching BPM demo track so the playlist is immediately playable
        audio_paths = ensure_demo_audio_files()
        key = "running_180bpm.wav" if item.scene == "running" else ("yoga_80bpm.wav" if item.scene == "yoga" else "strength_140bpm.wav")
        db.add(
            PlaylistTrack(
                playlist_id=item.id,
                title=f"{item.title} · 伴奏节拍",
                artist="内置可播节拍（可上传MP3替换）",
                audio_url=audio_paths[key],
                duration_seconds=16,
                source_type="builtin",
            )
        )
    db.commit()
    loaded = (
        db.query(WorkoutPlaylist)
        .options(joinedload(WorkoutPlaylist.tracks))
        .filter(WorkoutPlaylist.id == item.id)
        .first()
    )
    return _serialize_playlist(loaded, str(request.base_url).rstrip("/"))


@router.post("/playlists/{playlist_id}/tracks/upload")
async def upload_playlist_track(
    playlist_id: int,
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(default=""),
    artist: str = Form(default="本地上传"),
    db: Session = Depends(get_db),
):
    user = get_or_create_demo_user(db)
    pl = (
        db.query(WorkoutPlaylist)
        .filter(WorkoutPlaylist.id == playlist_id, WorkoutPlaylist.user_id == user.id)
        .first()
    )
    if not pl:
        raise HTTPException(status_code=404, detail="Playlist not found")

    orig_name = file.filename or "track.mp3"
    ext = Path(orig_name).suffix.lower()
    if ext not in (".mp3", ".wav", ".m4a", ".aac", ".ogg"):
        raise HTTPException(status_code=400, detail="仅支持 MP3 / WAV / M4A / AAC / OGG 音频文件")

    content = await file.read()
    if len(content) > 30 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="单个音频文件不能超过 30MB")

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    save_name = f"track_{playlist_id}_{int(time.time() * 1000)}{ext}"
    (AUDIO_DIR / save_name).write_bytes(content)

    track_title = title.strip() or Path(orig_name).stem
    rel_url = f"/uploads/audio/{save_name}"
    track = PlaylistTrack(
        playlist_id=playlist_id,
        title=track_title[:128],
        artist=artist.strip()[:64] or "本地上传",
        audio_url=rel_url,
        duration_seconds=180,
        source_type="upload",
    )
    db.add(track)
    db.commit()
    db.refresh(track)
    base = str(request.base_url).rstrip("/")
    return {
        "id": track.id,
        "playlist_id": track.playlist_id,
        "title": track.title,
        "artist": track.artist,
        "audio_url": f"{base}{rel_url}",
        "duration_seconds": track.duration_seconds,
        "source_type": track.source_type,
    }


@router.post("/playlists/{playlist_id}/tracks")
def add_track_by_url(
    playlist_id: int,
    payload: TrackCreateIn,
    db: Session = Depends(get_db),
):
    user = get_or_create_demo_user(db)
    pl = (
        db.query(WorkoutPlaylist)
        .filter(WorkoutPlaylist.id == playlist_id, WorkoutPlaylist.user_id == user.id)
        .first()
    )
    if not pl:
        raise HTTPException(status_code=404, detail="Playlist not found")
    track = PlaylistTrack(
        playlist_id=playlist_id,
        title=payload.title.strip(),
        artist=payload.artist.strip() or "音频直链",
        audio_url=payload.audio_url.strip(),
        duration_seconds=payload.duration_seconds,
        source_type="direct_url",
    )
    db.add(track)
    db.commit()
    db.refresh(track)
    return {
        "id": track.id,
        "playlist_id": track.playlist_id,
        "title": track.title,
        "artist": track.artist,
        "audio_url": track.audio_url,
        "duration_seconds": track.duration_seconds,
        "source_type": track.source_type,
    }


@router.delete("/playlists/tracks/{track_id}")
def delete_track(track_id: int, db: Session = Depends(get_db)):
    track = db.query(PlaylistTrack).filter(PlaylistTrack.id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    db.delete(track)
    db.commit()
    return {"deleted": True, "id": track_id}


@router.put("/playlists/{playlist_id}")
def update_playlist(
    playlist_id: int,
    payload: PlaylistUpdateIn,
    request: Request,
    db: Session = Depends(get_db),
):
    user = get_or_create_demo_user(db)
    item = (
        db.query(WorkoutPlaylist)
        .options(joinedload(WorkoutPlaylist.tracks))
        .filter(WorkoutPlaylist.id == playlist_id, WorkoutPlaylist.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Playlist not found")
    item.title = payload.title.strip()
    if payload.scene:
        item.scene = payload.scene
    if payload.bpm_tag:
        item.bpm_tag = payload.bpm_tag
    db.commit()
    db.refresh(item)
    return _serialize_playlist(item, str(request.base_url).rstrip("/"))


@router.post("/playlists/{playlist_id}/default")
def set_default_playlist(playlist_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    item = (
        db.query(WorkoutPlaylist)
        .options(joinedload(WorkoutPlaylist.tracks))
        .filter(WorkoutPlaylist.id == playlist_id, WorkoutPlaylist.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Playlist not found")
    db.query(WorkoutPlaylist).filter(WorkoutPlaylist.user_id == user.id).update({"is_default": False})
    item.is_default = True
    db.commit()
    db.refresh(item)
    return _serialize_playlist(item, str(request.base_url).rstrip("/"))


@router.delete("/playlists/{playlist_id}")
def delete_playlist(playlist_id: int, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    item = (
        db.query(WorkoutPlaylist)
        .filter(WorkoutPlaylist.id == playlist_id, WorkoutPlaylist.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Playlist not found")
    db.delete(item)
    db.commit()
    return {"deleted": True, "id": playlist_id}
