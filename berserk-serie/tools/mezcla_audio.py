"""Diseño sonoro procedural (guía): música oscura + SFX sincronizados + voz.
Música a ~-20 dB bajo la voz, corte seco de 0.3 s antes del giro y subida en el clímax.
Uso: python mezcla_audio.py <audio/sfx.json> <voz.wav> <salida.wav>
Los SFX sintetizados son marcadores de calidad "animatic": en la edición final
sustitúyelos por librería (ver guion.md → Mapa de SFX) manteniendo los mismos tiempos.
"""
import sys, json, wave
import numpy as np

SR = 44100
cfg = json.load(open(sys.argv[1]))
vw = wave.open(sys.argv[2]); vsr = vw.getframerate()
voz = np.frombuffer(vw.readframes(vw.getnframes()), dtype=np.int16).astype(np.float32) / 32768
if vsr != SR:
    voz = np.interp(np.arange(0, len(voz), vsr / SR), np.arange(len(voz)), voz).astype(np.float32)
N = int(cfg["duracion"] * SR) + SR
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lp(x, k=0.05):  # pasa-bajos de un polo
    y = np.empty_like(x); acc = 0.0
    kk = np.broadcast_to(np.asarray(k, dtype=np.float32), x.shape)
    for i in range(len(x)):
        acc += kk[i] * (x[i] - acc); y[i] = acc
    return y

def noise(n): return rng.standard_normal(n).astype(np.float32)

def sfx(kind):
    if kind == "whoosh":
        n = int(.45 * SR); t = np.arange(n) / SR
        s = noise(n) * np.sin(np.pi * t / t[-1]) ** 2
        return lp(s, 0.02 + 0.25 * (t / t[-1])) * 1.2
    if kind == "hit":  # golpe sub-grave para encabezados
        n = int(.9 * SR); t = np.arange(n) / SR
        f = 70 * np.exp(-t * 6) + 38
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .35) + noise(n) * env(n, .001, .02) * .3) * .9
    if kind == "sello":
        return sfx("hit") * .8 + np.pad(lp(noise(int(.12 * SR)), .3) * env(int(.12 * SR), .001, .03), (0, int(.78 * SR))) * .8
    if kind == "clang":  # acero: parciales inarmónicos
        n = int(1.4 * SR); t = np.arange(n) / SR
        s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, a, dcy in
                [(523, .5, 3), (1187, .4, 4), (1979, .3, 5), (2871, .25, 6), (4120, .15, 8)])
        return s * env(n, .001, 2) * .7 + noise(n) * env(n, .001, .015) * .5
    if kind == "boom":
        n = int(1.6 * SR); t = np.arange(n) / SR
        return (lp(noise(n), .03) * 3 * env(n, .002, .5) + np.sin(2 * np.pi * (45 * np.exp(-t * 2) + 25) * t) * env(n, .002, .6)) * .9
    if kind in ("pop", "tick"):
        n = int(.08 * SR); t = np.arange(n) / SR; f = 1400 if kind == "pop" else 2600
        return np.sin(2 * np.pi * f * t) * env(n, .001, .018) * (.45 if kind == "pop" else .25)
    if kind == "zoom":
        n = int(.35 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(300 + 1500 * t / t[-1]) / SR) * np.sin(np.pi * t / t[-1]) * .18
    if kind == "latido":
        n = int(.6 * SR); t = np.arange(n) / SR
        b = lambda o: np.sin(2 * np.pi * 55 * (t - o)) * np.where(t >= o, np.exp(-(t - o) * 18), 0)
        return (b(0) + .7 * b(.22)) * 1.1
    if kind == "barra":
        n = int(.6 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(200 + 500 * t / t[-1]) / SR) * env(n, .01, .3) * .15
    if kind == "moneda":
        n = int(.4 * SR); t = np.arange(n) / SR
        return sum(np.sin(2 * np.pi * f * t) for f in (3150, 4720, 6010)) * env(n, .001, .08) * .12
    if kind == "grieta":
        n = int(.5 * SR)
        return lp(noise(n), .5) * env(n, .001, .06) * .6 + sfx("hit")[:n] * .5
    if kind == "tachar":
        n = int(.3 * SR); return lp(noise(n), .2) * np.sin(np.pi * np.arange(n) / n) * .35
    if kind == "riser":
        n = int(1.9 * SR); t = np.arange(n) / SR
        s = noise(n) * (t / t[-1]) ** 2
        return lp(s, .02 + .3 * (t / t[-1])) * 1.4 + np.sin(2 * np.pi * np.cumsum(80 + 400 * (t / t[-1]) ** 2) / SR) * (t / t[-1]) ** 2 * .2
    return np.zeros(1)

bus = np.zeros(N, np.float32)
for t, kind in cfg["cues"]:
    s = sfx(kind).astype(np.float32); i = int(max(0, t) * SR)
    bus[i:i + len(s)] += s[:N - i]

# ── música: dron grave (Re) + pulso de cuerdas graves + capa de tensión en el clímax ──
T = t_all
dron = (np.sin(2 * np.pi * 36.7 * T) + .5 * np.sin(2 * np.pi * 73.4 * T) + .25 * np.sin(2 * np.pi * 55 * T)) * .5
beat = (T * 80 / 60) % 1  # 80 bpm
pulso = np.sin(2 * np.pi * 73.4 * T) * np.exp(-beat * 6) * .6 + np.sin(2 * np.pi * 110 * T) * np.exp(-((T * 80 / 60 + .5) % 1) * 9) * .2
trem = (np.sin(2 * np.pi * 293.7 * T) + np.sin(2 * np.pi * 311.1 * T) * .6) * (.5 + .5 * np.sin(2 * np.pi * 7 * T)) * .25
clim = np.clip((T - cfg.get("climax", 1e9)) / 2, 0, 1)
musica = dron + pulso + trem * clim + pulso * clim * .6
c0, c1 = cfg.get("corteMusica", [1e9, 1e9])
gate = np.where((T >= c0) & (T < c1), 0.0, 1.0)
k = int(.01 * SR); gate = np.convolve(gate, np.ones(k) / k, "same")  # sin clics
musica *= gate
musica *= np.clip(T / .05, 0, 1)

def rms(x): return np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2) + 1e-12)
v = np.zeros(N, np.float32); v[:len(voz)] = voz[:N]
v *= 10 ** (-16 / 20) / rms(v)
musica *= 10 ** (-36 / 20) / rms(musica)   # ≈ -20 dB respecto a la voz
bus *= 10 ** (-24 / 20) / rms(bus)
mix = v + musica + bus
mix /= max(1.0, np.abs(mix).max() / .95)
mix = mix[:int(cfg["duracion"] * SR)]
with wave.open(sys.argv[3], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("mezcla:", sys.argv[3], f"{len(mix)/SR:.2f}s")
