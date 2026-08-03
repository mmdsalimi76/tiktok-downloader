# TikTok Engine

A modular Python engine for extracting TikTok metadata and downloading media. Supports single posts and profile scraping with automatic TLS impersonation to bypass CDN restrictions.

## Features

- **Post Download** — Automatically detects and downloads TikTok videos (watermark-free when available)
- **Profile Scraping** — Extracts rich profile metadata (followers, bio, avatar, recent videos)
- **TLS Impersonation** — Uses `curl_cffi` and `yt-dlp` impersonation to mimic real browser fingerprints
- **Proxy Support** — Optional proxy routing for production/high-volume use
- **Structured Output** — Clean JSON responses via Pydantic models

## Project Structure

```
├── main.py              # CLI entry point
├── requirements.txt     # Python dependencies
├── src/
│   ├── __init__.py
│   ├── engine.py        # Core extraction & download logic
│   ├── models.py        # Pydantic data models
│   ├── exceptions.py    # Custom exception hierarchy
│   └── proxy.py         # Server-side byte-stream proxy demo
└── downloads/           # Downloaded media (git-ignored)
```

## Installation

```bash
# Clone the repo
git clone https://github.com/<your-username>/tiktok-engine.git
cd tiktok-engine

# Create & activate a virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Download a TikTok video

```bash
python main.py "https://www.tiktok.com/@user/video/123456789"
```

The video is saved to the `downloads/` directory and the full metadata is printed as JSON.

### Scrape a profile

```bash
python main.py "https://www.tiktok.com/@username"
```

Returns follower/following counts, bio, avatar URL, and the 10 most recent videos.

### Use a proxy

```bash
python main.py "https://www.tiktok.com/@user/video/123" --proxy "http://user:pass@host:port"
```

## Output Schema

| Field           | Type     | Description                                  |
|-----------------|----------|----------------------------------------------|
| `status`        | `string` | `"success"` or `"error"`                     |
| `link_type`     | `string` | `"post"` or `"profile"`                      |
| `data.video_id` | `string` | TikTok video ID (posts only)                 |
| `data.title`    | `string` | Video caption / description                  |
| `data.author`   | `string` | Uploader username                            |
| `data.download_url` | `string` | Direct CDN media link                    |
| `data.headers`  | `object` | Headers required to fetch the CDN link       |
| `data.saved_path` | `string` | Local path of the downloaded file          |

## Production Notes

- **Session-bound links** — TikTok CDN URLs are tied to the TLS fingerprint and headers used during extraction. They will return `403` if fetched from a standard browser.
- **Server-side downloads** — Integrate the JSON output into your backend and replay the provided `headers` when fetching media.
- **Residential proxies** — Recommended for high-volume scraping to avoid rate limits.

## Dependencies

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — Media extraction backbone
- [curl_cffi](https://github.com/yifeikong/curl_cffi) — TLS fingerprint impersonation
- [pydantic](https://docs.pydantic.dev/) — Data validation & serialization
- [loguru](https://github.com/Delgan/loguru) — Logging
- [requests](https://docs.python-requests.org/) — HTTP utilities

## License

This project is provided as-is for educational and personal use.
