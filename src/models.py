from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel

class TikTokLinkType(str, Enum):
    POST = "post"
    PROFILE = "profile"
    UNKNOWN = "unknown"

class TikTokPostData(BaseModel):
    url: str
    video_id: Optional[str] = None
    title: Optional[str] = None
    author: Optional[str] = None
    download_url: Optional[str] = None
    thumbnail: Optional[str] = None
    is_video: bool = True
    view_count: Optional[int] = None
    like_count: Optional[int] = None
    comment_count: Optional[int] = None
    duration: Optional[float] = None
    headers: Optional[Dict[str, str]] = None
    images: Optional[List[str]] = None
    saved_path: Optional[str] = None

class TikTokProfileData(BaseModel):
    url: str
    username: str
    sec_uid: Optional[str] = None
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    signature: Optional[str] = None
    verified: bool = False
    follower_count: Optional[int] = 0
    following_count: Optional[int] = 0
    heart_count: Optional[int] = 0
    video_count: Optional[int] = 0
    recent_videos: List[Dict] = []

class TikTokEngineResponse(BaseModel):
    status: str = "success"
    link_type: TikTokLinkType
    data: Optional[Dict] = None  # Using Dict to handle both model types flexibly
    error: Optional[str] = None
