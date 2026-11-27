import re
from urllib.parse import parse_qs, urlparse
from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)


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
    try:
        if hasattr(api, "fetch"):  # youtube-transcript-api >= 1.0
            try:
                entries = api.fetch(video_id, languages=list(languages))
            except NoTranscriptFound:
                transcript_list = api.list(video_id)
                entries = next(iter(transcript_list)).fetch()
            return "\n".join(f"[{int(e.start)}] {e.text}" for e in entries)

        entries = YouTubeTranscriptApi.get_transcript(video_id, languages=list(languages))
        return "\n".join(f"[{int(e['start'])}] {e['text']}" for e in entries)
    except TranscriptsDisabled as exc:
        raise RuntimeError(f"Subtitles are disabled for video {video_id}.") from exc
    except VideoUnavailable as exc:
        raise RuntimeError(f"Video {video_id} is unavailable or private.") from exc
    except StopIteration as exc:
        raise RuntimeError(f"No transcripts found for video {video_id}.") from exc