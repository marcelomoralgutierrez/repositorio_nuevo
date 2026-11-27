"""Genera index.html (composición HyperFrames) a partir del guion y los tiempos.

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

# Escala de cada pose (altura en px dentro del vídeo, anclada abajo).
POSE_H = {"senala-arriba": 760, "para": 740, "piensa": 740, "saluda": 740, "senala-lado": 740}
POSE_SRC = {"emocionado": (804, 855), "encoge": (868, 852), "explica": (786, 859), "facepalm": (798, 838),
            "para": (747, 1002), "piensa": (591, 1000), "saluda": (837, 996), "senala-arriba": (1199, 1305),
            "senala-lado": (605, 990), "sorpresa": (808, 861), "vamos": (794, 856)}


def f(x):
    return f"{x:.3f}"


def words_of(sid):
    return [w for w in W if w["s"] == sid]


def at(sid, i):
    """Momento en que se dice la palabra i de la frase sid."""
    return words_of(sid)[i]["start"]


# ---------- ventanas de escena ----------
scenes = []
for i, s in enumerate(G):
    start = 0.0 if i == 0 else T[s["id"]]["start"] - 0.05
    end = END if i == len(G) - 1 else T[G[i + 1]["id"]]["start"] - 0.05
    scenes.append((s, round(start, 3), round(end, 3)))

# ---------- grupos de subtítulos ----------
groups = []
for s, sc0, sc1 in scenes:
    ws = words_of(s["id"])
    chunk = []
    for w in ws:
        chunk.append(w)
        brk = re.search(r"[.:?]$", w["text"]) and len(chunk) >= 4
        if len(chunk) >= 10 or brk:
            groups.append(chunk)
            chunk = []
    if chunk:
        if groups and groups[-1][0]["s"] == s["id"] and len(chunk) <= 3 and len(groups[-1]) <= 9:
            groups[-1] += chunk
        else:
            groups.append(chunk)
gtimes = []
for gi, g in enumerate(groups):
    g0 = max(0.1, g[0]["start"] - 0.08)
    g1 = END - 0.4 if gi == len(groups) - 1 else max(0.1, groups[gi + 1][0]["start"] - 0.08)
    gtimes.append((round(g0, 3), round(g1, 3)))

# ---------- piezas reutilizables ----------
ICON_PLAY = '<svg viewBox="0 0 100 100" width="{s}" height="{s}"><path d="M28 18 L84 50 L28 82 Z" fill="var(--color-accent)" stroke="var(--color-ink)" stroke-width="7" stroke-linejoin="round"/></svg>'
ICON_PAD = ('<svg viewBox="0 0 200 120" width="{w}"><path d="M40 20 H160 C190 20 198 60 192 90 C186 118 160 116 145 92 L132 74 H68 L55 92 C40 116 14 118 8 90 C2 60 10 20 40 20 Z" '
            'fill="#fff" stroke="var(--color-ink)" stroke-width="8" stroke-linejoin="round"/>'
            '<path d="M50 48 V76 M36 62 H64" stroke="var(--color-ink)" stroke-width="9" stroke-linecap="round"/>'
            '<circle cx="140" cy="54" r="9" fill="var(--color-accent)"/><circle cx="160" cy="72" r="9" fill="var(--color-ink)"/></svg>')
ARROW = ('<svg viewBox="0 0 200 60" width="{w}"><path d="M8 30 H170" stroke="var(--color-ink)" stroke-width="10" stroke-linecap="round"/>'
         '<path d="M150 8 L190 30 L150 52" fill="none" stroke="var(--color-ink)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>')
CHECK = ('<svg viewBox="0 0 100 100" width="{s}"><circle cx="50" cy="50" r="44" fill="var(--color-accent)" stroke="var(--color-ink)" stroke-width="7"/>'
         '<path d="M28 52 L44 67 L73 36" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>')
THUMB = ('<svg viewBox="0 0 100 100" width="{s}"><path d="M30 46 L46 14 C54 12 58 18 56 28 L53 42 H80 C88 42 92 50 89 57 L80 82 C78 87 74 90 68 90 H30 Z" fill="#fff" stroke="var(--color-ink)" stroke-width="7" stroke-linejoin="round"/>'
         '<rect x="10" y="44" width="20" height="48" rx="4" fill="var(--color-accent)" stroke="var(--color-ink)" stroke-width="7"/></svg>')


def window(inner, cls="", style="", title=""):
    return (f'<div class="win {cls}" style="{style}"><div class="bar"><i></i><i></i><i></i><span>{title}</span></div>'
            f'<div class="body">{inner}</div></div>')


def cart(id_, style, label="CONSOLA"):
    return (f'<div class="cart" id="{id_}" style="{style}"><div class="notch"></div>'
            f'<div class="label"><b>{label}</b><span></span><span></span></div></div>')


# ---------- escenas: HTML + animaciones ----------
scene_html = {}
scene_js = {}


def add(sid, html, js):
    scene_html[sid] = html
    scene_js[sid] = js


s = "s1"
add(s, f'''
  {cart("s1-cart", "left:70px;top:110px;width:270px;height:320px;")}
  <div class="abs" id="s1-arrow" style="left:370px;top:240px;">{ARROW.format(w=190)}</div>
  {window('<div class="center col">' + ICON_PLAY.format(s=150) + '<b class="big">NATIVO</b></div>', style="left:590px;top:60px;width:420px;height:430px;", title="juego.exe").replace('class="win "', 'class="win " id="s1-pc"')}
  <div class="stamp abs" id="s1-stamp" style="left:250px;top:470px;">SIN EMULADOR</div>
''', f'''
  tl.from("#s1-arrow", {{scaleX: 0.2, transformOrigin: "0% 50%", duration: 0.5, ease: "power3.out"}}, 0.5);
  tl.from("#s1-pc", {{y: 30, rotation: 3, duration: 0.45, ease: "back.out(1.8)"}}, 0.8);
  tl.from("#s1-stamp", {{scale: 1.8, opacity: 0, rotation: -18, duration: 0.3, ease: "back.out(2.2)"}}, {f(at(s, 9) - 0.05)});
''')

s = "s2"
add(s, f'''
  <div class="chip abs" id="s2-chip" style="left:110px;top:140px;">IA</div>
  <div class="card abs" id="s2-gauge" style="left:470px;top:90px;width:500px;height:380px;">
    <svg viewBox="0 0 400 240" width="440" style="position:absolute;left:25px;top:40px">
      <path d="M40 210 A160 160 0 0 1 360 210" fill="none" stroke="#E6DCCB" stroke-width="34" stroke-linecap="round"/>
      <path id="s2-arc" d="M40 210 A160 160 0 0 1 360 210" fill="none" stroke="var(--color-accent)" stroke-width="34" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="88"/>
      <g id="s2-needle" style="transform-origin:200px 210px"><path d="M200 210 L200 70" stroke="var(--color-ink)" stroke-width="12" stroke-linecap="round"/></g>
      <circle cx="200" cy="210" r="20" fill="var(--color-ink)"/>
    </svg>
    <b class="lbl" style="position:absolute;left:0;right:0;bottom:26px;text-align:center">VELOCIDAD</b>
  </div>
''', f'''
  tl.from("#s2-chip", {{scale: 0, rotation: -40, duration: 0.4, ease: "back.out(2)"}}, {f(T[s]['start'] + 0.0)});
  tl.from("#s2-gauge", {{x: 120, opacity: 0, duration: 0.35, ease: "power3.out"}}, {f(T[s]['start'] + 0.15)});
  tl.fromTo("#s2-needle", {{rotation: -75}}, {{rotation: 72, duration: 0.7, ease: "back.out(1.4)"}}, {f(at(s, 5) - 0.1)});
  tl.to("#s2-arc", {{attr: {{"stroke-dashoffset": 6}}, duration: 0.7, ease: "power2.out"}}, {f(at(s, 5) - 0.1)});
''')

s = "s3"
add(s, f'''
  {window('<div class="fake" id="s3-fake"><div class="center col">' + ICON_PAD.format(w=230) + '<b class="lbl">CONSOLA FALSA</b></div></div>', style="left:110px;top:40px;width:860px;height:520px;", title="emulador").replace('class="win "', 'class="win " id="s3-win"')}
  <div class="tag abs" id="s3-tag" style="left:640px;top:10px;">EMULADOR</div>
''', f'''
  tl.from("#s3-win", {{y: -80, opacity: 0, duration: 0.35, ease: "power3.out"}}, {f(T[s]['start'])});
  tl.from("#s3-tag", {{scale: 0, duration: 0.3, ease: "back.out(2.4)"}}, {f(at(s, 1) - 0.05)});
  tl.from("#s3-fake", {{scale: 0.6, opacity: 0, duration: 0.35, ease: "back.out(1.6)"}}, {f(at(s, 2))});
  tl.to("#s3-fake", {{x: -6, duration: 0.06, yoyo: true, repeat: 5, ease: "none"}}, {f(at(s, 6))});
''')

s = "s4"
mips = ["lw  t0,0(a0)", "addiu t0,1", "sw  t0,0(a0)", "jr  ra"]
x86 = ["mov eax,[rdi]", "add eax,1", "mov [rdi],eax", "ret"]
left = "".join(f'<div class="code-l" id="s4-l{i}">{c}</div>' for i, c in enumerate(mips))
right = "".join(f'<div class="code-l" id="s4-r{i}">{c}</div>' for i, c in enumerate(x86))
add(s, f'''
  <div class="card navy abs" style="left:40px;top:40px;width:440px;height:330px;"><b class="mini">CONSOLA</b>{left}</div>
  <div class="abs" style="left:487px;top:180px;">{ARROW.format(w=100)}</div>
  <div class="card navy abs" style="left:600px;top:40px;width:440px;height:330px;"><b class="mini">TU PC</b>{right}</div>
  <div class="card abs" id="s4-cpu" style="left:140px;top:420px;width:800px;height:120px;">
    <b class="lbl" style="position:absolute;left:30px;top:30px">CPU</b>
    <div class="meter" style="left:160px;top:38px;width:600px"><div class="fill" id="s4-fill"></div></div>
  </div>
''', "\n".join(
    [f'  tl.from("#s4-l{i}", {{opacity: 0, x: -20, duration: 0.12}}, {f(T[s]["start"] + 0.15 + i * 0.62)});\n'
     f'  tl.from("#s4-r{i}", {{opacity: 0, x: -20, duration: 0.12}}, {f(T[s]["start"] + 0.42 + i * 0.62)});' for i in range(4)]) + f'''
  tl.fromTo("#s4-fill", {{scaleX: 0.1}}, {{scaleX: 0.93, duration: 2.6, ease: "power1.in"}}, {f(T[s]['start'] + 0.2)});
  tl.to("#s4-fill", {{backgroundColor: "#E2401B", duration: 0.2}}, {f(at(s, 9) - 0.1)});
  tl.to("#s4-cpu", {{x: 8, duration: 0.05, yoyo: true, repeat: 7, ease: "none"}}, {f(at(s, 9))});
''')

s = "s5"
add(s, f'''
  <div class="card abs" id="s5-card" style="left:110px;top:30px;width:860px;height:300px;">
    <b class="lbl" style="position:absolute;left:44px;top:38px">TRADUCCIÓN</b>
    <div class="meter" style="left:44px;top:120px;width:640px;height:60px"><div class="fill" id="s5-fill"></div></div>
    <div class="abs" id="s5-check" style="left:720px;top:96px">{CHECK.format(s=110)}</div>
    <div class="abs mini2" style="left:44px;top:215px">antes de jugar</div>
  </div>
  <div class="stamp big-stamp abs" id="s5-stamp" style="left:200px;top:380px;">1 SOLA VEZ</div>
''', f'''
  tl.from("#s5-card", {{scale: 0.85, opacity: 0, duration: 0.3, ease: "back.out(1.6)"}}, {f(T[s]['start'])});
  tl.fromTo("#s5-fill", {{scaleX: 0}}, {{scaleX: 1, duration: 1.2, ease: "power2.inOut"}}, {f(T[s]['start'] + 0.3)});
  tl.from("#s5-check", {{scale: 0, duration: 0.3, ease: "back.out(2.5)"}}, {f(T[s]['start'] + 1.5)});
  tl.from("#s5-stamp", {{scale: 2, opacity: 0, rotation: 12, duration: 0.3, ease: "back.out(2)"}}, {f(at(s, 6) - 0.05)});
''')

s = "s6"
add(s, f'''
  <div class="card navy abs" id="s6-a" style="left:20px;top:110px;width:310px;height:330px;"><b class="mini">MÁQUINA</b>
    <div class="code-l">8C 88 00 00</div><div class="code-l">25 08 00 01</div><div class="code-l">AC 88 00 00</div></div>
  <div class="abs" id="s6-ar1" style="left:332px;top:250px;">{ARROW.format(w=56)}</div>
  <div class="card navy abs" id="s6-b" style="left:390px;top:110px;width:310px;height:330px;"><b class="mini">CÓDIGO C</b>
    <div class="code-l">t0 = MEM(a0);</div><div class="code-l">t0 += 1;</div><div class="code-l">MEM(a0) = t0;</div></div>
  <div class="abs" id="s6-ar2" style="left:702px;top:250px;">{ARROW.format(w=56)}</div>
  <div class="abs" id="s6-c" style="left:760px;top:110px;width:300px;height:330px;">{window('<div class="center col">' + ICON_PLAY.format(s=110) + '<b class="lbl">.EXE</b></div>', style="position:absolute;inset:0;", title="nativo")}</div>
''', f'''
  tl.from("#s6-a", {{y: 60, opacity: 0, duration: 0.3, ease: "power3.out"}}, {f(T[s]['start'])});
  tl.from("#s6-ar1", {{scaleX: 0, transformOrigin: "0% 50%", duration: 0.25}}, {f(at(s, 6) - 0.3)});
  tl.from("#s6-b", {{y: 60, opacity: 0, duration: 0.3, ease: "power3.out"}}, {f(at(s, 6) - 0.15)});
  tl.from("#s6-ar2", {{scaleX: 0, transformOrigin: "0% 50%", duration: 0.25}}, {f(at(s, 12) - 0.3)});
  tl.from("#s6-c", {{scale: 0.5, opacity: 0, duration: 0.35, ease: "back.out(2)"}}, {f(at(s, 16) - 0.1)});
''')

s = "s7"
add(s, f'''
  <div class="card abs game" id="s7-a" style="left:90px;top:30px;width:900px;height:240px;">
    <div class="console navy">N64</div><div class="gtxt"><b>Majora's Mask</b><span>Zelda 64: Recompiled · 2024</span></div></div>
  <div class="card abs game" id="s7-b" style="left:90px;top:320px;width:900px;height:240px;">
    <div class="console navy">360</div><div class="gtxt"><b>Sonic Unleashed</b><span>Unleashed Recompiled · 2025</span></div></div>
''', f'''
  tl.from("#s7-a", {{x: -1000, duration: 0.4, ease: "power4.out"}}, {f(at(s, 2) - 0.2)});
  tl.from("#s7-b", {{x: 1000, duration: 0.4, ease: "power4.out"}}, {f(at(s, 8) - 0.2)});
''')

s = "s8"
add(s, f'''
  <div class="card badge abs" id="s8-a" style="left:60px;top:60px;width:440px;height:220px;"><b>16:9</b><span>panorámica</span></div>
  <div class="card badge orange abs" id="s8-b" style="left:580px;top:140px;width:440px;height:220px;"><b>+FPS</b><span>más fluido</span></div>
  <div class="card badge navy abs" id="s8-c" style="left:280px;top:360px;width:520px;height:200px;"><b>MODS</b></div>
''', f'''
  tl.from("#s8-a", {{scale: 0, rotation: -10, duration: 0.3, ease: "back.out(2.2)"}}, {f(at(s, 1) - 0.1)});
  tl.from("#s8-b", {{scale: 0, rotation: 10, duration: 0.3, ease: "back.out(2.2)"}}, {f(at(s, 4) - 0.1)});
  tl.from("#s8-c", {{scale: 0, duration: 0.3, ease: "back.out(2.2)"}}, {f(at(s, 6) - 0.3)});
''')

s = "s9"
months = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL"]
pages = "".join(f'<div class="page" data-layout-allow-overlap data-layout-allow-occlusion id="s9-p{i}">{m}</div>' for i, m in enumerate(months))
add(s, f'''
  <div class="card abs" id="s9-cal" style="left:290px;top:30px;width:500px;height:520px;overflow:hidden">
    <div class="calhead"></div>{pages}</div>
''', f'''
  tl.from("#s9-cal", {{y: -300, opacity: 0, duration: 0.35, ease: "bounce.out"}}, {f(T[s]['start'])});
''' + "\n".join(f'  tl.to("#s9-p{i}", {{yPercent: -110, rotationX: 70, opacity: 0, duration: 0.18, ease: "power2.in"}}, {f(T[s]["start"] + 0.55 + i * 0.32)});' for i in range(len(months) - 1)))

s = "s10"
code = ["// func_80041A20", "void func_80041A20(ctx) {", "  t0 = MEM_W(ctx->a0);", "  t0 += 1;", "  MEM_W(ctx->a0) = t0;", "}"]
lines = "".join(f'<div class="code-l" id="s10-l{i}">{c}</div>' for i, c in enumerate(code))
add(s, f'''
  <div class="card navy abs" id="s10-chat" style="left:60px;top:20px;width:960px;height:540px;">
    <div class="ai-head"><span class="dot"></span>Asistente de código · IA</div>
    <div style="padding:10px 36px">{lines}</div>
    <div class="meter dark" style="left:36px;bottom:34px;width:884px"><div class="fill" id="s10-fill"></div></div>
  </div>
''', f'''
  tl.from("#s10-chat", {{y: 120, opacity: 0, duration: 0.35, ease: "power3.out"}}, {f(T[s]['start'])});
''' + "\n".join(f'  tl.from("#s10-l{i}", {{opacity: 0, x: -14, duration: 0.08}}, {f(at(s, 2) + i * 0.32)});' for i in range(len(code))) + f'''
  tl.fromTo("#s10-fill", {{scaleX: 0}}, {{scaleX: 1, duration: 1.4, ease: "power3.inOut"}}, {f(at(s, 12) - 0.6)});
''')

s = "s11"
add(s, f'''
  <div class="card abs bubble" id="s11-a" style="left:50px;top:40px;width:560px;height:220px;">
    <div class="abs" style="left:28px;top:50px">{THUMB.format(s=110)}</div><b style="left:160px">¡Qué pasada de port!</b></div>
  <div class="card abs bubble navy" id="s11-b" style="left:420px;top:320px;width:610px;height:220px;">
    <div class="abs" style="left:28px;top:50px;transform:scaleY(-1)">{THUMB.format(s=110)}</div><b style="left:160px">“No AI code is used”</b></div>
  <svg class="abs" id="s11-crack" viewBox="0 0 400 60" style="left:340px;top:262px;width:400px"><path d="M0 30 L60 10 L110 46 L170 14 L230 50 L290 8 L350 40 L400 22" fill="none" stroke="var(--color-accent)" stroke-width="10" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg>
''', f'''
  tl.from("#s11-a", {{x: -700, duration: 0.35, ease: "power3.out"}}, {f(T[s]['start'])});
  tl.to("#s11-crack path", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.3, ease: "power2.out"}}, {f(at(s, 6) - 0.3)});
  tl.from("#s11-b", {{x: 700, duration: 0.35, ease: "power3.out"}}, {f(at(s, 6) - 0.1)});
''')

s = "s12"
add(s, f'''
  {cart("s12-cart", "left:370px;top:20px;width:340px;height:400px;", "TU JUEGO")}
  <div class="abs" id="s12-check" style="left:640px;top:0px">{CHECK.format(s=130)}</div>
  <div class="tag abs" id="s12-tag" style="left:330px;top:460px;font-size:34px">El port no incluye el juego</div>
''', f'''
  tl.from("#s12-cart", {{y: 200, opacity: 0, duration: 0.35, ease: "back.out(1.5)"}}, {f(T[s]['start'])});
  tl.from("#s12-check", {{scale: 0, rotation: -90, duration: 0.3, ease: "back.out(2.4)"}}, {f(at(s, 4) - 0.1)});
  tl.from("#s12-tag", {{y: 40, opacity: 0, duration: 0.3, ease: "power3.out"}}, {f(at(s, 2))});
''')

s = "s13"
wishes = ["Metroid Prime", "GTA San Andreas", "Mario Kart 64"]
bubbles = "".join(f'<div class="wish" id="s13-w{i}"><span class="av"></span>{w}</div>' for i, w in enumerate(wishes))
add(s, f'''
  <div class="card abs" id="s13-box" style="left:70px;top:20px;width:940px;height:540px;">
    <b class="mini dark">COMENTARIOS</b>
    <div class="input"><span id="s13-type">¿Cuál quieres nativo?</span><i class="caret"></i></div>
    {bubbles}
  </div>
''', f'''
  tl.from("#s13-box", {{scale: 0.8, opacity: 0, duration: 0.3, ease: "back.out(1.7)"}}, {f(T[s]['start'])});
  tl.from("#s13-type", {{clipPath: "inset(0 100% 0 0)", duration: 0.9, ease: "steps(20)"}}, {f(T[s]['start'] + 0.3)});
''' + "\n".join(f'  tl.from("#s13-w{i}", {{x: 80, opacity: 0, duration: 0.25, ease: "back.out(1.8)"}}, {f(at(s, 7) + i * 0.35)});' for i in range(3)))

# ---------- montaje ----------
scene_blocks, js_blocks = [], []
for s_, a, b in scenes:
    sid = s_["id"]
    scene_blocks.append(
        f'<div id="sc-{sid}" class="clip scene" data-start="{f(a)}" data-duration="{f(b - a)}" data-track-index="1">'
        f'<div class="stage"><div class="stin" id="st-{sid}">{scene_html[sid]}</div></div></div>')
    js_blocks.append(f"  // ---- {sid}\n" + scene_js[sid].strip("\n") +
                     f'\n  tl.to("#st-{sid}", {{opacity: 0, scale: 0.96, duration: 0.12, ease: "power2.in"}}, {f(b - 0.14)});'
                     if sid != G[-1]["id"] else f"  // ---- {sid}\n" + scene_js[sid].strip("\n"))

pose_blocks, pose_js = [], []
for s_, a, b in scenes:
    sid, pose = s_["id"], s_["pose"]
    w0, h0 = POSE_SRC[pose]
    h = POSE_H.get(pose, 700)
    w = round(w0 * h / h0)
    pose_blocks.append(
        f'<div id="pose-{sid}" class="clip pose" data-start="{f(a)}" data-duration="{f(b - a)}" data-track-index="2">'
        f'<img id="pimg-{sid}" src="assets/personaje/{pose}.png" alt="" style="width:{w}px;height:{h}px;left:{540 - w // 2}px"></div>')
    pose_js.append(
        f'  tl.fromTo("#pimg-{sid}", {{y: 26, scaleY: 0.95, scaleX: 1.03}}, {{y: 0, scaleY: 1, scaleX: 1, duration: 0.3, ease: "back.out(2)"}}, {f(a)});\n'
        f'  tl.to("#pimg-{sid}", {{scaleY: 1.012, duration: {f(max(0.4, (b - a - 0.35) / 2))}, yoyo: true, repeat: 1, ease: "sine.inOut"}}, {f(a + 0.3)});')

cap_blocks, cap_js = [], []
for gi, (g, (g0, g1)) in enumerate(zip(groups, gtimes)):
    spans = []
    for w in g:
        spans.append(f'<span class="w" id="{w["id"]}">{w["text"]}</span>')
        col = "var(--color-accent)" if w["clave"] else "var(--color-ink)"
        cap_js.append(f'  tl.to("#{w["id"]}", {{color: "{col}", duration: 0.08}}, {f(w["start"])});')
    cap_blocks.append(f'<div id="cap{gi}" class="clip cap" data-start="{f(g0)}" data-duration="{f(g1 - g0)}" data-track-index="3"><div class="ci" id="ci{gi}">{" ".join(spans)}</div></div>')
    cap_js.append(f'  tl.from("#ci{gi}", {{y: 16, opacity: 0, duration: 0.16, ease: "power2.out"}}, {f(g0)});')

html = f'''<!doctype html>
<html lang="es" data-resolution="portrait" data-composition-variables='[
  {{"id":"color-ground","type":"color","label":"Fondo","default":"#F1E1CB"}},
  {{"id":"color-ink","type":"color","label":"Tinta","default":"#1E2433"}},
  {{"id":"color-accent","type":"color","label":"Acento","default":"#F26B1D"}},
  {{"id":"font-display","type":"string","label":"Fuente","default":"Poppins"}}
]'>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  :root {{ --color-ground:#F1E1CB; --color-ink:#1E2433; --color-accent:#F26B1D; --color-navy:#1E2537; --color-wait:#A39178; --font-display:"Poppins"; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:1080px; height:1920px; overflow:hidden; background:var(--color-ground); }}
  #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:var(--font-display); color:var(--color-ink); }}
  #ground {{ position:absolute; inset:0; background:var(--color-ground); }}
  .abs {{ position:absolute; }}
  .scene, .pose, .cap {{ position:absolute; inset:0; }}
  .stage {{ position:absolute; left:0; top:620px; width:1080px; height:600px; transform:scale(0.8); transform-origin:470px 0; }}
  .stin {{ position:absolute; inset:0; }}
  .card {{ background:#fff; border:5px solid var(--color-ink); border-radius:28px; box-shadow:9px 9px 0 var(--color-ink); }}
  .navy {{ background:var(--color-navy); color:#fff; }}
  .orange {{ background:var(--color-accent); color:#fff; }}
  .center {{ display:flex; align-items:center; justify-content:center; height:100%; }}
  .col {{ flex-direction:column; gap:14px; }}
  .big {{ font-size:64px; font-weight:800; letter-spacing:-0.02em; color:#fff; }}
  .lbl {{ font-size:40px; font-weight:800; letter-spacing:0.02em; }}
  .mini {{ display:block; font-size:28px; font-weight:700; letter-spacing:0.08em; color:var(--color-accent); padding:22px 28px 6px; }}
  .mini.dark {{ color:var(--color-ink); }}
  .mini2 {{ font-size:32px; font-weight:600; color:#7A6E5E; }}
  .win {{ position:absolute; background:var(--color-navy); border:5px solid var(--color-ink); border-radius:26px; box-shadow:9px 9px 0 var(--color-ink); overflow:hidden; }}
  .win .bar {{ height:58px; background:#fff; border-bottom:5px solid var(--color-ink); display:flex; align-items:center; gap:10px; padding:0 20px; }}
  .win .bar i {{ width:18px; height:18px; border-radius:50%; border:4px solid var(--color-ink); }}
  .win .bar i:first-child {{ background:var(--color-accent); }}
  .win .bar span {{ margin-left:12px; font:600 28px "JetBrains Mono"; color:var(--color-ink); }}
  .win .body {{ position:absolute; top:58px; left:0; right:0; bottom:0; }}
  .cart {{ position:absolute; background:#D8D1C5; border:5px solid var(--color-ink); border-radius:22px 22px 30px 30px; box-shadow:9px 9px 0 var(--color-ink); }}
  .cart .notch {{ position:absolute; left:18%; right:18%; top:-5px; height:34px; background:var(--color-ground); border:5px solid var(--color-ink); border-top:none; border-radius:0 0 14px 14px; }}
  .cart .label {{ position:absolute; left:12%; right:12%; top:26%; bottom:12%; background:#fff; border:5px solid var(--color-ink); border-radius:14px; padding:22px; display:flex; flex-direction:column; gap:14px; }}
  .cart .label b {{ font-size:34px; font-weight:800; color:var(--color-accent); }}
  .cart .label span {{ height:14px; border-radius:7px; background:#E6DCCB; }}
  .stamp {{ font-size:58px; font-weight:800; color:var(--color-accent); border:7px solid var(--color-accent); border-radius:18px; padding:6px 26px; transform:rotate(-7deg); background:var(--color-ground); }}
  .big-stamp {{ font-size:92px; }}
  .chip {{ width:260px; height:260px; border-radius:40px; background:var(--color-accent); border:6px solid var(--color-ink); box-shadow:10px 10px 0 var(--color-ink); color:#fff; font-size:120px; font-weight:800; display:flex; align-items:center; justify-content:center; }}
  .tag {{ background:var(--color-accent); color:#fff; font-size:40px; font-weight:800; padding:10px 28px; border-radius:999px; border:5px solid var(--color-ink); box-shadow:6px 6px 0 var(--color-ink); white-space:nowrap; }}
  .fake {{ position:absolute; left:70px; right:70px; top:50px; bottom:50px; border:6px dashed var(--color-accent); border-radius:22px; }}
  .fake .lbl {{ color:#fff; }}
  .code-l {{ font:500 30px/1.55 "JetBrains Mono"; color:#E8EEFF; padding:0 28px; white-space:nowrap; }}
  .meter {{ position:absolute; height:44px; border:5px solid var(--color-ink); border-radius:999px; background:#EFE6D8; overflow:hidden; }}
  .meter.dark {{ border-color:#fff; background:#2E3750; }}
  .meter .fill {{ position:absolute; inset:0; background:var(--color-accent); transform-origin:0 50%; }}
  .game {{ display:flex; align-items:center; gap:36px; padding:0 36px; }}
  .console {{ width:170px; height:170px; border-radius:24px; border:5px solid var(--color-ink); display:flex; align-items:center; justify-content:center; font-size:52px; font-weight:800; flex:none; }}
  .gtxt b {{ display:block; font-size:62px; font-weight:800; letter-spacing:-0.02em; line-height:1.1; }}
  .gtxt span {{ display:block; font-size:32px; font-weight:600; color:#7A6E5E; margin-top:8px; }}
  .badge {{ display:flex; flex-direction:column; align-items:center; justify-content:center; }}
  .badge b {{ font-size:100px; font-weight:800; line-height:1; letter-spacing:-0.03em; }}
  .badge span {{ font-size:38px; font-weight:600; margin-top:8px; }}
  .calhead {{ position:absolute; left:0; right:0; top:0; height:110px; background:var(--color-accent); border-bottom:5px solid var(--color-ink); }}
  .page {{ position:absolute; left:0; right:0; top:110px; bottom:0; display:flex; align-items:center; justify-content:center; font-size:170px; font-weight:800; background:#fff; transform-origin:50% 0; }}
  .ai-head {{ height:90px; display:flex; align-items:center; gap:18px; padding:0 36px; font-size:36px; font-weight:700; border-bottom:4px solid #3A4460; }}
  .ai-head .dot {{ width:26px; height:26px; border-radius:50%; background:var(--color-accent); }}
  .bubble b {{ position:absolute; top:0; bottom:0; right:30px; display:flex; align-items:center; font-size:46px; font-weight:800; line-height:1.15; }}
  .input {{ margin:10px 36px 26px; height:96px; border:5px solid var(--color-ink); border-radius:999px; display:flex; align-items:center; padding:0 34px; font-size:42px; font-weight:700; }}
  .input .caret {{ width:5px; height:50px; background:var(--color-accent); margin-left:8px; }}
  .wish {{ margin:0 36px 18px; height:96px; border-radius:24px; background:#F4ECDF; border:4px solid var(--color-ink); display:flex; align-items:center; gap:22px; padding:0 26px; font-size:40px; font-weight:700; }}
  .wish .av {{ width:54px; height:54px; border-radius:50%; background:var(--color-accent); border:4px solid var(--color-ink); flex:none; }}
  .pose img {{ position:absolute; bottom:0; transform-origin:50% 100%; }}
  .cap .ci {{ position:absolute; left:135px; top:300px; width:740px; font-size:56px; font-weight:700; line-height:1.18; letter-spacing:-0.01em; color:var(--color-wait); }}
  .w {{ display:inline-block; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
  <div id="ground"></div>
  <audio id="voz" src="assets/audio/voz.wav" data-start="0" data-track-index="4"></audio>
  {chr(10).join("  " + b for b in scene_blocks)}
  {chr(10).join("  " + b for b in pose_blocks)}
  {chr(10).join("  " + b for b in cap_blocks)}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js_blocks)}
  // ---- personaje
{chr(10).join(pose_js)}
  // ---- subtítulos
{chr(10).join(cap_js)}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
'''
(ROOT / "index.html").write_text(html)
print("index.html", END, "s;", len(groups), "grupos de subtítulos")
