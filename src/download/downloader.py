from pathlib import Path

import aiofiles
import httpx

from src.core.config import Settings
from src.core.errors import DownloadError


class VideoDownloader:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def download(
        self,
        url: str,
        filename: str,
        overwrite: bool = False,
        cookie: str = "",
        proxy: str | None = None,
    ) -> tuple[Path, bool]:
        self.settings.download_dir.mkdir(parents=True, exist_ok=True)
        target = self.settings.download_dir / filename

        if target.exists() and not overwrite:
            return target, False

        tmp_path = target.with_suffix(target.suffix + ".part")
        headers = {
            "User-Agent": self.settings.user_agent,
            "Referer": self.settings.referer,
        }
        if cookie:
            headers["Cookie"] = cookie

        try:
            client_kwargs = {
                "timeout": self.settings.timeout,
                "follow_redirects": True,
                "verify": self.settings.verify_ssl,
            }
            if proxy:
                client_kwargs["proxy"] = proxy

            async with httpx.AsyncClient(**client_kwargs) as client:
                async with client.stream(
                    "GET",
                    url,
                    headers=headers,
                ) as response:
                    response.raise_for_status()
                    async with aiofiles.open(tmp_path, "wb") as f:
                        async for chunk in response.aiter_bytes(self.settings.chunk_size):
                            if chunk:
                                await f.write(chunk)
        except (OSError, httpx.HTTPError) as exc:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise DownloadError(str(exc)) from exc

        tmp_path.replace(target)
        return target, True
