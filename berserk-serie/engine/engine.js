/* =====================================================================
   MOTOR DE MOTION GRAPHICS 9:16 — Serie Berserk (formato "infografía narrativa")
   Render determinista: window.renderAt(t) dibuja el fotograma exacto del
   segundo t. Lo usa render.mjs (Playwright → PNG → FFmpeg) y la vista previa.
   Personajes: PNG externos en public/characters/ (capa 'pj'), sustituibles sin tocar código.
   Las siluetas genéricas (capa 'fig') quedan para masas y extras.
   ===================================================================== */
const W = 1080, H = 1920;
let EP = null;

/* ---------- utilidades ---------- */
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const prog = (t, a, d) => clamp((t - a) / d);
const lerp = (a, b, k) => a + (b - a) * k;
const easeOut = k => 1 - Math.pow(1 - k, 3);
const easeIO = k => (k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const back = k => { const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const deg = a => a * Math.PI / 180;

const PAL = {
  carmesi: { c1: '#4a070b', c2: '#0a0203', acc: '#ff2a3d' },
  noche:   { c1: '#12264a', c2: '#02040a', acc: '#6fb8ff' },
  ambar:   { c1: '#4a2a0a', c2: '#0b0603', acc: '#ffab3d' },
  acero:   { c1: '#272c34', c2: '#050608', acc: '#c9d4e0' },
  oro:     { c1: '#4a3a10', c2: '#090703', acc: '#ffe29a' },
  negro:   { c1: '#141014', c2: '#000000', acc: '#ff2a3d' },
};
const COL = { carmesi: '#ff2a3d', ambar: '#ffab3d', azul: '#6fb8ff', oro: '#ffe29a', blanco: '#f4f1ea', ascua: '#ff6a1f', violeta: '#b56bff', rosa: '#ff5fa2', verde: '#5fe08a', cian: '#4de0e0', lima: '#c8e04d', magenta: '#ff3df2' };
const col = c => COL[c] || c || '#ff2a3d';

/* ---------- defs comunes ---------- */
const DEFS = `
<defs>
 <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="glowS" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="blur14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
 <filter id="blur40" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
 <radialGradient id="vig" cx="50%" cy="46%" r="75%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity=".85"/></radialGradient>
 <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".0"/><stop offset=".25" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity=".95"/></linearGradient>
 <linearGradient id="silver" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#b9c2cc"/><stop offset="1" stop-color="#6d7680"/></linearGradient>
</defs>`;

/* =====================================================================
   SILUETAS (original, genéricas). builder(extra, fill, stroke) → svg
   Se pintan 3 veces: halo difuminado, borde neón y cuerpo negro.
   ===================================================================== */
function limb(x1, y1, len, ang, w, extra, fill) {
  const x2 = x1 + Math.sin(deg(ang)) * len, y2 = y1 + Math.cos(deg(ang)) * len;
  return { svg: `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${fill}" stroke-width="${w + extra}" stroke-linecap="round"/>`, x2, y2 };
}
function poly(pts, extra, fill) {
  return `<polygon points="${pts.map(p => p.join(',')).join(' ')}" fill="${fill}" stroke="${fill}" stroke-width="${extra}" stroke-linejoin="round"/>`;
}
function weapon(kind, x, y, ang, sz, extra, fill) {
  // arma anclada en la mano (x,y), apuntando hacia "ang" (0 = abajo, 180 = arriba)
  const g = (inner) => `<g transform="translate(${x},${y}) rotate(${-ang})">${inner}</g>`;
  if (kind === 'espada') { // espada sobredimensionada genérica
    const L = sz, w = sz * 0.11;
    return g(poly([[-w * .9, -6], [w * .9, -6], [w * .9, 6], [-w * .9, 6]], extra, fill) +
      poly([[-w / 2, 0], [w / 2, 0], [w / 2, L * .9], [0, L], [-w / 2, L * .9]], extra, fill) +
      poly([[-8, -6], [8, -6], [8, -sz * .16], [-8, -sz * .16]], extra, fill));
  }
  if (kind === 'espadaCorta') {
    const L = sz, w = sz * .07;
    return g(poly([[-w * 1.6, -5], [w * 1.6, -5], [w * 1.6, 5], [-w * 1.6, 5]], extra, fill) +
      poly([[-w / 2, 0], [w / 2, 0], [w / 2, L * .92], [0, L], [-w / 2, L * .92]], extra, fill));
  }
  if (kind === 'hacha') {
    return g(poly([[-6, -sz * .2], [6, -sz * .2], [6, sz], [-6, sz]], extra, fill) +
      `<path d="M6 ${sz * .72} Q ${sz * .42} ${sz * .62} ${sz * .4} ${sz * .98} Q ${sz * .2} ${sz * .9} 6 ${sz * .95} Z" fill="${fill}" stroke="${fill}" stroke-width="${extra}"/>`);
  }
  if (kind === 'muleta') return g(poly([[-7, -10], [7, -10], [7, sz], [-7, sz]], extra, fill) + poly([[-30, -16], [30, -16], [30, -4], [-30, -4]], extra, fill));
  if (kind === 'botella') return g(poly([[-12, 10], [12, 10], [12, 58], [-12, 58]], extra, fill) + poly([[-5, -6], [5, -6], [5, 12], [-5, 12]], extra, fill));
  if (kind === 'lanza') return g(poly([[-4, -sz * .3], [4, -sz * .3], [4, sz], [-4, sz]], extra, fill) + poly([[-12, sz], [12, sz], [0, sz + 50]], extra, fill));
  return '';
}

/* p: {kind, h, t (tiempo local), pose...} → builder */
function figureBuilder(p, t) {
  const h = p.h || 500, k = p.kind;
  const breath = Math.sin(t * 2.2 + (p.seed || 0)) * h * 0.004;
  return (extra, fill) => {
    let s = '';
    const headR = h * (k === 'bebe' ? .32 : k === 'nino' ? .085 : .068);
    if (k === 'bebe') { // fardo envuelto
      s += `<ellipse cx="0" cy="${-h * .32}" rx="${h * .55 + extra / 2}" ry="${h * .32 + extra / 2}" fill="${fill}"/>`;
      s += `<circle cx="${-h * .42}" cy="${-h * .5}" r="${h * .2 + extra / 2}" fill="${fill}"/>`;
      return s;
    }
    const big = (k === 'mercenario' || k === 'cojo' || k === 'caballero') ? 1.25 : (k === 'mujer' ? .85 : 1);
    const sw = h * .13 * big, hipY = -h * .47, shY = -h * .8 + breath, headY = -h * .9 + breath;
    const legW = h * .075 * big, armW = h * .055 * big;
    const run = p.run ? Math.sin(t * 11) : 0;
    // piernas
    const lA = p.legL ?? (8 + run * 32), rA = p.legR ?? (-8 - run * 32);
    if (!p.lying) {
      s += limb(-sw * .35, hipY, -hipY - legW / 2, lA, legW, extra, fill).svg;
      if (k !== 'cojo' || p.dosPiernas) s += limb(sw * .35, hipY, -hipY - legW / 2, rA, legW, extra, fill).svg;
      else s += limb(sw * .35, hipY, h * .12, -6, legW, extra, fill).svg; // muñón
    }
    // capa / falda
    if (p.capa) s += poly([[-sw * 1.05, shY], [sw * 1.05, shY], [sw * 1.7 + run * 10, -h * .08], [-sw * 1.6 + run * 14, -h * .06]], extra, fill);
    if (k === 'mujer') s += poly([[-sw * .7, hipY - 10], [sw * .7, hipY - 10], [sw * 1.05, -h * .2], [-sw * 1.05, -h * .2]], extra, fill);
    // torso
    s += poly([[-sw, shY], [sw, shY], [sw * .62, hipY], [-sw * .62, hipY]], extra, fill);
    if (k === 'caballero') s += poly([[-sw * 1.35, shY - 8], [-sw * .5, shY - 20], [-sw * .5, shY + 40], [-sw * 1.35, shY + 30]], extra, fill) + poly([[sw * 1.35, shY - 8], [sw * .5, shY - 20], [sw * .5, shY + 40], [sw * 1.35, shY + 30]], extra, fill);
    // cabeza + pelo
    s += `<circle cx="0" cy="${headY}" r="${headR + extra / 2}" fill="${fill}"/>`;
    s += `<rect x="${-headR * .45 - extra / 2}" y="${headY}" width="${headR * .9 + extra}" height="${shY - headY + 4}" fill="${fill}"/>`;
    if (k === 'joven' || k === 'nino') for (let i = -2; i <= 2; i++) s += poly([[i * headR * .42 - headR * .3, headY - headR * .5], [i * headR * .42 + headR * .3, headY - headR * .5], [i * headR * .55 + i * 4, headY - headR * 1.55 + Math.abs(i) * headR * .3]], extra, fill);
    if (k === 'lider') s += poly([[-headR * 1.15, headY - headR * .3], [headR * 1.15, headY - headR * .3], [headR * 1.5, shY + h * .1], [-headR * 1.5, shY + h * .1]], extra, fill);
    if (k === 'mujer') s += poly([[headR * .5, headY - headR * .8], [headR * 1.1, headY - headR * .3], [headR * 2.1, headY + headR * 2.2], [headR * 1.2, headY + headR * 2.4]], extra, fill);
    if (k === 'mercenario' || k === 'cojo') s += poly([[-headR * .9, headY + headR * .3], [headR * .9, headY + headR * .3], [0, headY + headR * 1.7]], extra, fill);
    if (k === 'caballero' || k === 'soldado') s += poly([[-headR * 1.2, headY + headR * .2], [headR * 1.2, headY + headR * .2], [headR, headY - headR * 1.3], [-headR, headY - headR * 1.3]], extra, fill) +
      (k === 'caballero' ? poly([[-headR, headY - headR], [-headR * 2.2, headY - headR * 2.4], [-headR * .5, headY - headR * 1.2]], extra, fill) + poly([[headR, headY - headR], [headR * 2.2, headY - headR * 2.4], [headR * .5, headY - headR * 1.2]], extra, fill) : '');
    // brazos (ángulos: 0 = abajo, 90 = hacia +x, 180 = arriba)
    const aL = p.armL ?? (-14 - run * 30), aR = p.armR ?? (14 + run * 30);
    const armLen = h * .33;
    const L = limb(-sw * .95, shY + 10, armLen, aL, armW, extra, fill), R = limb(sw * .95, shY + 10, armLen, aR, armW, extra, fill);
    // arma a la espalda
    if (p.espaldaEspada) s = weapon('espada', sw * .3, shY + 30, 160, p.espaldaEspada, extra, fill) + s;
    s += L.svg + R.svg;
    if (p.armaR) s += weapon(p.armaR, R.x2, R.y2, p.armaRAng ?? aR, p.armaRSize || h * .8, extra, fill);
    if (p.armaL) s += weapon(p.armaL, L.x2, L.y2, p.armaLAng ?? aL, p.armaLSize || h * .8, extra, fill);
    if (p.fardo) s += `<ellipse cx="${(L.x2 + R.x2) / 2}" cy="${(L.y2 + R.y2) / 2 - 10}" rx="${h * .1 + extra / 2}" ry="${h * .06 + extra / 2}" fill="${fill}"/>`;
    return s;
  };
}
function silhouette(builder, color, opacity = 1, glowAmt = 1) {
  const c = col(color);
  return `<g opacity="${opacity}">
    <g filter="url(#blur14)" opacity="${.85 * glowAmt}">${builder(22, c)}</g>
    <g>${builder(7, c)}</g>
    <g>${builder(0, '#08070a')}</g>
  </g>`;
}

/* =====================================================================
   CAPAS
   ===================================================================== */
const L = {};
/* personaje */
L.fig = (o, t) => {
  if (t < (o.t ?? -1e9) || t > (o.out ?? 1e9) + .25) return '';
  const lt = t - (o.t ?? 0);
  let a = o.t != null ? easeOut(prog(t, o.t, .35)) : 1;
  if (o.out != null) a *= 1 - prog(t, o.out, .25);
  let x = o.x, y = o.y, rot = 0, sc = 1;
  if (o.t != null && o.entra) { x += (1 - easeOut(prog(t, o.t, .45))) * o.entra; }
  if (o.moverA) { const k = easeIO(prog(t, o.moverA.t, o.moverA.d)); x = lerp(x, o.moverA.x, k); }
  if (o.crece) { sc = lerp(1, o.crece.a, easeIO(prog(t, o.crece.t, o.crece.d))); }
  const pose = { ...o };
  if (o.golpe) { // golpe: brazo de arriba a abajo en golpe.t
    const k = easeOut(prog(t, o.golpe.t, .16)), up = prog(t, o.golpe.t - .6, .4);
    pose.armR = lerp(lerp(o.armR ?? 20, 165, up), 40, k); pose.armaRAng = pose.armR;
  }
  if (o.levanta) { const k = easeOut(prog(t, o.levanta, .5)); pose.armR = lerp(o.armR ?? 20, 170, k); pose.armaRAng = pose.armR; }
  if (o.cae) { const k = easeIO(prog(t, o.cae.t, .6)); rot = k * (o.cae.dir || 1) * 82; a *= 1 - .55 * k; }
  if (o.rodilla) { const k = easeOut(prog(t, o.rodilla, .35)); y += k * o.h * .18; rot = -k * 10; }
  const glowPulse = .75 + .25 * Math.sin(t * 3 + (o.seed || 0));
  const b = figureBuilder(pose, lt);
  const flip = o.flip ? -1 : 1;
  return `<g transform="translate(${x},${y}) rotate(${rot}) scale(${flip * sc},${sc})${o.lying ? ' rotate(90)' : ''}">${silhouette(b, o.color, a * (o.op ?? 1), glowPulse)}</g>`;
};
/* árbol con soga (sin cuerpo: solo la cuerda y una sombra) */
L.arbol = (o, t) => {
  const sway = Math.sin(t * 1.3) * 3;
  return `<g opacity=".95">
   <path d="M${o.x} ${o.y} C ${o.x - 20} ${o.y - 300}, ${o.x + 30} ${o.y - 520}, ${o.x - 10} ${o.y - 700}" stroke="#05060a" stroke-width="46" fill="none" stroke-linecap="round"/>
   <path d="M${o.x - 10} ${o.y - 640} Q ${o.x - 200} ${o.y - 720} ${o.x - 330} ${o.y - 690}" stroke="#05060a" stroke-width="24" fill="none" stroke-linecap="round"/>
   <path d="M${o.x} ${o.y - 520} Q ${o.x + 160} ${o.y - 600} ${o.x + 250} ${o.y - 700}" stroke="#05060a" stroke-width="18" fill="none" stroke-linecap="round"/>
   <line x1="${o.x - 260}" y1="${o.y - 700}" x2="${o.x - 260 + sway}" y2="${o.y - 430}" stroke="${col('azul')}" stroke-width="5" filter="url(#glowS)" opacity=".8"/>
   <ellipse cx="${o.x - 200}" cy="${o.y + 8}" rx="190" ry="22" fill="#000" opacity=".6"/>
  </g>`;
};
L.luna = (o, t) => `<g><circle cx="${o.x}" cy="${o.y}" r="${o.r * 2.2}" fill="${col(o.color || 'azul')}" opacity=".12" filter="url(#blur40)"/><circle cx="${o.x}" cy="${o.y}" r="${o.r}" fill="#dfe9ff" opacity=".92"/></g>`;
L.lanzas = (o, t) => { // horizonte de batalla
  let s = `<g opacity="${o.op ?? .9}">`;
  for (let i = 0; i < 26; i++) { const x = i * 44 + rnd(i) * 20, hh = 120 + rnd(i + 9) * 180, y = o.y; s += `<line x1="${x}" y1="${y}" x2="${x + (rnd(i + 3) - .5) * 60}" y2="${y - hh}" stroke="#040405" stroke-width="7"/><polygon points="${x + (rnd(i + 3) - .5) * 60 - 9},${y - hh} ${x + (rnd(i + 3) - .5) * 60 + 9},${y - hh} ${x + (rnd(i + 3) - .5) * 60},${y - hh - 34}" fill="#040405"/>`; }
  for (let i = 0; i < 9; i++) { const x = 60 + i * 120, y = o.y - 40 - rnd(i + 30) * 40; s += `<path d="M${x} ${y} l 0 -170" stroke="#040405" stroke-width="5"/><path d="M${x} ${y - 170} l 70 18 l -70 22 z" fill="${o.flag || '#2a0508'}"/>`; }
  return s + `<rect x="0" y="${o.y}" width="${W}" height="${H - o.y}" fill="#040405"/></g>`;
};
L.montes = (o, t) => `<polygon points="0,${o.y} 160,${o.y - 260} 330,${o.y - 120} 520,${o.y - 380} 700,${o.y - 150} 880,${o.y - 300} 1080,${o.y - 90} 1080,${H} 0,${H}" fill="#05070d" opacity=".95"/>`;
L.tienda = (o, t) => `<g opacity="${o.op ?? 1}"><polygon points="40,1640 540,420 1040,1640" fill="#120a05" stroke="${col('ambar')}" stroke-opacity=".25" stroke-width="4"/><polygon points="540,420 420,1640 660,1640" fill="#000" opacity=".35"/><circle cx="820" cy="1120" r="${60 + Math.sin(t * 9) * 6}" fill="${col('ambar')}" opacity=".18" filter="url(#blur40)"/></g>`;
L.suelo = (o, t) => {
  let s = `<rect x="0" y="${o.y}" width="${W}" height="${H - o.y}" fill="url(#floor)"/>`;
  for (let i = -6; i <= 6; i++) s += `<line x1="${540 + i * 40}" y1="${o.y}" x2="${540 + i * 230}" y2="${H}" stroke="${col(o.color || 'carmesi')}" stroke-opacity=".08" stroke-width="2"/>`;
  return s + `<line x1="0" y1="${o.y}" x2="${W}" y2="${o.y}" stroke="${col(o.color || 'carmesi')}" stroke-opacity=".25" stroke-width="2"/>`;
};
L.columnaLuz = (o, t) => `<rect x="${o.x - o.w / 2}" y="0" width="${o.w}" height="${H}" fill="${col(o.color)}" opacity="${.13 + .05 * Math.sin(t * 2)}" filter="url(#blur40)"/>`;

/* encabezado bilingüe */
function header(hd, t, t0, animate) {
  const k = animate ? prog(t, t0, .28) : 1;
  const sc = animate ? lerp(1.35, 1, back(k)) : 1, a = animate ? clamp(k * 1.6) : 1;
  const flash = animate ? (1 - prog(t, t0, .4)) : 0;
  const size = hd.es.length > 14 ? 104 : 124;
  return `<g transform="translate(540,440) scale(${sc})" opacity="${a}">
    <text y="-118" text-anchor="middle" font-family="NotoJP" font-size="40" fill="#fff" opacity=".9" filter="url(#glowS)" letter-spacing="4">${esc(hd.jp)}</text>
    <text y="0" text-anchor="middle" font-family="Bebas" font-size="${size}" fill="#fff" filter="url(#glow)" letter-spacing="2">${esc(hd.es)}</text>
    <text y="0" text-anchor="middle" font-family="Bebas" font-size="${size}" fill="#fff" opacity="${flash}" filter="url(#blur14)">${esc(hd.es)}</text>
  </g>`;
}
/* badge canónico */
function badge(txt, t, t0, color, y = 525, animate = true) {
  const k = animate ? easeOut(prog(t, t0 + .15, .3)) : 1;
  const w = txt.length * 19 + 70, c = col(color);
  return `<g transform="translate(540,${y + (1 - k) * -20})" opacity="${k}">
    <rect x="${-w / 2}" y="-32" width="${w}" height="64" rx="12" fill="#0b0c12" fill-opacity=".78" stroke="${c}" stroke-width="2.5" filter="url(#glowS)"/>
    <text y="12" text-anchor="middle" font-family="Bebas" font-size="38" fill="#fff" letter-spacing="2.5">${esc(txt)}</text></g>`;
}
L.badge = (o, t) => (t >= o.t ? badge(o.texto, t, o.t, o.color, o.y || 1110) : '');

/* contador gigante */
L.contador = (o, t) => {
  if (t < o.t || t > (o.out ?? 1e9)) return '';
  const k = prog(t, o.t, o.dur ?? .6), v = Math.round(lerp(o.de ?? 0, o.a, easeOut(k)));
  const pop = 1 + .18 * (1 - prog(t, o.t + (o.dur ?? .6), .25)) * (k >= 1 ? 1 : 0);
  const c = col(o.color);
  return `<g transform="translate(${o.x ?? 540},${o.y ?? 640}) scale(${pop * lerp(.6, 1, back(prog(t, o.t, .3)))})" opacity="${prog(t, o.t, .15)}">
    <text y="-150" text-anchor="middle" font-family="Bebas" font-size="44" fill="#fff" letter-spacing="5" opacity=".85">${esc(o.label)}</text>
    <text y="40" text-anchor="middle" font-family="Bebas" font-size="${o.size || 230}" fill="${c}" filter="url(#glow)">${v}${esc(o.sufijo || '')}</text></g>`;
};
/* sello inclinado */
L.sello = (o, t) => {
  if (t < o.t || t > (o.out ?? 1e9)) return '';
  const k = prog(t, o.t, .16), sc = lerp(2.4, 1, easeOut(k)), c = col(o.color);
  const fs = o.size || 96, w = o.texto.length * fs * .47 + 80;
  return `<g transform="translate(${o.x ?? 540},${o.y ?? 980}) rotate(${o.rot ?? -9}) scale(${sc})" opacity="${clamp(k * 2)}">
    <rect x="${-w / 2}" y="${-fs * .72}" width="${w}" height="${fs * 1.28}" rx="10" fill="#000" fill-opacity=".55" stroke="${c}" stroke-width="7" filter="url(#glowS)"/>
    <rect x="${-w / 2 + 12}" y="${-fs * .72 + 12}" width="${w - 24}" height="${fs * 1.28 - 24}" rx="6" fill="none" stroke="${c}" stroke-width="2.5"/>
    <text y="${fs * .32}" text-anchor="middle" font-family="Bebas" font-size="${fs}" fill="${c}" letter-spacing="3" filter="url(#glowS)">${esc(o.texto)}</text></g>`;
};
/* diagrama de flujo causa → efecto */
L.flujo = (o, t) => {
  if (t < o.items[0].t) return '';
  const n = o.items.length, fs = o.size || 46;
  const widths = o.items.map(it => it.texto.length * fs * .5 + 50), gap = 70;
  const total = widths.reduce((a, b) => a + b, 0) + gap * (n - 1);
  let x = 540 - total / 2, s = `<g transform="translate(0,${o.y || 640})">`;
  o.items.forEach((it, i) => {
    const w = widths[i], k = prog(t, it.t, .22);
    if (k > 0) {
      const c = col(it.color || o.color);
      s += `<g transform="translate(${x + w / 2},0) scale(${lerp(.5, 1, back(k))})" opacity="${clamp(k * 2)}">
        <rect x="${-w / 2}" y="-40" width="${w}" height="80" rx="40" fill="#0b0c12" fill-opacity=".85" stroke="${c}" stroke-width="3" filter="url(#glowS)"/>
        <text y="${fs * .34}" text-anchor="middle" font-family="Bebas" font-size="${fs}" fill="#fff" letter-spacing="2">${esc(it.texto)}</text></g>`;
      if (i > 0) { const ka = prog(t, it.t - .1, .2); s += `<g opacity="${ka}"><line x1="${x - gap + 10}" y1="0" x2="${x - gap + 10 + (gap - 24) * ka}" y2="0" stroke="#fff" stroke-width="4"/><polygon points="${x - 14},-10 ${x - 2},0 ${x - 14},10" fill="#fff"/></g>`; }
    }
    x += w + gap;
  });
  return s + '</g>';
};
/* barra de estado vertical (estilo referencia) */
L.barra = (o, t) => {
  if (t < o.t || t > (o.out ?? 1e9)) return '';
  const a = prog(t, o.t, .25), v = lerp(o.de, o.a, easeIO(prog(t, o.anim ?? o.t + .3, o.dur ?? 1)));
  const x = o.x ?? 110, y = o.y ?? 700, h = o.h ?? 420, c = col(o.color);
  return `<g opacity="${a}">
   <text x="${x}" y="${y - 24}" text-anchor="middle" font-family="Bebas" font-size="36" fill="#fff" letter-spacing="2">${esc(o.label)}</text>
   <rect x="${x - 22}" y="${y}" width="44" height="${h}" rx="22" fill="#0b0c12" fill-opacity=".8" stroke="${c}" stroke-opacity=".6" stroke-width="2"/>
   <rect x="${x - 14}" y="${y + 8 + (h - 16) * (1 - v)}" width="28" height="${(h - 16) * v}" rx="14" fill="${c}" filter="url(#glowS)"/>
   <text x="${x}" y="${y + h + 46}" text-anchor="middle" font-family="Bebas" font-size="40" fill="${c}">${Math.round(v * 100)}%</text></g>`;
};
/* línea de tiempo en píldora (edades) */
L.edades = (o, t) => {
  if (t < o.t) return '';
  const a = prog(t, o.t, .3), ages = o.edades, y = o.y ?? 640, x0 = 190, x1 = 890;
  let act = 0; o.marcas.forEach(([ti, idx]) => { if (t >= ti) act = idx; });
  const step = (x1 - x0) / (ages.length - 1);
  let s = `<g opacity="${a}"><rect x="${x0 - 50}" y="${y - 34}" width="${x1 - x0 + 100}" height="68" rx="34" fill="#0b0c12" fill-opacity=".75" stroke="#fff" stroke-opacity=".25"/>`;
  const fillK = (() => { let prevT = o.t, last = 0; o.marcas.forEach(([ti, idx]) => { if (t >= ti) { prevT = ti; last = idx; } }); return last; })();
  s += `<line x1="${x0}" y1="${y}" x2="${x0 + step * fillK}" y2="${y}" stroke="${col(o.color)}" stroke-width="6" filter="url(#glowS)"/>`;
  ages.forEach((ag, i) => {
    const on = i <= act, cur = i === act;
    s += `<circle cx="${x0 + step * i}" cy="${y}" r="${cur ? 24 : 15}" fill="${on ? col(o.color) : '#2a2a30'}" ${cur ? 'filter="url(#glow)"' : ''}/>
          <text x="${x0 + step * i}" y="${y + (cur ? 9 : 6)}" text-anchor="middle" font-family="Bebas" font-size="${cur ? 30 : 22}" fill="${on ? '#000' : '#888'}">${ag}</text>`;
  });
  return s + `<text x="${x0 - 50}" y="${y - 48}" font-family="Bebas" font-size="30" fill="#fff" opacity=".75" letter-spacing="3">EDAD DE GUTS</text></g>`;
};
/* lupa / zoom circular */
L.lupa = (o, t) => {
  if (t < o.t || t > (o.out ?? 1e9)) return '';
  const k = back(prog(t, o.t, .35)), r = o.r * k, id = 'cl' + Math.round(o.t * 100);
  let inner = '';
  if (o.contenido === 'monedas') for (let i = 0; i < 3; i++) { const cx = -70 + i * 70, cy = 20 - i * 18 + Math.sin(t * 3 + i) * 5; inner += `<circle cx="${cx}" cy="${cy}" r="62" fill="url(#silver)" stroke="#59606a" stroke-width="5"/><circle cx="${cx}" cy="${cy}" r="44" fill="none" stroke="#7c858f" stroke-width="3"/><path d="M${cx - 25} ${cy - 30} l 18 0" stroke="#fff" stroke-width="6" opacity="${.5 + .5 * Math.sin(t * 6 + i)}"/>`; }
  if (o.contenido === 'fardo') inner += `<circle r="${150 + Math.sin(t * 7) * 12}" fill="${col('azul')}" opacity=".18" filter="url(#blur14)"/><ellipse cx="10" cy="40" rx="140" ry="80" fill="#e9e3d6"/><circle cx="-90" cy="-10" r="55" fill="#e9e3d6"/><path d="M-60 40 q 60 -40 150 0" stroke="#bdb5a5" stroke-width="6" fill="none"/>`;
  if (o.contenido === 'espalda') { const hx = lerp(260, 70, easeIO(prog(t, o.t + .4, 1.2))); inner += `<path d="M-200 220 Q -170 -40 0 -60 Q 170 -40 200 220 Z" fill="#08070a" stroke="${col('carmesi')}" stroke-width="5"/><g transform="translate(${hx},${-hx * .3})" opacity=".85"><path d="M0 0 l 90 -30 l 10 30 l -90 40 z M0 0 l -30 -40 l 10 -6 l 30 36 M5 -8 l -20 -55 l 10 -4 l 20 52" fill="#3a0a0e" stroke="${col('carmesi')}" stroke-width="4"/></g>`; }
  if (o.contenido === 'gema') inner += `<circle r="${150 + Math.sin(t * 6.5) * 12}" fill="${col('carmesi')}" opacity=".25" filter="url(#blur14)"/><ellipse rx="92" ry="128" fill="#2a0408" stroke="${col('carmesi')}" stroke-width="8"/><ellipse rx="62" ry="92" fill="${col('carmesi')}" opacity=".6"/><ellipse cx="-26" cy="-40" rx="16" ry="34" fill="#fff" opacity=".6" transform="rotate(18 -26 -40)"/>`;
  const pulse = o.latido ? 1 + .04 * Math.max(0, Math.sin(t * 7.5)) : 1;
  return `<g transform="translate(${o.x},${o.y}) scale(${pulse})">
    <clipPath id="${id}"><circle r="${r}"/></clipPath>
    <circle r="${r + 8}" fill="#000" opacity=".6"/>
    <g clip-path="url(#${id})"><circle r="${r}" fill="#0b0c12"/><g transform="scale(${k * (o.r / 200)})">${inner}</g></g>
    <circle r="${r}" fill="none" stroke="#fff" stroke-width="9" filter="url(#glowS)"/>
    <line x1="${r * .72}" y1="${r * .72}" x2="${r * 1.25}" y2="${r * 1.25}" stroke="#fff" stroke-width="22" stroke-linecap="round"/></g>`;
};
/* pantalla dividida diagonal */
L.split = (o, t) => {
  if (t < o.t || t > (o.out ?? 1e9)) return '';
  const k = easeOut(prog(t, o.t, .4)), dx = 160;
  return `<g opacity="${k}">
    <polygon points="0,0 ${540 + dx},0 ${540 - dx},${H} 0,${H}" fill="${col(o.izq)}" opacity=".16"/>
    <polygon points="${540 + dx},0 ${W},0 ${W},${H} ${540 - dx},${H}" fill="${col(o.der)}" opacity=".16"/>
    <line x1="${540 + dx}" y1="${-H * (1 - k)}" x2="${540 - dx}" y2="${H * k}" stroke="#fff" stroke-width="7" filter="url(#glow)"/></g>`;
};
/* tajo */
L.tajo = (o, t) => {
  const k = prog(t, o.t, .12), f = 1 - prog(t, o.t + .12, .5);
  if (t < o.t || f <= 0) return '';
  return `<line x1="${o.x1}" y1="${o.y1}" x2="${lerp(o.x1, o.x2, k)}" y2="${lerp(o.y1, o.y2, k)}" stroke="#fff" stroke-width="${16 * f + 2}" stroke-linecap="round" filter="url(#glow)" opacity="${f}"/>`;
};
L.explosion = (o, t) => {
  if (t < o.t || t > o.t + 1.2) return '';
  const k = easeOut(prog(t, o.t, .5)), f = 1 - prog(t, o.t + .2, 1);
  let s = `<g opacity="${f}"><circle cx="${o.x}" cy="${o.y}" r="${60 + 360 * k}" fill="${col('ascua')}" opacity=".35" filter="url(#blur40)"/><circle cx="${o.x}" cy="${o.y}" r="${30 + 180 * k}" fill="#ffd9a0" opacity=".6" filter="url(#blur14)"/>`;
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, r1 = 60 + 260 * k, r2 = r1 + 80; s += `<line x1="${o.x + Math.cos(a) * r1}" y1="${o.y + Math.sin(a) * r1}" x2="${o.x + Math.cos(a) * r2}" y2="${o.y + Math.sin(a) * r2}" stroke="#ffd9a0" stroke-width="6"/>`; }
  return s + '</g>';
};
/* tarjeta de giro: frase tachada → frase revelada */
L.giro = (o, t) => {
  let s = '';
  if (t >= o.t1) { const k = back(prog(t, o.t1, .3)), st = easeOut(prog(t, o.tachar, .3));
    s += `<g transform="translate(540,880) scale(${lerp(.6, 1, k)})" opacity="${prog(t, o.t1, .15) * lerp(1, .45, st)}"><text text-anchor="middle" font-family="Bebas" font-size="104" fill="#fff">${esc(o.l1)}</text>
      <line x1="-400" y1="-30" x2="${-400 + 800 * st}" y2="-36" stroke="${col('carmesi')}" stroke-width="12" filter="url(#glowS)"/></g>`; }
  if (t >= o.t2) { const k = back(prog(t, o.t2, .3));
    s += `<g transform="translate(540,1060) scale(${lerp(1.6, 1, k)})" opacity="${prog(t, o.t2, .15)}"><text text-anchor="middle" font-family="Bebas" font-size="124" fill="${col('carmesi')}" filter="url(#glow)">${esc(o.l2)}</text></g>`; }
  return s;
};
/* casas (hogares) que se agrietan */
L.hogares = (o, t) => {
  let s = '';
  o.casas.forEach((c, i) => {
    const ti = c.t ?? -1e9; if (t < ti) return;
    const a = prog(t, ti, .25), cr = o.grieta != null ? easeOut(prog(t, o.grieta + i * .12, .35)) : 0;
    const gold = col('oro'), y = c.y, x = c.x, sp = cr * 26;
    const half = (side) => `<g transform="translate(${side * sp},${cr * 10}) rotate(${side * cr * 7},${x},${y})"><clipPath id="hc${i}${side}"><rect x="${side < 0 ? x - 80 : x}" y="${y - 80}" width="80" height="160"/></clipPath>
      <g clip-path="url(#hc${i}${side})"><polygon points="${x - 52},${y - 6} ${x},${y - 56} ${x + 52},${y - 6} ${x + 40},${y - 6} ${x + 40},${y + 44} ${x - 40},${y + 44} ${x - 40},${y - 6}" fill="#0b0c12" fill-opacity=".7" stroke="${cr > 0 ? col('carmesi') : gold}" stroke-width="5" stroke-linejoin="round" filter="url(#glowS)"/>
      <rect x="${x - 12}" y="${y + 12}" width="24" height="32" fill="${cr > 0 ? col('carmesi') : gold}" opacity=".8"/></g></g>`;
    s += `<g opacity="${a}" transform="translate(0,${Math.sin(t * 2 + i) * 6})">${half(-1)}${half(1)}${cr > 0 && cr < 1 ? `<path d="M${x} ${y - 56} l -8 30 l 12 18 l -10 30 l 8 22" stroke="#fff" stroke-width="4" fill="none" opacity="${1 - cr}"/>` : ''}</g>`;
  });
  return s;
};
/* corro de siluetas que se cierra */
L.corro = (o, t) => {
  if (t < o.t) return '';
  let s = '';
  for (let i = 0; i < o.n; i++) {
    const ti = o.t + i * .12, a = prog(t, ti, .3); if (a <= 0) continue;
    const ang = Math.PI * (1.05 + i / (o.n - 1) * .9);
    const r = lerp(560, 400, easeIO(prog(t, o.t + .5, 2.5)));
    const x = 540 + Math.cos(ang) * r, y = 1560 + Math.sin(ang) * r * .25 - 60, h = 300 + (i % 3) * 30;
    const b = figureBuilder({ kind: i % 2 ? 'soldado' : 'joven', h, armaR: 'espadaCorta', armR: 25, armaRSize: 150, seed: i }, t);
    s += `<g transform="translate(${x},${y}) scale(${x > 540 ? -1 : 1},1)">${silhouette(b, o.color, a * .9)}</g>`;
  }
  return s;
};
/* calavera e icono espada (para "blandir o morir") */
L.icono = (o, t) => {
  if (t < o.t) return '';
  const k = back(prog(t, o.t, .3)), c = col(o.color);
  let g = '';
  if (o.icono === 'espada') g = `<g transform="rotate(-35)"><rect x="-14" y="-230" width="28" height="330" rx="4" fill="#0b0c12" stroke="${c}" stroke-width="6"/><rect x="-70" y="96" width="140" height="22" rx="6" fill="${c}"/><rect x="-10" y="118" width="20" height="80" fill="${c}"/></g>`;
  if (o.icono === 'calavera') g = `<path d="M-110 -40 a110 110 0 1 1 220 0 v 60 h -40 v 50 h -140 v -50 h -40 z" fill="#0b0c12" stroke="${c}" stroke-width="7"/><circle cx="-45" cy="-20" r="30" fill="${c}"/><circle cx="45" cy="-20" r="30" fill="${c}"/><path d="M-50 70 v 30 M-17 70 v 30 M17 70 v 30 M50 70 v 30" stroke="${c}" stroke-width="6"/>`;
  if (o.icono === 'halcon') g = `<path d="M0 -40 C -60 -120 -220 -110 -300 -60 C -200 -60 -140 -30 -110 10 C -60 0 -30 30 0 80 C 30 30 60 0 110 10 C 140 -30 200 -60 300 -60 C 220 -110 60 -120 0 -40 Z" fill="none" stroke="${c}" stroke-width="5"/>`;
  if (o.icono === 'corona') {
    const cr = o.grieta != null && t >= o.grieta, sp = cr ? 26 * easeOut(prog(t, o.grieta, .25)) : 0;
    const half = side => `<g transform="translate(${side * sp},${-sp * .3}) rotate(${side * sp * .25})"><path d="M-130 70 L-150 -70 L-70 -10 L0 -110 L70 -10 L150 -70 L130 70 Z" fill="#0b0c12" stroke="${c}" stroke-width="7" stroke-linejoin="round" clip-path="url(#cc${side})"/></g>`;
    g = `<defs><clipPath id="cc-1"><rect x="-400" y="-300" width="400" height="600"/></clipPath><clipPath id="cc1"><rect x="0" y="-300" width="400" height="600"/></clipPath></defs>${half(-1)}${half(1)}
      <rect x="-130" y="70" width="260" height="30" rx="8" fill="${c}"/>${[-150, 0, 150].map((x, i) => `<circle cx="${x}" cy="${[-70, -110, -70][i]}" r="16" fill="${c}"/>`).join('')}
      ${cr ? `<path d="M0 -110 L-14 -40 L12 0 L-10 50 L4 100" stroke="#fff" stroke-width="6" fill="none" opacity="${1 - prog(t, o.grieta + 1.2, .6)}"/>` : ''}`;
  }
  if (o.icono === 'behelit') { // amuleto en forma de huevo (genérico, sin rostro)
    const pu = 1 + .06 * Math.max(0, Math.sin(t * 6.5));
    g = `<circle r="${150 * pu}" fill="${c}" opacity=".22" filter="url(#blur14)"/><ellipse rx="78" ry="108" fill="#2a0408" stroke="${c}" stroke-width="7"/><ellipse rx="52" ry="78" fill="${c}" opacity=".55"/><ellipse cx="-22" cy="-34" rx="14" ry="30" fill="#fff" opacity=".6" transform="rotate(18 -22 -34)"/><path d="M0 -108 L0 -150" stroke="${c}" stroke-width="6"/><circle cy="-158" r="12" fill="none" stroke="${c}" stroke-width="6"/>`;
  }
  if (o.icono === 'equis') g = `<path d="M-90 -90 L 90 90 M 90 -90 L -90 90" stroke="${c}" stroke-width="26" stroke-linecap="round"/>`;
  return `<g transform="translate(${o.x},${o.y}) scale(${(o.s || 1) * lerp(.4, 1, k)})" opacity="${clamp(prog(t, o.t, .2)) * (o.op ?? 1)}" filter="url(#glowS)">${g}</g>`;
};
/* regla de alturas (niño vs espada) */
L.regla = (o, t) => {
  if (t < o.t) return '';
  let s = `<g opacity="${prog(t, o.t, .3)}" font-family="Bebas" font-size="40" fill="#fff">`;
  o.items.forEach((it, i) => { const k = easeOut(prog(t, o.t + i * .35, .4)), y2 = lerp(it.y0, it.y1, k);
    s += `<line x1="${it.x}" y1="${it.y0}" x2="${it.x}" y2="${y2}" stroke="${col(it.color)}" stroke-width="5" filter="url(#glowS)"/><line x1="${it.x - 18}" y1="${it.y0}" x2="${it.x + 18}" y2="${it.y0}" stroke="${col(it.color)}" stroke-width="5"/><line x1="${it.x - 18}" y1="${y2}" x2="${it.x + 18}" y2="${y2}" stroke="${col(it.color)}" stroke-width="5"/>
      <text x="${it.x}" y="${y2 - 20}" text-anchor="middle" fill="${col(it.color)}" opacity="${k}">${esc(it.label)}</text>`; });
  return s + '</g>';
};
L.monedasLluvia = (o, t) => {
  if (t < o.t) return ''; let s = '';
  for (let i = 0; i < 10; i++) { const st = o.t + i * .25, k = (t - st) % 2.4; if (t < st) continue; const x = 200 + rnd(i) * 680, y = -60 + k * 700, r = 26;
    s += `<g opacity="${clamp(1.6 - k)}"><ellipse cx="${x}" cy="${y}" rx="${r * Math.abs(Math.cos(t * 4 + i))}" ry="${r}" fill="url(#silver)" stroke="#59606a" stroke-width="3"/></g>`; }
  return s;
};
L.memoria = (o, t) => { // destello rojo de recuerdo
  const f = Math.max(0, 1 - Math.abs(t - o.t) / .35);
  return f > 0 ? `<g opacity="${f}"><rect width="${W}" height="${H}" fill="#4a0008" opacity=".55"/>${L.tienda({ op: .8 }, t)}</g>` : '';
};
L.texto = (o, t) => (t < o.t || t > (o.out ?? 1e9)) ? '' : `<text x="${o.x ?? 540}" y="${o.y}" text-anchor="middle" font-family="Bebas" font-size="${o.size || 60}" fill="${col(o.color || 'blanco')}" opacity="${prog(t, o.t, .25) * (o.op ?? 1)}" letter-spacing="3" filter="url(#glowS)">${esc(o.texto)}</text>`;

/* partículas: ceniza / brasas deterministas */
function particles(t, color, n = 46) {
  let s = '';
  for (let i = 0; i < n; i++) {
    const sp = 30 + rnd(i) * 70, x = (rnd(i + 1) * W + Math.sin(t * .6 + i) * 30) % W;
    const y = H - ((t * sp + rnd(i + 2) * H) % (H + 100)), r = 1.5 + rnd(i + 3) * 3.5;
    s += `<circle cx="${x}" cy="${y}" r="${r}" fill="${col(color)}" opacity="${.25 + .5 * rnd(i + 4)}"/>`;
  }
  return s;
}

/* subtítulos dinámicos tipo karaoke (bloques de 2-5 palabras) */
function subtitles(t) {
  const words = EP.palabras, blocks = EP.bloques;
  let bi = -1;
  for (let i = 0; i < blocks.length; i++) {
    const b0 = words[blocks[i][0]].s, b1 = words[blocks[i][blocks[i].length - 1]].e;
    const next = i + 1 < blocks.length ? words[blocks[i + 1][0]].s : b1 + .5;
    if (t >= b0 - .05 && t < Math.min(next, b1 + .6)) { bi = i; break; }
  }
  if (bi < 0) return '';
  const blk = blocks[bi].map(i => words[i]);
  const ctx = (window.__mctx ||= document.createElement('canvas').getContext('2d'));
  const measure = f => { ctx.font = `700 ${f}px Poppins`; return blk.map(w => ctx.measureText(w.w).width); };
  let fs = 64, sp = 24, est = measure(fs), total = est.reduce((a, b) => a + b, 0) + sp * (blk.length - 1);
  const MAXW = 800; // dentro de zona segura (deja libre el 15% derecho)
  if (total > MAXW) { fs = Math.floor(fs * MAXW / total); sp = 22; est = measure(fs); total = est.reduce((a, b) => a + b, 0) + sp * (blk.length - 1); }
  const CX = 505;
  let x = CX - total / 2, s = `<g font-family="Poppins" font-weight="700" font-size="${fs}">`;
  const kw = EP.claves || [];
  blk.forEach((w, i) => {
    const spoken = t >= w.s, cur = t >= w.s && t < w.e + .08;
    const isK = kw.some(k => w.w.toLowerCase().replace(/[.,:…!?]/g, '').startsWith(k));
    const fill = spoken ? (isK ? col('carmesi') : '#fff') : '#bfbfbf';
    const sc = cur ? 1.07 : 1, cx = x + est[i] / 2;
    s += `<text x="${cx}" y="1335" text-anchor="middle" transform="translate(${cx},1315) scale(${sc}) translate(${-cx},-1315)" fill="${fill}" opacity="${spoken ? 1 : .55}" stroke="#000" stroke-width="10" paint-order="stroke" stroke-linejoin="round">${esc(w.w)}</text>`;
    x += est[i] + sp;
  });
  return s + '</g>';
}

/* zonas seguras (solo revisión: ?safe=1) */
const SAFE = `<g opacity=".35"><rect width="${W}" height="${H * .15}" fill="#00f"/><rect y="${H * .8}" width="${W}" height="${H * .2}" fill="#00f"/><rect x="${W * .85}" width="${W * .15}" height="${H}" fill="#f0f"/></g>`;

/* =====================================================================
   RENDER
   ===================================================================== */
/* =====================================================================
   PERSONAJES (imagen externa)  →  public/characters/<nombre>.png
   Cada personaje es un PNG con fondo transparente, pies apoyados en el borde
   inferior y centrado en horizontal (provisionales: 1080×1400). Cambiar el PNG
   no exige tocar código: el render lee el tamaño real de cada archivo.

   Etiqueta de nombre: el episodio define EP.nombres[img] = {nombre, rol, color, primera}.
   El color es FIJO por personaje en toda la serie; el rol aparece 3 s desde `primera`.
   etiqueta:false oculta la etiqueta; rol:false oculta solo el rol.

   capa 'pj': {
     img, x, y (línea de los pies), h (alto en pantalla), flip, z, op, color (aura, si no hay color fijo),
     t, out                 aparición / salida
     entrada: 'desliza' | 'pop' | 'fundido'   (por defecto 'pop'; 'desliza' si hay entra)
     entra: dx              desplazamiento inicial para 'desliza'
     flota: px              flotación vertical continua (0 = solo respiración)
     sombra: true|false     sombra de contacto bajo los pies (por defecto true)
     silueta: true          modo silueta negra + borde neón (secundarios / fantasmas)
     fantasma: t            transición a silueta translúcida en t (opFantasma)
     busto: 0..1            muestra solo la parte superior (plano cercano)
     crece: {a,t,d}         escala animada
     moverA: {t,d,x}  correr: true  golpe: {t,dx}  amenaza: t  cae: {t,dir}  rodilla: t
   }
   ===================================================================== */
const BACK = new Set(['suelo', 'columnaLuz', 'luna', 'montes', 'lanzas', 'arbol', 'tienda', 'split', 'corro', 'fig', 'monedasLluvia']);
const POOL = {};
function pjName(name) { return EP.pj[name] ? name : (EP.alias || {})[name] || name; }
function pjSrc(name) { return EP.charsBase + pjName(name) + '.png'; }
function getEl(key, make) {
  if (!POOL[key]) { POOL[key] = make(); document.getElementById('chars').appendChild(POOL[key]); }
  POOL[key].__used = true; return POOL[key];
}
function pjStyle(o, t, key) {
  const meta = EP.pj[pjName(o.img)]; if (!meta) return;
  if (t < (o.t ?? -1e9) || t > (o.out ?? 1e9) + .25) return;
  const N = (EP.nombres || {})[pjName(o.img)];
  const c = col((N && N.color) || o.color || 'carmesi'), dirX = o.flip ? -1 : 1;
  const tipoEntrada = o.entrada || (o.entra ? 'desliza' : 'pop');
  const kin = o.t != null ? prog(t, o.t, .45) : 1;
  let a = o.t != null ? easeOut(prog(t, o.t, tipoEntrada === 'fundido' ? .6 : .3)) : 1;
  if (o.out != null) a *= 1 - prog(t, o.out, .25);
  let x = o.x, y = o.y, rot = 0, sc = 1, filt = '';
  if (tipoEntrada === 'desliza' && o.entra) x += (1 - easeOut(kin)) * o.entra;
  if (tipoEntrada === 'pop' && o.t != null) sc *= lerp(.82, 1, back(kin));
  if (o.moverA) x = lerp(x, o.moverA.x, easeIO(prog(t, o.moverA.t, o.moverA.d)));
  if (o.crece) sc *= lerp(1, o.crece.a, easeIO(prog(t, o.crece.t, o.crece.d)));
  let lift = (o.flota ?? 0) * (.5 + .5 * Math.sin(t * 1.8 + (o.seed || 0)));
  if (o.correr) lift += Math.abs(Math.sin(t * 9)) * 18;
  if (o.golpe) { const g = o.golpe, k1 = easeIO(prog(t, g.t - .18, .18)), k2 = prog(t, g.t + .25, .5); x += dirX * (g.dx ?? 140) * (k1 - k1 * easeOut(k2)); rot += 6 * dirX * (k1 - k1 * k2); }
  if (o.amenaza) { const k = easeOut(prog(t, o.amenaza, .5)); sc *= 1 + .06 * k; x += dirX * 40 * k; }
  if (o.cae) { const k = easeIO(prog(t, o.cae.t, .7)); rot += k * (o.cae.dir || 1) * 70; a *= 1 - .6 * k; if (k > 0) filt += ` grayscale(${k}) brightness(${1 - .4 * k})`; }
  if (o.rodilla) { const k = easeOut(prog(t, o.rodilla, .35)); y += k * o.h * .12; rot += -dirX * k * 8; }
  const breath = 1 + .008 * Math.sin(t * 2.1 + (o.seed || 0));
  const fk = o.fantasma != null ? easeIO(prog(t, o.fantasma, .6)) : 0, sil = o.silueta ? 1 : fk;
  const glow = 10 + 6 * Math.sin(t * 3 + (o.seed || 0));
  filt = (sil > 0 ? `brightness(${1 - sil}) drop-shadow(0 0 3px ${c}) drop-shadow(0 0 3px ${c}) drop-shadow(0 0 ${glow + 8}px ${c})`
                  : `drop-shadow(0 0 4px ${c}) drop-shadow(0 0 ${glow + 10}px ${c}aa)`) + filt;
  const op = a * (o.op ?? 1) * lerp(1, o.opFantasma ?? .4, fk);
  const w = o.h * meta.w / meta.h, frac = o.busto || 1;
  const el = getEl(key, () => {
    const d = document.createElement('div'); d.className = 'pj';
    d.innerHTML = '<div class="sombra"></div><div class="cuerpo"><img></div><div class="tag"><b></b><i></i></div>'; return d;
  });
  const [sh, body, tag] = el.children, im = body.firstChild;
  const src = pjSrc(o.img); if (im.getAttribute('src') !== src) im.setAttribute('src', src);
  el.style.display = 'block'; el.style.zIndex = o.z || 1; el.style.opacity = op;
  // sombra de contacto: se encoge y aclara al flotar
  const shOn = (o.sombra ?? true) && frac === 1 && !o.cae;
  Object.assign(sh.style, { display: shOn ? 'block' : 'none', left: (x - w * .38) + 'px', top: (y - 22) + 'px', width: (w * .76) + 'px', height: '44px',
    transform: `scale(${1 - lift / 260})`, opacity: .75 - lift / 200 });
  Object.assign(body.style, { left: (x - w / 2) + 'px', top: (y - lift - o.h * frac) + 'px', width: w + 'px', height: (o.h * frac) + 'px', filter: filt,
    transform: `rotate(${rot}deg) scale(${dirX * sc},${sc * breath})`, transformOrigin: '50% 100%',
    webkitMaskImage: frac < 1 ? 'linear-gradient(to bottom, #000 70%, transparent 100%)' : 'none' });
  Object.assign(im.style, { width: w + 'px', height: o.h + 'px' });
  // etiqueta de nombre (banda y=1398…, dentro de las zonas seguras; no vuela con la caída)
  if (N && o.etiqueta !== false && op > .05) {
    const showRole = o.rol !== false && N.rol && N.primera != null && t >= N.primera && t < N.primera + 3;
    const [nb, rb] = [tag.children[0], tag.children[1]];
    if (nb.textContent !== N.nombre) nb.textContent = N.nombre;
    rb.style.display = showRole ? 'block' : 'none';
    if (showRole && rb.textContent !== N.rol) rb.textContent = N.rol;
    rb.style.color = c;
    const tw = tag.offsetWidth || 200, left = clamp(x - tw / 2, 36, 912 - tw);
    const k = showRole ? back(prog(t, N.primera, .3)) : 1;
    Object.assign(tag.style, { display: 'block', left: left + 'px', top: '1396px', borderColor: c, boxShadow: `0 0 18px ${c}88, inset 0 0 12px ${c}33`,
      opacity: Math.min(1, op * 1.4) * (o.cae ? clamp(1 - prog(t, o.cae.t, .5)) : 1), transform: `scale(${showRole ? lerp(.8, 1, k) : 1})` });
  } else tag.style.display = 'none';
}

window.loadEpisode = ep => {
  EP = ep;
  // precarga y decodificación de todas las ilustraciones
  window.__ready = Promise.all(Object.keys(EP.pj || {}).map(n => { const i = new Image(); i.src = EP.charsBase + n + '.png'; return i.decode().catch(() => null); }));
};
window.renderAt = function (t) {
  const sc = EP.escenas.find(s => t >= s.t0 && t < s.t1) || EP.escenas[EP.escenas.length - 1];
  const pal = PAL[sc.paleta] || PAL.carmesi;
  const lt = t - sc.t0;
  let zoom = 1 + .05 * easeIO(clamp(lt / (sc.t1 - sc.t0))), sx = 0, sy = 0;
  (EP.sacudidas || []).forEach(st => { const k = 1 - prog(t, st, .35); if (t >= st && k > 0) { sx += Math.sin(t * 90) * 16 * k; sy += Math.cos(t * 77) * 12 * k; } });
  const bgPulse = .5 + .08 * Math.sin(t * 1.7);
  let back = '', front = '';
  Object.values(POOL).forEach(e => { e.__used = false; });
  (sc.capas || []).forEach((c, i) => {
    const key = sc.t0 + ':' + i;
    if (c.tipo === 'pj') return pjStyle(c, t, key);
    const f = L[c.tipo]; if (!f) return;
    if (BACK.has(c.tipo)) back += f(c, t); else front += f(c, t);
  });
  Object.values(POOL).forEach(e => { if (!e.__used) e.style.display = 'none'; });
  const tr = sc.t0 > 0 ? 1 - prog(t, sc.t0, .22) : 0;
  const wipe = sc.t0 > 0 ? prog(t, sc.t0 - .05, .3) : 1;
  const flash = (EP.destellos || []).reduce((m, f) => Math.max(m, (t >= f.t ? 1 - prog(t, f.t, .3) : 0) * (f.i || .8)), 0);
  const silencio = EP.silencioVisual && t >= EP.silencioVisual[0] && t < EP.silencioVisual[1];
  const open = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${DEFS}`;
  document.getElementById('world').style.transform = `translate(${sx}px,${sy}px) scale(${zoom})`;
  document.getElementById('back').innerHTML = `${open}
   <rect width="${W}" height="${H}" fill="${pal.c2}"/>
   <circle cx="540" cy="900" r="1100" fill="${pal.c1}" opacity="${bgPulse}" filter="url(#blur40)"/>
   ${particles(t, sc.particulas || 'ascua', 40)}${back}</svg>`;
  document.getElementById('front').innerHTML = `${open}${front}</svg>`;
  document.getElementById('ui').innerHTML = `${open}
   <rect width="${W}" height="${H}" fill="url(#vig)"/>
   ${silencio ? `<rect width="${W}" height="${H}" fill="#000"/>` : ''}
   ${sc.header ? header(sc.header, t, sc.headerT ?? sc.t0, sc.t0 > 0 && !sc.sinAnimarHeader) : ''}
   ${sc.badge ? badge(sc.badge, t, sc.t0, sc.badgeColor || 'carmesi', 525, sc.t0 > 0 && !sc.sinAnimarHeader) : ''}
   ${subtitles(t)}
   <rect width="${W}" height="${H}" fill="#fff" opacity="${flash * .7}"/>
   <rect width="${W}" height="${H}" fill="#000" opacity="${tr * .85}"/>
   ${wipe < 1 ? `<polygon points="${-400 + wipe * 1900},0 ${-100 + wipe * 1900},0 ${-500 + wipe * 1900},${H} ${-800 + wipe * 1900},${H}" fill="#fff" opacity="${.18 * (1 - wipe)}" filter="url(#blur14)"/>` : ''}
   ${window.__SAFE ? SAFE : ''}</svg>`;
};
