from pathlib import Path

import httpx

from src.core.config import Settings
from src.core.errors import TranscriptionError


class TranscriptionClient:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def transcribe(self, audio_path: Path) -> str:
        api_key = self.settings.llm_key
        if not api_key:
            raise TranscriptionError("Missing API key: set LLM_KEY or SILICONFLOW_API_KEY")

        endpoint = f"{self.settings.siliconflow_base_url.rstrip('/')}/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {api_key}"}

        try:
            async with httpx.AsyncClient(
                timeout=self.settings.timeout,
                verify=self.settings.verify_ssl,
            ) as client:
                with audio_path.open("rb") as audio_fp:
                    files = {"file": (audio_path.name, audio_fp, "audio/mpeg")}
                    data = {"model": self.settings.siliconflow_transcribe_model}
                    response = await client.post(endpoint, headers=headers, files=files, data=data)
                response.raise_for_status()
                payload = response.json()
        except (OSError, ValueError, httpx.HTTPError) as exc:
            raise TranscriptionError(f"Transcription request failed: {exc}") from exc

        text = payload.get("text")
        if not isinstance(text, str):
            raise TranscriptionError("Transcription response missing 'text'")
        return text
