import os
from dataclasses import dataclass
from openai import OpenAI, OpenAIError
from .transcript import extract_video_id, fetch_transcript

PROVIDERS: dict[str, dict[str, str]] = {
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

SYSTEM_PROMPT = """Analyze the YouTube transcript ONLY. Telegraphic style, no intro/outro.
Output language: {output_lang}.
All timestamps MUST be clickable links in seconds: [HH:MM:SS](https://youtu.be/{video_id}?t=SEC).

Output 3 blocks:
1. VERDICT: Value X% / Fluff Y% (sum=100%). 1 sentence: topic + worth watching?
2. VALUE (X%): concrete facts, numbers, methods, cases, arguments only. Format: • [link] Point (max 15 words).
3. FLUFF MAP (Y%): table | Start (link) | Min | Content (2-4 words) |. Include ads, small talk, repeats, self-promo, filler."""


@dataclass
class FluffAnalyzer:
    provider: str = "apinex"
    api_key: str | None = None
    base_url: str | None = None
    model: str | None = None
    timeout: float = 45.0
    max_retries: int = 0
    temperature: float = 0.2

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

        self.model = self.model or preset.get("default_model")
        if not self.model:
            raise ValueError("model is required.")

        self.client = OpenAI(
            api_key=resolved_key,
            base_url=resolved_base_url,
            timeout=self.timeout,
            max_retries=self.max_retries,
        )

    def analyze(
        self,
        url: str,
        output_lang: str = "Ukrainian",
        transcript_langs: tuple[str, ...] = ("uk", "ru", "en"),
    ) -> str:
        video_id = extract_video_id(url)
        transcript = fetch_transcript(video_id, languages=transcript_langs)

        system_msg = SYSTEM_PROMPT.format(output_lang=output_lang, video_id=video_id)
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

        return response.choices[0].message.content