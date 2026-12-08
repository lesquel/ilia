"""Narración con voz personalizada vía ElevenLabs.

Misma salida que generate_module_voices / clone_voice_qwen:
  <slug>.wav (24 kHz mono) + <slug>-boundaries.json

Requiere:
  ELEVENLABS_API_KEY
  ELEVENLABS_VOICE_ID   (voz ya clonada en tu cuenta)
  opcional: ELEVENLABS_MODEL_ID  (default eleven_multilingual_v2)

Uso:
  set ELEVENLABS_API_KEY=...
  set ELEVENLABS_VOICE_ID=...
  set ILIA_COURSE_DIR=media/cursos/introduccion-ia-docentes
  python media/video-tools/eleven_voice.py modulo-2-pedido-claro

Para listar voces de la cuenta:
  python media/video-tools/eleven_voice.py --list-voices

Para clonar una voz desde un WAV de referencia (Instant Voice Clone):
  python media/video-tools/eleven_voice.py --clone ruta/referencia.wav "Nombre de la voz"
  (imprime el voice_id; guárdalo en ELEVENLABS_VOICE_ID)
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys

import numpy as np
import soundfile as sf
from elevenlabs.client import ElevenLabs

SAMPLE_RATE = 24000
PAUSE = 0.3
DEFAULT_MODEL = "eleven_multilingual_v2"


def client() -> ElevenLabs:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise SystemExit(
            "Falta ELEVENLABS_API_KEY. Crea una clave en https://elevenlabs.io "
            "y expórtala en el entorno o en .env"
        )
    return ElevenLabs(api_key=key)


def list_voices() -> None:
    voices = client().voices.get_all().voices
    for v in voices:
        labels = getattr(v, "labels", None) or {}
        lang = labels.get("language") or labels.get("accent") or ""
        print(f"{v.voice_id}  ·  {v.name}" + (f"  ({lang})" if lang else ""))


def clone_voice(ref_path: pathlib.Path, name: str) -> str:
    if not ref_path.exists():
        raise SystemExit(f"No existe el audio de referencia: {ref_path}")
    with ref_path.open("rb") as f:
        voice = client().voices.ivc.create(name=name, files=[f])
    voice_id = voice.voice_id
    print(f"Voz clonada: {name}")
    print(f"ELEVENLABS_VOICE_ID={voice_id}")
    print("Guarda ese ID en tu .env y vuelve a correr la narración.")
    return voice_id


def synthesize_sentence(api: ElevenLabs, voice_id: str, text: str, model_id: str) -> np.ndarray:
    stream = api.text_to_speech.convert(
        voice_id=voice_id,
        text=text,
        model_id=model_id,
        output_format="pcm_24000",
    )
    chunks = []
    for chunk in stream:
        if chunk:
            chunks.append(chunk)
    raw = b"".join(chunks)
    # pcm_24000 = int16 mono little-endian
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return audio


def narrate_module(slug: str) -> None:
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    if not voice_id:
        raise SystemExit(
            "Falta ELEVENLABS_VOICE_ID. Lista voces con --list-voices "
            "o clona una con --clone referencia.wav \"Nombre\""
        )
    model_id = os.environ.get("ELEVENLABS_MODEL_ID", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    root = pathlib.Path(os.environ.get("ILIA_COURSE_DIR", ".")).resolve()
    modules_path = root / "videos-modulos.json"
    if not modules_path.exists():
        raise SystemExit(f"No encuentro {modules_path}. Define ILIA_COURSE_DIR.")

    modules = {item["slug"]: item for item in json.loads(modules_path.read_text(encoding="utf-8"))}
    if slug not in modules:
        raise SystemExit(f"Módulo desconocido: {slug}")

    narration = modules[slug]["narration"].strip()
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", narration) if part.strip()]
    api = client()

    parts: list[np.ndarray] = []
    boundaries = []
    cursor = 0.0
    for index, sentence in enumerate(sentences):
        wav = synthesize_sentence(api, voice_id, sentence, model_id)
        duration = len(wav) / SAMPLE_RATE
        boundaries.append({"offset": cursor, "duration": duration, "text": sentence})
        parts.append(wav)
        cursor += duration
        if index < len(sentences) - 1:
            gap = np.zeros(round(PAUSE * SAMPLE_RATE), dtype=np.float32)
            parts.append(gap)
            cursor += len(gap) / SAMPLE_RATE
        print(f"  [{index + 1}/{len(sentences)}] {duration:.1f}s · {sentence[:60]}")

    out_wav = root / f"{slug}.wav"
    out_bounds = root / f"{slug}-boundaries.json"
    sf.write(out_wav, np.concatenate(parts), SAMPLE_RATE, subtype="PCM_16")
    out_bounds.write_text(json.dumps(boundaries, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {out_wav.name} · {cursor:.1f}s · voz {voice_id[:8]}…")


def main(argv: list[str]) -> None:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return
    if argv[0] == "--list-voices":
        list_voices()
        return
    if argv[0] == "--clone":
        if len(argv) < 3:
            raise SystemExit("Uso: --clone <referencia.wav> \"Nombre de la voz\"")
        clone_voice(pathlib.Path(argv[1]), argv[2])
        return
    narrate_module(argv[0])


if __name__ == "__main__":
    main(sys.argv[1:])
