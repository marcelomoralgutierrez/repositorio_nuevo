"""Experimento A/B de voz: qué configuración suena más natural y pronuncia mejor.

Genera el mismo párrafo con varias configuraciones, y para cada una mide:
naturalidad (UTMOS22), variación de entonación (semitonos) y fidelidad de la
transcripción. También prueba grafías de nombres de modelos.
Resultados en guion/experimento-voz.json y audios en guion/exp/.
"""
import difflib
import json
import os
import re
import subprocess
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
os.makedirs("guion/exp", exist_ok=True)
SR = 48000
MOS = ort.InferenceSession("/root/models/utmos-onnx/utmos22_strong.onnx", providers=["CPUExecutionProvider"])
NPX = ["npx", "--prefix", "/home/user/repositorio_nuevo", "hyperframes"]

PARRAFO = [
    "Oye, montar un pecé este año está carísimo.",
    "Y no es culpa tuya, ¿eh? Es por la inteligencia artificial.",
    "Los centros de datos se están quedando con casi toda la memoria, y claro, los precios se han disparado.",
]
PARRAFO_TXT = "Oye, montar un PC este año está carísimo. Y no es culpa tuya, ¿eh? Es por la inteligencia artificial. Los centros de datos se están quedando con casi toda la memoria, y claro, los precios se han disparado."

NOMBRES = {  # grafía hablada -> lo que debería entender un oyente
    "rx_a": ("La erre equis noventa sesenta equis te.", "La RX 9060 XT."),
    "rx_b": ("La erre, equis, nueve mil sesenta, equis, te.", "La RX 9060 XT."),
    "rx_c": ("La Radeon noventa sesenta, equis te.", "La Radeon 9060 XT."),
    "am5_a": ("La plataforma a eme cinco.", "La plataforma AM5."),
    "am5_b": ("La plataforma A, M, cinco.", "La plataforma AM5."),
    "cpu_a": ("Un Raizen cinco siete mil quinientos efe.", "Un Ryzen 5 7500F."),
    "cpu_b": ("Un Ryzen cinco, setenta y cinco cero cero efe.", "Un Ryzen 5 7500F."),
    "rtx_a": ("La erre te equis cincuenta sesenta te i.", "La RTX 5060 Ti."),
    "rtx_b": ("La Nvidia, erre te equis, cincuenta sesenta, ti.", "La Nvidia RTX 5060 Ti."),
}


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", s)


def transcribe(a):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "c.wav")
        ta.save(p, torch.from_numpy(a).unsqueeze(0), SR)
        r = subprocess.run(NPX + ["transcribe", p, "--model", "small", "--language", "es", "--json"], capture_output=True, text=True,
                           env=dict(os.environ, NODE_USE_ENV_PROXY="1"), stdin=subprocess.DEVNULL, timeout=600)
        try:
            info = json.loads(r.stdout.strip().splitlines()[-1])
            raw = json.load(open(info["transcriptPath"]))
        except Exception:
            return ""
    w = raw.get("words", raw) if isinstance(raw, dict) else raw
    return " ".join(x.get("text", x.get("word", "")) for x in w)


def medir(a, objetivo):
    x16 = AF.resample(torch.from_numpy(a), SR, 16000).numpy().astype(np.float32)[None, :]
    mos = float(MOS.run(["mos"], {"wave": x16})[0][0])
    f0 = AF.detect_pitch_frequency(torch.from_numpy(a).unsqueeze(0), SR, freq_low=70, freq_high=400)[0].numpy()
    f0 = f0[(f0 > 70) & (f0 < 400)]
    tono = float(12 * np.log2(np.percentile(f0, 95) / np.percentile(f0, 5))) if len(f0) > 10 else 0
    oido = transcribe(a)
    sim = difflib.SequenceMatcher(a=norm(objetivo), b=norm(oido)).ratio()
    return {"mos": round(mos, 2), "tono_st": round(tono, 1), "texto": round(sim, 2), "oido": oido}


def gen(m, text, ref, ex, cfg, seed=5):
    torch.manual_seed(seed)
    kw = dict(language_id="es", exaggeration=ex, cfg_weight=cfg)
    if ref:
        kw["audio_prompt_path"] = ref
    w = m.generate(text, **kw)
    a = AF.resample(w, m.sr, SR).squeeze(0).numpy().astype(np.float32)
    idx = np.where(np.abs(a) > 0.006)[0]
    return a[max(0, idx[0] - 4800): idx[-1] + 6000]


m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
res = {}
REF_K = "guion/referencia-voz.wav"
configs = {
    "A_actual_por_frase": dict(ref=REF_K, ex=0.65, cfg=0.4, bloque=False),
    "B_bloque": dict(ref=REF_K, ex=0.65, cfg=0.4, bloque=True),
    "C_bloque_expresivo": dict(ref=REF_K, ex=0.85, cfg=0.3, bloque=True),
    "D_bloque_muy_expresivo": dict(ref=REF_K, ex=1.0, cfg=0.25, bloque=True),
    "E_voz_por_defecto": dict(ref=None, ex=0.75, cfg=0.35, bloque=True),
}
for name, c in configs.items():
    if c["bloque"]:
        a = gen(m, " ".join(PARRAFO), c["ref"], c["ex"], c["cfg"])
    else:
        a = np.concatenate([np.concatenate([gen(m, t, c["ref"], c["ex"], c["cfg"]), np.zeros(int(0.15 * SR), np.float32)]) for t in PARRAFO])
    ta.save(f"guion/exp/{name}.wav", torch.from_numpy(a).unsqueeze(0), SR)
    res[name] = medir(a, PARRAFO_TXT)
    print(name, res[name], flush=True)

best = max(res, key=lambda k: res[k]["mos"] + res[k]["tono_st"] / 20 + res[k]["texto"])
cb = configs[best]
print("MEJOR:", best, flush=True)
pron = {}
for k, (spoken, target) in NOMBRES.items():
    a = gen(m, spoken, cb["ref"], cb["ex"], cb["cfg"])
    pron[k] = medir(a, target)
    print(k, pron[k]["texto"], "|", pron[k]["oido"], flush=True)
json.dump({"configs": res, "mejor": best, "pronunciacion": pron}, open("guion/experimento-voz.json", "w"), ensure_ascii=False, indent=1)
