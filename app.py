"""Web app for the Voice TTS engine.

Run: uvicorn app:app --host 127.0.0.1 --port 8000
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from voice_tts import get_engine

app = FastAPI(title="Voice", version="1.0.0")
_STATIC = Path(__file__).resolve().parent / "voice_tts" / "static"


class SynthesizeRequest(BaseModel):
    text: str = Field(min_length=1)
    voice: str = "af_heart"
    speed: float = Field(default=1.0, ge=0.5, le=2.0)
    lang: str | None = None


@app.get("/")
def index() -> FileResponse:
    return FileResponse(_STATIC / "index.html")


@app.get("/api/voices")
def list_voices() -> dict:
    engine = get_engine()
    return {"voices": engine.voices(), "languages": engine.languages()}


@app.post("/api/synthesize")
def synthesize(req: SynthesizeRequest) -> Response:
    engine = get_engine()
    try:
        wav = engine.synthesize_to_wav(
            req.text, voice=req.voice, speed=req.speed, lang=req.lang
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(
        content=wav,
        media_type="audio/wav",
        headers={"Content-Disposition": 'attachment; filename="speech.wav"'},
    )


@app.get("/api/sample")
def sample(voice: str = "af_heart", speed: float = 1.0) -> Response:
    engine = get_engine()
    text = f"Hello, this is the {voice.replace('_', ' ')} voice."
    try:
        wav = engine.synthesize_to_wav(text, voice=voice, speed=speed)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(content=wav, media_type="audio/wav")
