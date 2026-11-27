import os
import re
from dataclasses import dataclass
from openai import OpenAI, OpenAIError
from .transcript import extract_video_id, fetch_transcript

PROVIDERS: dict[str, dict[str, str]] = {
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "env_key": "GEMINI_API_KEY",
        "default_model": "gemini-2.5-flash",
    },
    "apinex": {
        "base_url": "https://api.apinex.bond/v1",
        "env_key": "APINEX_API_KEY",
        "default_model": "free/gemini-4-hydrogen",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "env_key": "OPENAI_API_KEY",
        "default_model": "gpt-4o-mini",
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "env_key": "OPENROUTER_API_KEY",
        "default_model": "google/gemini-2.5-flash",
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "env_key": "GROQ_API_KEY",
        "default_model": "llama-3.3-70b-versatile",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "env_key": "OLLAMA_API_KEY",
        "default_model": "llama3.1",
    },
}

SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "english": "English",
    "es": "Spanish",
    "spanish": "Spanish",
    "español": "Spanish",
    "uk": "Ukrainian",
    "ua": "Ukrainian",
    "ukrainian": "Ukrainian",
    "ru": "Russian",
    "russian": "Russian",
}

DEFAULT_TRANSCRIPT_LANGS: tuple[str, ...] = ("en", "es", "uk", "ru")

SYSTEM_PROMPT = """Ruthless signal-to-noise filter on tangible human progress. Transcript ONLY. Telegraphic, no intro/outro.
Language: {output_lang}. Copy timestamps ONLY as @SEC from transcript (never write URLs).

ABSOLUTE VALUE (not relative to video): ONLY concrete, non-obvious, reproducible progress in:
1. Intellect: hard science, math, engineering, verified mechanisms.
2. Body: evidence-based training, biomechanics, physiology, medical/nutrition protocols.
3. Leverage: code, tools, automation, AI/software workflows scaling output.
4. Humanity: real research, scalable inventions, high-impact problem solving.

LITMUS: Concrete mechanism/protocol/tool/breakthrough? If NO -> FLUFF.
FLUFF (0%): life/relationship/therapy stories, gossip, venting, platitudes ("eat well", "set boundaries"), trivia, ads, promo, repeats. Lifestyle/talk shows = 0-5% Value. Never inflate politely; output "None." if nothing passes.
Calculate % strictly by runtime share.

Output:
1. VERDICT: Value X% / Fluff Y% (sum=100%). 1 blunt sentence: what it is + worth watching?
2. VALUE (X%): max 10 items. `• @SEC Concrete mechanism (<=12 words)` or `None.`
3. FLUFF MAP (Y%): max 6 merged blocks covering full runtime. Table `| Start | Min | Content (2-4w) |` using @SEC."""


def _normalize_language(lang: str) -> str:
    resolved = SUPPORTED_LANGUAGES.get(lang.strip().lower())
    if not resolved:
        raise ValueError(
            f"Unsupported language '{lang}'. Supported: English (en), Spanish (es), Ukrainian (uk), Russian (ru)."
        )
    return resolved


def _expand_timestamps(text: str, video_id: str) -> str:
    def _replace(match: re.Match[str]) -> str:
        sec = int(match.group(1))
        h, rem = divmod(sec, 3600)
        m, s = divmod(rem, 60)
        label = f"{h:02d}:{m:02d}:{s:02d}"
        return f"[{label}](https://youtu.be/{video_id}?t={sec})"

    return re.sub(r"(?<!\w)@(\d+)\b", _replace, text)


@dataclass
class FluffAnalyzer:
    provider: str = "gemini"
    api_key: str | None = None
    base_url: str | None = None
    model: str | None = None
    timeout: float = 120.0
    max_retries: int = 3
    temperature: float = 0.1
    chunk_seconds: int = 30

    def __post_init__(self) -> None:
        preset = PROVIDERS.get(self.provider, {})
        resolved_base_url = self.base_url or preset.get("base_url")
        env_var = preset.get("env_key", "LLM_API_KEY")
        resolved_key = (self.api_key or os.environ.get(env_var, "")).strip()

        if self.provider == "ollama" and not resolved_key:
            resolved_key = "ollama"
        if not resolved_key:
            raise ValueError(f"API key missing. Pass api_key or set {env_var}.")
        if not resolved_base_url:
            raise ValueError("base_url is required for custom providers.")

        raw_model = self.model or preset.get("default_model")
        if not raw_model:
            raise ValueError("model is required.")
        self.model = raw_model.removeprefix("models/")

        self.client = OpenAI(
            api_key=resolved_key,
            base_url=resolved_base_url,
            timeout=self.timeout,
            max_retries=self.max_retries,
        )

    def analyze(
        self,
        url: str,
        output_lang: str = "English",
        transcript_langs: tuple[str, ...] = DEFAULT_TRANSCRIPT_LANGS,
    ) -> str:
        resolved_lang = _normalize_language(output_lang)
        video_id = extract_video_id(url)
        transcript = fetch_transcript(
            video_id,
            languages=transcript_langs,
            chunk_seconds=self.chunk_seconds,
        )

        system_msg = SYSTEM_PROMPT.format(output_lang=resolved_lang)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": transcript},
                ],
                temperature=self.temperature,
            )
        except OpenAIError as exc:
            raise RuntimeError(f"{self.provider} request failed: {exc}") from exc

        if not response.choices or not response.choices[0].message.content:
            raise RuntimeError(f"{self.provider} returned empty response")

        return _expand_timestamps(response.choices[0].message.content, video_id)