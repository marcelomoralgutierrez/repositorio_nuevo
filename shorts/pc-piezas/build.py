"""Genera index.html (composición HyperFrames) a partir del guion y los tiempos.

Estilo v3: cibernético verde, escenas 3D por tipos (escenas.py), pensado para render a 60 fps.

Uso:  python3 build.py
Entradas: guion/guion.json, guion/tiempos-frases.json, guion/palabras.json
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
G = json.loads((ROOT / "guion/guion.json").read_text())
T = {t["id"]: t for t in json.loads((ROOT / "guion/tiempos-frases.json").read_text())}
W = json.loads((ROOT / "guion/palabras.json").read_text())
END = round(T[G[-1]["id"]]["end"] + 2.6, 2)

# Altura de cada pose dentro del vídeo (px, anclada abajo).
POSE_H = {"senala-arriba": 760, "para": 740, "piensa": 740, "saluda": 740, "senala-lado": 740}
POSE_SRC = {"emocionado": (804, 855), "encoge": (868, 852), "explica": (786, 859), "facepalm": (798, 838),
            "para": (747, 1002), "piensa": (591, 1000), "saluda": (837, 996), "senala-arriba": (1199, 1305),
            "senala-lado": (605, 990), "sorpresa": (808, 861), "vamos": (794, 856)}

JS = []  # todas las animaciones, en orden
SFX = []  # efectos de sonido: (momento visual, nombre, volumen, duración máx.)
PICOS = json.loads((ROOT / "assets/sfx/picos.json").read_text())


def sfx(name, t, vol=0.4, dur=None):
    """Coloca un efecto para que su golpe caiga un fotograma después de la imagen en t."""
    SFX.append((t, name, vol, dur))


def tw(method, sel, a, t, b=None):
    """Añade una animación GSAP: tl.to / tl.from / tl.set / tl.fromTo."""
    if method == "fromTo":
        JS.append(f"  tl.fromTo({json.dumps(sel)}, {json.dumps(a)}, {json.dumps(b)}, {t:.3f});")
    else:
        JS.append(f"  tl.{method}({json.dumps(sel)}, {json.dumps(a)}, {t:.3f});")


def words_of(sid):
    return [w for w in W if w["s"] == sid]


def at(sid, i):
    ws = words_of(sid)
    return ws[min(i, len(ws) - 1)]["start"]


def f(x):
    return f"{x:.3f}"


# ---------- ventanas de escena ----------
scenes = []
for i, s in enumerate(G):
    start = 0.0 if i == 0 else T[s["id"]]["start"] - 0.12
    end = END if i == len(G) - 1 else T[G[i + 1]["id"]]["start"] - 0.12
    scenes.append((s, round(start, 3), round(end, 3)))
SC = {s["id"]: (a, b) for s, a, b in scenes}

# ---------- iconos ----------
NEON = "var(--neon)"
ICON_PLAY = ('<svg viewBox="0 0 100 100" width="{s}" height="{s}"><path d="M30 18 L84 50 L30 82 Z" fill="var(--neon)" '
             'stroke="var(--neon)" stroke-width="6" stroke-linejoin="round"/></svg>')
ICON_PAD = ('<svg viewBox="0 0 200 120" width="{w}"><path d="M40 20 H160 C190 20 198 60 192 90 C186 118 160 116 145 92 L132 74 H68 '
            'L55 92 C40 116 14 118 8 90 C2 60 10 20 40 20 Z" fill="none" stroke="var(--neon)" stroke-width="7" stroke-linejoin="round"/>'
            '<path d="M50 48 V76 M36 62 H64" stroke="var(--neon)" stroke-width="8" stroke-linecap="round"/>'
            '<circle cx="140" cy="54" r="9" fill="var(--neon)"/><circle cx="160" cy="72" r="9" fill="var(--mint)"/></svg>')
CHECK = ('<svg viewBox="0 0 100 100" width="{s}"><circle cx="50" cy="50" r="44" fill="var(--neon)"/>'
         '<path d="M28 52 L44 67 L73 36" fill="none" stroke="#03100A" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>')
THUMB = ('<svg viewBox="0 0 100 100" width="{s}"><path d="M30 46 L46 14 C54 12 58 18 56 28 L53 42 H80 C88 42 92 50 89 57 L80 82 '
         'C78 87 74 90 68 90 H30 Z" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round"/>'
         '<rect x="10" y="44" width="20" height="48" rx="4" fill="{c}"/></svg>')


def beam(id_, x, y, w):
    return (f'<svg class="abs" id="{id_}" viewBox="0 0 {w} 40" style="left:{x}px;top:{y}px;width:{w}px;height:40px">'
            f'<path d="M4 20 H{w - 30}" stroke="var(--neon)" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 12"/>'
            f'<path d="M{w - 40} 4 L{w - 6} 20 L{w - 40} 36" fill="none" stroke="var(--neon)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def window(id_, inner, style, title):
    return (f'<div class="win" id="{id_}" style="{style}"><div class="bar"><i></i><i></i><i></i><span>{title}</span></div>'
            f'<div class="body">{inner}</div></div>')


def cart3d(id_, style, label):
    """Cartucho con grosor real (cara frontal, lateral y superior en 3D)."""
    return (f'<div class="cart3d" id="{id_}" style="{style}">'
            f'<div class="face front"><div class="notch"></div><div class="label"><b>{label}</b><span></span><span></span></div></div>'
            f'<div class="face side"></div><div class="face top"></div></div>')


def cube(id_, size, text):
    h = size / 2
    faces = [("0", "0", text, "#39FF88"), ("90", "0", "</>", "#21C26A"), ("180", "0", text, "#2BE07A"),
             ("-90", "0", "01", "#1A9E57"), ("0", "90", "", "#7DFFB5"), ("0", "-90", "", "#128045")]
    out = []
    for ry, rx, t, col in faces:
        out.append(f'<div class="cface" data-layout-ignore style="width:{size}px;height:{size}px;background:{col};transform:rotateY({ry}deg) rotateX({rx}deg) translateZ({h}px)">{t}</div>')
    return f'<div class="cube" id="{id_}" style="width:{size}px;height:{size}px">{"".join(out)}</div>'


# ---------- escenas (biblioteca en escenas.py) ----------
import escenas  # noqa: E402

GBY = {s_["id"]: s_ for s_ in G}


def CLAVE(sid):
    return [w for w in words_of(sid) if w["clave"]]


def kw(sid, n):
    """Momento en que se dice la n-ésima palabra clave de la frase (o un reparto uniforme si no hay)."""
    ks = CLAVE(sid)
    a, b = SC[sid]
    if n < len(ks):
        return ks[n]["start"]
    return a + (b - a) * (n + 1) / (len(ks) + n + 2)


escenas.setup(dict(tw=tw, sfx=sfx, kw=kw, at=at, CLAVE=CLAVE, cart3d=cart3d, beam=beam, window=window, cube=cube,
                   ICON_PLAY=ICON_PLAY, ICON_PAD=ICON_PAD, CHECK=CHECK, THUMB=THUMB))
HTML = {}
for s_, a, b in scenes:
    HTML[s_["id"]] = getattr(escenas, "v_" + s_["vis"])(s_["id"], s_.get("p", {}), a, b)

# ---------- montaje de escenas: entrada y salida 3D + órbita lenta de cámara ----------
scene_blocks = []
SCENE_JS = []
for k, (s_, a, b) in enumerate(scenes):
    sid = s_["id"]
    d = 1 if k % 2 == 0 else -1
    scene_blocks.append(
        f'<div id="sc-{sid}" class="clip scene" data-start="{f(a)}" data-duration="{f(b - a)}" data-track-index="1">'
        f'<div class="stage"><div class="orbit" id="ob-{sid}"><div class="stin" id="st-{sid}">{HTML[sid]}</div></div></div></div>')
    SCENE_JS.append(len(JS))
    tw("fromTo", f"#ob-{sid}", {"rotationY": -4 * d, "rotationX": 2}, a, {"rotationY": 4 * d, "rotationX": -2, "duration": b - a, "ease": "sine.inOut"})
    if k > 0:
        tw("from", f"#st-{sid}", {"rotationY": -60 * d, "z": -260, "opacity": 0, "duration": 0.55, "ease": "expo.out"}, a)
    if k < len(scenes) - 1:
        tw("to", f"#st-{sid}", {"rotationY": 55 * d, "z": -200, "opacity": 0, "duration": 0.28, "ease": "power2.in"}, b - 0.3)

WHOOSH = ["whoosh", "swipe-whoosh", "swoosh-fast"]
for k, (s_, a, b) in enumerate(scenes):
    if k > 0:
        sfx(WHOOSH[k % 3], a + 0.12, 0.22)

# ---------- personaje: fundido cruzado entre poses + balanceo ----------
pose_blocks = []
XF = 0.0  # corte seco entre poses: nunca se ven dos a la vez
for k, (s_, a, b) in enumerate(scenes):
    sid, pose = s_["id"], s_["pose"]
    close = pose.endswith("+")  # "+" = primer plano: más grande y recortado por abajo
    pose = pose.rstrip("+")
    w0, h0 = POSE_SRC[pose]
    h = POSE_H.get(pose, 700)
    bottom = 0
    if close:
        bottom = -round(h * 0.42) + 30
        h = round(h * 1.42)
    w = round(w0 * h / h0)
    last = k == len(scenes) - 1
    dur = (b - a) + (0 if last else XF)
    pose_blocks.append(
        f'<div id="pose-{sid}" class="clip pose" data-start="{f(a)}" data-duration="{f(dur)}" data-track-index="{2 + k % 2}">'
        f'<img id="pimg-{sid}" src="assets/personaje/{pose}.png" alt="" style="width:{w}px;height:{h}px;left:{540 - w // 2}px;bottom:{bottom}px"></div>')
    if k == 0:
        tw("fromTo", f"#pimg-{sid}", {"y": 40, "opacity": 1}, a, {"y": 0, "duration": 0.6, "ease": "expo.out"})
    else:
        tw("fromTo", f"#pimg-{sid}", {"y": 26, "scaleY": 0.93, "scaleX": 1.04}, a, {"y": 0, "scaleY": 1, "scaleX": 1, "duration": 0.34, "ease": "back.out(2.2)"})
    sway = max(0.6, (b - a) / 2)
    tw("fromTo", f"#pimg-{sid}", {"rotation": -0.8, "x": -5}, a + 0.3, {"rotation": 0.8, "x": 5, "duration": sway, "yoyo": True, "repeat": 1, "ease": "sine.inOut"})

# ---------- subtítulos palabra a palabra ----------
groups = []
ENLACE = {"y", "o", "e", "de", "del", "la", "el", "los", "las", "un", "una", "en", "a", "al", "que", "con", "por", "para", "su", "sus", "tu", "lo", "se", "ya", "más", "muy"}
for s_, a, b in scenes:
    ws = words_of(s_["id"])
    n = len(ws)
    k = max(1, -(-n // 9))  # nº de grupos: como mucho ~9 palabras por grupo
    cuts, start = [], 0
    for g_i in range(1, k):
        ideal = round(n * g_i / k)
        best, best_cost = ideal, 99
        for c in range(max(start + 3, ideal - 3), min(n - 3, ideal + 3) + 1):
            prev = ws[c - 1]["text"]
            cost = abs(c - ideal)
            if re.search(r"[,.:;?!]$", prev):
                cost -= 3
            if prev.lower().strip("¿¡,.:") in ENLACE:
                cost += 4
            if cost < best_cost:
                best, best_cost = c, cost
        cuts.append(best)
        start = best
    edges = [0] + cuts + [n]
    for x, y in zip(edges, edges[1:]):
        if y > x:
            groups.append(ws[x:y])
cap_blocks = []
for gi, g in enumerate(groups):
    g0 = max(0.1, g[0]["start"] - 0.12)
    g1 = END - 0.4 if gi == len(groups) - 1 else max(0.1, groups[gi + 1][0]["start"] - 0.12)
    spans = " ".join(f'<span class="w{" k" if w["clave"] else ""}" id="{w["id"]}">{w["text"]}</span>' for w in g)
    cap_blocks.append(f'<div id="cap{gi}" class="clip cap" data-start="{f(g0)}" data-duration="{f(g1 - g0)}" data-track-index="4"><div class="ci" id="ci{gi}">{spans}</div></div>')
    tw("from", f"#ci{gi}", {"y": 22, "opacity": 0, "duration": 0.35, "ease": "expo.out"}, g0)
    if gi < len(groups) - 1:
        tw("to", f"#ci{gi}", {"opacity": 0, "y": -10, "duration": 0.1, "ease": "power2.in"}, g1 - 0.11)
    for w in g:
        col = "#FF8A2A" if w["clave"] else "#EEF6FF"
        tw("to", f"#{w['id']}", {"color": col, "duration": 0.12, "ease": "power1.out"}, w["start"] - 0.03)

# ---------- fondo vivo: rejilla 3D, anillo holográfico y partículas hex ----------
tw("fromTo", "#bp", {"backgroundPosition": "0px 0px"}, 0, {"backgroundPosition": f"0px {round(END * 14)}px", "duration": END, "ease": "none"})
tw("fromTo", "#ring1", {"rotationZ": 0}, 0, {"rotationZ": 90, "duration": END, "ease": "none"})
tw("fromTo", "#ring2", {"rotationZ": 0}, 0, {"rotationZ": -140, "duration": END, "ease": "none"})
HEX = ["Ø 120", "12 V", "PCIe 4.0", "DDR5", "M.2", "AM5", "ATX", "650 W", "R 45", "6.000 MB/s", "x16", "5 V"]
parts = []
for i, h in enumerate(HEX):
    x = 60 + (i * 83) % 940
    y = 1300 + (i * 137) % 560
    parts.append(f'<span class="hex" data-layout-ignore id="hx{i}" style="left:{x}px;top:{y}px">{h}</span>')
    tw("fromTo", f"#hx{i}", {"y": 0, "opacity": 0}, 0, {"y": -500 - (i % 4) * 80, "opacity": 0.45, "duration": END, "ease": "none"})

# ---------- pista de efectos: alinear el golpe y repartir en carriles sin solapes ----------
fx_blocks, lanes = [], []
for i, (t, name, vol, dur) in enumerate(sorted(SFX)):
    info = PICOS[name]
    start = max(0.0, t + 1 / 60 - info["pico_s"])
    length = min(info["dur_s"], dur) if dur else info["dur_s"]
    lane = next((j for j, end in enumerate(lanes) if end <= start), None)
    if lane is None:
        lanes.append(0)
        lane = len(lanes) - 1
    lanes[lane] = start + length
    fx_blocks.append(f'<audio id="fx{i}" class="clip" src="{info["archivo"]}" data-start="{f(start)}" data-duration="{f(length)}" '
                     f'data-volume="{vol}" data-fade-out="0.05" data-track-index="{6 + lane}"></audio>')

MUSIC = ""
if False and (ROOT / "assets/audio/musica.wav").exists():  # música desactivada: la añade el creador en TikTok
    MUSIC = (f'\n  <audio id="musica" class="clip" src="assets/audio/musica.wav" data-start="0" data-duration="{f(END)}" '
             f'data-volume="0.22" data-fade-in="0.8" data-fade-out="2.5" data-track-index="30"></audio>')

html = f'''<!doctype html>
<html lang="es" data-resolution="portrait" data-composition-variables='[
  {{"id":"color-ground","type":"color","label":"Fondo","default":"#03100A"}},
  {{"id":"color-neon","type":"color","label":"Neón","default":"#39FF88"}},
  {{"id":"color-ink","type":"color","label":"Texto","default":"#EAFFF4"}},
  {{"id":"font-display","type":"string","label":"Fuente","default":"Outfit"}}
]'>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  :root {{ --ground:#03100A; --panel:rgba(5,30,19,0.94); --neon:#39FF88; --mint:#00E0A4; --ink:#EAFFF4; --muted:#6FA389; --wait:#4E8068; --hot:#FF3B6B; --font-display:"Outfit"; }}
  @font-face {{ font-family:"Space Grotesk"; src:url("assets/fonts/space-grotesk-latin-500-normal.woff2") format("woff2"); font-weight:400 600; }}
  @font-face {{ font-family:"Space Grotesk"; src:url("assets/fonts/space-grotesk-latin-700-normal.woff2") format("woff2"); font-weight:700 900; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
  #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:var(--font-display); color:var(--ink); }}
  .abs {{ position:absolute; }}
  #ground {{ position:absolute; inset:0; background:var(--ground); }}
  #glow-top {{ position:absolute; left:-200px; top:-300px; width:1480px; height:1300px; background:radial-gradient(closest-side, rgba(79,216,255,0.16), rgba(79,216,255,0.04) 55%, rgba(79,216,255,0) 100%); }}
  #glow-bot {{ position:absolute; left:40px; top:1180px; width:1000px; height:900px; background:radial-gradient(closest-side, rgba(255,138,42,0.16), rgba(255,138,42,0) 100%); }}
  #bp {{ position:absolute; inset:0; background-image:
           linear-gradient(rgba(79,216,255,0.16) 2px, transparent 2px), linear-gradient(90deg, rgba(79,216,255,0.16) 2px, transparent 2px),
           linear-gradient(rgba(79,216,255,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(79,216,255,0.06) 1px, transparent 1px);
         background-size:200px 200px, 200px 200px, 40px 40px, 40px 40px; }}
  #vign {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 45%, rgba(6,26,51,0) 40%, rgba(3,12,26,0.85) 100%); }}
  .ringwrap {{ position:absolute; left:190px; top:1330px; width:700px; height:700px; }}
  .ring {{ position:absolute; inset:0; border-radius:50%; border:2px solid rgba(79,216,255,0.45); }}
  #ring1::before, #ring1::after {{ content:""; position:absolute; background:rgba(79,216,255,0.45); }}
  #ring1::before {{ left:50%; top:-40px; bottom:-40px; width:2px; }}
  #ring1::after {{ top:50%; left:-40px; right:-40px; height:2px; }}
  #ring2 {{ inset:70px; border:2px dashed rgba(255,138,42,0.55); }}
  .hex {{ position:absolute; font:500 26px "IBM Plex Mono"; color:rgba(79,216,255,0.55); letter-spacing:0.04em; }}
  .hud {{ position:absolute; width:60px; height:60px; border:3px solid rgba(255,138,42,0.75); }}
  .dim {{ position:absolute; height:2px; background:rgba(79,216,255,0.4); }}
  .dim::before, .dim::after {{ content:""; position:absolute; top:-10px; width:2px; height:22px; background:rgba(79,216,255,0.4); }}
  .dim::before {{ left:0; }} .dim::after {{ right:0; }}
  .dim span {{ position:absolute; left:50%; top:-36px; transform:translateX(-50%); font:500 22px "IBM Plex Mono"; color:rgba(79,216,255,0.6); white-space:nowrap; }}
  .scene, .pose, .cap {{ position:absolute; inset:0; }}
  .stage {{ position:absolute; left:0; top:615px; width:1080px; height:580px; perspective:1400px; transform:scale(0.84); transform-origin:470px 0; }}
  .orbit, .stin {{ position:absolute; inset:0; transform-style:preserve-3d; }}
  .card {{ background:var(--panel); border:2px solid var(--neon); border-radius:8px; box-shadow:0 0 0 6px rgba(57,255,136,0.06), 0 0 24px rgba(57,255,136,0.18); color:var(--ink); }}
  .hot {{ border-color:var(--hot); box-shadow:0 0 34px rgba(255,59,107,0.35), inset 0 0 40px rgba(255,59,107,0.10); }}
  .center {{ display:flex; align-items:center; justify-content:center; height:100%; }}
  .col {{ flex-direction:column; gap:14px; }}
  .big {{ font-size:60px; font-weight:800; letter-spacing:0.02em; color:var(--ink); }}
  .lbl {{ font-size:40px; font-weight:800; letter-spacing:0.04em; color:var(--ink); }}
  .mini {{ display:block; font:700 30px "JetBrains Mono"; letter-spacing:0.08em; color:var(--neon); padding:22px 28px 8px; }}
  .mini2 {{ font-size:34px; font-weight:600; color:var(--muted); }}
  .win {{ position:absolute; background:var(--panel); border:3px solid var(--neon); border-radius:20px; box-shadow:0 0 36px rgba(57,255,136,0.32); overflow:hidden; }}
  .win .bar {{ height:58px; background:rgba(57,255,136,0.12); border-bottom:3px solid var(--neon); display:flex; align-items:center; gap:10px; padding:0 20px; }}
  .win .bar i {{ width:16px; height:16px; border-radius:50%; border:3px solid var(--neon); }}
  .win .bar i:first-child {{ background:var(--neon); }}
  .win .bar span {{ margin-left:12px; font:600 28px "JetBrains Mono"; color:var(--neon); }}
  .win .body {{ position:absolute; top:58px; left:0; right:0; bottom:0; }}
  .cart3d {{ position:absolute; transform-style:preserve-3d; }}
  .cart3d .face {{ position:absolute; border:3px solid var(--neon); }}
  .cart3d .front {{ inset:0; background:#0B2A1D; border-radius:20px 20px 28px 28px; box-shadow:0 0 30px rgba(57,255,136,0.35); transform:translateZ(22px); }}
  .cart3d .side {{ top:10px; bottom:10px; right:-22px; width:44px; background:#06331F; transform:rotateY(90deg); transform-origin:50% 50%; }}
  .cart3d .top {{ left:10px; right:10px; top:-22px; height:44px; background:#0A3D26; transform:rotateX(90deg); }}
  .cart3d .notch {{ position:absolute; left:20%; right:20%; top:-3px; height:30px; border:3px solid var(--neon); border-top:none; border-radius:0 0 12px 12px; background:var(--ground); }}
  .cart3d .label {{ position:absolute; left:12%; right:12%; top:26%; bottom:12%; border:3px solid var(--neon); border-radius:12px; padding:20px; display:flex; flex-direction:column; gap:14px; background:rgba(57,255,136,0.08); }}
  .cart3d .label b {{ font-size:32px; font-weight:800; color:var(--neon); }}
  .cart3d .label span {{ height:12px; border-radius:6px; background:rgba(57,255,136,0.35); }}
  .stamp {{ font-size:56px; font-weight:800; color:var(--neon); border:6px solid var(--neon); border-radius:16px; padding:6px 26px; background:rgba(3,16,10,0.9); box-shadow:0 0 30px rgba(57,255,136,0.5); text-shadow:0 0 18px rgba(57,255,136,0.7); white-space:nowrap; }}
  .big-stamp {{ font-size:88px; }}
  .cube-wrap {{ perspective:900px; }}
  .cube {{ position:relative; transform-style:preserve-3d; }}
  .cface {{ position:absolute; left:0; top:0; display:flex; align-items:center; justify-content:center; font-size:96px; font-weight:800; color:var(--ground);
           background:var(--neon); border:4px solid #0B2A1D; box-shadow:inset 0 0 40px rgba(0,0,0,0.25); backface-visibility:hidden; }}
  .tag {{ background:var(--neon); color:var(--ground); font-size:38px; font-weight:800; padding:10px 28px; border-radius:999px; box-shadow:0 0 26px rgba(57,255,136,0.55); white-space:nowrap; }}
  .fake {{ position:absolute; left:70px; right:70px; top:46px; bottom:46px; border:5px dashed var(--neon); border-radius:20px; }}
  .code-l {{ font:500 30px/1.6 "JetBrains Mono"; color:#C9FFE2; padding:0 28px; white-space:nowrap; }}
  .meter {{ position:absolute; height:44px; border:3px solid var(--neon); border-radius:999px; background:rgba(57,255,136,0.08); overflow:hidden; }}
  .meter .fill {{ position:absolute; inset:0; background:var(--neon); transform-origin:0 50%; box-shadow:0 0 20px rgba(57,255,136,0.8); }}
  .carousel {{ position:absolute; inset:0; transform-style:preserve-3d; }}
  .carcard {{ position:absolute; left:0; top:0; width:400px; height:330px; backface-visibility:hidden; }}
  .steps {{ display:flex; justify-content:center; gap:28px; }}
  .steps i {{ width:120px; height:14px; border-radius:7px; background:#1A4632; }}
  .game {{ display:flex; align-items:center; gap:34px; padding:0 34px; }}
  .console {{ width:160px; height:160px; border-radius:22px; border:3px solid var(--neon); background:rgba(57,255,136,0.12); color:var(--neon); display:flex; align-items:center; justify-content:center; font-size:50px; font-weight:800; flex:none; }}
  .gtxt b {{ display:block; font-size:60px; font-weight:800; line-height:1.1; }}
  .gtxt span {{ display:block; font-size:32px; font-weight:600; color:var(--muted); margin-top:8px; }}
  .badge {{ display:flex; flex-direction:column; align-items:center; justify-content:center; }}
  .badge b {{ font-size:96px; font-weight:800; line-height:1; color:var(--neon); text-shadow:0 0 22px rgba(57,255,136,0.6); }}
  .badge.hot b {{ color:var(--hot); text-shadow:0 0 22px rgba(255,59,107,0.6); }}
  .badge span {{ font-size:38px; font-weight:600; margin-top:8px; }}
  #s9-cal {{ perspective:1100px; }}
  .calhead {{ position:absolute; left:0; right:0; top:0; height:100px; background:var(--neon); border-radius:18px 18px 0 0; box-shadow:0 0 30px rgba(57,255,136,0.5); display:flex; justify-content:center; gap:150px; padding-top:20px; z-index:30; }}
  .calhead i {{ width:26px; height:26px; border-radius:50%; background:var(--ground); }}
  .pages {{ position:absolute; left:0; right:0; top:100px; bottom:0; transform-style:preserve-3d; }}
  .page {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; background:#082318; border:3px solid var(--neon); border-top:none;
          border-radius:0 0 18px 18px; transform-origin:50% 0; backface-visibility:hidden; }}
  .page b {{ font-size:170px; font-weight:800; line-height:1; color:var(--ink); }}
  .page span {{ font:600 34px "JetBrains Mono"; color:var(--neon); margin-top:10px; }}
  .ai-head {{ height:90px; display:flex; align-items:center; gap:18px; padding:0 34px; font-size:36px; font-weight:700; border-bottom:3px solid rgba(57,255,136,0.4); }}
  .ai-head .dot {{ width:24px; height:24px; border-radius:50%; background:var(--neon); box-shadow:0 0 14px var(--neon); }}
  .bubble b {{ position:absolute; top:0; bottom:0; right:28px; display:flex; align-items:center; font-size:44px; font-weight:800; line-height:1.15; }}
  .input {{ margin:6px 34px 24px; height:92px; border:3px solid var(--neon); border-radius:999px; display:flex; align-items:center; padding:0 32px; font-size:42px; font-weight:700; background:rgba(57,255,136,0.06); }}
  .input .caret {{ width:5px; height:48px; background:var(--neon); margin-left:8px; }}
  .wish {{ margin:0 34px 18px; height:92px; border-radius:20px; background:rgba(57,255,136,0.08); border:2px solid rgba(57,255,136,0.55); display:flex; align-items:center; gap:22px; padding:0 26px; font-size:40px; font-weight:700; }}
  .wish .av {{ width:50px; height:50px; border-radius:50%; background:var(--neon); flex:none; }}
  .pose img {{ position:absolute; bottom:0; transform-origin:50% 100%; filter:drop-shadow(0 0 22px rgba(57,255,136,0.45)); }}
  .cap .ci {{ position:absolute; left:150px; top:300px; width:730px; font-size:58px; font-weight:700; line-height:1.16; color:var(--wait); padding-left:26px; border-left:6px solid var(--hot); letter-spacing:-0.01em; }}
  .w {{ display:inline-block; }}
  .w.k {{ text-shadow:none; }}
{escenas.CSS.replace('{{', '{').replace('}}', '}')}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920" data-fps="60">
  <div id="ground"></div>
  <div id="bp" data-layout-ignore></div>
  <div id="glow-top"></div>
  <div id="glow-bot"></div>
  <div id="vign"></div>
  <div class="dim" data-layout-ignore style="left:120px;top:230px;width:840px"><span>1080 px · LÁMINA 04 · CÓMO FUNCIONA UN PC</span></div>
  <div class="ringwrap"><div class="ring" id="ring1"></div><div class="ring" id="ring2"></div></div>
  {"".join(parts)}
  <div class="hud" style="left:48px;top:250px;border-right:none;border-bottom:none"></div>
  <div class="hud" style="right:48px;top:250px;border-left:none;border-bottom:none"></div>
  <audio id="voz" src="assets/audio/voz.wav" data-start="0" data-track-index="5"></audio>{MUSIC}
  {chr(10).join("  " + x for x in fx_blocks)}
  {chr(10).join("  " + x for x in scene_blocks)}
  {chr(10).join("  " + x for x in pose_blocks)}
  {chr(10).join("  " + x for x in cap_blocks)}
  </div>
<script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
'''
THEME = [  # tema "plano técnico": azul marino, cian y naranja
    ("57,255,136", "79,216,255"), ("#39FF88", "#4FD8FF"), ("0,224,164", "122,167,255"), ("#00E0A4", "#7AA7FF"),
    ("255,59,107", "255,138,42"), ("#FF3B6B", "#FF8A2A"), ("#03100A", "#061A33"), ("3,16,10", "6,26,51"),
    ("5,30,19", "9,30,62"), ("8,40,26", "11,36,74"), ("#EAFFF4", "#EEF6FF"), ("#6FA389", "#8BA3C7"), ("#4E8068", "#56719A"),
    ("#0B2A1D", "#0C2347"), ("#06331F", "#0A2B57"), ("#0A3D26", "#0E3366"), ("#082318", "#0A2140"), ("#1A4632", "#1C3A66"),
    ("#C9FFE2", "#D6ECFF"), ('"Outfit"', '"Space Grotesk"'), ("Outfit", "Space Grotesk"), ('"JetBrains Mono"', '"IBM Plex Mono"'),
    ("JetBrains Mono", "IBM Plex Mono"),
]
for a_, b_ in THEME:
    html = html.replace(a_, b_)
(ROOT / "index.html").write_text(html)
print("index.html", END, "s;", len(groups), "grupos de subtítulos;", len(JS), "animaciones;", len(fx_blocks), "efectos")
