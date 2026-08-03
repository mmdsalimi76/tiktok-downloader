class TikTokError(Exception):
    """Base exception for all errors raised by the TikTok Engine."""
    def __init__(self, message: str, code: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code

class InvalidURLError(TikTokError):
    """Raised when the provided URL is not a valid TikTok URL."""
    def __init__(self, message: str = "The provided URL is not a valid TikTok link."):
        super().__init__(message, code=400)

class ExtractionError(TikTokError):
    """Raised when metadata extraction fails due to blocking or API changes."""
    def __init__(self, message: str, code: int = 500):
        super().__init__(message, code=code)

class PrivatePostError(TikTokError):
    """Raised when the content is private and cannot be extracted."""
    def __init__(self, message: str = "This post is private and inaccessible."):
        super().__init__(message, code=403)
