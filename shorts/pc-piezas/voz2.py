"""Voz v2: genera la locución en BLOQUES de 2-3 frases (entonación continua, menos "leída").

- Configuración elegida por el experimento A/B: exaggeration 1.0, cfg 0.25 (naturalidad 3.78, transcripción 100 %).
- Cada bloque se genera hasta 4 veces y se queda el mejor según naturalidad (UTMOS22), fidelidad de la
  transcripción, pausas internas y palabras alargadas.
- Los límites de cada frase dentro del bloque se calculan alineando la transcripción con el guion.
Salida: assets/audio/voz-raw.wav, guion/tiempos-frases.json, guion/voz-informe.json, guion/voz2/<bloque>.wav

Uso: HF_HUB_DISABLE_XET=1 /root/cb-venv/bin/python voz2.py [b3 b7 ...]   (rehace esos bloques)
"""
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

import numpy as np
import onnxruntime as ort
import torch
import torchaudio as ta
import torchaudio.functional as AF
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
G = json.load(open("guion/guion.json"))
REDO = set(sys.argv[1:])
SR = 48000
EX, CFG = 1.0, 0.25
NPX = ["npx", "--prefix", "/home/user/repositorio_nuevo", "hyperframes"]
MOS = ort.InferenceSession("/root/models/utmos-onnx/utmos22_strong.onnx", providers=["CPUExecutionProvider"])
os.makedirs("guion/voz2", exist_ok=True)

NUM = {"2026": "dos mil veintiseis", "2025": "dos mil veinticinco", "32": "treinta y dos", "100": "cien", "450": "cuatrocientos cincuenta",
       "650": "seiscientos cincuenta", "400": "cuatrocientos", "700": "setecientos", "800": "ochocientos", "16": "dieciseis",
       "130": "ciento treinta", "6000": "seis mil", "1700": "mil setecientos", "1": "uno", "5": "cinco", "8": "ocho", "40": "cuarenta", "2": "dos", "3": "tres", "4": "cuatro", "6": "seis",
       "10": "diez", "24": "veinticuatro", "90": "noventa", "1000": "mil", "4000": "cuatro mil", "150": "ciento cincuenta",
       "230": "doscientos treinta", "22": "veintidos", "29": "veintinueve", "145": "ciento cuarenta y cinco",
       "160": "ciento sesenta", "85": "ochenta y cinco", "75": "setenta y cinco", "1735": "mil setecientos treinta y cinco",
       "60": "sesenta", "12": "doce"}


def norm(s):
    s = re.sub(r"(\d)\.(\d{3})", r"\1\2", s.lower())  # 1.735 -> 1735
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    out = []
    for w in re.findall(r"[a-z]+|[0-9]+", s):  # separa "9060xt" -> "9060", "xt"
        out += NUM.get(w, w).split()
    return out


# ---- bloques: 2-3 frases seguidas, sin pasar de ~230 caracteres hablados ----
# cortes fijos para conservar la agrupación de bloques ya validados (resto: agrupación automática)
BREAK_BEFORE = set(json.load(open("guion/cortes.json"))) if os.path.exists("guion/cortes.json") else set()
blocks, cur = [], []
for s in G:
    if cur and (s["id"] in BREAK_BEFORE or len(cur) >= 3 or sum(len(x["voz"]) for x in cur) + len(s["voz"]) > 230):
        blocks.append(cur)
        cur = []
    cur.append(s)
if cur:
    blocks.append(cur)


def transcribe(a):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "c.wav")
        ta.save(p, torch.from_numpy(a).unsqueeze(0), SR)
        r = subprocess.run(NPX + ["transcribe", p, "--model", "small", "--language", "es", "--json"], capture_output=True, text=True,
                           env=dict(os.environ, NODE_USE_ENV_PROXY="1"), stdin=subprocess.DEVNULL, timeout=900)
        try:
            raw = json.load(open(json.loads(r.stdout.strip().splitlines()[-1])["transcriptPath"]))
        except Exception:
            return []
    w = raw.get("words", raw) if isinstance(raw, dict) else raw
    return [{"text": x.get("text", x.get("word", "")), "start": float(x["start"]), "end": float(x["end"])} for x in w]


