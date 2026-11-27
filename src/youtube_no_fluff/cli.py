import argparse
import sys
from .analyzer import FluffAnalyzer


def main() -> None:
    parser = argparse.ArgumentParser(description="YouTube fluff detector (transcript-only)")
    parser.add_argument("url", help="YouTube video URL or ID")
    parser.add_argument("-p", "--provider", default="apinex", help="apinex, openai, openrouter, groq, ollama, custom")
    parser.add_argument("-m", "--model", default=None, help="Model name override")
    parser.add_argument("--base-url", default=None, help="Custom OpenAI-compatible base URL")
    parser.add_argument("--api-key", default=None, help="API key (or use env var)")
    parser.add_argument(
        "-l",
        "--lang",
        default="English",
        help="Output language: en/English (default), es/Spanish, uk/Ukrainian, ru/Russian",
    )
    args = parser.parse_args()

    try:
        analyzer = FluffAnalyzer(
            provider=args.provider,
            model=args.model,
            base_url=args.base_url,
            api_key=args.api_key,
        )
        print(analyzer.analyze(args.url, output_lang=args.lang))
    except Exception as exc:
        raise SystemExit(f"Error: {exc}") from exc


if __name__ == "__main__":
    main()