"""Genera la voz humanizada (Chatterbox Multilingual) frase a frase con control de calidad.

Cada frase se genera, se transcribe con whisper y se repite (hasta 4 intentos) si:
  - alguna palabra dura demasiado (vocales alargadas, p. ej. "IAAAA"),
  - el ritmo es anormalmente lento o rápido,
  - el texto transcrito se parece poco al guion.
Se guarda el mejor intento de cada frase en guion/voz/<id>.wav y luego se monta assets/audio/voz.wav.

Uso:
  HF_HUB_DISABLE_XET=1 /root/cb-venv/bin/python voz.py            # genera lo que falte
  HF_HUB_DISABLE_XET=1 /root/cb-venv/bin/python voz.py s12 s30    # rehace esas frases
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

import numpy as np
import torch
import torchaudio as ta

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
G = json.load(open("guion/guion.json"))
REDO = set(sys.argv[1:])
os.makedirs("guion/voz", exist_ok=True)
SR = 48000
NPX = ["npx", "--prefix", "/home/user/repositorio_nuevo", "hyperframes"]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", s)


def syl(text):
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", text.lower())))


def transcribe(path):
    with tempfile.TemporaryDirectory() as d:
        clip = os.path.join(d, "c.wav")
        subprocess.run(["cp", path, clip], check=True)
        env = dict(os.environ, NODE_USE_ENV_PROXY="1")
        r = subprocess.run(NPX + ["transcribe", clip, "--model", "small", "--language", "es", "--json"],
                           capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=600)
        try:
            info = json.loads(r.stdout.strip().splitlines()[-1])
            raw = json.load(open(info["transcriptPath"]))
        except Exception:
            return []
    words = raw.get("words", raw) if isinstance(raw, dict) else raw
    return [{"text": w.get("text", w.get("word", "")), "start": float(w["start"]), "end": float(w["end"])} for w in words]


def score(s, a):
    """Devuelve (puntuación, motivo). Más alto = mejor; >= 1.0 aprobado."""
    dur = len(a) / SR
    words = transcribe_tmp(a)
    got = norm(" ".join(w["text"] for w in words))
    want = norm(s["texto"])
    sim = difflib.SequenceMatcher(a=want, b=got).ratio()
    longest = max([w["end"] - w["start"] for w in words] or [0])
    rate = dur / syl(s["voz"])
    problems = []
    if sim < 0.72:
        problems.append(f"texto {sim:.2f}")
    if longest > 0.95:
        problems.append(f"palabra larga {longest:.2f}s")
    if rate > 0.27 or rate < 0.09:
        problems.append(f"ritmo {rate:.2f}s/síl")
    mos, hueco = oir(a)
    if mos < 3.5:
        problems.append(f"naturalidad {mos:.2f}")
    if hueco > 0.6:
        problems.append(f"pausa interna {hueco:.2f}s")
    sc = sim + (mos - 3.5) * 0.6 - max(0, hueco - 0.6) - max(0, longest - 0.95) - max(0, rate - 0.27) * 3 + (0.5 if not problems else 0)
    return sc, problems, " ".join(w["text"] for w in words)


def transcribe_tmp(a):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        p = f.name
    ta.save(p, torch.from_numpy(a).unsqueeze(0), SR)
    try:
        return transcribe(p)
    finally:
        os.unlink(p)


def trim(a):
    idx = np.where(np.abs(a) > 0.006)[0]
    return a[max(0, idx[0] - int(0.12 * SR)): idx[-1] + int(0.14 * SR)]


import onnxruntime as ort  # noqa: E402
import torchaudio.functional as AF  # noqa: E402
from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # noqa: E402

MOS = ort.InferenceSession("/root/models/utmos-onnx/utmos22_strong.onnx", providers=["CPUExecutionProvider"])


def oir(a):
    """Naturalidad (UTMOS22, 1-5) y silencio interno más largo en segundos."""
    x16 = AF.resample(torch.from_numpy(a), SR, 16000).numpy().astype(np.float32)[None, :]
    mos = float(MOS.run(["mos"], {"wave": x16})[0][0])
    win = int(SR * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
    v = rms > rms.max() * 0.08
    idx = np.where(v)[0]
    run = best = 0
    for flag in v[idx[0]:idx[-1]]:
        run = 0 if flag else run + 1
        best = max(best, run)
    return mos, best / SR

model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
report = []
for s in G:
    out = f"guion/voz/{s['id']}.wav"
    if os.path.exists(out) and s["id"] not in REDO:
        continue
    best = None
    for attempt in range(4):
        torch.manual_seed(100 + attempt * 17 + int(s["id"][1:]))
        ex, cfg = [(0.65, 0.4), (0.55, 0.45), (0.7, 0.35), (0.5, 0.5)][attempt]
        w = model.generate(s["voz"], language_id="es", audio_prompt_path="guion/referencia-voz.wav", exaggeration=ex, cfg_weight=cfg)
        a = ta.functional.resample(w, model.sr, SR).squeeze(0).numpy().astype(np.float32)
        a = trim(a)
        sc, problems, heard = score(s, a)
        print(f"{s['id']} intento {attempt + 1}: {'OK' if not problems else ', '.join(problems)} | {heard}", flush=True)
        if best is None or sc > best[0]:
            best = (sc, a, problems, heard)
        if not problems:
            break
    ta.save(out, torch.from_numpy(best[1]).unsqueeze(0), SR)
    report.append({"id": s["id"], "problemas": best[2], "oido": best[3]})

# ---- montaje ----
gap = np.zeros(int(0.12 * SR), np.float32)
parts = [np.zeros(int(0.12 * SR), np.float32)]
t = 0.12
tim = []
segs = []
def recorta(a):
    win = int(SR * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
    idx = np.where(rms > rms.max() * 0.05)[0]
    return a[max(0, idx[0] - int(0.15 * SR)): idx[-1] + int(0.12 * SR)]


for s in G:
    a, sr = ta.load(f"guion/voz/{s['id']}.wav")
    segs.append(recorta(a[0].numpy()))
rms = np.sqrt(np.mean(np.concatenate(segs) ** 2))
for s, a in zip(G, segs):
    a = a * (rms / max(1e-6, np.sqrt(np.mean(a ** 2)))) ** 0.5  # iguala un poco el volumen entre frases
    tim.append({"id": s["id"], "start": round(t, 3), "end": round(t + len(a) / SR, 3)})
    parts += [a, gap]
    t += (len(a) + len(gap)) / SR
y = np.concatenate(parts)
y = y / np.abs(y).max() * 0.89
ta.save("assets/audio/voz-raw.wav", torch.from_numpy(y).unsqueeze(0), SR)
json.dump(tim, open("guion/tiempos-frases.json", "w"), indent=1)
json.dump(report, open("guion/voz-informe.json", "w"), ensure_ascii=False, indent=1)
print("total", round(len(y) / SR, 2), "s")
