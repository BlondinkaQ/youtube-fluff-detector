# YouTube Fluff Detector

Stop wasting hours on bloated YouTube podcasts, interviews, and tutorials.

**YouTube Fluff Detector** analyzes videos **using transcripts only** (zero video-frame tokens) via any OpenAI-compatible LLM API and returns:
- **Value / Fluff ratio** (adds up to 100%) + a 1-sentence verdict
- **Concrete takeaways** (facts, numbers, methods, cases) with clickable second-level timestamps
- **Fluff map** showing where ads, small talk, self-promo, and filler live

Works out of the box with **APInex**, **OpenAI**, **OpenRouter**, **Groq**, **Ollama**, and any custom OpenAI-compatible endpoint.

---

## Installation

Install directly from GitHub as a Python library and CLI tool:

```bash
pip install git+[https://github.com/BlondinkaQ/youtube-fluff-detector.git](https://github.com/BlondinkaQ/youtube-fluff-detector.git)
```

Or install globally as an isolated CLI command (recommended for everyday use):

```bash
pipx install git+[https://github.com/BlondinkaQ/youtube-fluff-detector.git](https://github.com/BlondinkaQ/youtube-fluff-detector.git)
```

To update to the latest version later:

```bash
pip install --upgrade git+[https://github.com/BlondinkaQ/youtube-fluff-detector.git](https://github.com/BlondinkaQ/youtube-fluff-detector.git)
```

---

## Quick Start (CLI)

1. Set your API key (example with APInex):

```bash
export APINEX_API_KEY="your_api_key_here"
```

2. Run `nofluff` on any YouTube link or video ID:

```bash
nofluff "[https://www.youtube.com/watch?v=n0IRinhi1Uc](https://www.youtube.com/watch?v=n0IRinhi1Uc)"
```

### More CLI Examples

```bash
# Output in English
nofluff "[https://youtu.be/n0IRinhi1Uc](https://youtu.be/n0IRinhi1Uc)" -l English

# Use OpenRouter with a specific model
export OPENROUTER_API_KEY="sk-or-..."
nofluff "[https://youtu.be/n0IRinhi1Uc](https://youtu.be/n0IRinhi1Uc)" -p openrouter -m google/gemini-2.5-flash

# Use a local Ollama model (no API key required)
nofluff "[https://youtu.be/n0IRinhi1Uc](https://youtu.be/n0IRinhi1Uc)" -p ollama -m llama3.1

# Use any custom OpenAI-compatible API
nofluff "[https://youtu.be/n0IRinhi1Uc](https://youtu.be/n0IRinhi1Uc)" -p custom --base-url "[https://api.deepseek.com/v1](https://api.deepseek.com/v1)" --api-key "sk-..." -m deepseek-chat
```

---

## Python API Usage

```python
from youtube_no_fluff import FluffAnalyzer

# Default provider (APInex, reads APINEX_API_KEY from environment)
analyzer = FluffAnalyzer(provider="apinex")
report = analyzer.analyze("[https://www.youtube.com/watch?v=n0IRinhi1Uc](https://www.youtube.com/watch?v=n0IRinhi1Uc)", output_lang="Ukrainian")
print(report)
```

Using a custom provider:

```python
from youtube_no_fluff import FluffAnalyzer

analyzer = FluffAnalyzer(
    provider="custom",
    base_url="[https://api.deepseek.com/v1](https://api.deepseek.com/v1)",
    api_key="sk-...",
    model="deepseek-chat",
)
print(analyzer.analyze("[https://youtu.be/n0IRinhi1Uc](https://youtu.be/n0IRinhi1Uc)", output_lang="English"))
```

---

## Supported Providers

| Provider | Flag (`-p`) | Default Env Variable | Default Model |
|---|---|---|---|
| APInex | `apinex` | `APINEX_API_KEY` | `free/gemini-4-hydrogen` |
| OpenAI | `openai` | `OPENAI_API_KEY` | `gpt-4o-mini` |
| OpenRouter | `openrouter` | `OPENROUTER_API_KEY` | `google/gemini-2.5-flash` |
| Groq | `groq` | `GROQ_API_KEY` | `llama-3.3-70b-versatile` |
| Ollama (local) | `ollama` | *(not required)* | `llama3.1` |
| Any other | `custom` | `LLM_API_KEY` | *(pass via `-m`)* |

---

## Example Output

```markdown
1. VERDICT: Value 45% / Fluff 55%. Business podcast with solid B2B & YouTube workflows; skip the filler and jump to timestamps.

2. VALUE (45%):
• [00:15:13](https://youtu.be/n0IRinhi1Uc?t=913) Avoid one-off agency projects; focus strictly on long-term retainers.
• [01:04:04](https://youtu.be/n0IRinhi1Uc?t=3844) Street-test first 2 minutes of video edits to fix retention drops.

3. FLUFF MAP (55%):
| Start | Min | Content |
|---|---|---|
| [00:00:00](https://youtu.be/n0IRinhi1Uc?t=0) | 3 | Intro & iPhone giveaway |
| [00:11:00](https://youtu.be/n0IRinhi1Uc?t=660) | 2 | Sponsored ad read |
```

---

## License

MIT
