from pathlib import Path
from re import sub

from src.audio.extractor import AudioExtractor
from src.clients.douyin_client import DouyinClient
from src.clients.transcription_client import TranscriptionClient
from src.core.config import Settings, get_settings
from src.core.errors import DouyinAPIError, LinkParseError
from src.download.downloader import VideoDownloader
from src.parsers.link_parser import extract_aweme_id


def sanitize_filename(name: str) -> str:
    clean = sub(r"[\\/:*?\"<>|]+", "_", name).strip()
    return clean[:120] if clean else "douyin_video"


def pick_best_video(video: dict) -> dict:
    candidates = []
    for item in video.get("bit_rate", []):
        play_addr = item.get("play_addr", {})
        urls = play_addr.get("url_list") or []
        if not urls:
            continue
        candidates.append(
            {
                "url": urls[-1],
                "height": play_addr.get("height", -1),
                "width": play_addr.get("width", -1),
                "fps": item.get("FPS", 0),
                "bit_rate": item.get("bit_rate", 0),
                "size": play_addr.get("data_size", 0),
            }
        )

    if candidates:
        candidates.sort(
            key=lambda x: (
                max(x["height"], x["width"]),
                x["fps"],
                x["bit_rate"],
                x["size"],
            )
        )
        return candidates[-1]

    fallback = video.get("play_addr", {})
    fallback_urls = fallback.get("url_list") or []
    return {
        "url": fallback_urls[-1] if fallback_urls else "",
        "height": fallback.get("height", -1),
        "width": fallback.get("width", -1),
    }


def parse_aweme_detail(aweme: dict) -> dict:
    video = aweme.get("video") or {}
    best = pick_best_video(video)
    if not best.get("url"):
        raise DouyinAPIError("No playable video URL found in aweme detail")

    aweme_id = str(aweme.get("aweme_id") or "")
    desc = str(aweme.get("desc") or "")
    filename_seed = sanitize_filename(desc or aweme_id or "douyin_video")

    return {
        "aweme_id": aweme_id,
        "desc": desc,
        "author": (aweme.get("author") or {}).get("nickname", ""),
        "duration_ms": int(video.get("duration") or 0),
        "width": int(best.get("width", -1)),
        "height": int(best.get("height", -1)),
        "video_url": best["url"],
        "file_name": f"{filename_seed}.mp4",
    }


class DouyinService:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.downloader = VideoDownloader(self.settings)
        self.audio_extractor = AudioExtractor()
        self.transcription_client = TranscriptionClient(self.settings)

    async def resolve(self, text: str, cookie: str = "", proxy: str | None = None) -> dict:
        async with DouyinClient(self.settings) as client:
            resolved_url = await client.resolve_share_url(text, proxy)
            aweme_id = extract_aweme_id(resolved_url) or extract_aweme_id(text)
            if not aweme_id:
                raise LinkParseError("Unable to extract aweme_id from link")
            aweme = await client.fetch_aweme_detail(aweme_id, cookie, proxy)

        data = parse_aweme_detail(aweme)
        data["resolved_url"] = resolved_url
        return data

    async def download(
        self,
        text: str,
        cookie: str = "",
        proxy: str | None = None,
        overwrite: bool = False,
    ) -> tuple[dict, str]:
        data = await self.resolve(text, cookie, proxy)
        path, downloaded = await self.downloader.download(
            data["video_url"],
            data["file_name"],
            overwrite=overwrite,
            cookie=cookie,
            proxy=proxy,
        )
        data["file_path"] = str(path)
        data["downloaded"] = downloaded
        return data, str(path)

    async def transcribe(
        self,
        text: str,
        cookie: str = "",
        proxy: str | None = None,
        overwrite: bool = False,
    ) -> dict[str, str]:
        data, file_path = await self.download(
            text=text,
            cookie=cookie,
            proxy=proxy,
            overwrite=overwrite,
        )
        video_path = Path(file_path)
        audio_path = self.audio_extractor.extract_mp3(video_path)
        try:
            transcript_text = await self.transcription_client.transcribe(audio_path)
            return {
                "text": transcript_text,
                "desc": data.get("desc", ""),
            }
        finally:
            audio_path.unlink(missing_ok=True)
