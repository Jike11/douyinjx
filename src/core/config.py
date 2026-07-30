from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import os

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
)


def env_bool(name: str, default: bool = True) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


@dataclass(frozen=True)
class Settings:
    detail_api: str = "https://www.douyin.com/aweme/v1/web/aweme/detail/"
    referer: str = "https://www.douyin.com/?recommend=1"
    user_agent: str = DEFAULT_USER_AGENT
    timeout: float = 10.0
    max_retries: int = 3
    chunk_size: int = 8192
    download_dir: Path = Path("downloads")
    llm_key: str = ""
    siliconflow_base_url: str = "https://api.siliconflow.cn"
    siliconflow_transcribe_model: str = "FunAudioLLM/SenseVoiceSmall"
    verify_ssl: bool = True


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        user_agent=os.getenv("DOUYIN_USER_AGENT", DEFAULT_USER_AGENT),
        timeout=float(os.getenv("DOUYIN_TIMEOUT", "10")),
        max_retries=max(1, int(os.getenv("DOUYIN_MAX_RETRIES", "3"))),
        chunk_size=max(1024, int(os.getenv("DOUYIN_CHUNK_SIZE", "8192"))),
        download_dir=Path(os.getenv("DOUYIN_DOWNLOAD_DIR", "downloads")),
        llm_key=os.getenv("LLM_KEY", os.getenv("SILICONFLOW_API_KEY", "")),
        siliconflow_base_url=os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn"),
        siliconflow_transcribe_model=os.getenv(
            "SILICONFLOW_TRANSCRIBE_MODEL",
            "FunAudioLLM/SenseVoiceSmall",
        ),
        verify_ssl=env_bool("VERIFY_SSL", True),
    )