def internal_gap(a):
    win = int(SR * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
    v = rms > rms.max() * 0.06
    idx = np.where(v)[0]
    run = best = 0
    for f in v[idx[0]:idx[-1]]:
        run = 0 if f else run + 1
        best = max(best, run)
    return best / SR


def trim(a):
    win = int(SR * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
    idx = np.where(rms > rms.max() * 0.04)[0]
    return a[max(0, idx[0] - int(0.15 * SR)): idx[-1] + int(0.15 * SR)]


def evaluate(blk, a):
    words = transcribe(a)
    want = norm(" ".join(s["texto"] for s in blk))
    got = norm(" ".join(w["text"] for w in words))
    sim = difflib.SequenceMatcher(a=want, b=got, autojunk=False).ratio()
    x16 = AF.resample(torch.from_numpy(a), SR, 16000).numpy().astype(np.float32)[None, :]
    mos = float(MOS.run(["mos"], {"wave": x16})[0][0])
    gap = internal_gap(a)
    longest = max([w["end"] - w["start"] for w in words] or [0])
    probs = []
    if sim < 0.8:
        probs.append(f"texto {sim:.2f}")
    if mos < 3.5:
        probs.append(f"naturalidad {mos:.2f}")
    if gap > 0.9:
        probs.append(f"pausa {gap:.2f}s")
    if longest > 1.6:
        probs.append(f"palabra larga {longest:.2f}s")
    score = sim * 1.5 + (mos - 3.5) - max(0, gap - 0.9) - max(0, longest - 1.6) + (0.5 if not probs else 0)
    return score, probs, words, sim, mos


def boundaries(blk, words, dur):
    """Instantes de corte entre frases del bloque, alineando palabras transcritas con el guion."""
    script, owner = [], []
    for k, s in enumerate(blk):
        for w in norm(s["texto"]):
            script.append(w)
            owner.append(k)
    heard, times = [], []
    for w in words:
        for t in norm(w["text"]):
            heard.append(t)
            times.append((w["start"], w["end"]))
    sm = difflib.SequenceMatcher(a=script, b=heard, autojunk=False)
    first, last = {}, {}
    for blk_m in sm.get_matching_blocks():
        for i in range(blk_m.size):
            k = owner[blk_m.a + i]
            st, en = times[blk_m.b + i]
            first.setdefault(k, st)
            last[k] = max(last.get(k, 0), en)
    cuts = []
    for k in range(len(blk) - 1):
        if k in last and (k + 1) in first and first[k + 1] > last[k]:
            cuts.append((last[k] + first[k + 1]) / 2)
        else:  # reparto por longitud si la alineación falla
            tot = sum(len(s["voz"]) for s in blk)
            cuts.append(dur * sum(len(s["voz"]) for s in blk[:k + 1]) / tot)
    return cuts


model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
report, segs, timing = [], [], []
for bi, blk in enumerate(blocks):
    bid = f"b{bi + 1}"
    key = hashlib.sha1(" ".join(s["voz"] for s in blk).encode()).hexdigest()[:12]  # caché por contenido
    path = f"guion/voz2/{key}.wav"
    meta = f"guion/voz2/{key}.json"
    redo = bid in REDO or any(s["id"] in REDO for s in blk)
    if os.path.exists(path) and os.path.exists(meta) and not redo:
        a = ta.load(path)[0][0].numpy()
        info = json.load(open(meta))
    else:
        best = None
        text = " ".join(s["voz"] for s in blk)
        for att in range(4):
            torch.manual_seed(1000 + bi * 13 + att * 7)
            w = model.generate(text, language_id="es", audio_prompt_path="guion/referencia-voz.wav", exaggeration=EX, cfg_weight=CFG)
            a = trim(AF.resample(w, model.sr, SR).squeeze(0).numpy().astype(np.float32))
            sc, probs, words, sim, mos = evaluate(blk, a)
            print(f"{bid} ({', '.join(s['id'] for s in blk)}) intento {att + 1}: {'OK' if not probs else ', '.join(probs)} | MOS {mos:.2f} texto {sim:.2f}", flush=True)
            if best is None or sc > best[0]:
                best = (sc, a, probs, words, mos, sim)
            if not probs:
                break
        _, a, probs, words, mos, sim = best
        ta.save(path, torch.from_numpy(a).unsqueeze(0), SR)
        info = {"probs": probs, "mos": round(mos, 2), "sim": round(sim, 2), "cuts": boundaries(blk, words, len(a) / SR),
                "oido": " ".join(w["text"] for w in words)}
        json.dump(info, open(meta, "w"), ensure_ascii=False, indent=1)
    report.append({"bloque": bid, "frases": [s["id"] for s in blk], **{k: info[k] for k in ("probs", "mos", "sim", "oido")}})
    segs.append((blk, a, info["cuts"]))

# ---- montaje ----
gap = np.zeros(int(0.22 * SR), np.float32)
parts = [np.zeros(int(0.12 * SR), np.float32)]
t = 0.12
tim = []
for blk, a, cuts in segs:
    dur = len(a) / SR
    edges = [0.0] + list(cuts) + [dur]
    for k, s in enumerate(blk):
        tim.append({"id": s["id"], "start": round(t + edges[k] + (0.0 if k == 0 else 0.03), 3), "end": round(t + edges[k + 1] - (0.0 if k == len(blk) - 1 else 0.03), 3)})
    parts += [a, gap]
    t += dur + len(gap) / SR
y = np.concatenate(parts)
y = y / np.abs(y).max() * 0.89
ta.save("assets/audio/voz-raw.wav", torch.from_numpy(y).unsqueeze(0), SR)
json.dump(tim, open("guion/tiempos-frases.json", "w"), indent=1)
json.dump(report, open("guion/voz-informe.json", "w"), ensure_ascii=False, indent=1)
print("total", round(len(y) / SR, 2), "s;", len(blocks), "bloques")
