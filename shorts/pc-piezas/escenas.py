"""Biblioteca de escenas 3D (estilo cibernético verde) para build.py.

Cada tipo de escena es una función  v_<tipo>(sid, p, a, b)  que devuelve el HTML
de la escena y registra sus animaciones con tw(). El guion elige el tipo con el
campo "vis" y sus parámetros con "p".
"""
import re


def setup(ctx):
    """Recibe de build.py: tw, kw, at, iconos y utilidades."""
    globals().update(ctx)


# ---------- piezas ----------
def card_title(t):
    return f'<b class="mini">{t}</b>'


def pins(n, cls):
    return f'<div class="pins {cls}">' + "<i></i>" * n + "</div>"


def letters(id_, text, cls="ttl"):
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            out.append('<span class="sp"> </span>')
        else:
            out.append(f'<span class="lt" id="{id_}-{i}">{ch}</span>')
    return f'<div class="{cls}" id="{id_}">' + "".join(out) + "</div>", [f"#{id_}-{i}" for i, ch in enumerate(text) if ch != " "]


# ---------- tipos ----------
def v_hook(sid, p, a, b):
    html = f'''
  {cart3d(f"{sid}-cart", "left:130px;top:120px;width:240px;height:290px;", "CONSOLA")}
  {beam(f"{sid}-beam", 400, 245, 170)}
  {window(f"{sid}-pc", '<div class="center col">' + ICON_PLAY.format(s=130) + '<b class="big">NATIVO</b></div>', "left:590px;top:70px;width:340px;height:390px;", "juego.exe")}
  <div class="stamp abs" id="{sid}-stamp" style="left:250px;top:470px;">SIN EMULADOR</div>'''
    tw("fromTo", f"#{sid}-cart", {"rotationY": -38, "rotationX": 8}, a, {"rotationY": 22, "rotationX": -4, "duration": b - a, "ease": "sine.inOut"})
    tw("fromTo", f"#{sid}-beam path", {"strokeDashoffset": 0}, a, {"strokeDashoffset": -26 * int(b - a + 1), "duration": b - a, "ease": "none"})
    tw("from", f"#{sid}-beam", {"scaleX": 0, "transformOrigin": "0% 50%", "duration": 0.6, "ease": "expo.out"}, a + 0.35)
    tw("fromTo", f"#{sid}-pc", {"rotationY": -40, "z": -120}, a, {"rotationY": 0, "z": 0, "duration": 1.2, "ease": "expo.out"})
    tw("fromTo", f"#{sid}-stamp", {"scale": 2.4, "z": 300, "opacity": 0, "rotation": -18},
       kw(sid, 1) - 0.25, {"scale": 1, "z": 0, "opacity": 1, "rotation": -6, "duration": 0.45, "ease": "back.out(1.7)"})
    sfx("impact-hit", kw(sid, 1) - 0.05, 0.3)
    return html


