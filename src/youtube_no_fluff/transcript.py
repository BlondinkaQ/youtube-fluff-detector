import re
from urllib.parse import parse_qs, urlparse
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.hostname in ("youtu.be", "www.youtu.be"):
        return parsed.path.lstrip("/")
    if parsed.hostname in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [""])[0]
        match = re.search(r"/(embed|shorts|live)/([a-zA-Z0-9_-]{11})", parsed.path)
        if match:
            return match.group(2)
    if re.fullmatch(r"[a-zA-Z0-9_-]{11}", url.strip()):
        return url.strip()
    raise ValueError(f"Invalid YouTube URL or ID: {url}")


def fetch_transcript(video_id: str, languages: tuple[str, ...] = ("uk", "ru", "en")) -> str:
    """Returns compact transcript lines: [SEC] text"""
    api = YouTubeTranscriptApi()
    if hasattr(api, "fetch"):  # youtube-transcript-api >= 1.0
        entries = api.fetch(video_id, languages=list(languages))
        return "\n".join(f"[{int(e.start)}] {e.text}" for e in entries)

    # youtube-transcript-api < 1.0
    entries = YouTubeTranscriptApi.get_transcript(video_id, languages=list(languages))
    return "\n".join(f"[{int(e['start'])}] {e['text']}" for e in entries)