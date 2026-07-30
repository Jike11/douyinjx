from pathlib import Path
import subprocess

from src.core.errors import AudioExtractError


class AudioExtractor:
    def extract_mp3(self, video_path: Path) -> Path:
        if not video_path.exists():
            raise AudioExtractError(f"Video file not found: {video_path}")

        audio_path = video_path.with_suffix(".mp3")
        command = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-acodec",
            "libmp3lame",
            "-q:a",
            "2",
            str(audio_path),
        ]

        try:
            proc = subprocess.run(command, capture_output=True, text=True, check=False)
        except FileNotFoundError as exc:
            raise AudioExtractError("ffmpeg not found in PATH") from exc

        if proc.returncode != 0 or not audio_path.exists():
            stderr = (proc.stderr or "").strip()
            raise AudioExtractError(f"Audio extraction failed: {stderr}")

        return audio_path
