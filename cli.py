"""Command line interface for Voice TTS.

Examples:
  python cli.py "Hello world" -o hello.wav
  python cli.py --file book.txt --voice am_michael --speed 1.2 -o book.wav
  python cli.py --list-voices
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from voice_tts import get_engine


def main() -> int:
    parser = argparse.ArgumentParser(description="Realistic offline text-to-speech (Kokoro-82M)")
    parser.add_argument("text", nargs="*", help="Text to speak (or use --file)")
    parser.add_argument("--file", type=Path, help="Read text from a file (any length)")
    parser.add_argument("--voice", default="af_heart", help="Voice id (see --list-voices)")
    parser.add_argument("--lang", default=None, help="Language code, e.g. en-us, es, fr-fr")
    parser.add_argument("--speed", type=float, default=1.0, help="Speech speed, 0.5 to 2.0")
    parser.add_argument("-o", "--out", type=Path, default=Path("output/speech.wav"))
    parser.add_argument("--list-voices", action="store_true", help="List available voices and exit")
    args = parser.parse_args()

    engine = get_engine()

    if args.list_voices:
        current_lang = None
        for voice in engine.voices():
            if voice["language"] != current_lang:
                current_lang = voice["language"]
                print(f"\n{current_lang}:")
            print(f"  {voice['id']:<14} {voice['gender']}")
        return 0

    if args.file:
        text = args.file.read_text(encoding="utf-8")
    elif args.text:
        text = " ".join(args.text)
    else:
        parser.error("provide text or --file")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    wav = engine.synthesize_to_wav(text, voice=args.voice, speed=args.speed, lang=args.lang)
    args.out.write_bytes(wav)
    print(f"wrote {args.out} ({len(wav) / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
