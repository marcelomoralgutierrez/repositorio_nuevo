"""Genera index.html (composición HyperFrames) a partir del guion y los tiempos.

Estilo v2: cibernético verde, transiciones y objetos 3D, pensado para render a 60 fps.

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
    faces = [("0", "0", text), ("90", "0", "</>"), ("180", "0", text), ("-90", "0", "01"), ("0", "90", ""), ("0", "-90", "")]
    out = []
    for ry, rx, t in faces:
        out.append(f'<div class="cface" data-layout-ignore style="width:{size}px;height:{size}px;transform:rotateY({ry}deg) rotateX({rx}deg) translateZ({h}px)">{t}</div>')
    return f'<div class="cube" id="{id_}" style="width:{size}px;height:{size}px">{"".join(out)}</div>'


# ---------- escenas ----------
HTML = {}
x0 = 110  # margen izquierdo de la zona de ilustración (zona útil 110..970)


def scene(sid, html):
    HTML[sid] = html


# s1: cartucho 3D -> haz -> ventana nativa + sello
s = "s1"
a, b = SC[s]
scene(s, f'''
  {cart3d("s1-cart", "left:130px;top:120px;width:240px;height:290px;", "CONSOLA")}
  {beam("s1-beam", 400, 245, 170)}
  {window("s1-pc", '<div class="center col">' + ICON_PLAY.format(s=130) + '<b class="big">NATIVO</b></div>', "left:590px;top:70px;width:360px;height:390px;", "juego.exe")}
  <div class="stamp abs" id="s1-stamp" style="left:250px;top:470px;">SIN EMULADOR</div>
''')
tw("fromTo", "#s1-cart", {"rotationY": -38, "rotationX": 8}, a, {"rotationY": 22, "rotationX": -4, "duration": 3.2, "ease": "sine.inOut"})
tw("fromTo", "#s1-beam path", {"strokeDashoffset": 0}, a, {"strokeDashoffset": -78, "duration": 3.2, "ease": "none"})
tw("from", "#s1-beam", {"scaleX": 0, "transformOrigin": "0% 50%", "duration": 0.6, "ease": "expo.out"}, a + 0.35)
tw("fromTo", "#s1-pc", {"rotationY": -40, "z": -120}, a, {"rotationY": 0, "z": 0, "duration": 1.2, "ease": "expo.out"})
tw("fromTo", "#s1-stamp", {"scale": 2.4, "z": 300, "opacity": 0, "rotation": -18},
   at(s, 9) - 0.25, {"scale": 1, "z": 0, "opacity": 1, "rotation": -6, "duration": 0.45, "ease": "back.out(1.7)"})

# s2: cubo 3D "IA" + velocímetro
s = "s2"
a, b = SC[s]
scene(s, f'''
  <div class="abs cube-wrap" style="left:150px;top:150px;width:240px;height:240px">{cube("s2-cube", 220, "IA")}</div>
  <div class="card abs" id="s2-gauge" style="left:470px;top:90px;width:480px;height:380px;">
    <svg viewBox="0 0 400 240" width="420" style="position:absolute;left:25px;top:40px">
      <path d="M40 210 A160 160 0 0 1 360 210" fill="none" stroke="#123526" stroke-width="30" stroke-linecap="round"/>
      <path id="s2-arc" d="M40 210 A160 160 0 0 1 360 210" fill="none" stroke="var(--neon)" stroke-width="30" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="90"/>
      <g id="s2-needle" style="transform-origin:200px 210px"><path d="M200 210 L200 72" stroke="var(--ink)" stroke-width="10" stroke-linecap="round"/></g>
      <circle cx="200" cy="210" r="18" fill="var(--neon)"/>
    </svg>
    <b class="lbl" style="position:absolute;left:0;right:0;bottom:26px;text-align:center">VELOCIDAD</b>
  </div>
''')
tw("fromTo", "#s2-cube", {"rotationY": -30, "rotationX": -18}, a, {"rotationY": 330, "rotationX": 12, "duration": b - a, "ease": "power1.inOut"})
tw("from", "#s2-gauge", {"rotationY": 60, "z": -150, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a + 0.15)
tw("fromTo", "#s2-needle", {"rotation": -75}, at(s, 5) - 0.2, {"rotation": 72, "duration": 0.9, "ease": "back.out(1.3)"})
tw("to", "#s2-arc", {"attr": {"stroke-dashoffset": 6}, "duration": 0.9, "ease": "power3.out"}, at(s, 5) - 0.2)

# s3: ventana del emulador inclinada en 3D con "consola falsa"
s = "s3"
a, b = SC[s]
scene(s, f'''
  {window("s3-win", '<div class="fake" id="s3-fake"><div class="center col">' + ICON_PAD.format(w=210) + '<b class="lbl">CONSOLA FALSA</b></div></div>', "left:130px;top:50px;width:820px;height:480px;", "emulador")}
  <div class="tag abs" id="s3-tag" style="left:660px;top:16px;">EMULADOR</div>
''')
tw("fromTo", "#s3-win", {"rotationX": 28, "rotationY": -8}, a, {"rotationX": 6, "rotationY": 6, "duration": b - a, "ease": "sine.inOut"})
tw("from", "#s3-tag", {"scale": 0, "z": 200, "duration": 0.45, "ease": "back.out(2)"}, at(s, 1) - 0.1)
tw("from", "#s3-fake", {"scale": 0.7, "opacity": 0, "z": -120, "duration": 0.6, "ease": "expo.out"}, at(s, 2) - 0.05)
tw("to", "#s3-fake", {"opacity": 0.55, "duration": 0.35, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, at(s, 5))

# s4: código consola vs PC en paneles 3D + CPU al límite
s = "s4"
a, b = SC[s]
mips = ["lw  t0,0(a0)", "addiu t0,1", "sw  t0,0(a0)", "jr  ra"]
x86 = ["mov eax,[rdi]", "add eax,1", "mov [rdi],eax", "ret"]
left = "".join(f'<div class="code-l" id="s4-l{i}">{c}</div>' for i, c in enumerate(mips))
right = "".join(f'<div class="code-l" id="s4-r{i}">{c}</div>' for i, c in enumerate(x86))
scene(s, f'''
  <div class="card abs" id="s4-a" style="left:110px;top:40px;width:400px;height:320px;"><b class="mini">CONSOLA</b>{left}</div>
  <div class="card abs" id="s4-b" style="left:570px;top:40px;width:400px;height:320px;"><b class="mini">TU PC</b>{right}</div>
  <div class="card abs" id="s4-cpu" style="left:150px;top:410px;width:780px;height:120px;">
    <b class="lbl" style="position:absolute;left:30px;top:34px">CPU</b>
    <div class="meter" style="left:150px;top:40px;width:590px"><div class="fill" id="s4-fill"></div></div>
  </div>
''')
tw("fromTo", "#s4-a", {"rotationY": 32, "z": -80}, a, {"rotationY": 18, "z": 0, "duration": b - a, "ease": "sine.out"})
tw("fromTo", "#s4-b", {"rotationY": -32, "z": -80}, a, {"rotationY": -18, "z": 0, "duration": b - a, "ease": "sine.out"})
for i in range(4):
    tw("from", f"#s4-l{i}", {"opacity": 0, "x": -24, "duration": 0.25, "ease": "power2.out"}, a + 0.2 + i * 0.62)
    tw("from", f"#s4-r{i}", {"opacity": 0, "x": -24, "duration": 0.25, "ease": "power2.out"}, a + 0.5 + i * 0.62)
tw("fromTo", "#s4-fill", {"scaleX": 0.08}, a + 0.2, {"scaleX": 0.94, "duration": 2.8, "ease": "power2.in"})
tw("to", "#s4-fill", {"backgroundColor": "#FF3B6B", "duration": 0.3}, at(s, 9) - 0.15)
tw("to", "#s4-cpu", {"x": 7, "duration": 0.05, "yoyo": True, "repeat": 9, "ease": "none"}, at(s, 9))

# s5: traducción completada + sello "1 SOLA VEZ" que llega desde la cámara
s = "s5"
a, b = SC[s]
scene(s, f'''
  <div class="card abs" id="s5-card" style="left:130px;top:40px;width:820px;height:290px;">
    <b class="lbl" style="position:absolute;left:44px;top:38px">TRADUCCIÓN</b>
    <div class="meter" style="left:44px;top:118px;width:600px;height:56px"><div class="fill" id="s5-fill"></div></div>
    <div class="abs" id="s5-check" style="left:680px;top:92px">{CHECK.format(s=104)}</div>
    <div class="abs mini2" style="left:44px;top:206px">antes de jugar</div>
  </div>
  <div class="stamp big-stamp abs" id="s5-stamp" style="left:210px;top:380px;">1 SOLA VEZ</div>
''')
tw("from", "#s5-card", {"rotationX": -70, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
tw("fromTo", "#s5-fill", {"scaleX": 0}, a + 0.35, {"scaleX": 1, "duration": 1.4, "ease": "power3.inOut"})
tw("from", "#s5-check", {"scale": 0, "rotationY": 180, "duration": 0.5, "ease": "back.out(2)"}, a + 1.7)
tw("fromTo", "#s5-stamp", {"scale": 3, "z": 500, "opacity": 0, "rotation": 14},
   at(s, 6) - 0.3, {"scale": 1, "z": 0, "opacity": 1, "rotation": -5, "duration": 0.5, "ease": "back.out(1.6)"})

# s6: carrusel 3D máquina -> C -> nativo (la cámara gira hacia cada tarjeta)
s = "s6"
a, b = SC[s]
cards6 = [
    ("MÁQUINA", '<div class="code-l">8C 88 00 00</div><div class="code-l">25 08 00 01</div><div class="code-l">AC 88 00 00</div>'),
    ("CÓDIGO C", '<div class="code-l">t0 = MEM(a0);</div><div class="code-l">t0 += 1;</div><div class="code-l">MEM(a0) = t0;</div>'),
    ("NATIVO", '<div class="center col" style="height:220px">' + ICON_PLAY.format(s=100) + '<b class="lbl">juego.exe</b></div>'),
]
car = "".join(
    f'<div class="card carcard" data-layout-allow-overlap data-layout-allow-occlusion id="s6-c{i}" style="transform:rotateY({i * 50}deg) translateZ(430px)"><b class="mini">{t}</b>{body}</div>'
    for i, (t, body) in enumerate(cards6))
scene(s, f'''
  <div class="abs" style="left:340px;top:60px;width:400px;height:330px;transform-style:preserve-3d">
    <div id="s6-car" class="carousel">{car}</div>
  </div>
  <div class="abs steps" style="left:190px;top:470px;width:700px">
    <i id="s6-d0"></i><i id="s6-d1"></i><i id="s6-d2"></i>
  </div>
''')
tw("fromTo", "#s6-car", {"rotationY": 25, "z": -430}, a, {"rotationY": 0, "z": -430, "duration": 0.7, "ease": "expo.out"})
tw("to", "#s6-car", {"rotationY": -50, "duration": 0.8, "ease": "power3.inOut"}, at(s, 6) - 0.4)
tw("to", "#s6-car", {"rotationY": -100, "duration": 0.8, "ease": "power3.inOut"}, at(s, 14) - 0.5)
tw("to", "#s6-d0", {"backgroundColor": "#39FF88", "duration": 0.2}, a + 0.2)
tw("to", "#s6-d1", {"backgroundColor": "#39FF88", "duration": 0.2}, at(s, 6))
tw("to", "#s6-d2", {"backgroundColor": "#39FF88", "duration": 0.2}, at(s, 15))

# s7: dos juegos que se abaten en 3D
s = "s7"
a, b = SC[s]
scene(s, f'''
  <div class="card abs game" id="s7-a" style="left:120px;top:40px;width:840px;height:230px;">
    <div class="console">N64</div><div class="gtxt"><b>Majora's Mask</b><span>Zelda 64: Recompiled · 2024</span></div></div>
  <div class="card abs game" id="s7-b" style="left:120px;top:320px;width:840px;height:230px;">
    <div class="console">360</div><div class="gtxt"><b>Sonic Unleashed</b><span>Unleashed Recompiled · 2025</span></div></div>
''')
tw("from", "#s7-a", {"rotationX": -95, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.75, "ease": "expo.out"}, at(s, 2) - 0.3)
tw("from", "#s7-b", {"rotationX": -95, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.75, "ease": "expo.out"}, at(s, 8) - 0.3)

# s8: tres "monedas" que giran al entrar
s = "s8"
a, b = SC[s]
scene(s, f'''
  <div class="card badge abs" id="s8-a" style="left:120px;top:50px;width:400px;height:220px;"><b>16:9</b><span>panorámica</span></div>
  <div class="card badge hot abs" id="s8-b" style="left:560px;top:130px;width:400px;height:220px;"><b>+FPS</b><span>más fluido</span></div>
  <div class="card badge abs" id="s8-c" style="left:290px;top:370px;width:500px;height:180px;"><b>MODS</b></div>
''')
tw("from", "#s8-a", {"rotationY": -360, "scale": 0.3, "opacity": 0, "duration": 0.8, "ease": "expo.out"}, at(s, 1) - 0.25)
tw("from", "#s8-b", {"rotationY": 360, "scale": 0.3, "opacity": 0, "duration": 0.8, "ease": "expo.out"}, at(s, 4) - 0.3)
tw("from", "#s8-c", {"rotationX": 360, "scale": 0.3, "opacity": 0, "duration": 0.8, "ease": "expo.out"}, at(s, 6) - 0.45)

# s9: calendario con hojas que pasan en 3D sobre la bisagra superior
s = "s9"
a, b = SC[s]
months = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL"]
pages = "".join(f'<div class="page" data-layout-allow-overlap data-layout-allow-occlusion id="s9-p{i}" style="z-index:{20 - i}">'
                f'<b>{m}</b><span>2024</span></div>' for i, m in enumerate(months))
scene(s, f'''
  <div class="abs" id="s9-cal" style="left:300px;top:20px;width:480px;height:530px;">
    <div class="calhead"><i></i><i></i></div>
    <div class="pages">{pages}</div>
  </div>
''')
tw("from", "#s9-cal", {"rotationX": 60, "z": -200, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
for i in range(len(months) - 1):
    tw("to", f"#s9-p{i}", {"rotationX": 180, "duration": 0.5, "ease": "power2.inOut"}, a + 0.6 + i * 0.36)

# s10: terminal del asistente IA escribiendo
s = "s10"
a, b = SC[s]
code = ["// func_80041A20", "void func_80041A20(ctx) {", "  t0 = MEM_W(ctx->a0);", "  t0 += 1;", "  MEM_W(ctx->a0) = t0;", "}"]
lines = "".join(f'<div class="code-l type" id="s10-l{i}">{c}</div>' for i, c in enumerate(code))
scene(s, f'''
  <div class="card abs" id="s10-chat" style="left:110px;top:30px;width:860px;height:520px;">
    <div class="ai-head"><span class="dot" id="s10-dot"></span>Asistente de código · IA</div>
    <div style="padding:14px 6px">{lines}</div>
    <div class="meter" style="left:34px;bottom:34px;width:786px"><div class="fill" id="s10-fill"></div></div>
  </div>
''')
tw("fromTo", "#s10-chat", {"rotationX": 24, "z": -160, "opacity": 0}, a, {"rotationX": 12, "z": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
tw("to", "#s10-chat", {"rotationX": 4, "duration": b - a - 0.7, "ease": "sine.inOut"}, a + 0.7)
for i in range(len(code)):
    tw("fromTo", f"#s10-l{i}", {"clipPath": "inset(0 100% 0 0)"}, at(s, 2) + i * 0.34,
       {"clipPath": "inset(0 0% 0 0)", "duration": 0.3, "ease": "none"})
tw("to", "#s10-dot", {"opacity": 0.25, "duration": 0.3, "yoyo": True, "repeat": 7, "ease": "sine.inOut"}, a + 0.4)
tw("fromTo", "#s10-fill", {"scaleX": 0}, at(s, 12) - 0.7, {"scaleX": 1, "duration": 1.5, "ease": "power3.inOut"})

# s11: la comunidad dividida
s = "s11"
a, b = SC[s]
scene(s, f'''
  <div class="card abs bubble" id="s11-a" style="left:110px;top:40px;width:560px;height:210px;">
    <div class="abs" style="left:28px;top:50px">{THUMB.format(s=104, c="var(--neon)")}</div><b style="left:160px">¡Qué pasada de port!</b></div>
  <div class="card abs bubble hot" id="s11-b" style="left:390px;top:320px;width:580px;height:210px;">
    <div class="abs" style="left:28px;top:50px;transform:scaleY(-1)">{THUMB.format(s=104, c="#FF3B6B")}</div><b style="left:160px">“No AI code is used”</b></div>
  <svg class="abs" id="s11-crack" viewBox="0 0 400 60" style="left:340px;top:258px;width:400px"><path d="M0 30 L60 10 L110 46 L170 14 L230 50 L290 8 L350 40 L400 22" fill="none" stroke="#FF3B6B" stroke-width="8" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg>
''')
tw("from", "#s11-a", {"rotationY": -80, "transformOrigin": "0% 50%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
tw("to", "#s11-a", {"rotationY": 14, "duration": 1.2, "ease": "sine.inOut"}, at(s, 6))
tw("to", "#s11-crack path", {"attr": {"stroke-dashoffset": 0}, "duration": 0.4, "ease": "power2.out"}, at(s, 6) - 0.35)
tw("from", "#s11-b", {"rotationY": 80, "transformOrigin": "100% 50%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, at(s, 6) - 0.15)

# s12: tu propia copia
s = "s12"
a, b = SC[s]
scene(s, f'''
  {cart3d("s12-cart", "left:400px;top:30px;width:280px;height:340px;", "TU JUEGO")}
  <div class="abs" id="s12-check" style="left:640px;top:10px">{CHECK.format(s=120)}</div>
  <div class="tag abs" id="s12-tag" style="left:300px;top:450px;">El port no incluye el juego</div>
''')
tw("fromTo", "#s12-cart", {"rotationY": 40, "rotationX": 6, "opacity": 0, "z": -200}, a,
   {"rotationY": -20, "rotationX": -4, "opacity": 1, "z": 0, "duration": b - a, "ease": "power2.out"})
tw("from", "#s12-check", {"scale": 0, "rotationY": -180, "duration": 0.55, "ease": "back.out(2)"}, at(s, 3) - 0.15)
tw("from", "#s12-tag", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.6, "ease": "expo.out"}, at(s, 2))

# s13: comentarios
s = "s13"
a, b = SC[s]
wishes = ["Metroid Prime", "GTA San Andreas", "Mario Kart 64"]
bubbles = "".join(f'<div class="wish" id="s13-w{i}"><span class="av"></span>{w}</div>' for i, w in enumerate(wishes))
scene(s, f'''
  <div class="card abs" id="s13-box" style="left:110px;top:20px;width:860px;height:530px;">
    <b class="mini">COMENTARIOS</b>
    <div class="input"><span id="s13-type">¿Cuál quieres nativo?</span><i class="caret" id="s13-caret"></i></div>
    {bubbles}
  </div>
''')
tw("from", "#s13-box", {"rotationY": -70, "z": -200, "opacity": 0, "duration": 0.75, "ease": "expo.out"}, a)
tw("fromTo", "#s13-type", {"clipPath": "inset(0 100% 0 0)"}, a + 0.4, {"clipPath": "inset(0 0% 0 0)", "duration": 1.0, "ease": "none"})
tw("to", "#s13-caret", {"opacity": 0, "duration": 0.4, "yoyo": True, "repeat": 5, "ease": "steps(1)"}, a + 1.5)
for i in range(3):
    tw("from", f"#s13-w{i}", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.55, "ease": "expo.out"}, at(s, 7) + i * 0.32)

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

# ---------- personaje: fundido cruzado entre poses + balanceo ----------
pose_blocks = []
XF = 0.3
for k, (s_, a, b) in enumerate(scenes):
    sid, pose = s_["id"], s_["pose"]
    w0, h0 = POSE_SRC[pose]
    h = POSE_H.get(pose, 700)
    w = round(w0 * h / h0)
    last = k == len(scenes) - 1
    dur = (b - a) + (0 if last else XF)
    pose_blocks.append(
        f'<div id="pose-{sid}" class="clip pose" data-start="{f(a)}" data-duration="{f(dur)}" data-track-index="{2 + k % 2}">'
        f'<img id="pimg-{sid}" src="assets/personaje/{pose}.png" alt="" style="width:{w}px;height:{h}px;left:{540 - w // 2}px"></div>')
    if k == 0:
        tw("fromTo", f"#pimg-{sid}", {"y": 40, "opacity": 1}, a, {"y": 0, "duration": 0.6, "ease": "expo.out"})
    else:
        tw("fromTo", f"#pimg-{sid}", {"y": 34, "opacity": 0, "scale": 0.97}, a, {"y": 0, "opacity": 1, "scale": 1, "duration": XF + 0.1, "ease": "power3.out"})
    if not last:
        tw("to", f"#pimg-{sid}", {"opacity": 0, "y": 10, "duration": XF - 0.02, "ease": "power2.in"}, b)
    sway = max(0.6, (b - a) / 2)
    tw("fromTo", f"#pimg-{sid}", {"rotation": -0.8, "x": -5}, a + 0.3, {"rotation": 0.8, "x": 5, "duration": sway, "yoyo": True, "repeat": 1, "ease": "sine.inOut"})

# ---------- subtítulos palabra a palabra ----------
groups = []
for s_, a, b in scenes:
    ws = words_of(s_["id"])
    chunk = []
    for w in ws:
        chunk.append(w)
        brk = re.search(r"[.:?]$", w["text"]) and len(chunk) >= 4
        if len(chunk) >= 10 or brk:
            groups.append(chunk)
            chunk = []
    if chunk:
        if groups and groups[-1][0]["s"] == s_["id"] and len(chunk) <= 3 and len(groups[-1]) <= 9:
            groups[-1] += chunk
        else:
            groups.append(chunk)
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
        col = "#39FF88" if w["clave"] else "#EAFFF4"
        tw("to", f"#{w['id']}", {"color": col, "duration": 0.12, "ease": "power1.out"}, w["start"] - 0.03)

# ---------- fondo vivo: rejilla 3D, anillo holográfico y partículas hex ----------
tw("fromTo", "#floor", {"backgroundPositionY": "0px"}, 0, {"backgroundPositionY": f"{round(END * 60)}px", "duration": END, "ease": "none"})
tw("fromTo", "#ring1", {"rotationX": 74, "rotationZ": 0}, 0, {"rotationX": 74, "rotationZ": 360, "duration": END, "ease": "none"})
tw("fromTo", "#ring2", {"rotationX": 74, "rotationZ": 0}, 0, {"rotationX": 74, "rotationZ": -540, "duration": END, "ease": "none"})
HEX = ["0x1F", "MIPS", "01", "0xA0", "PPC", "C++", "10", "0x80", "x86", "0xFF", "jr ra", "01"]
parts = []
for i, h in enumerate(HEX):
    x = 60 + (i * 83) % 940
    y = 1300 + (i * 137) % 560
    parts.append(f'<span class="hex" data-layout-ignore id="hx{i}" style="left:{x}px;top:{y}px">{h}</span>')
    tw("fromTo", f"#hx{i}", {"y": 0, "opacity": 0}, 0, {"y": -900 - (i % 4) * 120, "opacity": 0.5, "duration": END, "ease": "none"})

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
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
  #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:var(--font-display); color:var(--ink); }}
  .abs {{ position:absolute; }}
  #ground {{ position:absolute; inset:0; background:var(--ground); }}
  #glow-top {{ position:absolute; left:-200px; top:-300px; width:1480px; height:1300px; background:radial-gradient(closest-side, rgba(57,255,136,0.20), rgba(57,255,136,0.06) 55%, rgba(57,255,136,0) 100%); }}
  #glow-bot {{ position:absolute; left:40px; top:1180px; width:1000px; height:900px; background:radial-gradient(closest-side, rgba(0,224,164,0.28), rgba(0,224,164,0) 100%); }}
  #floorwrap {{ position:absolute; left:0; top:1150px; width:1080px; height:770px; perspective:700px; overflow:hidden; }}
  #floor {{ position:absolute; left:-900px; right:-900px; top:0; height:1500px; transform-origin:50% 0; transform:rotateX(68deg);
           background-image:linear-gradient(rgba(57,255,136,0.8) 3px, transparent 3px), linear-gradient(90deg, rgba(57,255,136,0.8) 3px, transparent 3px);
           background-size:120px 120px; }}
  #floorfade {{ position:absolute; left:0; top:1150px; width:1080px; height:260px; background:linear-gradient(var(--ground), rgba(3,16,10,0)); }}
  #scan {{ position:absolute; inset:0; background:repeating-linear-gradient(0deg, rgba(0,0,0,0.16) 0 2px, rgba(0,0,0,0) 2px 5px); pointer-events:none; }}
  .ringwrap {{ position:absolute; left:140px; top:1360px; width:800px; height:800px; perspective:900px; }}
  .ring {{ position:absolute; inset:0; border-radius:50%; border:4px solid rgba(57,255,136,0.75); }}
  #ring2 {{ inset:90px; border:3px dashed rgba(0,224,164,0.8); }}
  .hex {{ position:absolute; font:600 28px "JetBrains Mono"; color:rgba(57,255,136,0.55); }}
  .hud {{ position:absolute; width:70px; height:70px; border:4px solid rgba(57,255,136,0.6); }}
  .scene, .pose, .cap {{ position:absolute; inset:0; }}
  .stage {{ position:absolute; left:0; top:615px; width:1080px; height:580px; perspective:1400px; transform:scale(0.84); transform-origin:470px 0; }}
  .orbit, .stin {{ position:absolute; inset:0; transform-style:preserve-3d; }}
  .card {{ background:var(--panel); border:3px solid var(--neon); border-radius:18px; box-shadow:0 0 0 1px rgba(57,255,136,0.25), 0 0 34px rgba(57,255,136,0.30), inset 0 0 40px rgba(57,255,136,0.08); color:var(--ink); }}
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
  .cap .ci {{ position:absolute; left:135px; top:300px; width:760px; font-size:58px; font-weight:800; line-height:1.16; color:var(--wait); }}
  .w {{ display:inline-block; }}
  .w.k {{ text-shadow:0 0 18px rgba(57,255,136,0.45); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920" data-fps="60">
  <div id="ground"></div>
  <div id="glow-top"></div>
  <div id="floorwrap" data-layout-ignore><div id="floor" data-layout-ignore></div></div>
  <div id="floorfade"></div>
  <div id="glow-bot"></div>
  <div class="ringwrap"><div class="ring" id="ring1"></div><div class="ring" id="ring2"></div></div>
  {"".join(parts)}
  <div class="hud" style="left:48px;top:250px;border-right:none;border-bottom:none"></div>
  <div class="hud" style="right:48px;top:250px;border-left:none;border-bottom:none"></div>
  <audio id="voz" src="assets/audio/voz.wav" data-start="0" data-track-index="5"></audio>
  {chr(10).join("  " + x for x in scene_blocks)}
  {chr(10).join("  " + x for x in pose_blocks)}
  {chr(10).join("  " + x for x in cap_blocks)}
  <div id="scan"></div>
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
(ROOT / "index.html").write_text(html)
print("index.html", END, "s;", len(groups), "grupos de subtítulos;", len(JS), "animaciones")
