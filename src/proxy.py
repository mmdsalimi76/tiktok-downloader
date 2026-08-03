import yt_dlp
from typing import Dict
from loguru import logger
try:
    from yt_dlp.networking.impersonate import ImpersonateTarget
except ImportError:
    ImpersonateTarget = None

def download_video(url: str, headers: Dict[str, str], output_path: str):
    """
    Final attempt at local download verification using yt-dlp's internal engine
    with exact session reproduction.
    """
    try:
        logger.info(f"Proof of Concept: Local Download...")
        
        # Merge headers into a clean dict
        clean_headers = {k: v for k, v in headers.items()}
        
        ydl_opts = {
            'outtmpl': output_path,
            'quiet': False, # We WANT to see the output now
            'no_warnings': False,
            'impersonate': 'chrome',
            'http_headers': clean_headers,
            'nocheckcertificate': True,
            'verbose': True,
        }

        if ImpersonateTarget:
            try:
                ydl_opts['impersonate'] = ImpersonateTarget.from_str('chrome')
            except Exception:
                ydl_opts['impersonate'] = 'chrome'
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # We use the direct media URL extracted by the engine
            ydl.download([url])
                
        logger.success(f"Verification Success! Saved to: {output_path}")
        return True
    except Exception as e:
        logger.error(f"Final Verification Failed: {e}")
        return False
