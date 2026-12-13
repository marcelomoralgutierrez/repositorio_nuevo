"""Genera la voz guía (TTS Piper, es_ES) de un episodio con pausas controladas.
Uso: python tts_guia.py <locucion.txt> <modelo.onnx> <salida.wav> [length_scale]
Cada línea del .txt es un bloque. Pausas: 0.30s tras líneas marcadas con [P], 0.15s si no.
Escribe además <salida>.lines.json con el inicio/fin de cada línea (para el storyboard)."""
import sys, wave, json, io, re
from piper import PiperVoice, SynthesisConfig

src, model, out = sys.argv[1:4]
ls = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
voice = PiperVoice.load(model)
cfg = SynthesisConfig(length_scale=ls)
lines = [l.strip() for l in open(src, encoding="utf-8") if l.strip()]
frames = b""; meta = []; rate = None
for l in lines:
    pause = 0.30 if l.endswith("[P]") else 0.15
    text = re.sub(r"\[P\]$", "", l).strip()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voice.synthesize_wav(text, w, syn_config=cfg)
    buf.seek(0)
    with wave.open(buf) as r:
        rate = r.getframerate(); data = r.readframes(r.getnframes())
    start = len(frames) / 2 / rate
    frames += data
    meta.append({"text": text, "start": round(start, 3), "end": round(len(frames) / 2 / rate, 3)})
    frames += b"\x00\x00" * int(rate * pause)
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(frames)
json.dump(meta, open(out + ".lines.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"duración: {len(frames)/2/rate:.2f}s, líneas: {len(meta)}")
