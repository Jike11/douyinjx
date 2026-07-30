from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from src.api.schemas import (
    DownloadData,
    DownloadRequest,
    DownloadResponse,
    ResolveData,
    ResolveRequest,
    ResolveResponse,
    TranscribeRequest,
    TranscribeResponse,
)
from src.core.errors import AppError
from src.services.douyin_service import DouyinService

router = APIRouter()
service = DouyinService()


@router.post("/resolve", response_model=ResolveResponse)
async def resolve_video(payload: ResolveRequest) -> ResolveResponse:
    try:
        data = await service.resolve(payload.url, payload.cookie, payload.proxy)
        return ResolveResponse(message="ok", data=ResolveData(**data))
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.to_dict()) from exc


@router.post("/download")
async def download_video(payload: DownloadRequest):
    try:
        data, file_path = await service.download(
            payload.url,
            payload.cookie,
            payload.proxy,
            payload.overwrite,
        )
        if payload.output == "stream":
            return FileResponse(
                path=file_path,
                media_type="video/mp4",
                filename=data["file_name"],
            )
        return DownloadResponse(message="ok", data=DownloadData(**data))
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.to_dict()) from exc


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_video(payload: TranscribeRequest) -> TranscribeResponse:
    try:
        result = await service.transcribe(
            payload.url,
            payload.cookie,
            payload.proxy,
            payload.overwrite,
        )
        return TranscribeResponse(**result)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.to_dict()) from exc
