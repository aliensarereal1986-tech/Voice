# Voice

Realistic, unrestricted text-to-speech powered by [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) running fully offline via ONNX.

- **Unlimited length** — paste a sentence or a whole book; long text is chunked into sentences and stitched into one continuous WAV automatically.
- **54 voices across 9 languages** — American/British English, Spanish, French, Hindi, Italian, Brazilian Portuguese, Japanese, Mandarin.
- **Full voice control** — pick any voice, override the language, and dial speech speed from 0.5× to 2×.
- **No limits, no accounts** — no API keys, quotas, or per-character costs. The model (~330 MB) downloads once, then everything runs on your own CPU.

## Quickstart

```bash
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000, type or paste text, pick a voice, press **Generate speech**. The first run downloads the model automatically.

## Command line

```bash
python cli.py "Hello world" -o hello.wav
python cli.py --file book.txt --voice am_michael --speed 1.2 -o book.wav
python cli.py --list-voices
```

## Python API

```python
from voice_tts import get_engine

engine = get_engine()
wav = engine.synthesize_to_wav("Hello from Voice!", voice="af_heart", speed=1.0)
open("hello.wav", "wb").write(wav)
```

## HTTP API

| Method | Path | Description |
|---|---|---|
| GET | `/api/voices` | List voices and languages |
| GET | `/api/sample?voice=af_heart` | Short preview sample of a voice |
| POST | `/api/synthesize` | JSON body `{text, voice, speed, lang}` → `audio/wav` |

## Web UI

The app serves a browser UI at `/` with a character-unlimited text area, voice picker grouped by language, per-voice instant preview, speed slider, inline playback, and WAV download.

## Language support

Voices are named `<language><gender>_<name>`, e.g. `af_heart` = American English, female. Language is derived from the voice automatically; you can override it with `--lang` / the UI dropdown.

Note: Japanese (`jf_*`, `jm_*`) and Mandarin (`zf_*`, `zm_*`) voices need the G2P extras:

```bash
pip install "misaki[ja]" "misaki[zh]"
```

## Model storage

Model files are cached in `models/` (override with the `VOICE_MODELS_DIR` environment variable). Delete that folder to force a re-download.

## Files

- `app.py` — FastAPI web app and HTTP API
- `cli.py` — command line interface
- `voice_tts/engine.py` — engine wrapper, model bootstrap, synthesis
- `voice_tts/languages.py` — language/voice metadata
- `voice_tts/static/index.html` — web UI
