"""Guion diálogo Carlos ↔ Lía + audios + overlays con fondo transparente."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from elevenlabs.client import ElevenLabs
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
MASCOT = REPO / "apps" / "mobile" / "assets" / "mascot"
OUT = ROOT / "dialogo-lia"
AUDIO = OUT / "audio"
OVERLAY = OUT / "overlay"
FFMPEG = REPO / "media" / "video-tools" / "node_modules" / "ffmpeg-static" / "ffmpeg.exe"
ENV_PATH = REPO / ".env"

# Voz usable en plan free (Diana biblioteca exige plan de pago)
VOICE_FALLBACK = "EXAVITQu4vr4xnSDxMaL"  # Sarah
MODEL = "eleven_multilingual_v2"
SAMPLE_RATE = 24000

# Diálogo Video 1 — presentación del proyecto (3 diapositivas)
DIALOGUE = [
    {
        "id": "01",
        "slide": 1,
        "who": "carlos",
        "pose": None,
        "text": (
            "Buenos días. Soy Carlos Chile, líder del Grupo 1. "
            "Presentamos el proyecto completo ILIA, de Gestión de Proyectos de Software en la ULEAM, "
            "con el docente Ing. Carlos Anchundia."
        ),
    },
    {
        "id": "02",
        "slide": 1,
        "who": "lia",
        "pose": "talk",
        "text": (
            "Hola, soy Lía. Soy la compañera de los docentes dentro de ILIA. "
            "Estoy para acompañarlos mientras practican prompts y se preparan para la próxima clase."
        ),
    },
    {
        "id": "03",
        "slide": 1,
        "who": "carlos",
        "pose": "listen",
        "text": (
            "El cliente es la Dirección de Educación Complementaria de la Alcaldía de Manta. "
            "El equipo somos Carlos Chile, Luis Figueroa, Bryan Menoscal y Miquel Muñiz. "
            "A la derecha se ve la landing real del proyecto."
        ),
    },
    {
        "id": "04",
        "slide": 2,
        "who": "lia",
        "pose": "curious",
        "text": (
            "El problema es simple: las charlas de inteligencia artificial enganchan, "
            "pero después el docente se queda solo. Falta continuidad, medición y un certificado con evidencia."
        ),
    },
    {
        "id": "05",
        "slide": 2,
        "who": "carlos",
        "pose": "listen",
        "text": (
            "ILIA responde con tres piezas: cursos prácticos, un laboratorio que evalúa prompts, "
            "y un certificado PDF verificable por código o QR. "
            "Estas capturas son del proyecto en demo: catálogo, login y ficha de curso."
        ),
    },
    {
        "id": "06",
        "slide": 2,
        "who": "lia",
        "pose": "explain",
        "text": (
            "En el laboratorio yo reviso el pedido y el resultado. "
            "Si la evaluación está en modo de prueba, no se emite certificado. Eso es una regla honesta."
        ),
    },
    {
        "id": "07",
        "slide": 3,
        "who": "carlos",
        "pose": "listen",
        "text": (
            "Cada integrante grabará su aporte en pantalla, en el orden del docente dentro de la app. "
            "Video 3, Luis: entra a la app. Video 4, Miquel: ve el curso. "
            "Video 5, yo: estudio y certifico. Video 6, Bryan: cómo se evalúa."
        ),
    },
    {
        "id": "08",
        "slide": 3,
        "who": "lia",
        "pose": "proud",
        "text": (
            "El Video 2 será la evidencia ante el cliente. "
            "Cuando junten los videos, van a ver el camino completo: entrar, estudiar, practicar y certificar. "
            "Yo los acompaño en esa ruta."
        ),
    },
    {
        "id": "09",
        "slide": 3,
        "who": "carlos",
        "pose": "happy",
        "text": "Gracias.",
    },
]


def load_env() -> None:
    if not ENV_PATH.exists():
        return
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.strip().startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


def voice_id() -> str:
    preferred = os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    # Diana (biblioteca) falla en free; usamos Sarah salvo override forzado
    if preferred and preferred != "LgkUduUnNELIv0NBU2rV":
        return preferred
    return os.environ.get("ELEVENLABS_VOICE_FALLBACK", VOICE_FALLBACK)


def tts(api: ElevenLabs, text: str, out_wav: Path) -> float:
    stream = api.text_to_speech.convert(
        voice_id=voice_id(),
        text=text,
        model_id=MODEL,
        output_format="pcm_24000",
    )
    raw = b"".join(chunk for chunk in stream if chunk)
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    sf.write(out_wav, audio, SAMPLE_RATE, subtype="PCM_16")
    return len(audio) / SAMPLE_RATE


def write_guion() -> Path:
    lines = [
        "# Guion diálogo — Carlos ↔ Lía (Video 1)",
        "",
        "Archivo PPT: `ILIA_3_Diapositivas.pptx`",
        "Audios de Lía: `dialogo-lia/audio/`",
        "Overlays transparentes: `dialogo-lia/overlay/` (WebM con alfa + PNG)",
        "",
        "Cómo grabar:",
        "1. Abre el PPT en pantalla completa.",
        "2. Tú hablas tus bloques (CARLOS).",
        "3. Cuando toca LÍA, pega el overlay correspondiente encima del video y reproduce su WAV.",
        "4. Usa los `.webm` con fondo transparente (CapCut / Premiere / DaVinci).",
        "",
        "---",
        "",
    ]
    for turn in DIALOGUE:
        who = "TÚ (Carlos)" if turn["who"] == "carlos" else "LÍA"
        pose = turn.get("pose") or "—"
        lines.append(f"### [{turn['id']}] Diapositiva {turn['slide']} · {who}")
        if turn["who"] == "lia":
            lines.append(f"Overlay: `overlay/lia_{turn['pose']}.webm` · Audio: `audio/lia_{turn['id']}.wav`")
        elif turn.get("pose"):
            lines.append(f"(Lía en pose `{pose}` en silencio, opcional: `overlay/lia_{pose}.png`)")
        else:
            lines.append("(Puedes dejar a Lía fuera o en `overlay/lia_listen.png`)")
        lines.append("")
        lines.append(f"> {turn['text']}")
        lines.append("")
    path = OUT / "GUION_DIALOGO_LIA.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    # copia raíz entrega
    (ROOT / "GUION_DIALOGO_LIA.md").write_text("\n".join(lines), encoding="utf-8")
    return path


def normalize_frames(names: list[str], size: tuple[int, int], dest: Path) -> list[Path]:
    dest.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, name in enumerate(names):
        src = MASCOT / name
        im = Image.open(src).convert("RGBA")
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        # contain
        ratio = min(size[0] / im.width, size[1] / im.height)
        nw, nh = int(im.width * ratio), int(im.height * ratio)
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x = (size[0] - nw) // 2
        y = size[1] - nh  # pies abajo
        canvas.paste(resized, (x, y), resized)
        out = dest / f"frame_{i:02d}.png"
        canvas.save(out)
        paths.append(out)
    return paths


def make_webm(frames_dir: Path, out_webm: Path, fps: int = 8) -> None:
    pattern = str(frames_dir / "frame_%02d.png")
    cmd = [
        str(FFMPEG),
        "-y",
        "-framerate",
        str(fps),
        "-i",
        pattern,
        "-c:v",
        "libvpx-vp9",
        "-pix_fmt",
        "yuva420p",
        "-auto-alt-ref",
        "0",
        "-an",
        "-loop",
        "0",
        str(out_webm),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def make_static_png(src_name: str, out_png: Path, size=(720, 960)) -> None:
    im = Image.open(MASCOT / src_name).convert("RGBA")
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    ratio = min(size[0] / im.width, size[1] / im.height)
    nw, nh = int(im.width * ratio), int(im.height * ratio)
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((size[0] - nw) // 2, size[1] - nh), resized)
    canvas.save(out_png)


def build_overlays() -> dict[str, str]:
    OVERLAY.mkdir(parents=True, exist_ok=True)
    size = (720, 960)
    tmp = OVERLAY / "_frames"
    # talking loop
    talk_names = ["lia-talk.png", "lia-talk-2.png", "lia-talk-3.png", "lia-talk-4.png", "lia-talk-3.png", "lia-talk-2.png"]
    frames = normalize_frames(talk_names, size, tmp / "talk")
    talk_webm = OVERLAY / "lia_talk.webm"
    make_webm(tmp / "talk", talk_webm, fps=7)
    # also export first talk frame as png
    make_static_png("lia-talk.png", OVERLAY / "lia_talk.png", size)

    pose_map = {
        "listen": "lia-listen.png",
        "curious": "lia-curious.png",
        "explain": "lia-explain.png",
        "proud": "lia-proud.png",
        "happy": "lia-happy.png",
        "show": "lia-show.png",
        "think": "lia-think.png",
    }
    built = {"talk": str(talk_webm.name)}
    for pose, file in pose_map.items():
        if not (MASCOT / file).exists():
            continue
        png = OVERLAY / f"lia_{pose}.png"
        make_static_png(file, png, size)
        # short 2-frame "breathing" webm from same image scaled slightly
        d = tmp / pose
        d.mkdir(parents=True, exist_ok=True)
        base = Image.open(png).convert("RGBA")
        for i, scale in enumerate((1.0, 1.015, 1.0, 0.99)):
            w, h = int(base.width * scale), int(base.height * scale)
            frame = Image.new("RGBA", size, (0, 0, 0, 0))
            resized = base.resize((w, h), Image.Resampling.LANCZOS)
            frame.paste(resized, ((size[0] - w) // 2, size[1] - h), resized)
            frame.save(d / f"frame_{i:02d}.png")
        webm = OVERLAY / f"lia_{pose}.webm"
        make_webm(d, webm, fps=4)
        built[pose] = webm.name
    return built


def main() -> None:
    load_env()
    OUT.mkdir(parents=True, exist_ok=True)
    AUDIO.mkdir(parents=True, exist_ok=True)
    OVERLAY.mkdir(parents=True, exist_ok=True)

    guion = write_guion()
    print(f"OK guion {guion}")

    if not FFMPEG.exists():
        raise SystemExit(f"Falta ffmpeg: {FFMPEG}")

    overlays = build_overlays()
    print(f"OK overlays {overlays}")

    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise SystemExit("Falta ELEVENLABS_API_KEY en .env")
    api = ElevenLabs(api_key=key)

    timeline = []
    for turn in DIALOGUE:
        entry = {
            "id": turn["id"],
            "slide": turn["slide"],
            "who": turn["who"],
            "pose": turn.get("pose"),
            "text": turn["text"],
        }
        if turn["who"] == "lia":
            wav = AUDIO / f"lia_{turn['id']}.wav"
            dur = tts(api, turn["text"], wav)
            entry["audio"] = f"audio/{wav.name}"
            entry["duration_s"] = round(dur, 2)
            entry["overlay"] = f"overlay/lia_{turn['pose']}.webm"
            print(f"OK audio {wav.name} · {dur:.1f}s")
        timeline.append(entry)

    (OUT / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")

    # copia a Descargas
    downloads = Path(r"C:\Users\carlo\Downloads\ILIA_Dialogo_Lia")
    downloads.mkdir(parents=True, exist_ok=True)
    for src in [guion, OUT / "timeline.json"]:
        (downloads / src.name).write_bytes(src.read_bytes())
    for folder in (AUDIO, OVERLAY):
        dest = downloads / folder.name
        dest.mkdir(exist_ok=True)
        for f in folder.iterdir():
            if f.is_file() and f.suffix.lower() in {".wav", ".webm", ".png", ".md", ".json"}:
                (dest / f.name).write_bytes(f.read_bytes())
    print(f"OK carpeta {downloads}")


if __name__ == "__main__":
    main()
