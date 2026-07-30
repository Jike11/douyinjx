class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, code: str = "bad_request"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message}


class LinkParseError(AppError):
    def __init__(self, message: str = "Invalid or unsupported Douyin link"):
        super().__init__(message, status_code=400, code="invalid_link")


class DouyinAPIError(AppError):
    def __init__(self, message: str = "Douyin API request failed", status_code: int = 502):
        super().__init__(message, status_code=status_code, code="douyin_api_error")


class DownloadError(AppError):
    def __init__(self, message: str = "Failed to download video"):
        super().__init__(message, status_code=502, code="download_failed")


class AudioExtractError(AppError):
    def __init__(self, message: str = "Failed to extract audio"):
        super().__init__(message, status_code=500, code="audio_extract_failed")


class TranscriptionError(AppError):
    def __init__(self, message: str = "Failed to transcribe audio", status_code: int = 502):
        super().__init__(message, status_code=status_code, code="transcription_failed")
