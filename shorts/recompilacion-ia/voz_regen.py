"""Regenera frases sueltas de la voz y las vuelve a encajar.
Uso: HF_HUB_DISABLE_XET=1 /root/cb-venv/bin/python voz_regen.py s1 s4 ...
"""
import sys, json, numpy as np, torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
ids = sys.argv[1:]
g = {s["id"]: s for s in json.load(open("guion/guion.json"))}
T = json.load(open("guion/tiempos-frases.json"))
y, sr = ta.load("assets/audio/voz.wav"); y = y[0].numpy()
segs = {t["id"]: y[int(t["start"] * sr): int(t["end"] * sr)] for t in T}
rms_ref = np.sqrt(np.mean(np.concatenate([segs[t["id"]] for t in T if t["id"] not in ids]) ** 2))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
torch.manual_seed(11)
for sid in ids:
    w = m.generate(g[sid]["voz"], language_id="es", audio_prompt_path="guion/referencia-voz.wav", exaggeration=0.65, cfg_weight=0.4)
    a = ta.functional.resample(w, m.sr, sr).squeeze(0).numpy().astype(np.float32)
    idx = np.where(np.abs(a) > 0.006)[0]
    a = a[max(0, idx[0] - int(0.12 * sr)): idx[-1] + int(0.12 * sr)]
    a = a * (rms_ref / np.sqrt(np.mean(a ** 2)))
    segs[sid] = a
    print(sid, round(len(a) / sr, 2), flush=True)
gap = np.zeros(int(0.18 * sr), np.float32)
out = [np.zeros(int(0.12 * sr), np.float32)]; t = 0.12; tim = []
for tt in T:
    a = segs[tt["id"]]
    tim.append({"id": tt["id"], "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
    out += [a, gap]; t += (len(a) + len(gap)) / sr
y = np.concatenate(out); pk = np.abs(y).max()
if pk > 0.89: y = y / pk * 0.89
ta.save("assets/audio/voz.wav", torch.from_numpy(y).unsqueeze(0), sr)
json.dump(tim, open("guion/tiempos-frases.json", "w"), indent=1)
print("total", round(len(y) / sr, 2))
