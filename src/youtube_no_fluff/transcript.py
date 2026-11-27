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


def _compact_entries(entries, chunk_seconds: int = 30) -> str:
    """Group subtitle cues into @SEC chunks to cut timestamp token overhead."""
    chunks: list[str] = []
    buf: list[str] = []
    chunk_start: int | None = None

    for entry in entries:
        start = int(entry.start if hasattr(entry, "start") else entry["start"])
        raw_text = entry.text if hasattr(entry, "text") else entry["text"]
        text = re.sub(r"\[[^\]]*\]", "", raw_text)  # strip [Music], [Applause], etc.
        text = " ".join(text.split())
        if not text:
            continue

        if chunk_start is None:
            chunk_start = start
        elif start - chunk_start >= chunk_seconds and buf:
            chunks.append(f"@{chunk_start} {' '.join(buf)}")
            buf = []
            chunk_start = start

        buf.append(text)

    if buf and chunk_start is not None:
        chunks.append(f"@{chunk_start} {' '.join(buf)}")

    return "\n".join(chunks)


def fetch_transcript(
    video_id: str,
    languages: tuple[str, ...] = ("en", "es", "uk", "ru"),
    chunk_seconds: int = 30,
) -> str:
    """Returns token-efficient transcript chunks: @SEC text"""
    api = YouTubeTranscriptApi()
    try:
        if hasattr(api, "fetch"):  # youtube-transcript-api >= 1.0
            try:
                entries = api.fetch(video_id, languages=list(languages))
            except NoTranscriptFound:
                transcript_list = api.list(video_id)
                entries = next(iter(transcript_list)).fetch()
        else:
            entries = YouTubeTranscriptApi.get_transcript(video_id, languages=list(languages))
    except TranscriptsDisabled as exc:
        raise RuntimeError(f"Subtitles are disabled for video {video_id}.") from exc
    except VideoUnavailable as exc:
        raise RuntimeError(f"Video {video_id} is unavailable or private.") from exc
    except StopIteration as exc:
        raise RuntimeError(f"No transcripts found for video {video_id}.") from exc

    return _compact_entries(entries, chunk_seconds=chunk_seconds)