def v_cube(sid, p, a, b):
    if p.get("side"):
        html = f'''
  <div class="abs cube-wrap" style="left:150px;top:150px;width:240px;height:240px">{cube(f"{sid}-cube", 220, p["label"])}</div>
  <div class="card abs" id="{sid}-gauge" style="left:470px;top:90px;width:470px;height:380px;">
    <svg viewBox="0 0 400 240" width="420" style="position:absolute;left:22px;top:40px">
      <path d="M40 210 A160 160 0 0 1 360 210" fill="none" stroke="#123526" stroke-width="30" stroke-linecap="round"/>
      <path id="{sid}-arc" d="M40 210 A160 160 0 0 1 360 210" fill="none" stroke="var(--neon)" stroke-width="30" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="90"/>
      <g id="{sid}-needle" style="transform-origin:200px 210px"><path d="M200 210 L200 72" stroke="var(--ink)" stroke-width="10" stroke-linecap="round"/></g>
      <circle cx="200" cy="210" r="18" fill="var(--neon)"/>
    </svg>
    <b class="lbl" style="position:absolute;left:0;right:0;bottom:26px;text-align:center">{p["side"]}</b>
  </div>'''
        tw("fromTo", f"#{sid}-cube", {"rotationY": -30, "rotationX": -18}, a, {"rotationY": 330, "rotationX": 12, "duration": b - a, "ease": "power1.inOut"})
        tw("from", f"#{sid}-gauge", {"rotationY": 60, "z": -150, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a + 0.15)
        tw("fromTo", f"#{sid}-needle", {"rotation": -75}, kw(sid, 2) - 0.2, {"rotation": 72, "duration": 0.9, "ease": "back.out(1.3)"})
        tw("to", f"#{sid}-arc", {"attr": {"stroke-dashoffset": 6}, "duration": 0.9, "ease": "power3.out"}, kw(sid, 2) - 0.2)
    else:
        html = f'''
  <div class="abs orbitring" id="{sid}-or1" style="left:240px;top:40px;width:600px;height:600px"></div>
  <div class="abs orbitring dashed" id="{sid}-or2" style="left:300px;top:100px;width:480px;height:480px"></div>
  <div class="abs cube-wrap" style="left:400px;top:200px;width:280px;height:280px">{cube(f"{sid}-cube", 280, p["label"])}</div>'''
        tw("fromTo", f"#{sid}-cube", {"rotationY": -60, "rotationX": -25, "scale": 0.2}, a, {"rotationY": 20, "rotationX": 10, "scale": 1, "duration": 0.9, "ease": "expo.out"})
        tw("to", f"#{sid}-cube", {"rotationY": 200, "rotationX": -10, "duration": b - a - 0.9, "ease": "sine.inOut"}, a + 0.9)
        for k, sp in (("or1", 140), ("or2", -200)):
            tw("fromTo", f"#{sid}-{k}", {"rotationX": 70, "rotationZ": 0, "opacity": 0}, a, {"rotationX": 70, "rotationZ": sp, "opacity": 1, "duration": b - a, "ease": "none"})
    return html


def v_question(sid, p, a, b):
    html = f'''
  <div class="abs qmark" id="{sid}-qm" style="left:390px;top:0px">?</div>
  <div class="abs" style="left:0;right:0;top:400px;text-align:center"><div class="ttl huge" id="{sid}-q">{p["text"]}</div></div>'''
    tw("fromTo", f"#{sid}-qm", {"rotationY": -180, "scale": 0.3, "opacity": 0}, a, {"rotationY": 0, "scale": 1, "opacity": 1, "duration": 0.9, "ease": "expo.out"})
    tw("to", f"#{sid}-qm", {"rotationY": 25, "y": -14, "duration": max(0.5, b - a - 0.9), "ease": "sine.inOut"}, a + 0.9)
    tw("from", f"#{sid}-q", {"rotationX": -90, "scale": 1.4, "opacity": 0, "transformOrigin": "50% 100%", "duration": 0.6, "ease": "back.out(1.8)"}, kw(sid, 0) - 0.2)
    return html


def v_versus(sid, p, a, b):
    sub = f'<div class="tag abs" id="{sid}-sub" style="left:340px;top:470px">{p["sub"]}</div>' if p.get("sub") else ""
    html = f'''
  <div class="card abs vs" id="{sid}-l" style="left:110px;top:90px;width:340px;height:300px"><b style="font-size:{min(54, int(410 / len(p['l'])))}px">{p["l"]}</b>{f'<span class="vsp">{p["lp"]}</span>' if p.get("lp") else ""}</div>
  <div class="abs vsmid" id="{sid}-m" style="left:470px;top:150px">{p["mid"]}</div>
  <div class="card abs vs hot" id="{sid}-r" style="left:630px;top:90px;width:340px;height:300px"><b style="font-size:{min(54, int(410 / len(p['r'])))}px">{p["r"]}</b>{f'<span class="vsp">{p["rp"]}</span>' if p.get("rp") else ""}</div>
  {sub}'''
    tw("from", f"#{sid}-l", {"rotationY": -90, "transformOrigin": "0% 50%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a + 0.05)
    t_r = min(max(a + 0.3, kw(sid, 1) - 0.35), a + 0.75)
    tw("from", f"#{sid}-r", {"rotationY": 90, "transformOrigin": "100% 50%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, t_r)
    tw("from", f"#{sid}-m", {"scale": 0, "rotation": -180, "duration": 0.6, "ease": "back.out(2)"}, t_r + 0.25)
    sfx("swoosh-fast", t_r + 0.35, 0.35)
    tw("fromTo", f"#{sid}-l", {"rotationY": 0}, a + 0.8, {"rotationY": 14, "duration": max(0.5, b - a - 0.8), "ease": "sine.inOut"})
    if p.get("sub"):
        tw("from", f"#{sid}-sub", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.6, "ease": "expo.out"}, kw(sid, 1) + 0.2)
    return html


def v_chip(sid, p, a, b):
    html = f'''
  <div class="tag abs" id="{sid}-tag" style="left:110px;top:0px">{p["tag"]}</div>
  {f'<div class="pricepill abs" id="{sid}-pr" style="left:110px;top:300px">{p["price"]}</div>' if p.get("price") else ""}
  <div class="abs chipwrap" style="left:300px;top:70px;width:480px;height:480px">
    <div class="chip3d" id="{sid}-chip">
      {pins(9, "top")}{pins(9, "bottom")}{pins(9, "left")}{pins(9, "right")}
      <div class="die"><b>{p["name"]}</b><span>{p["spec"]}</span></div>
    </div>
  </div>'''
    tw("fromTo", f"#{sid}-chip", {"rotationX": 55, "rotationZ": -12, "scale": 0.6, "opacity": 0}, a,
       {"rotationX": 16, "rotationZ": -5, "scale": 1, "opacity": 1, "duration": 0.8, "ease": "expo.out"})
    tw("to", f"#{sid}-chip", {"rotationX": 10, "rotationZ": 5, "duration": max(0.5, b - a - 0.8), "ease": "sine.inOut"}, a + 0.8)
    tw("from", f"#{sid}-tag", {"x": -60, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, a + 0.2)
    if p.get("price"):
        tw("from", f"#{sid}-pr", {"scale": 0, "rotation": -12, "duration": 0.5, "ease": "back.out(2.2)"}, min(kw(sid, 1), b - 1.0))
        sfx("bubble-pop", min(kw(sid, 1), b - 1.0) + 0.2, 0.4)
    tw("fromTo", f"#{sid}-chip .die", {"boxShadow": "0 0 0px rgba(57,255,136,0)"}, kw(sid, 1) - 0.1,
       {"boxShadow": "0 0 60px rgba(57,255,136,0.9)", "duration": 0.4, "yoyo": True, "repeat": 1, "ease": "sine.inOut"})
    return html


def v_title(sid, p, a, b):
    words = p["text"].split(" ")
    one_line = len(p["text"]) <= 20  # títulos cortos en una sola línea (sin palabras huérfanas)
    size = min(96, int(800 / (len(p["text"]) * 0.58))) if one_line else min(96, int(800 / (max(len(w) for w in words) * 0.66)))
    spans = "".join(f'<span class="tword" id="{sid}-w{k}">{w}</span>' for k, w in enumerate(words))
    html = f'''
  <div class="abs kicker" id="{sid}-k" style="left:0;right:0;top:40px;text-align:center">{p["kicker"]}</div>
  <div class="abs titlewrap ttl" style="left:60px;right:60px;top:150px;text-align:center;font-size:{size}px;{"white-space:nowrap" if one_line else ""}">{spans}</div>'''
    tw("from", f"#{sid}-k", {"y": -24, "opacity": 0, "duration": 0.45, "ease": "power3.out"}, a)
    for k in range(len(words)):
        tw("fromTo", f"#{sid}-w{k}", {"y": 46, "opacity": 0, "scale": 0.92}, a + 0.12 + k * 0.09,
           {"y": 0, "opacity": 1, "scale": 1, "duration": 0.55, "ease": "power4.out"})
    return html


def v_window(sid, p, a, b):
    html = f'''
  {window(f"{sid}-win", f'<div class="fake" id="{sid}-fake"><div class="center col">' + ICON_PAD.format(w=210) + f'<b class="lbl">{p["inner"]}</b></div></div>', "left:130px;top:50px;width:820px;height:480px;", p["title"])}
  <div class="tag abs" id="{sid}-tag" style="left:640px;top:16px;">{p["tag"]}</div>'''
    tw("fromTo", f"#{sid}-win", {"rotationX": 28, "rotationY": -8}, a, {"rotationX": 6, "rotationY": 6, "duration": b - a, "ease": "sine.inOut"})
    tw("from", f"#{sid}-tag", {"scale": 0, "z": 200, "duration": 0.45, "ease": "back.out(2)"}, a + 0.3)
    tw("from", f"#{sid}-fake", {"scale": 0.7, "opacity": 0, "z": -120, "duration": 0.6, "ease": "expo.out"}, kw(sid, 0) - 0.15)
    tw("to", f"#{sid}-fake", {"opacity": 0.55, "duration": 0.35, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, kw(sid, 0) + 0.6)
    return html


def v_code2(sid, p, a, b):
    mips = ["lw  t0,0(a0)", "addiu t0,1", "sw  t0,0(a0)", "jr  ra"]
    x86 = ["mov eax,[rdi]", "add eax,1", "mov [rdi],eax", "ret"]
    left = "".join(f'<div class="code-l" id="{sid}-l{i}">{c}</div>' for i, c in enumerate(mips))
    right = "".join(f'<div class="code-l" id="{sid}-r{i}">{c}</div>' for i, c in enumerate(x86))
    html = f'''
  <div class="card abs" id="{sid}-a" style="left:110px;top:40px;width:400px;height:320px;">{card_title("CONSOLA")}{left}</div>
  <div class="card abs" id="{sid}-b" style="left:570px;top:40px;width:400px;height:320px;">{card_title("TU PC")}{right}</div>
  <div class="card abs" id="{sid}-cpu" style="left:150px;top:410px;width:780px;height:120px;">
    <b class="lbl" style="position:absolute;left:30px;top:34px">CPU</b>
    <div class="meter" style="left:150px;top:40px;width:590px"><div class="fill" id="{sid}-fill"></div></div>
  </div>'''
    tw("fromTo", f"#{sid}-a", {"rotationY": 32, "z": -80}, a, {"rotationY": 18, "z": 0, "duration": b - a, "ease": "sine.out"})
    tw("fromTo", f"#{sid}-b", {"rotationY": -32, "z": -80}, a, {"rotationY": -18, "z": 0, "duration": b - a, "ease": "sine.out"})
    step = max(0.35, (b - a - 1.0) / 4)
    for i in range(4):
        tw("from", f"#{sid}-l{i}", {"opacity": 0, "x": -24, "duration": 0.25, "ease": "power2.out"}, a + 0.2 + i * step)
        tw("from", f"#{sid}-r{i}", {"opacity": 0, "x": -24, "duration": 0.25, "ease": "power2.out"}, a + 0.2 + i * step + step / 2)
    tw("fromTo", f"#{sid}-fill", {"scaleX": 0.08}, a + 0.2, {"scaleX": 0.94, "duration": max(0.8, kw(sid, 2) - a - 0.2), "ease": "power2.in"})
    tw("to", f"#{sid}-fill", {"backgroundColor": "#FF3B6B", "duration": 0.3}, kw(sid, 2) - 0.15)
    tw("to", f"#{sid}-cpu", {"x": 7, "duration": 0.05, "yoyo": True, "repeat": 9, "ease": "none"}, kw(sid, 2))
    sfx("error-buzzer", kw(sid, 2) - 0.1, 0.25)
    return html


def v_pipeline(sid, p, a, b):
    steps = p["steps"]
    nodes = "".join(
        f'<div class="card abs node" id="{sid}-n{i}" style="left:{70 + i * 295}px;top:170px;width:250px;height:220px"><b>{t}</b></div>' for i, t in enumerate(steps))
    beams_ = "".join(beam(f"{sid}-bm{i}", 321 + i * 295, 260, 44) for i in range(len(steps) - 1))
    html = f'''
  <div class="abs kicker" id="{sid}-k" style="left:0;right:0;top:40px;text-align:center">{p["kicker"]}</div>
  {nodes}{beams_}
  <div class="abs packet" id="{sid}-pk" style="left:175px;top:450px"></div>
  <div class="abs track" style="left:190px;top:470px;width:600px"></div>'''
    tw("from", f"#{sid}-k", {"y": -30, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, a)
    n = len(steps)
    span = max(0.6, (b - a) - 1.0)
    prev = a - 0.25
    for i in range(n):
        even = a + 0.15 + i * min(0.6, (b - a) * 0.18)  # nunca más tarde que un reparto regular al inicio
        if p.get("at"):
            t = min(at(sid, p["at"][i]) - 0.3, even)
        else:
            t = min(a + 0.2 + i * span / n, even)
        t = max(prev + 0.35, a + 0.05, t)
        prev = t
        tw("from", f"#{sid}-n{i}", {"rotationY": -90, "z": -150, "opacity": 0, "duration": 0.6, "ease": "expo.out"}, t)
        if i > 0:
            tw("from", f"#{sid}-bm{i - 1}", {"scaleX": 0, "transformOrigin": "0% 50%", "duration": 0.35, "ease": "power2.out"}, t - 0.2)
    tw("fromTo", f"#{sid}-pk", {"x": 0}, a + 0.3, {"x": 600, "duration": max(0.8, b - a - 0.6), "ease": "power1.inOut"})
    for i in range(n - 1):
        tw("fromTo", f"#{sid}-bm{i} path", {"strokeDashoffset": 0}, a, {"strokeDashoffset": -52 * int(b - a + 1), "duration": b - a, "ease": "none"})
    return html


def v_checklist(sid, p, a, b):
    rows = "".join(
        f'<div class="crow" id="{sid}-r{i}"><span class="cmark">{p["mark"]}</span><b>{t}</b></div>' for i, t in enumerate(p["items"]))
    html = f'''
  <div class="card abs" id="{sid}-box" style="left:150px;top:40px;width:780px;height:500px;padding-top:40px">{rows}</div>'''
    tw("from", f"#{sid}-box", {"rotationX": 50, "z": -150, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    ncl = len(CLAVE(sid))
    for i in range(len(p["items"])):
        t = kw(sid, i) - 0.25 if i < ncl else a + 0.4 + i * max(0.4, (b - a - 1) / len(p["items"]))
        if i == 0:
            t = min(t, a + 0.35)
        tw("from", f"#{sid}-r{i}", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.55, "ease": "back.out(1.6)"}, max(a + 0.3 + i * 0.2, t))
        tw("from", f"#{sid}-r{i} .cmark", {"scale": 0, "rotation": -90, "duration": 0.4, "ease": "back.out(2.5)"}, max(a + 0.45 + i * 0.2, t + 0.15))
        sfx("switch-click", max(a + 0.45 + i * 0.2, t + 0.15), 0.35)
    return html


def v_lag(sid, p, a, b):
    pts = []
    for i in range(41):
        x = i * 18
        y = 60 + (i * 37 % 11) * 3
        if i in (9, 10, 22, 23, 24, 33):
            y = 190
        pts.append(f"{x},{y}")
    html = f'''
  <div class="abs bignum" id="{sid}-num" style="left:110px;top:30px;width:420px;text-align:center"><b>{p["num"]}</b><span>{p["unit"]}</span></div>
  <div class="card abs" id="{sid}-graph" style="left:560px;top:40px;width:410px;height:300px">
    {card_title("FPS")}
    <svg viewBox="0 0 720 230" style="position:absolute;left:20px;top:80px;width:370px;height:200px">
      <polyline id="{sid}-line" points="{" ".join(pts)}" fill="none" stroke="#FF3B6B" stroke-width="7" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
    </svg>
  </div>
  <div class="card abs hot glitch" id="{sid}-warn" style="left:180px;top:400px;width:720px;height:120px"><b>VA A TIRONES</b></div>'''
    tw("from", f"#{sid}-num", {"rotationY": -90, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, kw(sid, 1) - 0.4)
    tw("from", f"#{sid}-graph", {"rotationY": 70, "opacity": 0, "z": -150, "duration": 0.7, "ease": "expo.out"}, a)
    tw("to", f"#{sid}-line", {"attr": {"stroke-dashoffset": 0}, "duration": max(1.0, b - a - 0.8), "ease": "none"}, a + 0.3)
    tw("from", f"#{sid}-warn", {"scaleY": 0, "opacity": 0, "duration": 0.35, "ease": "back.out(2)"}, kw(sid, 0) - 0.15)
    tw("to", f"#{sid}-warn", {"x": 10, "duration": 0.06, "yoyo": True, "repeat": 7, "ease": "steps(1)"}, kw(sid, 0) + 0.2)
    sfx("glitch", kw(sid, 0) - 0.05, 0.4)
    return html


def v_progress(sid, p, a, b):
    html = f'''
  <div class="card abs" id="{sid}-card" style="left:130px;top:40px;width:820px;height:290px;">
    <b class="lbl" style="position:absolute;left:44px;top:38px">{p["label"]}</b>
    <div class="meter" style="left:44px;top:118px;width:600px;height:56px"><div class="fill" id="{sid}-fill"></div></div>
    <div class="abs" id="{sid}-check" style="left:680px;top:92px">{CHECK.format(s=104)}</div>
    <div class="abs mini2" style="left:44px;top:206px">antes de jugar</div>
  </div>
  <div class="stamp big-stamp abs" id="{sid}-stamp" style="left:210px;top:380px;">{p["stamp"]}</div>'''
    tw("from", f"#{sid}-card", {"rotationX": -70, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    tw("fromTo", f"#{sid}-fill", {"scaleX": 0}, a + 0.35, {"scaleX": 1, "duration": 1.3, "ease": "power3.inOut"})
    tw("from", f"#{sid}-check", {"scale": 0, "rotationY": 180, "duration": 0.5, "ease": "back.out(2)"}, a + 1.6)
    tw("fromTo", f"#{sid}-stamp", {"scale": 3, "z": 500, "opacity": 0, "rotation": 14},
       kw(sid, 0) - 0.3, {"scale": 1, "z": 0, "opacity": 1, "rotation": -5, "duration": 0.5, "ease": "back.out(1.6)"})
    sfx("impact-hit", kw(sid, 0) - 0.12, 0.3)
    return html


def v_carousel(sid, p, a, b):
    cards6 = [
        ("EJECUTABLE", '<div class="code-l">8C 88 00 00</div><div class="code-l">25 08 00 01</div><div class="code-l">AC 88 00 00</div>'),
        ("CÓDIGO C", '<div class="code-l">t0 = MEM(a0);</div><div class="code-l">t0 += 1;</div><div class="code-l">MEM(a0) = t0;</div>'),
        ("NATIVO", '<div class="center col" style="height:220px">' + ICON_PLAY.format(s=100) + '<b class="lbl">juego.exe</b></div>'),
    ]
    car = "".join(
        f'<div class="card carcard" data-layout-allow-overlap data-layout-allow-occlusion id="{sid}-c{i}" style="transform:rotateY({i * 50}deg) translateZ(430px)">{card_title(t)}{body}</div>'
        for i, (t, body) in enumerate(cards6))
    html = f'''
  <div class="abs" style="left:340px;top:60px;width:400px;height:330px;transform-style:preserve-3d">
    <div id="{sid}-car" class="carousel">{car}</div>
  </div>
  <div class="abs steps" style="left:190px;top:470px;width:700px"><i id="{sid}-d0"></i><i id="{sid}-d1"></i><i id="{sid}-d2"></i></div>'''
    tw("fromTo", f"#{sid}-car", {"rotationY": 25, "z": -430}, a, {"rotationY": 0, "z": -430, "duration": 0.7, "ease": "expo.out"})
    tw("to", f"#{sid}-car", {"rotationY": -50, "duration": 0.8, "ease": "power3.inOut"}, kw(sid, 1) - 0.4)
    sfx("swipe-whoosh", kw(sid, 1) - 0.1, 0.35)
    tw("to", f"#{sid}-d0", {"backgroundColor": "#39FF88", "duration": 0.2}, a + 0.2)
    tw("to", f"#{sid}-d1", {"backgroundColor": "#39FF88", "duration": 0.2}, kw(sid, 1))
    return html


def v_warning(sid, p, a, b):
    html = f'''
  <div class="abs" id="{sid}-tri" style="left:390px;top:20px;width:300px;height:270px">
    <svg viewBox="0 0 120 108" width="300"><path d="M60 6 L114 102 H6 Z" fill="rgba(255,59,107,0.12)" stroke="#FF3B6B" stroke-width="7" stroke-linejoin="round"/>
    <path d="M60 38 V68" stroke="#FF3B6B" stroke-width="9" stroke-linecap="round"/><circle cx="60" cy="84" r="5.5" fill="#FF3B6B"/></svg>
  </div>
  <div class="abs" style="left:0;right:0;top:320px;text-align:center"><b class="warnbig" id="{sid}-txt">{p["text"]}</b></div>
  <div class="abs mini2" id="{sid}-sub" style="left:0;right:0;top:450px;text-align:center">{p.get("sub", "")}</div>'''
    tw("fromTo", f"#{sid}-tri", {"rotationY": 180, "scale": 0.3, "opacity": 0}, a, {"rotationY": 0, "scale": 1, "opacity": 1, "duration": 0.8, "ease": "back.out(1.5)"})
    tw("to", f"#{sid}-tri", {"scale": 1.08, "duration": 0.3, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, a + 0.9)
    t_txt = min(kw(sid, 0) - 0.2, a + 0.35)
    tw("from", f"#{sid}-txt", {"scale": 1.6, "opacity": 0, "duration": 0.5, "ease": "back.out(1.6)"}, t_txt)
    sfx("digital-glitch", t_txt + 0.1, 0.35)
    tw("from", f"#{sid}-sub", {"y": 30, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, t_txt + 0.3)
    return html


def v_stack(sid, p, a, b):
    layers = p["layers"]
    n = len(layers)
    plates = "".join(
        f'<div class="plate{" hl" if (p.get("swap") and i == 1) else ""}" id="{sid}-p{i}" style="top:{10 + i * 140}px"><b>{t}</b></div>'
        for i, t in enumerate(layers))
    html = f'''
  <div class="abs isowrap" style="left:0;top:0;width:1080px;height:580px">
    <div class="iso" id="{sid}-iso">{plates}</div>
  </div>'''
    tw("fromTo", f"#{sid}-iso", {"rotationY": -10}, a, {"rotationY": 10, "duration": b - a, "ease": "sine.inOut"})
    ncl = len(CLAVE(sid))
    prev = a - 0.2
    for i in range(n):
        t = a + 0.1 + i * 0.3
        if i >= 1 and i - 1 < ncl:
            t = max(t, kw(sid, i - 1) - 0.35)
        t = max(t, prev + 0.25)
        prev = t
        tw("fromTo", f"#{sid}-p{i}", {"rotationX": 75, "y": -160, "opacity": 0}, t,
           {"rotationX": 38, "y": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
    if p.get("swap"):
        tw("fromTo", f"#{sid}-p1", {"boxShadow": "0 0 0px rgba(57,255,136,0)"}, kw(sid, 0),
           {"boxShadow": "0 0 70px rgba(57,255,136,0.95)", "duration": 0.5, "yoyo": True, "repeat": 3, "ease": "sine.inOut"})
    return html


def v_game(sid, p, a, b):
    html = f'''
  <div class="card abs game" id="{sid}-g" style="left:120px;top:110px;width:840px;height:260px;">
    <div class="console">{p["c"]}</div><div class="gtxt"><b>{p["t"]}</b><span>{p["sub"]}</span></div></div>
  <div class="stamp abs" id="{sid}-st" style="left:330px;top:430px;">RECOMPILED</div>'''
    tw("from", f"#{sid}-g", {"rotationX": -95, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.8, "ease": "expo.out"}, max(a + 0.05, kw(sid, 0) - 0.35))
    tw("fromTo", f"#{sid}-g", {"rotationY": -6}, a + 0.9, {"rotationY": 6, "duration": max(0.5, b - a - 0.9), "ease": "sine.inOut"})
    tw("fromTo", f"#{sid}-st", {"scale": 2.6, "z": 400, "opacity": 0, "rotation": 12}, kw(sid, len(CLAVE(sid)) - 1),
       {"scale": 1, "z": 0, "opacity": 1, "rotation": -5, "duration": 0.45, "ease": "back.out(1.6)"})
    sfx("camera-shutter", kw(sid, len(CLAVE(sid)) - 1) + 0.18, 0.4)
    return html


def v_badges(sid, p, a, b):
    pos = [(120, 30), (560, 30), (120, 300), (560, 300)]
    out = []
    for i, (big, small) in enumerate(p["items"]):
        x, y = pos[i]
        hot = " hot" if i == 1 else ""
        out.append(f'<div class="card badge abs{hot}" id="{sid}-b{i}" style="left:{x}px;top:{y}px;width:400px;height:230px;"><b>{big}</b><span>{small}</span></div>')
    html = "".join(out)
    n = len(p["items"])
    for i in range(n):
        ax = "rotationY" if i % 2 == 0 else "rotationX"
        t = max(a + 0.05 + i * 0.15, kw(sid, i) - 0.35)
        if i == 0:
            t = a + 0.15
        t = min(t, b - 1.2 - (n - 1 - i) * 0.2)
        tw("fromTo", f"#{sid}-b{i}", {"rotationY": -85 if i % 2 == 0 else 85, "scale": 0.85, "opacity": 0,
           "transformOrigin": "0% 50%" if i % 2 == 0 else "100% 50%"}, t,
           {"rotationY": 0, "scale": 1, "opacity": 1, "duration": 0.7, "ease": "power4.out"})
        sfx("bubble-pop", t + 0.25, 0.45)
    return html


def v_calendar(sid, p, a, b):
    pages = "".join(f'<div class="page" data-layout-allow-overlap data-layout-allow-occlusion id="{sid}-p{i}" style="z-index:{20 - i}">'
                    f'<b class="{"yr" if len(m) > 3 else ""}">{m}</b><span>{p["sub"]}</span></div>' for i, m in enumerate(p["pages"]))
    html = f'''
  <div class="abs cal" id="{sid}-cal" style="left:300px;top:20px;width:480px;height:530px;">
    <div class="calhead"><i></i><i></i></div>
    <div class="pages">{pages}</div>
  </div>'''
    tw("from", f"#{sid}-cal", {"rotationX": 60, "z": -200, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    n = len(p["pages"]) - 1
    step = max(0.3, min(0.45, (b - a - 1.3) / n))
    for i in range(n):
        tw("to", f"#{sid}-p{i}", {"rotationX": 180, "duration": 0.5, "ease": "power2.inOut"}, a + 0.7 + i * step)
        sfx("page-flip", a + 0.7 + i * step + 0.12, 0.3)
    return html


def v_uglycode(sid, p, a, b):
    code = ["void func_80041A20(ctx){", "  r1 = MEM_W(ctx->r4 + 0x18);", "  if (r1 != 0) goto L_8004;", "  r2 = r1 << 2; r3 = r2 + r5;", "L_8004: return;"]
    lines = "".join(f'<div class="code-l" id="{sid}-l{i}">{c}</div>' for i, c in enumerate(code))
    html = f'''
  <div class="card abs" id="{sid}-box" style="left:110px;top:30px;width:860px;height:390px;">{card_title("CÓDIGO RECOMPILADO")}{lines}</div>
  <div class="tag abs" id="{sid}-ok" style="left:360px;top:460px">✓ FUNCIONA</div>'''
    tw("fromTo", f"#{sid}-box", {"rotationX": 30, "z": -150, "opacity": 0}, a, {"rotationX": 10, "z": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
    for i in range(len(code)):
        tw("fromTo", f"#{sid}-l{i}", {"clipPath": "inset(0 100% 0 0)"}, a + 0.3 + i * 0.22, {"clipPath": "inset(0 0% 0 0)", "duration": 0.22, "ease": "none"})
    tw("from", f"#{sid}-ok", {"scale": 0, "rotationY": 180, "duration": 0.55, "ease": "back.out(2)"}, kw(sid, 1) - 0.2)
    sfx("keyboard-typing", a + 0.3, 0.2, 1.3)
    sfx("bubble-pop", kw(sid, 1) + 0.05, 0.4)
    return html


def v_terminal(sid, p, a, b):
    code = ["> analizar 0x80041A20", "  función encontrada ✓", "> escribir capa: input()", "  mando conectado ✓", "> depurar crash #12", "  arreglado ✓"]
    lines = "".join(f'<div class="code-l" id="{sid}-l{i}">{c}</div>' for i, c in enumerate(code))
    chips = "".join(f'<span class="chipl" id="{sid}-c{i}">{t}</span>' for i, t in enumerate(["funciones", "capa", "errores"]))
    html = f'''
  <div class="card abs" id="{sid}-chat" style="left:110px;top:20px;width:860px;height:540px;">
    <div class="ai-head"><span class="dot" id="{sid}-dot"></span>Asistente de código · IA</div>
    <div style="padding:12px 6px">{lines}</div>
    <div class="chiprow">{chips}</div>
  </div>'''
    tw("fromTo", f"#{sid}-chat", {"rotationX": 24, "z": -160, "opacity": 0}, a, {"rotationX": 12, "z": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
    tw("to", f"#{sid}-chat", {"rotationX": 4, "duration": max(0.5, b - a - 0.7), "ease": "sine.inOut"}, a + 0.7)
    for i in range(len(code)):
        tw("fromTo", f"#{sid}-l{i}", {"clipPath": "inset(0 100% 0 0)"}, a + 0.5 + i * max(0.3, (b - a - 1.2) / 6),
           {"clipPath": "inset(0 0% 0 0)", "duration": 0.3, "ease": "none"})
    tw("to", f"#{sid}-dot", {"opacity": 0.25, "duration": 0.3, "yoyo": True, "repeat": 9, "ease": "sine.inOut"}, a + 0.4)
    sfx("keyboard-typing", a + 0.5, 0.2, min(3.6, b - a - 0.8))
    for i in range(3):
        tw("from", f"#{sid}-c{i}", {"scale": 0, "rotationX": -90, "duration": 0.45, "ease": "back.out(2)"}, kw(sid, i) - 0.15)
    return html


def v_bars(sid, p, a, b):
    html = f'''
  <div class="abs bigyear" id="{sid}-y" style="left:110px;top:60px;width:500px;text-align:center"><b>2026</b><span>{p["label"]}</span></div>
  <svg class="abs" id="{sid}-arrow" viewBox="0 0 400 400" style="left:620px;top:60px;width:360px;height:360px">
    <path id="{sid}-ap" d="M20 360 L120 260 L190 300 L300 150 L370 40" fill="none" stroke="var(--neon)" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
    <path id="{sid}-ah" d="M300 40 H370 V110" fill="none" stroke="var(--neon)" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
  </svg>
  <div class="stamp abs" id="{sid}-st" style="left:260px;top:450px;">MÁS QUE NUNCA</div>'''
    tw("fromTo", f"#{sid}-y", {"rotationX": -90, "opacity": 0}, a, {"rotationX": 0, "opacity": 1, "duration": 0.8, "ease": "expo.out"})
    tw("to", f"#{sid}-ap", {"attr": {"stroke-dashoffset": 0}, "duration": 1.1, "ease": "power2.inOut"}, a + 0.4)
    tw("to", f"#{sid}-ah", {"attr": {"opacity": 1}, "duration": 0.2}, a + 1.45)
    tw("fromTo", f"#{sid}-st", {"scale": 2.6, "z": 400, "opacity": 0, "rotation": 12}, kw(sid, 0) - 0.25,
       {"scale": 1, "z": 0, "opacity": 1, "rotation": -5, "duration": 0.45, "ease": "back.out(1.6)"})
    sfx("impact-hit", kw(sid, 0) - 0.07, 0.28)
    return html


def v_split(sid, p, a, b):
    if p["phase"] == 1:
        html = f'''
  <div class="card abs bubble" id="{sid}-a" style="left:110px;top:60px;width:600px;height:210px;">
    <div class="abs" style="left:28px;top:50px">{THUMB.format(s=104, c="var(--neon)")}</div><b style="left:160px">¡Qué pasada de port!</b></div>
  <div class="card abs bubble hot" id="{sid}-b" style="left:370px;top:330px;width:600px;height:210px;">
    <div class="abs" style="left:28px;top:50px;transform:scaleY(-1)">{THUMB.format(s=104, c="#FF3B6B")}</div><b style="left:160px">Mmm… no sé yo</b></div>'''
        tw("from", f"#{sid}-a", {"rotationY": -80, "transformOrigin": "0% 50%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
        tw("from", f"#{sid}-b", {"rotationY": 80, "transformOrigin": "100% 50%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, kw(sid, 0) - 0.2)
    else:
        html = f'''
  <div class="card abs bubble hot" id="{sid}-b" style="left:110px;top:30px;width:640px;height:210px;">
    <div class="abs" style="left:28px;top:50px;transform:scaleY(-1)">{THUMB.format(s=104, c="#FF3B6B")}</div><b style="left:160px">“No AI code is used”</b></div>
  <svg class="abs" id="{sid}-crack" viewBox="0 0 400 60" style="left:340px;top:268px;width:400px"><path d="M0 30 L60 10 L110 46 L170 14 L230 50 L290 8 L350 40 L400 22" fill="none" stroke="#FF3B6B" stroke-width="8" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg>
  <div class="card abs badge hot" id="{sid}-q" style="left:150px;top:350px;width:360px;height:180px"><b class="sm">CALIDAD</b></div>
  <div class="card abs badge hot" id="{sid}-l" style="left:570px;top:350px;width:360px;height:180px"><b class="sm">LEGAL</b></div>'''
        tw("from", f"#{sid}-b", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a + 0.05)
        tw("to", f"#{sid}-crack path", {"attr": {"stroke-dashoffset": 0}, "duration": 0.4, "ease": "power2.out"}, kw(sid, 0))
        sfx("glitch", kw(sid, 0) + 0.05, 0.35)
        tw("from", f"#{sid}-q", {"rotationY": -360, "scale": 0.3, "opacity": 0, "duration": 0.8, "ease": "expo.out"}, kw(sid, 1) - 0.3)
        tw("from", f"#{sid}-l", {"rotationY": 360, "scale": 0.3, "opacity": 0, "duration": 0.8, "ease": "expo.out"}, kw(sid, 2) - 0.3)
    return html


def v_shield(sid, p, a, b):
    html = f'''
  <div class="abs" id="{sid}-sh" style="left:120px;top:40px;width:380px;height:440px">
    <svg viewBox="0 0 120 140" width="380"><path d="M60 6 L110 24 V66 C110 100 88 124 60 134 C32 124 10 100 10 66 V24 Z" fill="rgba(57,255,136,0.10)" stroke="var(--neon)" stroke-width="6" stroke-linejoin="round"/>
    <text x="60" y="86" text-anchor="middle" font-size="54" font-weight="800" fill="var(--neon)" font-family="Outfit">©</text></svg>
  </div>
  <div class="card abs" id="{sid}-msg" style="left:540px;top:90px;width:430px;height:300px">
    {card_title("ASISTENTE IA")}<div class="msgtxt">No puedo recrear un juego con derechos de autor.</div></div>
  <div class="stamp abs hotstamp" id="{sid}-st" style="left:560px;top:440px;">BLOQUEADO</div>'''
    tw("fromTo", f"#{sid}-sh", {"rotationY": -120, "opacity": 0, "scale": 0.5}, a, {"rotationY": 0, "opacity": 1, "scale": 1, "duration": 0.9, "ease": "expo.out"})
    tw("to", f"#{sid}-sh", {"rotationY": 18, "duration": max(0.5, b - a - 0.9), "ease": "sine.inOut"}, a + 0.9)
    tw("from", f"#{sid}-msg", {"rotationY": 80, "opacity": 0, "z": -150, "duration": 0.7, "ease": "expo.out"}, a + 0.4)
    tw("fromTo", f"#{sid}-st", {"scale": 2.6, "z": 400, "opacity": 0, "rotation": 12}, kw(sid, 1) - 0.2,
       {"scale": 1, "z": 0, "opacity": 1, "rotation": -5, "duration": 0.45, "ease": "back.out(1.6)"})
    sfx("error-buzzer", kw(sid, 1) - 0.02, 0.25)
    return html


def v_cart(sid, p, a, b):
    html = f'''
  {cart3d(f"{sid}-cart", "left:400px;top:30px;width:280px;height:340px;", "TU JUEGO")}
  <div class="abs" id="{sid}-check" style="left:640px;top:10px">{CHECK.format(s=120)}</div>
  <div class="tag abs" id="{sid}-tag" style="left:300px;top:450px;">El port no incluye el juego</div>'''
    tw("fromTo", f"#{sid}-cart", {"opacity": 0, "z": -200}, a, {"opacity": 1, "z": 0, "duration": 0.6, "ease": "expo.out"})
    tw("fromTo", f"#{sid}-cart", {"rotationY": 40, "rotationX": 6}, a, {"rotationY": -20, "rotationX": -4, "duration": b - a, "ease": "power2.out"})
    tw("from", f"#{sid}-tag", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.6, "ease": "expo.out"}, kw(sid, 0) - 0.2)
    tw("from", f"#{sid}-check", {"scale": 0, "rotationY": -180, "duration": 0.55, "ease": "back.out(2)"}, kw(sid, 2) - 0.15)
    sfx("bubble-pop", kw(sid, 2) + 0.1, 0.45)
    return html


def v_next(sid, p, a, b):
    items = "".join(f'<div class="card abs nextc" id="{sid}-n{i}" style="left:{120 + i * 290}px;top:120px;width:260px;height:300px"><b>?</b></div>' for i in range(3))
    html = f'''
  <div class="abs kicker" id="{sid}-k" style="left:0;right:0;top:30px;text-align:center">PRÓXIMAS CONSOLAS</div>
  {items}
  <div class="tag abs" id="{sid}-t" style="left:380px;top:470px">EXPERIMENTAL</div>'''
    tw("from", f"#{sid}-k", {"y": -30, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, a)
    for i in range(3):
        tw("from", f"#{sid}-n{i}", {"rotationY": 180, "opacity": 0, "duration": 0.8, "ease": "expo.out"}, a + 0.2 + i * 0.22)
        tw("fromTo", f"#{sid}-n{i} b", {"rotationY": 0}, a + 1.0 + i * 0.22, {"rotationY": 360, "duration": 1.2, "ease": "power2.inOut"})
    tw("from", f"#{sid}-t", {"scale": 0, "duration": 0.45, "ease": "back.out(2)"}, kw(sid, 0) - 0.2)
    return html


def v_comments(sid, p, a, b):
    wishes = p.get("wishes", ["Metroid Prime", "GTA San Andreas", "Mario Kart 64"])
    bubbles = "".join(f'<div class="wish" id="{sid}-w{i}"><span class="av"></span>{w}</div>' for i, w in enumerate(wishes))
    html = f'''
  <div class="card abs" id="{sid}-box" style="left:110px;top:20px;width:860px;height:530px;">
    {card_title("COMENTARIOS")}
    <div class="input"><span id="{sid}-type">{p.get("placeholder", "¿Cuál quieres nativo?")}</span><i class="caret" id="{sid}-caret"></i></div>
    {bubbles}
  </div>'''
    tw("from", f"#{sid}-box", {"rotationY": -70, "z": -200, "opacity": 0, "duration": 0.75, "ease": "expo.out"}, a)
    tw("fromTo", f"#{sid}-type", {"clipPath": "inset(0 100% 0 0)"}, a + 0.4, {"clipPath": "inset(0 0% 0 0)", "duration": 1.0, "ease": "none"})
    tw("to", f"#{sid}-caret", {"opacity": 0, "duration": 0.4, "yoyo": True, "repeat": 5, "ease": "steps(1)"}, a + 1.5)
    for i in range(3):
        tw0 = min(kw(sid, 1) - 0.2, a + 1.6)
        tw("from", f"#{sid}-w{i}", {"rotationX": -90, "transformOrigin": "50% 0%", "opacity": 0, "duration": 0.55, "ease": "expo.out"}, tw0 + i * 0.32)
        sfx("bubble-pop", tw0 + 0.25 + i * 0.32, 0.35)
    return html



# ======================= tipos del vídeo "PC calidad-precio" =======================
def tower(id_, style):
    fans = "".join(f'<div class="fan" style="top:{60 + k * 105}px"></div>' for k in range(3))
    return (f'<div class="tower3d" id="{id_}" style="{style}"><div class="tface front">{fans}<div class="tled"></div></div>'
            f'<div class="tface tside"></div><div class="tface ttop"></div></div>')


def v_pricehook(sid, p, a, b):
    html = f"""
  {tower(f"{sid}-tw", "left:150px;top:70px;width:250px;height:400px;")}
  <div class="abs pricetag" id="{sid}-tag" style="left:520px;top:60px;width:400px;height:250px"><i class="hole"></i><b>2026</b><span>PRECIOS ▲</span></div>
  <svg class="abs" viewBox="0 0 600 160" style="left:440px;top:360px;width:520px;height:140px">
    <path id="{sid}-up" d="M10 150 L150 120 L260 130 L380 70 L470 80 L590 10" fill="none" stroke="#FF3B6B" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
  </svg>"""
    tw("fromTo", f"#{sid}-tw", {"rotationY": -30, "rotationX": 6}, a, {"rotationY": 20, "rotationX": -3, "duration": b - a, "ease": "sine.inOut"})
    tw("fromTo", f"#{sid}-tag", {"rotation": -9, "transformOrigin": "12% 50%"}, a, {"rotation": 7, "duration": 0.9, "yoyo": True, "repeat": max(1, int((b - a) / 0.9)), "ease": "sine.inOut"})
    tw("to", f"#{sid}-up", {"attr": {"stroke-dashoffset": 0}, "duration": 1.0, "ease": "power2.inOut"}, kw(sid, 1) - 0.4)
    tw("fromTo", f"#{sid}-tag", {"scale": 1}, kw(sid, 1) - 0.1, {"scale": 1.12, "duration": 0.2, "yoyo": True, "repeat": 1, "ease": "power2.out"})
    sfx("impact-hit", kw(sid, 1), 0.3)
    return html


def v_datacenter(sid, p, a, b):
    racks = ""
    for r in range(3):
        leds = "".join(f'<i class="led" id="{sid}-l{r}{k}" style="top:{30 + k * 46}px"></i>' for k in range(7))
        racks += f'<div class="rack" id="{sid}-r{r}" style="left:{360 + r * 170}px">{leds}</div>'
    sticks = "".join(f'<div class="minidimm" id="{sid}-m{k}" style="top:{120 + (k % 4) * 70}px"></div>' for k in range(8))
    html = f"""
  <div class="abs kicker" id="{sid}-k" style="left:0;right:0;top:20px;text-align:center">CENTROS DE DATOS IA</div>
  <div class="abs racks" style="left:0;top:80px;width:1080px;height:440px">{racks}</div>
  <div class="abs" style="left:0;top:80px;width:1080px;height:440px">{sticks}</div>"""
    tw("from", f"#{sid}-k", {"y": -30, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, a)
    for r in range(3):
        tw("from", f"#{sid}-r{r}", {"rotationY": -70, "opacity": 0, "z": -200, "duration": 0.7, "ease": "expo.out"}, a + 0.1 + r * 0.15)
    for k in range(8):
        t0 = max(a + 0.6, kw(sid, 2) - 0.8) + k * 0.28
        tw("fromTo", f"#{sid}-m{k}", {"x": 120, "opacity": 0}, t0, {"x": 420 + (k % 3) * 170, "opacity": 1, "duration": 0.45, "ease": "power2.in"})
        tw("to", f"#{sid}-m{k}", {"opacity": 0, "scale": 0.4, "duration": 0.12}, t0 + 0.45)
    for r in range(3):
        for k in range(7):
            if (r + k) % 2 == 0:
                tw("to", f"#{sid}-l{r}{k}", {"opacity": 0.2, "duration": 0.25, "yoyo": True, "repeat": 5, "ease": "steps(1)"}, a + 0.6 + (r * 7 + k) * 0.05)
    sfx("swoosh-fast", max(a + 0.6, kw(sid, 2) - 0.8) + 0.4, 0.3)
    return html


def v_pricechart(sid, p, a, b):
    ratio = 0.15 if "RAM" in p["item"] else 0.5
    stamp = "≈ ×5" if "RAM" in p["item"] else "≈ ×2"
    html = f"""
  <div class="card abs" id="{sid}-c" style="left:110px;top:20px;width:860px;height:530px">
    {card_title(p["item"])}
    <div class="prow" style="top:120px"><span class="plbl">{p["oldlbl"]}</span><div class="ptrack"><div class="pbar" id="{sid}-o" style="width:{ratio * 100:.0f}%"></div></div><b class="pval" id="{sid}-ov">{p["old"]}</b></div>
    <div class="prow" style="top:280px"><span class="plbl">{p["newlbl"]}</span><div class="ptrack"><div class="pbar hot" id="{sid}-n" style="width:100%"></div></div><b class="pval hotv" id="{sid}-nv">{p["new"] if p["phase"] == 2 else "?"}</b></div>
  </div>
  <div class="stamp abs hotstamp" id="{sid}-st" style="left:600px;top:440px">{stamp}</div>"""
    if p["phase"] == 1:
        tw("from", f"#{sid}-c", {"rotationX": 50, "z": -150, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
        tw("fromTo", f"#{sid}-o", {"scaleX": 0}, a + 0.5, {"scaleX": 1, "transformOrigin": "0% 50%", "duration": 0.7, "ease": "power3.out"})
        tw("from", f"#{sid}-ov", {"scale": 0, "duration": 0.4, "ease": "back.out(2)"}, kw(sid, 2) - 0.1)
        tw("set", f"#{sid}-n", {"scaleX": 0}, a)
        tw("set", f"#{sid}-st", {"opacity": 0}, a)
        sfx("bubble-pop", kw(sid, 2), 0.4)
    else:
        tw("fromTo", f"#{sid}-n", {"scaleX": 0, "transformOrigin": "0% 50%"}, kw(sid, 0) - 0.5, {"scaleX": 1, "duration": 1.1, "ease": "power2.inOut"})
        tw("from", f"#{sid}-nv", {"scale": 0, "duration": 0.45, "ease": "back.out(2)"}, kw(sid, 1) - 0.2)
        tw("fromTo", f"#{sid}-st", {"scale": 2.6, "z": 400, "opacity": 0, "rotation": 12}, kw(sid, 1) + 0.15,
           {"scale": 1, "z": 0, "opacity": 1, "rotation": -5, "duration": 0.45, "ease": "back.out(1.6)"})
        tw("to", f"#{sid}-c", {"x": 6, "duration": 0.05, "yoyo": True, "repeat": 7, "ease": "none"}, kw(sid, 1) + 0.3)
        sfx("impact-hit", kw(sid, 1) + 0.3, 0.32)
    return html


def v_budget(sid, p, a, b):
    segs = [("GRÁFICA", 40, "var(--neon)"), ("CPU", 15, "#1FC27A"), ("RAM", 15, "#17A06A"), ("PLACA", 10, "#127F55"), ("RESTO", 20, "#0D5E3F")]
    bars, legend, x = "", "", 0
    for k, (n, pct, col) in enumerate(segs):
        bars += f'<div class="seg" id="{sid}-s{k}" style="left:{x}%;width:{pct}%;background:{col}"><b>{pct}%</b></div>'
        legend += f'<div class="leg" id="{sid}-g{k}"><i style="background:{col}"></i>{n}</div>'
        x += pct
    html = f"""
  <div class="card abs" id="{sid}-c" style="left:110px;top:40px;width:860px;height:470px">
    {card_title("REPARTO DEL PRESUPUESTO")}
    <div class="segbar">{bars}</div>
    <div class="legend">{legend}</div>
    <div class="mini2 abs" style="right:34px;top:24px">orientativo</div>
  </div>"""
    tw("from", f"#{sid}-c", {"rotationX": 40, "z": -150, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    for k in range(len(segs)):
        t = kw(sid, 0) - 0.4 if k == 0 else a + 0.6 + k * 0.25
        tw("from", f"#{sid}-s{k}", {"scaleX": 0, "transformOrigin": "0% 50%", "duration": 0.5, "ease": "power3.out"}, max(a + 0.4, t))
        tw("from", f"#{sid}-g{k}", {"opacity": 0, "y": 16, "duration": 0.35}, max(a + 0.5, t + 0.1))
    tw("fromTo", f"#{sid}-s0", {"boxShadow": "0 0 0px rgba(57,255,136,0)"}, kw(sid, 1),
       {"boxShadow": "0 0 50px rgba(57,255,136,0.95)", "duration": 0.45, "yoyo": True, "repeat": 3, "ease": "sine.inOut"})
    sfx("bubble-pop", kw(sid, 0), 0.4)
    return html


def dimm(id_, label, style):
    chips = "".join("<i></i>" for _ in range(8))
    return f'<div class="dimm" id="{id_}" style="{style}"><div class="chips">{chips}</div><b class="dl">{label}</b><div class="pins2"></div></div>'


def v_ram(sid, p, a, b):
    lab = "8 GB" if p["phase"] == 1 else "16 GB"
    tot = "16 GB · DUAL CHANNEL" if p["phase"] == 1 else "32 GB"
    html = f"""
  <div class="abs dimmwrap" style="left:0;top:20px;width:1080px;height:420px">
    {dimm(f"{sid}-d0", lab, "left:220px;top:60px")}
    {dimm(f"{sid}-d1", lab, "left:220px;top:230px")}
  </div>
  <div class="tag abs" id="{sid}-t" style="left:0;right:0;margin:auto;width:max-content;top:470px">{tot}</div>
  {f'<div class="abs mini2" id="{sid}-mdl" style="left:0;right:0;top:12px;text-align:center">{p["model"]}</div>' if p.get("model") else ""}"""
    for k in range(2):
        tw("fromTo", f"#{sid}-d{k}", {"rotationX": 55, "y": -260, "opacity": 0}, a + 0.15 + k * 0.3,
           {"rotationX": 28, "y": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
        sfx("switch-click", a + 0.8 + k * 0.3, 0.4)
    tw("from", f"#{sid}-t", {"scale": 0, "duration": 0.45, "ease": "back.out(2)"}, kw(sid, 1) - 0.1)
    if p["phase"] == 2:
        tw("fromTo", f"#{sid}-t", {"boxShadow": "0 0 0px rgba(57,255,136,0)"}, kw(sid, 1) + 0.4,
           {"boxShadow": "0 0 50px rgba(57,255,136,0.95)", "duration": 0.4, "yoyo": True, "repeat": 3})
        sfx("bubble-pop", kw(sid, 1), 0.4)
    return html


def v_build(sid, p, a, b):
    rows, show = p["rows"], p.get("show", [])
    last = max(show) if show else len(rows) - 1
    out = ""
    for k, (lbl, val, price) in enumerate(rows):
        hidden = k > last
        out += (f'<div class="brow" id="{sid}-r{k}" style="{"opacity:0" if hidden else ""}"><span class="blbl">{lbl}</span><b>{val}</b>'
                f'<span class="bprice">{price}</span></div>')
    tot = p.get("total")
    total_html = (f'<div class="btotal" id="{sid}-tot" style="{"" if p.get("show_total") else "opacity:0"}"><span>TOTAL</span><b>{tot}</b></div>' if tot else "")
    html = f"""
  <div class="card abs{" dense" if len(rows) > 7 else ""}" id="{sid}-c" style="left:70px;top:0px;width:790px;height:600px">
    {card_title(p.get("title", "MI PC CALIDAD-PRECIO · NOV 2026"))}
    {out}
    {total_html}
  </div>"""
    if show and min(show) == 0:
        tw("from", f"#{sid}-c", {"rotationY": -60, "z": -200, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    ncl, prev = len(CLAVE(sid)), a
    for j, k in enumerate(show):
        # filas ligadas a palabras clave mientras las haya; el resto, seguidas (sin huecos que tarden en llenarse)
        t = max(a + 0.3 + j * 0.3, kw(sid, j) - 0.25) if j < ncl else prev + 0.35
        if p.get("fast"):  # lista larga: filas seguidas desde el principio
            t = a + 0.35 + j * 0.2
        t = min(t, a + 0.45 + j * 0.4)  # la tarjeta nunca se queda vacía: primera fila casi al entrar
        prev = t
        t = min(t, b - 0.9 - (len(show) - 1 - j) * 0.25)
        tw("fromTo", f"#{sid}-r{k}", {"x": -40, "opacity": 0}, t, {"x": 0, "opacity": 1, "duration": 0.45, "ease": "power3.out"})
        tw("from", f"#{sid}-r{k} .bprice", {"scale": 0, "duration": 0.35, "ease": "back.out(2.5)"}, t + 0.25)
        sfx("switch-click", t + 0.25, 0.35)
    if tot and p.get("reveal_total"):
        tt = min(max(kw(sid, 2) - 0.2, a + 0.55 + len(show) * 0.2), b - 1.0) if p.get("fast") else min(kw(sid, 0), b - 1.2)
        tw("fromTo", f"#{sid}-tot", {"opacity": 0, "scale": 0.8}, tt, {"opacity": 1, "scale": 1, "duration": 0.5, "ease": "back.out(1.8)"})
        tw("fromTo", f"#{sid}-tot", {"boxShadow": "0 0 0px rgba(57,255,136,0)"}, tt + 0.5,
           {"boxShadow": "0 0 50px rgba(57,255,136,0.9)", "duration": 0.45, "yoyo": True, "repeat": 3})
        sfx("impact-hit", tt + 0.1, 0.3)
    return html


def v_history(sid, p, a, b):
    html = f"""
  <div class="card abs" id="{sid}-c" style="left:110px;top:20px;width:860px;height:520px">
    {card_title("HISTORIAL DE PRECIOS")}
    <svg viewBox="0 0 760 300" style="position:absolute;left:50px;top:110px;width:760px;height:300px">
      <path d="M0 250 H760" stroke="rgba(57,255,136,0.25)" stroke-width="3"/>
      <path id="{sid}-ln" d="M0 200 L180 200 L260 196 L380 120 L520 118 L560 200 L760 200" fill="none" stroke="var(--neon)" stroke-width="8" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
      <circle id="{sid}-pt" cx="560" cy="200" r="14" fill="#FF3B6B" opacity="0"/>
    </svg>
    <div class="abs dealtag" id="{sid}-dt" style="left:520px;top:300px">−25% <s>¿oferta?</s></div>
    <div class="mini2 abs" style="left:34px;bottom:24px">ilustrativo: subir el precio antes de "rebajarlo"</div>
  </div>"""
    tw("from", f"#{sid}-c", {"rotationX": 40, "z": -150, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    tw("to", f"#{sid}-ln", {"attr": {"stroke-dashoffset": 0}, "duration": max(1.2, kw(sid, 1) - a - 0.6), "ease": "power1.inOut"}, a + 0.4)
    tw("to", f"#{sid}-pt", {"attr": {"opacity": 1}, "duration": 0.2}, kw(sid, 1) - 0.1)
    tw("from", f"#{sid}-dt", {"scale": 2.4, "opacity": 0, "rotation": 14, "duration": 0.45, "ease": "back.out(1.6)"}, kw(sid, 1))
    sfx("camera-shutter", kw(sid, 1) + 0.2, 0.4)
    return html


def v_endcard(sid, p, a, b):
    html = f"""
  <div class="abs ringav" id="{sid}-ring" style="left:420px;top:0px;width:240px;height:240px"><div class="center">{ICON_PLAY.format(s=110)}</div></div>
  <div class="abs" style="left:0;right:0;top:262px;text-align:center"><b class="endtxt" id="{sid}-t">{p.get("canal", "MÁS GUÍAS DE PC")}</b></div>
  <div class="abs followbtn" id="{sid}-btn" style="left:0;right:0;margin:auto;width:max-content;top:410px">SEGUIR</div>
  <svg class="abs" id="{sid}-cur" viewBox="0 0 40 60" style="left:640px;top:470px;width:60px;height:90px"><path d="M4 4 L4 48 L16 36 L24 56 L32 52 L24 33 L40 33 Z" fill="#EAFFF4" stroke="#03100A" stroke-width="3"/></svg>"""
    tw("fromTo", f"#{sid}-ring", {"rotationY": -180, "scale": 0.3, "opacity": 0}, a, {"rotationY": 0, "scale": 1, "opacity": 1, "duration": 0.9, "ease": "expo.out"})
    tw("from", f"#{sid}-t", {"scale": 1.6, "opacity": 0, "duration": 0.5, "ease": "back.out(1.6)"}, a + 0.3)
    tw("from", f"#{sid}-btn", {"rotationX": -90, "opacity": 0, "duration": 0.6, "ease": "back.out(1.6)"}, a + 0.5)
    tw("fromTo", f"#{sid}-cur", {"x": 160, "y": 120, "opacity": 0}, a + 0.8, {"x": -20, "y": -40, "opacity": 1, "duration": 0.7, "ease": "power2.out"})
    tw("to", f"#{sid}-btn", {"scale": 0.9, "duration": 0.08, "yoyo": True, "repeat": 1}, a + 1.55)
    tw("to", f"#{sid}-btn", {"backgroundColor": "#EAFFF4", "duration": 0.15}, a + 1.6)
    tw("fromTo", f"#{sid}-ring", {"boxShadow": "0 0 0px rgba(57,255,136,0)"}, a + 1.7,
       {"boxShadow": "0 0 80px rgba(57,255,136,0.9)", "duration": 0.5, "yoyo": True, "repeat": 3})
    sfx("switch-click", a + 1.56, 0.45)
    return html


def v_chat(sid, p, a, b):
    """Conversación tipo mensajería: el usuario (derecha) y el agente (izquierda)."""
    msgs = p["msgs"]
    out = ""
    for k, (who, txt) in enumerate(msgs):
        cls = "me" if who == "yo" else "bot"
        out += f'<div class="msg {cls}" id="{sid}-m{k}">{txt}</div>'
    html = f"""
  <div class="card abs chatwin" id="{sid}-c" style="left:150px;top:0px;width:780px;height:590px">
    <div class="chathead"><span class="avbot">IA</span><b>{p.get("title", "Mi agente")}</b><i>en línea</i></div>
    <div class="chatbody">{out}</div>
  </div>"""
    tw("from", f"#{sid}-c", {"rotationY": -50, "z": -180, "opacity": 0, "duration": 0.7, "ease": "expo.out"}, a)
    n = len(msgs)
    span = max(0.8, b - a - 1.2)
    for k in range(n):
        t = a + 0.5 + k * span / n
        tw("fromTo", f"#{sid}-m{k}", {"y": 30, "opacity": 0, "scale": 0.9}, t, {"y": 0, "opacity": 1, "scale": 1, "duration": 0.4, "ease": "back.out(1.7)"})
        sfx("bubble-pop", t + 0.1, 0.3)
    return html

CSS = '''
  .chatwin {{ overflow:hidden; }}
  .chathead {{ height:86px; display:flex; align-items:center; gap:16px; padding:0 26px; border-bottom:3px solid rgba(57,255,136,0.35); }}
  .chathead .avbot {{ width:54px; height:54px; border-radius:50%; background:var(--neon); color:#03100A; font-weight:800; font-size:24px; display:flex; align-items:center; justify-content:center; }}
  .chathead b {{ font-size:34px; font-weight:800; }}
  .chathead i {{ font-style:normal; font:600 24px "JetBrains Mono"; color:var(--neon); margin-left:auto; }}
  .chatbody {{ display:flex; flex-direction:column; gap:16px; padding:22px 26px; }}
  .msg {{ max-width:78%; padding:16px 22px; border-radius:22px; font-size:32px; font-weight:600; line-height:1.25; }}
  .msg.me {{ align-self:flex-end; background:var(--neon); color:#03100A; border-bottom-right-radius:6px; }}
  .msg.bot {{ align-self:flex-start; background:rgba(57,255,136,0.12); border:2px solid rgba(57,255,136,0.5); border-bottom-left-radius:6px; }}

  .vs {{ flex-direction:column; gap:14px; }}
  .vsp {{ font-size:44px; font-weight:800; color:var(--neon); }}
  .vs.hot .vsp {{ color:var(--hot); }}
  .pricepill {{ background:#EAFFF4; color:#03100A; font-size:46px; font-weight:800; padding:10px 28px; border-radius:999px; box-shadow:0 0 30px rgba(57,255,136,0.6); }}
  .bprice {{ font-size:36px; font-weight:800; color:var(--neon); white-space:nowrap; }}
  .btotal {{ position:absolute; left:34px; right:34px; bottom:22px; height:84px; border-radius:16px; background:var(--neon); color:#03100A; display:flex; align-items:center; justify-content:space-between; padding:0 30px; }}
  .btotal span {{ font:800 32px "JetBrains Mono"; letter-spacing:0.1em; }}
  .btotal b {{ font-size:50px; font-weight:800; }}

  .tower3d {{ position:absolute; transform-style:preserve-3d; }}
  .tower3d .tface {{ position:absolute; border:3px solid var(--neon); }}
  .tower3d .front {{ inset:0; background:#0B2A1D; border-radius:16px; transform:translateZ(60px); box-shadow:0 0 30px rgba(57,255,136,0.35); }}
  .tower3d .tside {{ top:0; bottom:0; right:-60px; width:120px; background:#06331F; transform:rotateY(90deg); }}
  .tower3d .ttop {{ left:0; right:0; top:-60px; height:120px; background:#0A3D26; transform:rotateX(90deg); }}
  .fan {{ position:absolute; left:50%; margin-left:-45px; width:90px; height:90px; border-radius:50%; border:5px solid var(--neon); box-shadow:inset 0 0 20px rgba(57,255,136,0.5); }}
  .tled {{ position:absolute; left:20px; right:20px; bottom:20px; height:8px; border-radius:4px; background:var(--neon); box-shadow:0 0 16px var(--neon); }}
  .pricetag {{ background:var(--neon); border-radius:18px 50px 50px 18px; display:flex; flex-direction:column; align-items:center; justify-content:center; box-shadow:0 0 40px rgba(57,255,136,0.6); color:var(--ground); }}
  .pricetag .hole {{ position:absolute; left:22px; top:50%; margin-top:-16px; width:32px; height:32px; border-radius:50%; background:var(--ground); }}
  .pricetag b {{ font-size:112px; font-weight:800; line-height:1; padding-left:44px; }}
  .pricetag span {{ padding-left:44px; font:800 40px "JetBrains Mono"; letter-spacing:0.1em; color:#7A0F2B; }}
  .racks {{ perspective:1100px; }}
  .rack {{ position:absolute; top:40px; width:140px; height:360px; border:3px solid var(--neon); border-radius:12px; background:#071E14; box-shadow:0 0 26px rgba(57,255,136,0.3); }}
  .led {{ position:absolute; left:16px; right:16px; height:28px; border-radius:6px; background:rgba(57,255,136,0.18); border:2px solid rgba(57,255,136,0.6); }}
  .minidimm {{ position:absolute; left:0; width:110px; height:34px; border-radius:6px; background:var(--neon); box-shadow:0 0 18px var(--neon); }}
  .prow {{ position:absolute; left:34px; right:34px; height:120px; display:flex; align-items:center; gap:24px; }}
  .plbl {{ width:200px; font:700 30px "JetBrains Mono"; color:var(--muted); flex:none; }}
  .ptrack {{ position:relative; flex:1; height:56px; border-radius:12px; border:3px dashed rgba(57,255,136,0.35); }}
  .pbar {{ position:absolute; left:0; top:0; bottom:0; border-radius:10px; background:var(--neon); box-shadow:0 0 22px rgba(57,255,136,0.6); transform-origin:0 50%; }}
  .pbar.hot {{ background:var(--hot); box-shadow:0 0 22px rgba(255,59,107,0.6); }}
  .pval {{ position:absolute; right:0; top:-46px; font-size:48px; font-weight:800; color:var(--neon); }}
  .pval.hotv {{ color:var(--hot); }}
  .segbar {{ position:absolute; left:34px; right:34px; top:120px; height:150px; border-radius:16px; overflow:hidden; border:3px solid var(--neon); }}
  .seg {{ position:absolute; top:0; bottom:0; display:flex; align-items:center; justify-content:center; border-right:3px solid #03100A; }}
  .seg b {{ font-size:40px; font-weight:800; color:#03100A; }}
  .legend {{ position:absolute; left:34px; right:34px; top:300px; display:flex; flex-wrap:wrap; gap:18px 34px; }}
  .leg {{ display:flex; align-items:center; gap:12px; font-size:36px; font-weight:700; }}
  .leg i {{ width:30px; height:30px; border-radius:8px; }}
  .dimmwrap {{ perspective:1100px; }}
  .dimm {{ position:absolute; width:640px; height:130px; border-radius:10px; background:#0B2A1D; border:3px solid var(--neon); box-shadow:0 0 26px rgba(57,255,136,0.35); }}
  .dimm .chips {{ position:absolute; left:24px; right:180px; top:22px; display:flex; gap:14px; }}
  .dimm .chips i {{ width:40px; height:60px; border-radius:4px; background:#030B07; border:2px solid rgba(57,255,136,0.5); }}
  .dimm .dl {{ position:absolute; right:26px; top:30px; font-size:52px; font-weight:800; color:var(--neon); }}
  .dimm .pins2 {{ position:absolute; left:10px; right:10px; bottom:6px; height:14px; background:repeating-linear-gradient(90deg, #E6C35C 0 8px, transparent 8px 13px); }}
  .brow {{ display:flex; align-items:center; gap:18px; height:56px; white-space:nowrap; margin:0 34px; border-bottom:2px solid rgba(57,255,136,0.18); }}
  .blbl {{ width:140px; font:700 26px "JetBrains Mono"; color:var(--neon); flex:none; }}
  .brow b {{ flex:1; font-size:31px; overflow:hidden; text-overflow:ellipsis; font-weight:800; }}
  .bcheck {{ font-style:normal; width:46px; height:46px; border-radius:50%; background:var(--neon); color:#03100A; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:30px; }}
  .dealtag {{ background:var(--hot); color:#fff; font-size:46px; font-weight:800; padding:10px 26px; border-radius:14px; box-shadow:0 0 30px rgba(255,59,107,0.6); }}
  .dealtag s {{ font-size:30px; opacity:0.85; margin-left:10px; }}
  .ringav {{ border-radius:50%; border:6px solid var(--neon); }}
  .endtxt {{ font-size:72px; font-weight:800; color:var(--ink); text-shadow:0 0 30px rgba(57,255,136,0.6); }}
  .followbtn {{ background:var(--neon); color:#03100A; font-size:56px; font-weight:800; padding:18px 70px; border-radius:999px; box-shadow:0 0 40px rgba(57,255,136,0.7); }}

  .vs {{ display:flex; align-items:center; justify-content:center; }}
  .vs b {{ font-size:54px; font-weight:800; letter-spacing:0.02em; }}
  .vs.hot b {{ color:var(--hot); }}
  .vsmid {{ width:140px; text-align:center; font-size:150px; font-weight:800; color:var(--neon); text-shadow:0 0 30px rgba(57,255,136,0.7); line-height:1; }}
  .qmark {{ width:300px; text-align:center; font-size:340px; font-weight:800; line-height:1; color:var(--neon); text-shadow:0 0 50px rgba(57,255,136,0.8); }}
  .titlewrap.ttl {{ font-size:inherit; }}
  .tword {{ display:inline-block; margin:0 0.16em; }}
  .ttl {{ font-size:96px; font-weight:800; line-height:1.05; letter-spacing:0.01em; color:var(--ink); text-shadow:0 0 26px rgba(57,255,136,0.5); perspective:800px; }}
  .ttl.huge {{ font-size:110px; color:var(--neon); }}
  .lt {{ display:inline-block; }}
  .kicker {{ font:700 34px "JetBrains Mono"; letter-spacing:0.18em; color:var(--neon); }}
  .scanbar {{ height:6px; background:var(--neon); box-shadow:0 0 30px var(--neon); }}
  .chipwrap {{ perspective:1000px; }}
  .chip3d {{ position:absolute; inset:60px; transform-style:preserve-3d; }}
  .chip3d .die {{ position:absolute; inset:0; background:#0B2A1D; border:4px solid var(--neon); border-radius:22px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:12px; box-shadow:0 0 30px rgba(57,255,136,0.4); }}
  .chip3d .die b {{ font-size:52px; font-weight:800; color:var(--ink); text-align:center; line-height:1.1; padding:0 16px; }}
  .chip3d .die span {{ font:600 32px "JetBrains Mono"; color:var(--neon); }}
  .pins {{ position:absolute; display:flex; justify-content:space-around; }}
  .pins i {{ background:var(--neon); border-radius:3px; }}
  .pins.top, .pins.bottom {{ left:20px; right:20px; height:34px; }}
  .pins.top {{ top:-34px; }} .pins.bottom {{ bottom:-34px; }}
  .pins.top i, .pins.bottom i {{ width:12px; height:34px; }}
  .pins.left, .pins.right {{ top:20px; bottom:20px; width:34px; flex-direction:column; }}
  .pins.left {{ left:-34px; }} .pins.right {{ right:-34px; }}
  .pins.left i, .pins.right i {{ width:34px; height:12px; }}
  .node {{ display:flex; align-items:center; justify-content:center; text-align:center; padding:10px; }}
  .node b {{ font-size:31px; font-weight:800; line-height:1.1; }}
  .packet {{ width:40px; height:40px; border-radius:50%; background:var(--neon); box-shadow:0 0 30px var(--neon); }}
  .track {{ height:6px; background:rgba(57,255,136,0.25); border-radius:3px; }}
  .crow {{ display:flex; align-items:center; gap:30px; height:130px; padding:0 50px; }}
  .crow b {{ font-size:52px; font-weight:800; }}
  .cmark {{ width:84px; height:84px; border-radius:20px; background:var(--neon); color:var(--ground); display:flex; align-items:center; justify-content:center; font-size:58px; font-weight:800; flex:none; box-shadow:0 0 24px rgba(57,255,136,0.6); }}
  .bignum b {{ display:block; font-size:250px; font-weight:800; line-height:1; color:var(--neon); text-shadow:0 0 40px rgba(57,255,136,0.6); }}
  .bignum span {{ display:block; font:700 46px "JetBrains Mono"; letter-spacing:0.2em; color:var(--ink); }}
  .glitch {{ display:flex; align-items:center; justify-content:center; }}
  .glitch b {{ font-size:58px; font-weight:800; color:var(--hot); letter-spacing:0.04em; }}
  .warnbig {{ font-size:110px; font-weight:800; color:var(--hot); text-shadow:0 0 34px rgba(255,59,107,0.6); }}
  .isowrap {{ perspective:1300px; }}
  .iso {{ position:absolute; inset:0; transform-style:preserve-3d; }}
  .plate {{ position:absolute; left:220px; width:640px; height:118px; border:4px solid var(--neon); border-radius:22px; background:rgba(8,40,26,0.88); display:flex; align-items:center; justify-content:center; box-shadow:0 0 26px rgba(57,255,136,0.35); }}
  .plate b {{ font-size:46px; font-weight:800; color:var(--ink); text-align:center; }}
  .plate.hl {{ background:rgba(57,255,136,0.25); }}
  .plate.hl b {{ color:var(--neon); }}
  .badge b.sm {{ font-size:64px; }}
  .page b.yr {{ font-size:150px; }}
  .chiprow {{ position:absolute; left:34px; right:34px; bottom:30px; display:flex; gap:20px; }}
  .chipl {{ background:var(--neon); color:var(--ground); font-size:34px; font-weight:800; padding:8px 24px; border-radius:999px; box-shadow:0 0 20px rgba(57,255,136,0.6); }}
  .bigyear b {{ display:block; font-size:200px; font-weight:800; line-height:1; color:var(--neon); text-shadow:0 0 40px rgba(57,255,136,0.6); }}
  .bigyear span {{ display:block; font:700 46px "JetBrains Mono"; letter-spacing:0.2em; }}
  .msgtxt {{ padding:10px 30px; font-size:40px; font-weight:700; line-height:1.25; }}
  .hotstamp {{ color:var(--hot); border-color:var(--hot); text-shadow:0 0 18px rgba(255,59,107,0.7); box-shadow:0 0 30px rgba(255,59,107,0.5); }}
  .nextc {{ display:flex; align-items:center; justify-content:center; }}
  .nextc b {{ display:inline-block; font-size:170px; font-weight:800; color:var(--neon); text-shadow:0 0 30px rgba(57,255,136,0.7); }}
  .orbitring {{ border-radius:50%; border:4px solid rgba(57,255,136,0.7); }}
  .orbitring.dashed {{ border:3px dashed rgba(0,224,164,0.8); }}
'''


# ---------- escenas propias del vídeo "cómo funciona un PC" (estilo plano técnico) ----------
BOARD_PARTS = {  # zonas del esquema de placa base (coordenadas del SVG 760x500)
    "cpu": '<rect x="300" y="80" width="150" height="150" rx="6"/><rect x="325" y="105" width="100" height="100" rx="4"/>'
           '<text x="375" y="163" text-anchor="middle">CPU</text>',
    "cool": '<circle cx="375" cy="155" r="105" stroke-dasharray="10 8"/><g class="fan"><path d="M375 155 L375 70 A40 40 0 0 1 420 120 Z"/>'
            '<path d="M375 155 L460 155 A40 40 0 0 1 410 200 Z"/><path d="M375 155 L375 240 A40 40 0 0 1 330 190 Z"/>'
            '<path d="M375 155 L290 155 A40 40 0 0 1 340 110 Z"/></g>',
    "ram": '<rect x="500" y="50" width="16" height="230" rx="3"/><rect x="526" y="50" width="16" height="230" rx="3"/>'
           '<rect x="552" y="50" width="16" height="230" rx="3"/><rect x="578" y="50" width="16" height="230" rx="3"/>'
           '<text x="547" y="310" text-anchor="middle">RAM</text>',
    "ssd": '<rect x="90" y="250" width="180" height="40" rx="5"/><rect x="105" y="259" width="40" height="22"/><rect x="155" y="259" width="40" height="22"/>'
           '<text x="180" y="236" text-anchor="middle">SSD M.2</text>',
    "gpu": '<rect x="70" y="330" width="560" height="110" rx="10"/><circle cx="210" cy="385" r="40"/><circle cx="350" cy="385" r="40"/>'
           '<circle cx="490" cy="385" r="40"/><text x="350" y="470" text-anchor="middle">GPU · PCIe x16</text>',
    "psu": '<rect x="650" y="90" width="44" height="170" rx="5"/><path d="M672 130 L660 172 L676 172 L666 214" stroke-width="5"/>'
           '<text x="672" y="290" text-anchor="middle">24 PIN</text>',
    "bus": '<path d="M450 140 H500"/><path d="M450 170 H500"/><path d="M375 230 V330"/><path d="M345 230 V300 H270"/>'
           '<path d="M650 175 H600"/><path d="M405 230 V330"/>',
}


def v_board(sid, p, a, b):
    part = p.get("part", "all")
    groups = "".join(f'<g class="bz" id="{sid}-{k}">{svg}</g>' for k, svg in BOARD_PARTS.items() if k != "cool" or part == "cool")
    html = f'''
  <div class="bplabel abs" id="{sid}-lbl" style="left:0;right:0;top:0;text-align:center"><span>{p["label"]}</span></div>
  <div class="card abs bpcard" id="{sid}-c" style="left:90px;top:80px;width:790px;height:500px">
    <svg class="bpsvg" viewBox="0 0 760 500" style="position:absolute;left:25px;top:12px;width:740px;height:476px">
      <rect class="pcb" x="20" y="20" width="720" height="460" rx="12" pathLength="1"/>
      <g class="holes"><circle cx="50" cy="50" r="8"/><circle cx="710" cy="50" r="8"/><circle cx="50" cy="450" r="8"/><circle cx="710" cy="450" r="8"/></g>
      {groups}
    </svg>
  </div>'''
    tw("fromTo", f"#{sid}-c", {"rotationX": 38, "z": -160, "opacity": 0}, a, {"rotationX": 8, "z": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
    tw("to", f"#{sid}-c", {"rotationX": 2, "rotationY": 4, "duration": max(0.5, b - a - 0.7), "ease": "sine.inOut"}, a + 0.7)
    tw("fromTo", f"#{sid}-c .pcb", {"strokeDashoffset": 1}, a + 0.05, {"strokeDashoffset": 0, "duration": 0.9, "ease": "power2.inOut"})
    tw("from", f"#{sid}-lbl", {"y": -30, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, a + 0.15)
    keys = [k for k in BOARD_PARTS if k != "cool" or part == "cool"]
    if part == "all":  # cada pieza se enciende en orden
        for i, k in enumerate(["cpu", "ram", "ssd", "gpu", "psu", "bus"]):
            t = a + 0.35 + i * min(0.32, (b - a - 1.2) / 6)
            tw("fromTo", f"#{sid}-{k}", {"opacity": 0.25}, t, {"opacity": 1, "duration": 0.3, "ease": "power2.out"})
            tw("fromTo", f"#{sid}-{k} > *", {"stroke": "#FF8A2A"}, t, {"stroke": "#4FD8FF", "duration": 0.6, "ease": "power1.out"})
            sfx("switch-click", t, 0.18)
    else:
        t = min(a + 0.45, b - 1.0)
        for k in keys:
            if k != part:
                tw("to", f"#{sid}-{k}", {"opacity": 0.28, "duration": 0.35, "ease": "power2.out"}, t)
        tw("fromTo", f"#{sid}-{part} > rect, #{sid}-{part} > circle", {"stroke": "#4FD8FF", "fill": "rgba(255,138,42,0)"}, t,
           {"stroke": "#FF8A2A", "fill": "rgba(255,138,42,0.18)", "duration": 0.35, "ease": "power2.out"})
        tw("fromTo", f"#{sid}-{part}", {"filter": "drop-shadow(0 0 0px rgba(255,138,42,0))"}, t + 0.3,
           {"filter": "drop-shadow(0 0 16px rgba(255,138,42,0.95))", "duration": 0.45, "yoyo": True, "repeat": 3, "ease": "sine.inOut"})
        sfx("notification-ding", t + 0.05, 0.22)
        if part == "cool":
            tw("fromTo", f"#{sid}-cool .fan", {"rotation": 0, "transformOrigin": "50% 50%"}, a,
               {"rotation": 720, "duration": b - a, "ease": "none"})
        if part in ("bus", "psu"):  # datos / energía circulando por las pistas
            tw("fromTo", f"#{sid}-bus path", {"strokeDasharray": "10 14", "strokeDashoffset": 0}, a,
               {"strokeDashoffset": -24 * int((b - a) * 3), "duration": b - a, "ease": "none"})
    return html


PART_SVG = {  # ilustraciones de línea (viewBox 0 0 300 300)
    "cooler": '<rect x="40" y="40" width="130" height="220" rx="6"/>' + "".join(f'<path d="M52 {y} H158"/>' for y in range(60, 250, 14)) +
              '<circle cx="225" cy="150" r="62"/><g class="fan">' +
              "".join(f'<path d="M225 150 L{225 + 52 * c:.0f} {150 + 52 * s:.0f}" stroke-width="10"/>' for c, s in [(1, 0), (0, 1), (-1, 0), (0, -1), (0.7, 0.7), (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7)]) +
              '</g><path d="M80 260 V285 M130 260 V285"/>',
    "ssd": '<rect x="20" y="110" width="260" height="80" rx="8"/><rect x="40" y="128" width="60" height="44"/><rect x="112" y="128" width="60" height="44"/>'
           '<rect x="190" y="132" width="40" height="36"/><path d="M262 120 V180"/><circle cx="268" cy="150" r="8"/>'
           + "".join(f'<path d="M{x} 190 V202"/>' for x in range(30, 120, 10)),
    "gpu": '<rect x="10" y="80" width="280" height="130" rx="12"/><circle cx="95" cy="145" r="46"/><circle cx="205" cy="145" r="46"/>'
           '<g class="fan"><path d="M95 145 L95 103 M95 145 L137 145 M95 145 L95 187 M95 145 L53 145"/></g>'
           '<g class="fan2"><path d="M205 145 L205 103 M205 145 L247 145 M205 145 L205 187 M205 145 L163 145"/></g>'
           '<path d="M50 210 V228 H170 V210"/>' + "".join(f'<path d="M{x} 214 V226"/>' for x in range(60, 170, 12)),
    "board": '<rect x="30" y="30" width="240" height="240" rx="8"/><rect x="100" y="60" width="80" height="80"/><rect x="115" y="75" width="50" height="50"/>'
             '<rect x="200" y="50" width="10" height="120"/><rect x="218" y="50" width="10" height="120"/><rect x="60" y="190" width="190" height="20"/>'
             '<rect x="60" y="160" width="90" height="16"/><path d="M250 90 V150"/>',
    "psu": '<rect x="20" y="60" width="260" height="180" rx="10"/><circle cx="150" cy="150" r="70"/><circle cx="150" cy="150" r="48"/>'
           '<g class="fan"><path d="M150 150 L150 84 M150 150 L216 150 M150 150 L150 216 M150 150 L84 150"/></g>'
           '<path d="M280 110 C320 110 320 200 300 240"/><path d="M280 140 C310 140 310 210 292 250"/>',
    "case": '<rect x="70" y="10" width="160" height="280" rx="10"/><rect x="90" y="40" width="120" height="200" rx="4" stroke-dasharray="6 6"/>'
            '<circle cx="150" cy="90" r="30"/><circle cx="150" cy="170" r="30"/><circle cx="215" cy="25" r="5"/><path d="M90 290 V300 M210 290 V300"/>',
}


def v_part(sid, p, a, b):
    kind = p["kind"]
    html = f'''
  <div class="card abs partcard" id="{sid}-c" style="left:60px;top:40px;width:830px;height:500px">
    <svg class="partsvg" id="{sid}-svg" viewBox="0 0 300 300" style="position:absolute;left:24px;top:90px;width:320px;height:320px">{re.sub(r"<(path|rect|circle) ", r'<\1 pathLength="1" ', PART_SVG[kind])}</svg>
    <div class="ptxt">
      <span class="pbrand" id="{sid}-br">{p["brand"]}</span>
      <b class="pname" id="{sid}-nm">{p["name"]}</b>
      <span class="pspec" id="{sid}-sp">{p["spec"]}</span>
      <div class="pricepill" id="{sid}-pr">{p["price"]}</div>
    </div>
    <div class="pcorner tl"></div><div class="pcorner br"></div>
  </div>'''
    tw("fromTo", f"#{sid}-c", {"rotationY": -40, "z": -180, "opacity": 0}, a, {"rotationY": -6, "z": 0, "opacity": 1, "duration": 0.7, "ease": "expo.out"})
    tw("to", f"#{sid}-c", {"rotationY": 5, "duration": max(0.5, b - a - 0.7), "ease": "sine.inOut"}, a + 0.7)
    tw("fromTo", f"#{sid}-svg > *", {"strokeDashoffset": 1}, a + 0.15, {"strokeDashoffset": 0, "duration": 0.9, "stagger": 0.02, "ease": "power2.out"})
    for i, el in enumerate(["br", "nm", "sp"]):
        tw("from", f"#{sid}-{el}", {"x": 50, "opacity": 0, "duration": 0.5, "ease": "expo.out"}, a + 0.3 + i * 0.12)
    tp = min(max(a + 0.8, kw(sid, len(CLAVE(sid)) - 1) - 0.2), a + 1.1, b - 1.2)  # el precio, siempre a la vista pronto
    tw("fromTo", f"#{sid}-pr", {"scale": 0, "rotation": -10}, tp, {"scale": 1, "rotation": 0, "duration": 0.5, "ease": "back.out(2.2)"})
    sfx("bubble-pop", tp + 0.15, 0.4)
    for fan in ("fan", "fan2"):
        if f'class="{fan}"' in PART_SVG[kind]:
            tw("fromTo", f"#{sid}-svg .{fan}", {"rotation": 0, "transformOrigin": "50% 50%"}, a, {"rotation": 540, "duration": b - a, "ease": "none"})
    return html


CSS += '''
  .bplabel span {{ display:inline-block; font:600 40px "JetBrains Mono"; letter-spacing:0.06em; color:var(--ground); background:var(--hot);
                   padding:10px 30px; border-radius:6px; box-shadow:0 0 30px rgba(255,59,107,0.45); white-space:nowrap; }}
  .bpsvg *, .partsvg * {{ fill:none; stroke:var(--neon); stroke-width:3; stroke-linecap:round; stroke-linejoin:round; }}
  .bpsvg .pcb {{ stroke-width:4; stroke-dasharray:1; fill:rgba(57,255,136,0.04); }}
  .bpsvg .holes circle {{ stroke-width:2; }}
  .bpsvg text {{ fill:var(--neon); stroke:none; font:600 22px "JetBrains Mono"; letter-spacing:0.06em; }}
  .bz text {{ fill:var(--ink); }}
  .bpsvg .bz .fan path {{ fill:rgba(57,255,136,0.12); }}
  .partsvg > * {{ stroke-dasharray:1; }}
  .partsvg path, .partsvg rect, .partsvg circle {{ vector-effect:non-scaling-stroke; }}
  .ptxt {{ position:absolute; left:370px; right:34px; top:80px; display:flex; flex-direction:column; gap:18px; align-items:flex-start; }}
  .pbrand {{ font:600 32px "JetBrains Mono"; letter-spacing:0.12em; color:var(--neon); }}
  .pname {{ font-size:50px; font-weight:700; line-height:1.05; color:var(--ink); }}
  .pspec {{ font:500 28px "JetBrains Mono"; color:var(--muted); line-height:1.3; }}
  .ptxt .pricepill {{ margin-top:14px; background:var(--hot); color:var(--ground); box-shadow:0 0 30px rgba(255,59,107,0.5); }}
  .pcorner {{ position:absolute; width:46px; height:46px; border:4px solid var(--hot); }}
  .pcorner.tl {{ left:-12px; top:-12px; border-right:none; border-bottom:none; }}
  .pcorner.br {{ right:-12px; bottom:-12px; border-left:none; border-top:none; }}
'''

CSS += '''
  .dense .brow {{ height:46px; }}
  .dense .brow b {{ font-size:28px; }}
  .dense .blbl {{ font-size:23px; width:150px; }}
  .dense .bprice {{ font-size:32px; }}
'''
