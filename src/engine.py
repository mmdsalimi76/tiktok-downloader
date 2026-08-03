import os
import re
import json
import yt_dlp
from typing import Optional, Dict, Any, List
from loguru import logger
from pathlib import Path
from curl_cffi import requests as crequests

try:
    from yt_dlp.networking.impersonate import ImpersonateTarget
except ImportError:
    ImpersonateTarget = None

from .exceptions import InvalidURLError, ExtractionError
from .models import TikTokLinkType, TikTokPostData, TikTokProfileData, TikTokEngineResponse

class TikTokEngine:
    """
    Final Hybrid Production Engine.
    Handles automated detection, extraction, and downloading.
    """
    
    TIKTOK_DOMAIN_PATTERN = re.compile(r'^(https?://)?(www\.|vm\.|vt\.|t\.)?tiktok\.com/.*', re.IGNORECASE)

    def __init__(self, proxy: Optional[str] = None, download_dir: str = "downloads"):
        self.proxy = proxy
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)

    def validate_url(self, url: str) -> bool:
        return bool(self.TIKTOK_DOMAIN_PATTERN.match(url))

    def _sanitize_filename(self, filename: str) -> str:
        return re.sub(r'[\\/*?:"<>|]', "", filename).strip()

    def _get_impersonate_target(self) -> Optional[Any]:
        """Returns the appropriate impersonate target for yt-dlp."""
        if not ImpersonateTarget:
            return "chrome"
        try:
            return ImpersonateTarget.from_str("chrome")
        except Exception:
            return "chrome"

    def get_info(self, url: str) -> TikTokEngineResponse:
        """
        Main entry point. Automatically detects type, extracts info, 
        and downloads if it's a post.
        """
        if not self.validate_url(url):
            raise InvalidURLError("Invalid TikTok URL")

        # Initial pass to determine type and get metadata
        # We limit playlist_items to prevent hangs on large profiles
        ydl_opts = {
            'extract_flat': 'in_playlist',
            'playlist_items': '1:10',
            'nocheckcertificate': True,
            'quiet': True,
            'no_warnings': True,
            'impersonate': self._get_impersonate_target(),
        }

        if self.proxy:
            ydl_opts['proxy'] = self.proxy

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info(f"Analyzing URL: {url}")
                info = ydl.extract_info(url, download=False)
                
                # Check if it's a Profile
                if info.get('_type') == 'playlist' or 'entries' in info:
                    return self._handle_profile(info, url)

                # It's a Post - Execute Automated Download
                return self._handle_post_with_download(info, url)

        except Exception as e:
            import traceback
            logger.error(f"Engine failure details: {traceback.format_exc()}")
            error_text = str(e).replace('ERROR: ', '').strip() or "Unknown error occurred"
            raise ExtractionError(f"Engine failed: {error_text}")

    def _handle_profile(self, info: Dict[str, Any], url: str) -> TikTokEngineResponse:
        """Extracts rich profile metadata including social metrics."""
        
        # Base data from yt-dlp
        username = info.get('title') or info.get('id') or "unknown"
        
        # Attempt to scrape rich metadata (followers, bio, etc.) directly from the page
        # This is much faster than yt-dlp's deep extraction
        social_data = {
            "nickname": None,
            "avatar": None,
            "signature": None,
            "verified": False,
            "follower_count": 0,
            "following_count": 0,
            "heart_count": 0,
            "video_count": 0
        }

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
            }
            proxies = {"http": self.proxy, "https": self.proxy} if self.proxy else None
            
            # Using curl_cffi for reliable TLS impersonation
            resp = crequests.get(url, headers=headers, impersonate="chrome110", proxies=proxies, timeout=10)
            
            # Look for the universal data block
            match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>', resp.text)
            if match:
                raw_json = json.loads(match.group(1))
                user_info = raw_json.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail", {}).get("userInfo", {})
                
                if user_info:
                    u = user_info.get("user", {})
                    s = user_info.get("stats", {})
                    
                    social_data.update({
                        "nickname": u.get("nickname"),
                        "avatar": u.get("avatarLarger") or u.get("avatarThumb"),
                        "signature": u.get("signature"),
                        "verified": u.get("verified", False),
                        "follower_count": s.get("followerCount", 0),
                        "following_count": s.get("followingCount", 0),
                        "heart_count": s.get("heartCount", 0),
                        "video_count": s.get("videoCount", 0)
                    })
                    # Update username if more precise one found
                    username = u.get("uniqueId") or username
        except Exception as e:
            logger.warning(f"Rich profile extraction failed, falling back to basic data: {e}")

        # Extract recent videos list from yt-dlp info
        recent_videos = []
        for entry in info.get('entries', [])[:10]:
            recent_videos.append({
                "id": entry.get("id"),
                "title": entry.get("title"),
                "url": entry.get("url"),
                "view_count": entry.get("view_count")
            })

        profile_data = TikTokProfileData(
            url=url,
            username=username,
            sec_uid=info.get('id'),
            recent_videos=recent_videos,
            **social_data
        )
        
        return TikTokEngineResponse(
            link_type=TikTokLinkType.PROFILE,
            data=profile_data.dict()
        )

    def _handle_post_with_download(self, info: Dict[str, Any], url: str) -> TikTokEngineResponse:
        """Extracts post info and automatically downloads the video."""
        
        # Prepare file naming
        author = info.get('uploader', 'unknown')
        title = info.get('title', 'video')
        video_id = info.get('id', 'unknown')
        
        safe_title = self._sanitize_filename(title)[:50]
        filename = f"[{author}] {safe_title} ({video_id}).mp4"
        output_path = self.download_dir / filename

        # Configure download
        ydl_opts = {
            'outtmpl': str(output_path),
            'nocheckcertificate': True,
            'quiet': True,
            'no_warnings': True,
            'impersonate': self._get_impersonate_target(),
        }
        
        if self.proxy:
            ydl_opts['proxy'] = self.proxy

        logger.info(f"Downloading post to: {output_path}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # Format metadata
        formats = info.get('formats', [])
        video_formats = [f for f in formats if f.get('vcodec') != 'none' and f.get('format_note') != 'watermarked']
        if not video_formats:
            video_formats = [f for f in formats if f.get('vcodec') != 'none']
        
        best_format = video_formats[-1] if video_formats else {}
        
        post_data = TikTokPostData(
            url=url,
            video_id=video_id,
            title=title,
            author=author,
            thumbnail=info.get('thumbnail'),
            download_url=best_format.get('url'),
            view_count=info.get('view_count'),
            like_count=info.get('like_count'),
            comment_count=info.get('comment_count'),
            duration=info.get('duration'),
            headers=best_format.get('http_headers', info.get('http_headers', {})),
            saved_path=str(output_path.absolute())
        )

        return TikTokEngineResponse(
            link_type=TikTokLinkType.POST,
            data=post_data.dict()
        )
