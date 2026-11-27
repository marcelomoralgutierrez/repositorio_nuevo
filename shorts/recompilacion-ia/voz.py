"""Genera assets/audio/voz.wav con Chatterbox Multilingual (voz humanizada) frase a frase.
Uso: HF_HUB_DISABLE_XET=1 /root/cb-venv/bin/python voz.py
"""
import json, numpy as np, torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.manual_seed(7)
g = json.load(open("guion/guion.json"))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
sr = m.sr
gap = np.zeros(int(0.18 * sr), np.float32)
out = [np.zeros(int(0.12 * sr), np.float32)]
t = 0.12
tim = []
for s in g:
    w = m.generate(s["voz"], language_id="es", audio_prompt_path="guion/referencia-voz.wav", exaggeration=0.7, cfg_weight=0.35)
    a = w.squeeze(0).numpy().astype(np.float32)
    idx = np.where(np.abs(a) > 0.02)[0]
    a = a[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
    tim.append({"id": s["id"], "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
    out += [a, gap]
    t += (len(a) + len(gap)) / sr
    print(s["id"], round(len(a) / sr, 2), flush=True)
y = np.concatenate(out)
y = y / np.abs(y).max() * 0.9
ta.save("assets/audio/voz-raw.wav", torch.from_numpy(y).unsqueeze(0), sr)
json.dump(tim, open("guion/tiempos-frases.json", "w"), indent=1)
print("total", round(len(y) / sr, 2))
