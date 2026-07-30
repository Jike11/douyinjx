import asyncio
from urllib.parse import quote, urlencode

import httpx

from src.core.config import Settings
from src.core.errors import DouyinAPIError, LinkParseError
from src.parsers.link_parser import extract_first_url
from src.signature.a_bogus import ABogus


class DouyinClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.signer = ABogus(user_agent=settings.user_agent)
        self.client = httpx.AsyncClient(
            timeout=settings.timeout,
            follow_redirects=True,
            verify=settings.verify_ssl,
        )

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    def _headers(self, cookie: str = "") -> dict[str, str]:
        headers = {
            "User-Agent": self.settings.user_agent,
            "Referer": self.settings.referer,
        }
        if cookie:
            headers["Cookie"] = cookie
        return headers

    async def _request(
        self,
        method: str,
        url: str,
        headers: dict[str, str],
        proxy: str | None = None,
    ) -> httpx.Response:
        # httpx 0.28 does not support per-request proxy keyword.
        if proxy:
            async with httpx.AsyncClient(
                timeout=self.settings.timeout,
                follow_redirects=True,
                verify=self.settings.verify_ssl,
                proxy=proxy,
            ) as proxy_client:
                return await proxy_client.request(method, url, headers=headers)
        return await self.client.request(method, url, headers=headers)

    async def resolve_share_url(self, text: str, proxy: str | None = None) -> str:
        source_url = extract_first_url(text)
        if not source_url:
            raise LinkParseError("No valid URL found in request")

        for method in ("HEAD", "GET"):
            try:
                response = await self._request(
                    method,
                    source_url,
                    headers=self._headers(),
                    proxy=proxy,
                )
                response.raise_for_status()
                return str(response.url)
            except httpx.HTTPError:
                continue

        raise DouyinAPIError("Failed to resolve short link", status_code=502)

    @staticmethod
    def _detail_params(aweme_id: str) -> dict[str, str]:
        return {
            "device_platform": "webapp",
            "aid": "6383",
            "channel": "channel_pc_web",
            "pc_client_type": "1",
            "version_code": "190500",
            "version_name": "19.5.0",
            "cookie_enabled": "true",
            "browser_language": "zh-CN",
            "browser_platform": "Win32",
            "browser_name": "Chrome",
            "browser_version": "139.0.0.0",
            "browser_online": "true",
            "engine_name": "Blink",
            "engine_version": "139.0.0.0",
            "os_name": "Windows",
            "os_version": "10",
            "platform": "PC",
            "downlink": "10",
            "effective_type": "4g",
            "round_trip_time": "200",
            "msToken": "",
            "aweme_id": aweme_id,
        }

    async def fetch_aweme_detail(
        self,
        aweme_id: str,
        cookie: str = "",
        proxy: str | None = None,
    ) -> dict:
        params = self._detail_params(aweme_id)
        query = urlencode(params, safe="=", quote_via=quote)
        signature = self.signer.get_value(query, "GET")
        url = f"{self.settings.detail_api}?{query}&a_bogus={signature}"

        for attempt in range(1, self.settings.max_retries + 1):
            try:
                response = await self._request(
                    "GET",
                    url,
                    headers=self._headers(cookie),
                    proxy=proxy,
                )
                if response.status_code in (403, 429) and attempt < self.settings.max_retries:
                    await asyncio.sleep(0.3 * attempt)
                    continue
                response.raise_for_status()
                payload = response.json()
                if not payload.get("aweme_detail"):
                    raise DouyinAPIError("aweme_detail missing in response", 502)
                return payload["aweme_detail"]
            except httpx.HTTPStatusError as exc:
                if attempt >= self.settings.max_retries:
                    raise DouyinAPIError(
                        f"Douyin API returned HTTP {exc.response.status_code}",
                        status_code=exc.response.status_code,
                    ) from exc
                await asyncio.sleep(0.3 * attempt)
            except (httpx.RequestError, ValueError) as exc:
                if attempt >= self.settings.max_retries:
                    raise DouyinAPIError("Failed to request Douyin detail API") from exc
                await asyncio.sleep(0.3 * attempt)

        raise DouyinAPIError("Unable to fetch aweme detail", status_code=502)
