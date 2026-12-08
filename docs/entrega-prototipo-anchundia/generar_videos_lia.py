"""Videos de Lía: fondo transparente, movimiento suave, sin pico bugeado."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
MASCOT = REPO / "apps" / "mobile" / "assets" / "mascot"
DIALOG = ROOT / "dialogo-lia"
AUDIO = DIALOG / "audio"
OUT = DIALOG / "videos"
DOWNLOADS = Path(r"C:\Users\carlo\Downloads\ILIA_Dialogo_Lia")
FFMPEG = REPO / "media" / "video-tools" / "node_modules" / "ffmpeg-static" / "ffmpeg.exe"

# Horizontal (16:9) para overlay sobre PPT / grabación de pantalla
SIZE = (1920, 1080)
FPS = 30

# Orden ping-pong para el ciclo corporal
TALK = [
    "lia-talk.png",
    "lia-talk-2.png",
    "lia-talk-3.png",
    "lia-talk-4.png",
    "lia-talk-3.png",
    "lia-talk-2.png",
]

CLIPS = [
    {"id": "02", "wav": "lia_02.wav", "intro": "lia-happy.png", "outro": "lia-listen.png", "title": "Lía se presenta"},
    {"id": "04", "wav": "lia_04.wav", "intro": "lia-curious.png", "outro": "lia-think.png", "title": "Lía explica el problema"},
    {"id": "06", "wav": "lia_06.wav", "intro": "lia-explain.png", "outro": "lia-show.png", "title": "Lía habla del laboratorio"},
    {"id": "08", "wav": "lia_08.wav", "intro": "lia-proud.png", "outro": "lia-celebrate.png", "title": "Lía cierra la ruta"},
]


def remove_blue_square(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    blue = (a > 200) & (b > 140) & (b > r + 40) & (b > g + 30) & (r < 120)
    if not blue.any():
        return im
    ys, xs = np.where(blue)
    h, w = a.shape
    samples = []
    pad = 8
    for y, x in zip(ys[:: max(1, len(ys) // 50)], xs[:: max(1, len(xs) // 50)]):
        y0, y1 = max(0, y - pad), min(h, y + pad + 1)
        x0, x1 = max(0, x - pad), min(w, x + pad + 1)
        patch = arr[y0:y1, x0:x1]
        mask = ~blue[y0:y1, x0:x1] & (patch[:, :, 3] > 200)
        if mask.any():
            samples.append(patch[mask])
    fill = (
        np.median(np.concatenate(samples, axis=0), axis=0).astype(np.uint8)
        if samples
        else np.array([210, 210, 210, 255], dtype=np.uint8)
    )
    arr[blue] = fill
    return Image.fromarray(arr, "RGBA")


def fit_rgba(src: Path, size=SIZE) -> Image.Image:
    """Lía abajo-derecha en lienzo horizontal transparente (no llena todo el frame)."""
    im = remove_blue_square(Image.open(src).convert("RGBA"))
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    # ~42% del alto del frame → se ve bien sobre PPT 16:9
    target_h = int(size[1] * 0.78)
    ratio = target_h / im.height
    nw, nh = max(1, int(im.width * ratio)), max(1, int(im.height * ratio))
    # no que sobrepase ~38% del ancho
    max_w = int(size[0] * 0.38)
    if nw > max_w:
        ratio = max_w / im.width
        nw, nh = max(1, int(im.width * ratio)), max(1, int(im.height * ratio))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    margin_x, margin_y = int(size[0] * 0.04), int(size[1] * 0.03)
    x = size[0] - nw - margin_x
    y = size[1] - nh - margin_y
    canvas.paste(resized, (x, y), resized)
    return canvas


def ease_smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def blend(a: Image.Image, b: Image.Image, t: float) -> Image.Image:
    return Image.blend(a, b, ease_smooth(t))


def soft_sway(base: Image.Image, t: float, energy: float) -> Image.Image:
    """Balanceo suave de cuerpo (pocos píxeles)."""
    amp = 1.6 + 1.4 * energy
    dy = int(math.sin(t * 2 * math.pi * 0.55) * amp)
    dx = int(math.sin(t * 2 * math.pi * 0.28 + 0.4) * (amp * 0.4))
    # ligera respiración (escala casi imperceptible)
    scale = 1.0 + 0.008 * math.sin(t * 2 * math.pi * 0.4) + 0.01 * energy
    w, h = base.size
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    scaled = base.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ox = (w - nw) // 2 + dx
    oy = (h - nh) // 2 + dy
    out.paste(scaled, (ox, oy), scaled)
    return out


def find_beak_roi(im: Image.Image) -> tuple[int, int, int, int] | None:
    """ROI del pico (caja chica entre/bajo los ojos). Sin redibujar geometría."""
    arr = np.array(im)
    a = arr[:, :, 3] > 200
    dark = a & (arr[:, :, 0] < 50) & (arr[:, :, 1] < 50) & (arr[:, :, 2] < 50)
    ys, xs = np.where(a)
    if len(xs) < 50:
        return None
    top, bottom, left, right = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    bw, bh = right - left, bottom - top
    # zona facial media-alta
    y0 = top + int(bh * 0.22)
    y1 = top + int(bh * 0.40)
    x0 = left + int(bw * 0.22)
    x1 = left + int(bw * 0.55)
    region = dark[y0:y1, x0:x1]
    if region.sum() < 8:
        return None
    ry, rx = np.where(region)
    # quedarnos con la parte baja de esa región (= pico, no ojos)
    cut = np.percentile(ry, 60)
    keep = ry >= cut
    if not keep.any():
        return None
    cx = x0 + int(np.median(rx[keep]))
    cy = y0 + int(np.percentile(ry[keep], 70))
    rw = max(14, int(bw * 0.07))
    rh = max(12, int(bh * 0.055))
    return cx - rw, cy - rh // 2, cx + rw, cy + rh


def gentle_beak(im: Image.Image, open_amt: float, roi: tuple[int, int, int, int] | None) -> Image.Image:
    """Abre el pico con un estirón vertical mínimo del ROI original (sin polígonos)."""
    if roi is None or open_amt < 0.04:
        return im
    x0, y0, x1, y1 = roi
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(im.width, x1), min(im.height, y1)
    if x1 - x0 < 8 or y1 - y0 < 6:
        return im

    out = im.copy()
    crop = im.crop((x0, y0, x1, y1))
    # abrir = estirar un poco hacia abajo (máx ~18%)
    stretch = 1.0 + 0.18 * max(0.0, min(1.0, open_amt))
    nw, nh = crop.width, max(1, int(crop.height * stretch))
    stretched = crop.resize((nw, nh), Image.Resampling.LANCZOS)
    # centrar horizontal; anclar arriba para que “baje” la mandíbula
    paste_x = x0 + (crop.width - nw) // 2
    paste_y = y0
    # limpiar ROI original con transparencia y pegar estirado
    clear = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    out.paste(clear, (x0, y0))
    out.paste(stretched, (paste_x, paste_y), stretched)
    return out


def audio_envelope(wav_path: Path, n_frames: int) -> np.ndarray:
    audio, _rate = sf.read(str(wav_path), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    samples_per = max(1, len(audio) // n_frames)
    env = np.zeros(n_frames, dtype=np.float32)
    for i in range(n_frames):
        chunk = audio[i * samples_per : (i + 1) * samples_per]
        if len(chunk):
            env[i] = float(np.sqrt(np.mean(chunk * chunk)))
    # suavizado fuerte (más natural)
    for k in (7, 5):
        kernel = np.ones(k, dtype=np.float32) / k
        env = np.convolve(env, kernel, mode="same")
    peak = float(np.percentile(env, 95)) or 1.0
    env = np.clip(env / peak, 0.0, 1.0)
    # umbral suave
    env = np.maximum(0.0, (env - 0.06) / 0.94)
    return env.astype(np.float32)


def render_clip(clip: dict) -> Path:
    wav_path = AUDIO / clip["wav"]
    if not wav_path.exists():
        raise SystemExit(f"Falta audio {wav_path}")

    audio, rate = sf.read(str(wav_path), dtype="float32")
    duration = len(audio) / rate
    n_frames = max(1, int(math.ceil(duration * FPS)))
    env = audio_envelope(wav_path, n_frames)

    frames_dir = OUT / f"_frames_{clip['id']}"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)

    talk_imgs = [fit_rgba(MASCOT / name) for name in TALK]
    talk_rois = [find_beak_roi(im) for im in talk_imgs]
    intro = fit_rgba(MASCOT / clip["intro"])
    outro = fit_rgba(MASCOT / clip["outro"])
    intro_roi = find_beak_roi(intro)
    outro_roi = find_beak_roi(outro)

    intro_n = max(8, int(0.4 * FPS))
    outro_n = max(10, int(0.5 * FPS))
    intro_n = min(intro_n, n_frames // 8)
    outro_n = min(outro_n, n_frames // 7)
    talk_end = n_frames - outro_n

    # ciclo corporal lento y continuo
    cycle = 0.0
    for i in range(n_frames):
        t = i / FPS
        energy = float(env[i])

        if i < intro_n:
            u = i / max(1, intro_n - 1)
            frame = blend(intro, talk_imgs[0], u)
            roi = intro_roi if u < 0.55 else talk_rois[0]
            open_amt = energy * ease_smooth(u)
        elif i >= talk_end:
            u = (i - talk_end) / max(1, outro_n - 1)
            frame = blend(talk_imgs[0], outro, u)
            roi = talk_rois[0] if u < 0.45 else outro_roi
            open_amt = energy * (1.0 - ease_smooth(u))
        else:
            # más energía → ciclo un poco más rápido, pero acotado
            cycle += 0.22 + 0.55 * energy
            pos = cycle % len(talk_imgs)
            i0 = int(pos) % len(talk_imgs)
            i1 = (i0 + 1) % len(talk_imgs)
            frac = pos - int(pos)
            frame = blend(talk_imgs[i0], talk_imgs[i1], frac)
            roi = talk_rois[i0] if frac < 0.5 else talk_rois[i1]
            open_amt = energy

        frame = gentle_beak(frame, open_amt, roi)
        frame = soft_sway(frame, t, energy)
        frame.save(frames_dir / f"frame_{i:04d}.png")

    out_webm = OUT / f"lia_presenta_{clip['id']}.webm"
    cmd = [
        str(FFMPEG), "-y",
        "-framerate", str(FPS),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-i", str(wav_path),
        "-c:v", "libvpx-vp9",
        "-pix_fmt", "yuva420p",
        "-auto-alt-ref", "0",
        "-b:v", "1.6M",
        "-c:a", "libopus",
        "-b:a", "96k",
        "-shortest",
        str(out_webm),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg falló ({clip['id']}):\n{proc.stderr[-900:]}")
    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"OK {out_webm.name} · {duration:.1f}s · {clip['title']}")
    return out_webm


def main() -> None:
    if not FFMPEG.exists():
        raise SystemExit(f"Falta ffmpeg: {FFMPEG}")
    OUT.mkdir(parents=True, exist_ok=True)
    (DOWNLOADS / "videos").mkdir(parents=True, exist_ok=True)

    for clip in CLIPS:
        webm = render_clip(clip)
        dest = DOWNLOADS / "videos" / webm.name
        dest.write_bytes(webm.read_bytes())
        print(f"  → {dest}")

    meta = [{"id": c["id"], "title": c["title"], "file": f"lia_presenta_{c['id']}.webm"} for c in CLIPS]
    (OUT / "videos.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK {DOWNLOADS / 'videos'}")
    subprocess.run(["explorer.exe", str(DOWNLOADS / "videos")], check=False)


if __name__ == "__main__":
    main()
