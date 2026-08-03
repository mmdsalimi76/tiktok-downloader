TIKTOK ENGINE MODULE
====================

A modular Python engine for extracting TikTok metadata and direct media links. 
Designed for integration into larger backend services (Linux/Windows).

PROJECT STRUCTURE
-----------------
src/
  engine.py      - Core extraction logic (Hybrid Scraper + TLS Impersonation)
  models.py      - Pydantic data structures (JSON Schema)
  exceptions.py  - Custom error classes
  proxy.py       - Demonstration of server-side byte streaming
main.py          - CLI entry point for testing and verification
requirements.txt - Project dependencies

INSTALLATION
------------
1. Create virtual environment:
   (Windows) python -m venv venv
   (Linux)   python3 -m venv venv

2. Install dependencies:
   (Windows) .\venv\Scripts\pip install -r requirements.txt
   (Linux)   source venv/bin/activate && pip install -r requirements.txt

USAGE & TESTING
---------------
Metadata Extraction (Returns JSON for service integration):
  python main.py "https://www.tiktok.com/@user/video/123456789"

Verify Logic & Local Download (Proves the link is valid):
  python main.py "URL" --download

USING PROXIES (Production Only):
  python main.py "URL" --proxy "http://user:pass@host:port"

PRODUCTION ARCHITECTURE
-----------------------
1. SESSION BINDING: TikTok's media links are bound to the specific headers and 
   TLS fingerprint used during extraction. Links will 403 in standard browsers.
2. INTEGRATION: The 'larger app' should consume the JSON output and perform 
   the download ON THE SERVER using the provided 'headers' to bypass CDN blocks.
3. PROXIES: Residential proxies are recommended for high-volume production use.

DATA SCHEMA
-----------
The engine returns a JSON response containing:
- video_id, title (caption), author
- stats (view_count, like_count, comment_count)
- download_url (direct media link)
- headers (captured signatures/cookies required for download)
