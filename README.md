# YouTube Fluff Detector

Stop wasting hours on bloated YouTube podcasts, interviews, and talks.

**YouTube Fluff Detector** is a ruthless signal-to-noise filter that analyzes videos **using transcripts only** (compact timestamp chunks, zero video-frame tokens) via any OpenAI-compatible LLM API and evaluates content strictly on tangible progress (intellect, physical development, automation/leverage, and human progress):

- **Value / Fluff ratio** (adds up to 100%) + a blunt 1-sentence verdict
- **Concrete takeaways** (mechanisms, protocols, tools, research) with clickable second-level timestamps
- **Fluff map** covering the full runtime (padding, metaphors, ads, small talk, repeats)

Works out of the box with **Google Gemini**, **APInex**, **OpenAI**, **OpenRouter**, **Groq**, **Ollama**, and any custom OpenAI-compatible endpoint.

---

## Installation

Install directly from GitHub as a Python library and CLI tool:

```bash
pip install git+https://github.com/BlondinkaQ/youtube-fluff-detector.git
```

Or install globally as an isolated CLI command (recommended for everyday use):

```bash
pipx install git+https://github.com/BlondinkaQ/youtube-fluff-detector.git
```

To update to the latest version later:

```bash
pip install --upgrade --force-reinstall --no-deps git+https://github.com/BlondinkaQ/youtube-fluff-detector.git
```

---

## Quick Start (CLI)

1. Set your API key (default provider is **Google Gemini**):

```bash
export GEMINI_API_KEY="your_api_key_here"
```

2. Run `nofluff` on any YouTube link or video ID:

```bash
nofluff "https://www.youtube.com/watch?v=5MuIMqhT8DM"
```

### More CLI Examples

```bash
# Output in Ukrainian (supported: en, es, uk, ru; default: en)
nofluff "https://youtu.be/5MuIMqhT8DM" -l uk

# Output in Spanish
nofluff "https://youtu.be/5MuIMqhT8DM" -l es

# Use OpenRouter with a specific model
export OPENROUTER_API_KEY="sk-or-..."
nofluff "https://youtu.be/5MuIMqhT8DM" -p openrouter -m google/gemini-2.5-flash

# Use a local Ollama model (no API key required)
nofluff "https://youtu.be/5MuIMqhT8DM" -p ollama -m llama3.1

# Use a custom OpenAI-compatible endpoint
nofluff "https://youtu.be/5MuIMqhT8DM" -p custom \
  --base-url "https://generativelanguage.googleapis.com/v1beta/openai/" \
  --api-key "YOUR API KEY" \
  -m gemini-4-hydrogen
```

---

## Python API Usage

Using a custom endpoint and specific model:

```python
from youtube_no_fluff import FluffAnalyzer

analyzer = FluffAnalyzer(
    provider="custom",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    model="gemini-4-hydrogen",
    api_key="YOUR API KEY",
    timeout=120.0,
)

print(analyzer.analyze("https://www.youtube.com/watch?v=5MuIMqhT8DM", output_lang="en"))
```

Using the built-in `gemini` preset (reads `GEMINI_API_KEY` from environment):

```python
from youtube_no_fluff import FluffAnalyzer

analyzer = FluffAnalyzer(provider="gemini", model="gemini-4-hydrogen")
report = analyzer.analyze("https://www.youtube.com/watch?v=5MuIMqhT8DM", output_lang="en")
print(report)
```

---

## Supported Providers

| Provider | Flag (`-p`) | Default Env Variable | Default Model |
|---|---|---|---|
| Google Gemini | `gemini` *(default)* | `GEMINI_API_KEY` | `gemini-2.5-flash` |
| APInex | `apinex` | `APINEX_API_KEY` | `free/gemini-4-hydrogen` |
| OpenAI | `openai` | `OPENAI_API_KEY` | `gpt-4o-mini` |
| OpenRouter | `openrouter` | `OPENROUTER_API_KEY` | `google/gemini-2.5-flash` |
| Groq | `groq` | `GROQ_API_KEY` | `llama-3.3-70b-versatile` |
| Ollama (local) | `ollama` | *(not required)* | `llama3.1` |
| Any other | `custom` | `LLM_API_KEY` | *(pass via `-m` / `model`)* |

---

## Supported Output Languages

Pass via `-l` in CLI or `output_lang` in Python:

- **English** *(default)*: `en`, `English`
- **Spanish**: `es`, `Spanish`
- **Ukrainian**: `uk`, `ua`, `Ukrainian`
- **Russian**: `ru`, `Russian`

---

## Example Output

Output generated for [`https://www.youtube.com/watch?v=5MuIMqhT8DM`](https://www.youtube.com/watch?v=5MuIMqhT8DM):

```markdown
1. VERDICT: Value 40% / Fluff 60%. A pop-science TED talk summarizing clinical sleep-deprivation mechanisms and basic sleep hygiene, heavily padded with metaphors and soapboxing; worth skimming for mechanisms, skippable as a watch.

2. VALUE (40%):
- [00:00:00](https://youtu.be/5MuIMqhT8DM?t=0) Sleep under five hours shrinks testicles, ages testosterone by ten years.
- [00:02:36](https://youtu.be/5MuIMqhT8DM?t=156) Sleep deprivation shuts down hippocampus, causing 40% memory encoding deficit.
- [00:04:41](https://youtu.be/5MuIMqhT8DM?t=281) Deep-sleep slow waves and spindles transfer memories to long-term storage.
- [00:07:15](https://youtu.be/5MuIMqhT8DM?t=435) Synced direct current stimulation amplifies deep-sleep waves, doubling memory benefit.
- [00:08:49](https://youtu.be/5MuIMqhT8DM?t=529) Losing one hour sleep (DST) spikes heart attacks 24%; gaining drops 21%.
- [00:10:29](https://youtu.be/5MuIMqhT8DM?t=629) Single four-hour sleep night cuts natural killer cell activity by 70%.
- [00:12:35](https://youtu.be/5MuIMqhT8DM?t=755) Week of six-hour sleep alters 711 genes: suppresses immunity, upregulates inflammation/tumors.
- [00:14:09](https://youtu.be/5MuIMqhT8DM?t=849) Maintain daily sleep regularity; keep room 65°F/18°C for core temperature drop.
- [00:18:15](https://youtu.be/5MuIMqhT8DM?t=1095) Leave bed when awake to break bedroom-wakefulness neural association.

3. FLUFF MAP (60%):
| Start | Min | Content (2-4w) |
| --- | --- | --- |
| [00:00:00](https://youtu.be/5MuIMqhT8DM?t=0) | 2.6 | Intro jokes, study setup |
| [00:02:36](https://youtu.be/5MuIMqhT8DM?t=156) | 4.7 | Memory studies, dementia framing |
| [00:07:15](https://youtu.be/5MuIMqhT8DM?t=435) | 3.2 | tDCS, DST, immune metaphors |
| [00:10:29](https://youtu.be/5MuIMqhT8DM?t=629) | 3.7 | Cancer, mortality, gene rhetoric |
| [00:14:09](https://youtu.be/5MuIMqhT8DM?t=849) | 4.1 | Sleep tips, soapbox rant |
| [00:18:15](https://youtu.be/5MuIMqhT8DM?t=1095) | 0.8 | Insomnia protocol, Q&A outro |
```

---

## License

MIT
