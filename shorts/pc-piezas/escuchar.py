""""Escucha" la locución frase a frase y la puntúa.

Para cada guion/voz/<id>.wav calcula:
  - MOS (UTMOS22, versión ONNX): naturalidad percibida de 1 a 5, como la puntuaría un oyente (>3.5 bien, <3 suena raro).
  - Entonación: rango de tono en semitonos (muy bajo = monótono/robótico).
  - Ritmo: sílabas por segundo (lo normal en español es ~5-7).
  - Silencio interno más largo y nivel de pico (saturación).
Escribe guion/escucha.json y muestra las frases sospechosas.

Uso: /root/cb-venv/bin/python escuchar.py [s3 s7 ...]
"""
import json
import os
import re
import sys

import numpy as np
import soundfile as sf
import torch
import onnxruntime as ort
import torchaudio.functional as AF

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
G = json.load(open("guion/guion.json"))
ids = set(sys.argv[1:])
sess = ort.InferenceSession("/root/models/utmos-onnx/utmos22_strong.onnx", providers=["CPUExecutionProvider"])  # UTMOS22 en ONNX: solo pesos


def syl(t):
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", t.lower())))


rep = []
for s in G:
    if ids and s["id"] not in ids:
        continue
    wav, sr = sf.read(f"guion/voz/{s['id']}.wav", dtype="float32")
    if wav.ndim > 1:
        wav = wav.mean(1)
    x = torch.from_numpy(wav)
    x16 = AF.resample(x, sr, 16000).numpy().astype(np.float32)[None, :]
    mos = float(sess.run(["mos"], {"wave": x16})[0][0])
    f0 = AF.detect_pitch_frequency(x.unsqueeze(0), sr, freq_low=70, freq_high=400)[0].numpy()
    win = int(sr * 0.02)
    rms = np.sqrt(np.convolve(wav ** 2, np.ones(win) / win, mode="same"))
    voiced = rms > (rms.max() * 0.08)
    f0 = f0[(f0 > 70) & (f0 < 400)]
    rango = float(12 * np.log2(np.percentile(f0, 95) / np.percentile(f0, 5))) if len(f0) > 10 else 0.0
    # silencio interno más largo (entre la primera y la última zona con voz)
    idx = np.where(voiced)[0]
    inner = voiced[idx[0]: idx[-1]] if len(idx) else voiced
    longest, cur = 0, 0
    for v in inner:
        cur = 0 if v else cur + 1
        longest = max(longest, cur)
    dur = len(wav) / sr
    r = {"id": s["id"], "mos": round(mos, 2), "entonacion_st": round(rango, 1), "silabas_s": round(syl(s["voz"]) / dur, 1),
         "silencio_max_s": round(longest / sr, 2), "pico_db": round(float(20 * np.log10(np.abs(wav).max() + 1e-9)), 1), "texto": s["texto"]}
    r["sospechosa"] = bool(r["mos"] < 3.0 or r["entonacion_st"] < 3 or r["silencio_max_s"] > 0.7 or not (4.0 <= r["silabas_s"] <= 8.5))
    rep.append(r)
    print(f"{r['id']:>4}  MOS {r['mos']:.2f}  tono {r['entonacion_st']:>4} st  {r['silabas_s']:>4} síl/s  silencio {r['silencio_max_s']:.2f}s  {'⚠' if r['sospechosa'] else ''}", flush=True)

if not ids:
    json.dump(rep, open("guion/escucha.json", "w"), ensure_ascii=False, indent=1)
m = [r["mos"] for r in rep]
print(f"\nMOS medio {np.mean(m):.2f} (mín {min(m):.2f}); sospechosas: {[r['id'] for r in rep if r['sospechosa']]}")
