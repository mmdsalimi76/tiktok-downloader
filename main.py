import sys
import json
import argparse
from src.engine import TikTokEngine
from src.exceptions import TikTokError
from loguru import logger

# Configure Loguru to be less noisy for the final CLI output
logger.remove()
logger.add(sys.stderr, level="ERROR")

def main():
    parser = argparse.ArgumentParser(description="TikTok Engine CLI - Automated Download & Metadata")
    parser.add_argument("url", help="TikTok URL (Post or Profile)")
    parser.add_argument("--proxy", help="Proxy URL", default=None)
    
    args = parser.parse_args()
    
    # Initialize engine with default downloads directory
    engine = TikTokEngine(proxy=args.proxy)

    try:
        # get_info now automatically detects type and downloads posts
        response = engine.get_info(args.url)
        
        # Output clean JSON result
        print(json.dumps(response.model_dump(), indent=2))
        
        if response.link_type == "post" and response.data:
            saved_path = response.data.get('saved_path')
            if saved_path:
                print(f"\n[+] Success: Video saved to: {saved_path}", file=sys.stderr)

    except TikTokError as e:
        print(json.dumps({"status": "error", "message": str(e)}, indent=2))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"status": "critical_error", "message": str(e)}, indent=2))
        sys.exit(1)

if __name__ == "__main__":
    main()
