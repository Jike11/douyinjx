from typing import Literal

from pydantic import BaseModel, Field


class ResolveRequest(BaseModel):
    url: str = Field(..., description="Douyin share link or long video link")
    cookie: str = Field(default="", description="Optional Douyin cookie")
    proxy: str | None = Field(default=None, description="Optional proxy URL")


class ResolveData(BaseModel):
    aweme_id: str
    desc: str
    author: str
    duration_ms: int
    width: int
    height: int
    video_url: str
    file_name: str
    resolved_url: str


class ResolveResponse(BaseModel):
    message: str
    data: ResolveData


class DownloadRequest(ResolveRequest):
    output: Literal["path", "stream"] = Field(default="path")
    overwrite: bool = Field(default=False)


class DownloadData(ResolveData):
    file_path: str
    downloaded: bool


class DownloadResponse(BaseModel):
    message: str
    data: DownloadData


class TranscribeRequest(ResolveRequest):
    overwrite: bool = Field(default=False)


class TranscribeResponse(BaseModel):
    text: str
    desc: str
