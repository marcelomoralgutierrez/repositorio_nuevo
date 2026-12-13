// Genera los PNG provisionales de public/characters/ (1080×1400, fondo transparente).
// Siluetas ORIGINALES de arquetipos (niño con espada enorme, madre con fardo, veterano
// cojo, soldado de maza, caballero de placas, líder de capa, comandante…): cuerpo con
// volumen, ropa, capas, armaduras y props, con un borde de luz tenue y pliegues internos.
// No reproducen ningún diseño existente: se reconocen por la etiqueta de nombre.
// Sustitúyelos por tus PNG con el mismo nombre (pies abajo, centrado, fondo transparente).
// Uso: node tools/generar_siluetas.mjs   (o: npm run siluetas)
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import nodePath from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(nodePath.join(execSync('npm root -g').toString().trim(), 'playwright'))); }

const here = nodePath.dirname(fileURLToPath(import.meta.url));
const out = nodePath.resolve(here, '..', 'public', 'characters');
fs.mkdirSync(out, { recursive: true });
const W = 1080, H0 = 1400, FEET = 1385;
const BASE = '#0d0c10', RIM = '#524c5e', DET = '#4d475b';
const deg = a => a * Math.PI / 180;
const r1 = n => Math.round(n * 10) / 10;

/* ───────── primitivas ───────── */
const pts = a => a.map(p => `${r1(p[0])},${r1(p[1])}`).join(' ');
const poly = a => `<polygon points="${pts(a)}"/>`;
const circ = (x, y, r) => `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r)}"/>`;
const ell = (x, y, rx, ry, rot = 0) => `<ellipse cx="${r1(x)}" cy="${r1(y)}" rx="${r1(rx)}" ry="${r1(ry)}" transform="rotate(${rot} ${r1(x)} ${r1(y)})"/>`;
const path = d => `<path d="${d}"/>`;
function seg(ax, ay, bx, by, w1, w2) { // miembro cónico con articulaciones redondas
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  return poly([[ax + nx * w1 / 2, ay + ny * w1 / 2], [bx + nx * w2 / 2, by + ny * w2 / 2], [bx - nx * w2 / 2, by - ny * w2 / 2], [ax - nx * w1 / 2, ay - ny * w1 / 2]]) + circ(ax, ay, w1 / 2) + circ(bx, by, w2 / 2);
}
function ik(sx, sy, hx, hy, l1, l2, bend = 1) { // codo por cinemática inversa
  let dx = hx - sx, dy = hy - sy, d = Math.min(Math.hypot(dx, dy), l1 + l2 - 1);
  const ux = dx / (Math.hypot(dx, dy) || 1), uy = dy / (Math.hypot(dx, dy) || 1);
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(l1 * l1 - a * a, 0));
  return [sx + ux * a - bend * uy * h, sy + uy * a + bend * ux * h, sx + ux * d, sy + uy * d];
}
const outl = sh => sh.replace(/<(\w+) /, '<$1 fill="none" ');
const line = (x1, y1, x2, y2, w = 5) => `<line x1="${r1(x1)}" y1="${r1(y1)}" x2="${r1(x2)}" y2="${r1(y2)}" stroke-width="${w}"/>`;
const curve = d => `<path d="${d}" fill="none"/>`;
const zig = (x0, x1, y, n, amp, dir = 1) => { const p = []; for (let i = 0; i <= n; i++) p.push([x0 + (x1 - x0) * i / n, y + (i % 2 ? amp * dir : 0)]); return p; };

/* arma recta: pomo → empuñadura → guarda → hoja. (hx,hy)=mano, (dx,dy)=dirección de la hoja */
function sword(hx, hy, dx, dy, len, w, o = {}) {
  const L = Math.hypot(dx, dy); dx /= L; dy /= L; const nx = -dy, ny = dx, grip = o.grip ?? 120, gw = o.guard ?? w * 2.4;
  const gx = hx + dx * (o.gOff ?? 30), gy = hy + dy * (o.gOff ?? 30), tx = gx + dx * len, ty = gy + dy * len;
  const s = [];
  s.push(seg(hx - dx * grip, hy - dy * grip, gx, gy, w * .34, w * .34));
  s.push(circ(hx - dx * grip, hy - dy * grip, w * .42));
  s.push(poly([[gx + nx * gw / 2, gy + ny * gw / 2], [gx - nx * gw / 2, gy - ny * gw / 2], [gx - nx * gw / 2 + dx * 22, gy - ny * gw / 2 + dy * 22], [gx + nx * gw / 2 + dx * 22, gy + ny * gw / 2 + dy * 22]]));
  s.push(poly([[gx + nx * w / 2, gy + ny * w / 2], [tx + nx * w * .34, ty + ny * w * .34], [tx + dx * w * .9, ty + dy * w * .9], [tx - nx * w * .34, ty - ny * w * .34], [gx - nx * w / 2, gy - ny * w / 2]]));
  const d = [line(gx + dx * 40, gy + dy * 40, tx - dx * 30, ty - dy * 30, 4)];
  return { s, d, tip: [tx, ty] };
}

/* humanoide base (mira a +x; el motor lo voltea con `flip`) */
function human(o) {
  const H = o.H, cx = o.cx ?? 540, F = FEET, T = o.T ?? 1;
  const headR = H * (o.head ?? .062), headCY = F - H + headR;
  const shY = F - H * (o.shY ?? .8), hipY = F - H * .47;
  const sh = H * (o.sh ?? .14), wa = H * (o.wa ?? .105), hp = H * (o.hp ?? .11);
  const s = [], d = [], J = { cx, F, H, headR, headCY, shY, hipY, sh, wa, hp };
  // piernas
  const lg = o.legs ?? [7, 3, -7, -3], legLen = F - 26 - hipY;
  const leg = (sx, a1, a2, stump) => {
    const kx = sx + Math.sin(deg(a1)) * legLen * .52, ky = hipY + Math.cos(deg(a1)) * legLen * .52;
    s.push(seg(sx, hipY, kx, ky, H * .1 * T, H * .076 * T));
    if (stump) { s.push(circ(kx, ky + 6, H * .05 * T)); d.push(curve(`M${kx - 28},${ky + 4} q28,34 56,0`)); return { kx, ky, ax: kx, ay: ky }; }
    const ax = kx + Math.sin(deg(a2)) * legLen * .48, ay = ky + Math.cos(deg(a2)) * legLen * .48, bw = H * .046 * T * (o.boot ?? 1);
    s.push(seg(kx, ky, ax, ay, H * .076 * T, H * .058 * T));
    s.push(poly([[ax - bw, ay - 40], [ax + bw * .85, ay - 40], [ax + bw * .95, ay + (F - ay) * .6], [ax + bw * 2.6 * (o.toe ?? 1), F - 12], [ax + bw * 2.4 * (o.toe ?? 1), F], [ax - bw * 1.1, F], [ax - bw * 1.1, ay + 20]]));
    d.push(line(ax - bw, ay - 6, ax + bw * .9, ay - 6, 6));
    return { kx, ky, ax, ay };
  };
  J.legL = leg(cx - hp * .55, lg[0], lg[1], false);
  J.legR = leg(cx + hp * .55, lg[2], lg[3], o.stumpR);
  // torso + cuello + cabeza
  const nw = headR * .42, mid = (shY + hipY) / 2 + (o.waistLow ?? 0);
  s.push(poly([[cx - sh, shY + 10], [cx - sh * .62, shY - 18], [cx - nw, shY - 26], [cx + nw, shY - 26], [cx + sh * .62, shY - 18], [cx + sh, shY + 10],
    [cx + wa * 1.08, shY + (mid - shY) * .8], [cx + wa, mid], [cx + hp, hipY + 12], [cx - hp, hipY + 12], [cx - wa, mid], [cx - wa * 1.08, shY + (mid - shY) * .8]]));
  s.push(poly([[cx - nw, headCY + headR * .5], [cx + nw, headCY + headR * .5], [cx + nw * 1.15, shY - 20], [cx - nw * 1.15, shY - 20]]));
  s.push(ell(cx, headCY, headR * .88, headR * 1.08));
  s.push(poly([[cx - headR * .7, headCY + headR * .3], [cx + headR * .7, headCY + headR * .3], [cx + headR * .35, headCY + headR * 1.2], [cx - headR * .35, headCY + headR * 1.2]]));
  // brazos (objetivo de mano por IK)
  const armL = o.armL ?? [cx - sh - 24, shY + H * .3], armR = o.armR ?? [cx + sh + 24, shY + H * .3];
  const aw = H * .058 * T, l1 = H * .165, l2 = H * .155;
  const arm = (sx, sy, tgt, bend) => {
    const [ex, ey, hx, hy] = ik(sx, sy, tgt[0], tgt[1], l1, l2, bend);
    s.push(seg(sx, sy, ex, ey, aw, aw * .84), seg(ex, ey, hx, hy, aw * .84, aw * .68), circ(hx, hy, H * .034 * T));
    return { ex, ey, hx, hy };
  };
  J.handL = arm(cx - sh * .86, shY + 8, armL, o.bendL ?? -1);
  J.handR = arm(cx + sh * .86, shY + 8, armR, o.bendR ?? 1);
  return { s, d, J };
}

/* ───────── personajes ───────── */
const SIL = {};

SIL.guts_nino = () => { // niño flaco con una espada que le arrastra
  const cx = 620, H = 770, pre = [], post = [], d = [];
  const base = human({ H, cx, head: .088, sh: .125, wa: .1, hp: .1, T: .9, armR: [cx + 105, FEET - H * .47 - 52], armL: [cx + 60, FEET - H * .47 + 8], legs: [9, 4, -10, -5], bendL: 1 });
  const J = base.J;
  const sw = sword(J.handR.hx, J.handR.hy, -.86, .5, 700, 78, { grip: 130, guard: 190 });
  pre.push(...sw.s);
  // pelo: mechones redondeados desordenados
  for (let i = 0; i < 6; i++) { const a = deg(200 + i * 28); post.push(circ(cx + Math.cos(a) * J.headR * .95, J.headCY + Math.sin(a) * J.headR * .95, J.headR * (.3 + (i % 2) * .09))); }
  post.push(poly([[cx + J.headR * .2, J.headCY - J.headR * 1.1], [cx + J.headR * 1.5, J.headCY - J.headR * 1.5], [cx + J.headR * .9, J.headCY - J.headR * .5]]));
  // túnica raída
  post.push(poly([[cx - J.sh * 1.05, J.shY + 4], [cx + J.sh * 1.05, J.shY + 4], [cx + J.hp * 1.35, J.hipY + 90], ...zig(cx + J.hp * 1.35, cx - J.hp * 1.35, J.hipY + 90, 8, 38).map(p => p), [cx - J.hp * 1.35, J.hipY + 90]]));
  // vendas en los antebrazos
  for (let k = 0; k < 4; k++) { d.push(line(J.handR.hx - 20, J.handR.hy - 20 - k * 16, J.handR.hx + 20, J.handR.hy - 8 - k * 16, 5)); }
  d.push(curve(`M${cx - J.sh},${J.shY + 40} L${cx + J.sh * .7},${J.hipY + 30}`), ...sw.d);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.guts_15 = () => { // joven mercenario solitario: capa corta con capucha, espada larga baja
  const H = 1010, cx = 450, pre = [], post = [], d = [];
  const hipY = FEET - H * .47, shY = FEET - H * .8;
  const base = human({ H, cx, sh: .135, wa: .1, hp: .108, T: .95, armR: [cx + 190, hipY + 70], armL: [cx - 150, hipY - 20], legs: [10, 4, -10, -5] });
  const J = base.J;
  const sw = sword(J.handR.hx, J.handR.hy, .62, .79, 560, 54, { grip: 105, guard: 150 });
  post.push(...sw.s);
  // pelo: púas hacia atrás
  for (let i = 0; i < 6; i++) post.push(poly([[cx - J.headR * .7 + i * J.headR * .3, J.headCY - J.headR * .9], [cx - J.headR * .2 + i * J.headR * .3, J.headCY - J.headR * 1.0], [cx - J.headR * 1.6 + i * J.headR * .25, J.headCY - J.headR * 1.9 + Math.abs(i - 2) * 16]]));
  // media capa con capucha (hombro izquierdo de pantalla)
  post.push(path(`M${cx - J.sh * 1.3},${shY - 14} Q${cx - J.sh * 1.9},${shY + 190} ${cx - J.sh * 1.5},${hipY + 190} L${cx - J.sh * .9},${hipY + 140} L${cx - J.sh * .45},${hipY + 205} L${cx - J.sh * .2},${hipY + 120} L${cx + J.sh * .3},${shY + 40} Z`));
  post.push(ell(cx - J.sh * .75, shY - 30, J.sh * .55, J.sh * .34, -12));
  // hombrera de cuero y correas
  post.push(path(`M${cx + J.sh * .35},${shY - 14} Q${cx + J.sh * 1.25},${shY - 36} ${cx + J.sh * 1.2},${shY + 52} L${cx + J.sh * .6},${shY + 30} Z`));
  d.push(line(cx - J.sh * .8, shY + 20, cx + J.sh * .6, hipY + 20, 6), line(cx + J.sh * .7, shY + 30, cx - J.sh * .4, hipY + 20, 5), line(cx - J.hp, hipY - 10, cx + J.hp, hipY - 10, 9),
    curve(`M${cx - J.sh * 1.2},${hipY + 60} q${J.sh * .3},60 ${J.sh * .55},-12`), ...sw.d);
  // brazaletes
  d.push(line(J.handL.hx - 22, J.handL.hy - 34, J.handL.hx + 22, J.handL.hy - 34, 8));
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.guts_adulto = () => { // espadachín curtido: abrigo largo, bufanda, espada a la espalda
  const H = 1100, cx = 540, pre = [], post = [], d = [];
  const base = human({ H, cx, sh: .165, wa: .12, hp: .115, T: 1.1, legs: [9, 5, -9, -5], armR: [cx + 215, FEET - H * .47 - 20], armL: [cx - 225, FEET - H * .47 - 10] });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // espada a la espalda (detrás del cuerpo)
  const bs = sword(cx + 210, shY - 270, -.42, .91, 640, 52, { grip: 150, guard: 150 });
  pre.push(...bs.s);
  // abrigo largo con faldones al viento
  post.push(path(`M${cx - J.sh * 1.15},${shY - 6} L${cx + J.sh * 1.15},${shY - 6} L${cx + J.sh * 1.45},${hipY + 120} L${cx + J.sh * 1.75},${FEET - 230} L${cx + J.sh * .9},${FEET - 300} L${cx + J.sh * .25},${FEET - 210} L${cx - J.sh * .05},${hipY + 80} L${cx - J.sh * .3},${FEET - 220} L${cx - J.sh * 1.0},${FEET - 330} L${cx - J.sh * 1.9},${FEET - 210} L${cx - J.sh * 1.4},${hipY + 100} Z`));
  // bufanda / cuello alto y pelo corto
  post.push(ell(cx, shY - 26, J.sh * .62, 34), poly([[cx - J.headR, J.headCY - J.headR * .5], [cx + J.headR * .9, J.headCY - J.headR * .8], [cx + J.headR * 1.2, J.headCY - J.headR * 1.6], [cx - J.headR * .3, J.headCY - J.headR * 1.3], [cx - J.headR * 1.3, J.headCY - J.headR * 1.0]]));
  post.push(poly([[cx - J.sh * .5, shY - 8], [cx - J.sh * 1.2, shY + 150], [cx - J.sh * .85, shY + 190], [cx - J.sh * .3, shY + 60]]));
  // hombreras y brazales
  post.push(ell(cx - J.sh * .98, shY + 4, J.sh * .42, 40, -10), ell(cx + J.sh * .98, shY + 4, J.sh * .42, 40, 10));
  d.push(outl(ell(cx - J.sh * .98, shY + 4, J.sh * .42, 40, -10)), outl(ell(cx + J.sh * .98, shY + 4, J.sh * .42, 40, 10)), line(cx - J.sh * .9, shY + 24, cx + J.sh * .7, hipY + 20, 6), line(cx, shY + 10, cx, FEET - 330, 5), line(cx - J.hp * 1.05, hipY, cx + J.hp * 1.05, hipY, 10), ...bs.d);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.shisu = () => { // madre adoptiva: pañuelo, chal, falda larga raída, fardo en brazos
  const H = 1040, cx = 540, post = [], d = [];
  const shY0 = FEET - H * .8, hip0 = FEET - H * .47;
  const base = human({ H, cx, head: .064, sh: .115, wa: .085, hp: .095, T: .78, legs: [3, 1, -3, -1], armL: [cx - 40, shY0 + 200], armR: [cx + 60, shY0 + 215], bendL: 1, bendR: -1 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // falda larga con dobladillo desigual
  post.push(poly([[cx - J.wa * 1.05, hipY - 40], [cx + J.wa * 1.05, hipY - 40], [cx + J.hp * 2.5, FEET - 30], ...zig(cx + J.hp * 2.5, cx - J.hp * 2.5, FEET - 30, 10, 26, -1), [cx - J.hp * 2.5, FEET - 30]]));
  // chal sobre hombros con flecos
  post.push(path(`M${cx - J.sh * 1.4},${shY} Q${cx},${shY - 60} ${cx + J.sh * 1.4},${shY} L${cx + J.sh * 1.5},${shY + 250} L${cx + J.sh * 1.0},${shY + 300} L${cx - J.sh * 1.0},${shY + 280} L${cx - J.sh * 1.55},${shY + 240} Z`));
  // pañuelo anudado + trenza
  post.push(path(`M${cx - J.headR * 1.1},${J.headCY + J.headR * .2} Q${cx - J.headR * 1.1},${J.headCY - J.headR * 1.5} ${cx + J.headR * .2},${J.headCY - J.headR * 1.3} Q${cx + J.headR * 1.1},${J.headCY - J.headR * .9} ${cx + J.headR * .9},${J.headCY + J.headR * .2} Z`));
  post.push(seg(cx - J.headR * .9, J.headCY + J.headR * .4, cx - J.headR * 1.5, shY + 110, 34, 20), poly([[cx + J.headR * .8, J.headCY - J.headR * .6], [cx + J.headR * 1.9, J.headCY - J.headR * 1.1], [cx + J.headR * 1.5, J.headCY - J.headR * .2]]));
  // fardo (bebé) en brazos
  post.push(ell(cx + 10, shY + 235, 120, 66, -10), circ(cx - 70, shY + 205, 42));
  d.push(outl(ell(cx + 10, shY + 235, 120, 66, -10)), outl(circ(cx - 70, shY + 205, 42)), curve(`M${cx - 80},${shY + 245} q70,-46 170,-4`), curve(`M${cx - J.hp * 1.6},${FEET - 260} q40,60 20,150`), curve(`M${cx + J.hp * 1.2},${FEET - 300} q-20,90 20,200`));
  return { pre: [], s: [...base.s, ...post], d: [...base.d, ...d] };
};

function gambinoBase(herido) {
  const H = 1180, cx = 540, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const o = { H, cx, head: .06, sh: .205, wa: .165, hp: .15, T: 1.3, legs: [8, 4, -8, -4], waistLow: 20, stumpR: herido };
  o.armL = herido ? [cx - 250, hip0 - 10] : [cx - 285, hip0 - 40];
  o.armR = herido ? [cx + 275, sh0 + 160] : [cx + 330, hip0 + 40];
  const base = human(o); const J = base.J, shY = J.shY, hipY = J.hipY;
  if (herido) { // muleta bajo el brazo derecho
    const ax = cx + J.sh * .95, ay = shY + 34, gx = cx + J.sh + 150, gy = FEET - 6;
    pre.push(seg(ax, ay, gx, gy, 34, 26), poly([[ax - 62, ay - 10], [ax + 62, ay - 26], [ax + 62, ay + 8], [ax - 62, ay + 26]]), poly([[gx - 22, gy - 16], [gx + 22, gy - 16], [gx + 30, gy + 4], [gx - 30, gy + 4]]));
    d.push(line(ax + 8, ay + 36, gx - 4, gy - 40, 5), line((ax + gx) / 2 - 30, (ay + gy) / 2, (ax + gx) / 2 + 30, (ay + gy) / 2 - 4, 8));
  } else { // espada pesada apoyada, punta abajo
    const sw = sword(J.handR.hx, J.handR.hy - 20, .1, 1, FEET - J.handR.hy - 70, 62, { grip: 120, guard: 190 });
    pre.push(...sw.s); d.push(...sw.d);
  }
  // cuello de piel (bultos), barba ancha, pelo corto
  for (let i = 0; i < 9; i++) { const t = i / 8, x = cx - J.sh * 1.05 + t * J.sh * 2.1, y = shY - 16 - Math.sin(t * Math.PI) * 30; post.push(circ(x, y + 12, 38 + Math.sin(t * Math.PI) * 14)); }
  post.push(path(`M${cx - J.headR * 1.15},${J.headCY + J.headR * .1} Q${cx - J.headR * 1.3},${J.headCY + J.headR * 2.1} ${cx},${J.headCY + J.headR * 2.4} Q${cx + J.headR * 1.3},${J.headCY + J.headR * 2.1} ${cx + J.headR * 1.15},${J.headCY + J.headR * .1} Z`));
  post.push(poly([[cx - J.headR * .95, J.headCY - J.headR * .5], [cx - J.headR * .5, J.headCY - J.headR * 1.25], [cx + J.headR * .6, J.headCY - J.headR * 1.2], [cx + J.headR * 1.0, J.headCY - J.headR * .45]]));
  // hombrera de cuero, faldón y funda en la cadera
  post.push(path(`M${cx - J.sh * 1.2},${shY - 4} Q${cx - J.sh * 1.4},${shY + 70} ${cx - J.sh * .9},${shY + 100} L${cx - J.sh * .45},${shY + 10} Z`));
  post.push(poly([[cx - J.hp * 1.5, hipY - 10], [cx + J.hp * 1.5, hipY - 10], [cx + J.hp * 1.65, hipY + 150], [cx + J.hp * .6, hipY + 118], [cx, hipY + 165], [cx - J.hp * .6, hipY + 118], [cx - J.hp * 1.65, hipY + 150]]));
  post.push(seg(cx - J.hp * 1.4, hipY + 10, cx - J.hp * 2.6, hipY + 190, 40, 30));
  d.push(line(cx - J.hp * 1.6, hipY - 4, cx + J.hp * 1.6, hipY - 4, 12), line(cx - J.sh, shY + 40, cx + J.sh * .8, hipY - 20, 6), curve(`M${cx - 60},${shY + 60} q60,40 120,0`));
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
}
SIL.gambino = () => gambinoBase(false);
SIL.gambino_herido = () => gambinoBase(true);

SIL.donovan = () => { // soldado corpulento: yelmo de ala ancha, hombrera de pinchos, maza al hombro
  const H = 1180, cx = 560, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .058, sh: .21, wa: .17, hp: .14, T: 1.3, legs: [9, 5, -9, -5], armR: [cx + 285, sh0 + 70], armL: [cx - 270, hip0 - 20] });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // maza: mango y cabeza de púas sobre el hombro derecho
  const hx = J.handR.hx, hy = J.handR.hy, tx = hx - 60, ty = hy - 290;
  pre.push(seg(hx + 20, hy + 120, tx, ty, 36, 30), circ(tx - 6, ty - 40, 66));
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; pre.push(poly([[tx - 6 + Math.cos(a - .2) * 60, ty - 40 + Math.sin(a - .2) * 60], [tx - 6 + Math.cos(a + .2) * 60, ty - 40 + Math.sin(a + .2) * 60], [tx - 6 + Math.cos(a) * 100, ty - 40 + Math.sin(a) * 100]])); }
  // yelmo: cúpula, ala ancha y protector nasal
  post.push(path(`M${cx - J.headR * 1.0},${J.headCY - J.headR * .1} Q${cx},${J.headCY - J.headR * 2.1} ${cx + J.headR * 1.0},${J.headCY - J.headR * .1} Z`));
  post.push(poly([[cx - J.headR * 2.1, J.headCY - J.headR * .05], [cx + J.headR * 2.1, J.headCY - J.headR * .05], [cx + J.headR * 1.7, J.headCY + J.headR * .28], [cx - J.headR * 1.7, J.headCY + J.headR * .28]]));
  post.push(poly([[cx - 12, J.headCY], [cx + 12, J.headCY], [cx + 16, J.headCY + J.headR * 1.1], [cx - 16, J.headCY + J.headR * 1.1]]));
  // hombrera de pinchos (derecha) + gorjal
  post.push(path(`M${cx + J.sh * .2},${shY - 20} Q${cx + J.sh * 1.5},${shY - 50} ${cx + J.sh * 1.35},${shY + 100} L${cx + J.sh * .3},${shY + 60} Z`));
  for (let i = 0; i < 3; i++) post.push(poly([[cx + J.sh * (.5 + i * .3) - 22, shY - 30 + i * 12], [cx + J.sh * (.5 + i * .3) + 22, shY - 34 + i * 12], [cx + J.sh * (.56 + i * .3), shY - 120 + i * 16]]));
  post.push(ell(cx - J.sh * .95, shY + 6, J.sh * .4, 42, -8));
  // faldilla de tiras de cuero
  for (let i = -3; i <= 3; i++) post.push(poly([[cx + i * J.hp * .42 - 26, hipY], [cx + i * J.hp * .42 + 26, hipY], [cx + i * J.hp * .46 + 22, hipY + 190 - Math.abs(i) * 14], [cx + i * J.hp * .46 - 22, hipY + 190 - Math.abs(i) * 14]]));
  d.push(outl(poly([[cx - J.headR * 2.1, J.headCY - J.headR * .05], [cx + J.headR * 2.1, J.headCY - J.headR * .05], [cx + J.headR * 1.7, J.headCY + J.headR * .28], [cx - J.headR * 1.7, J.headCY + J.headR * .28]])), outl(ell(cx - J.sh * .95, shY + 6, J.sh * .4, 42, -8)), line(cx - J.hp * 1.4, hipY - 6, cx + J.hp * 1.4, hipY - 6, 12), line(cx - J.sh * .9, shY + 30, cx + J.sh * .5, hipY - 20, 7), line(J.handL.hx - 26, J.handL.hy - 38, J.handL.hx + 26, J.handL.hy - 38, 10), curve(`M${cx - 80},${shY + 70} q80,50 160,0`));
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.bazuso = () => { // caballero de placas: yelmo cerrado con penacho, hombreras enormes, hacha a dos manos
  const H = 1140, cx = 470, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8, ax = cx + 215;
  const base = human({ H, cx, head: .06, sh: .235, wa: .17, hp: .15, T: 1.42, legs: [10, 6, -10, -6], boot: 1.2, armR: [ax, sh0 + 150], armL: [ax - 6, sh0 + 300], bendL: 1, bendR: 1 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // hacha de guerra vertical
  pre.push(seg(ax, FEET - 20, ax, shY - 270, 34, 30));
  pre.push(path(`M${ax + 10},${shY - 250} Q${ax + 190},${shY - 270} ${ax + 215},${shY - 70} Q${ax + 130},${shY - 120} ${ax + 10},${shY - 100} Z`));
  pre.push(poly([[ax - 18, shY - 290], [ax + 18, shY - 290], [ax, shY - 350]]));
  // yelmo cerrado + visera + penacho en abanico
  post.push(path(`M${cx - J.headR * 1.35},${J.headCY + J.headR * 1.2} L${cx - J.headR * 1.3},${J.headCY - J.headR * .7} Q${cx},${J.headCY - J.headR * 2.0} ${cx + J.headR * 1.3},${J.headCY - J.headR * .7} L${cx + J.headR * 1.35},${J.headCY + J.headR * 1.2} Z`));
  for (let i = -3; i <= 3; i++) post.push(path(`M${cx + i * 10},${J.headCY - J.headR * 1.7} Q${cx + i * 52},${J.headCY - J.headR * 3.3} ${cx + i * 74},${J.headCY - J.headR * 2.4 + Math.abs(i) * 22} L${cx + i * 22},${J.headCY - J.headR * 1.5} Z`));
  // hombreras redondas, peto, escarcelas y rodilleras
  post.push(ell(cx - J.sh * .98, shY + 12, J.sh * .5, J.sh * .46), ell(cx + J.sh * .98, shY + 12, J.sh * .5, J.sh * .46));
  post.push(poly([[cx - J.sh * .9, shY - 6], [cx + J.sh * .9, shY - 6], [cx + J.wa * 1.15, hipY - 20], [cx - J.wa * 1.15, hipY - 20]]));
  for (let i = 0; i < 4; i++) post.push(poly([[cx - J.hp * (1.5 - i * .1), hipY - 10 + i * 46], [cx + J.hp * (1.5 - i * .1), hipY - 10 + i * 46], [cx + J.hp * (1.55 - i * .1), hipY + 54 + i * 46], [cx - J.hp * (1.55 - i * .1), hipY + 54 + i * 46]]));
  post.push(circ(J.legL.kx, J.legL.ky, 58), circ(J.legR.kx, J.legR.ky, 58));
  for (let k = 0; k < 8; k++) post.push(poly([[cx - 20 + k * 6, J.headCY - J.headR * 1.75], [cx - 6 + k * 6, J.headCY - J.headR * 1.75], [cx - 6 + k * 6, J.headCY - J.headR * 1.4]]));
  d.push(outl(ell(cx - J.sh * .98, shY + 12, J.sh * .5, J.sh * .46)), outl(ell(cx + J.sh * .98, shY + 12, J.sh * .5, J.sh * .46)), outl(circ(J.legL.kx, J.legL.ky, 58)), outl(circ(J.legR.kx, J.legR.ky, 58)), line(cx - J.headR * 1.1, J.headCY + J.headR * .1, cx + J.headR * 1.1, J.headCY + J.headR * .1, 9), line(cx, J.headCY - J.headR * .8, cx, J.headCY + J.headR * 1.1, 5),
    line(cx - J.sh * .85, shY + 70, cx + J.sh * .85, shY + 70, 6), line(cx, shY - 4, cx, hipY - 20, 6), curve(`M${cx - J.sh * 1.3},${shY + 12} q${J.sh * .3},-${J.sh * .5} ${J.sh * .6},0`), curve(`M${cx + J.sh * .7},${shY + 12} q${J.sh * .3},-${J.sh * .5} ${J.sh * .6},0`));
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.griffith = () => { // líder carismático: esbelto, capa larga, hombrera angular, florete
  const H = 1160, cx = 560, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .06, sh: .125, wa: .085, hp: .1, T: .8, legs: [4, 2, -4, -2], armL: [cx - 170, hip0 + 5], armR: [cx + 150, hip0 + 40], bendL: 1 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // capa larga desde el hombro derecho, ondeando hacia atrás
  pre.push(path(`M${cx + J.sh * .5},${shY - 16} Q${cx - J.sh * 2.4},${shY + 60} ${cx - J.sh * 3.2},${FEET - 330} Q${cx - J.sh * 3.0},${FEET - 120} ${cx - J.sh * 2.5},${FEET - 40} Q${cx - J.sh * 1.7},${FEET - 90} ${cx - J.sh * 1.1},${FEET - 30} Q${cx - J.sh * .5},${FEET - 100} ${cx + J.sh * .1},${FEET - 60} L${cx + J.sh * 1.0},${shY + 60} Z`));
  // tabardo largo central + cuello alto + hombrera angular
  post.push(poly([[cx - J.wa * 1.1, hipY - 30], [cx + J.wa * 1.1, hipY - 30], [cx + J.hp * 1.5, FEET - 190], [cx, FEET - 150], [cx - J.hp * 1.5, FEET - 190]]));
  post.push(poly([[cx - J.sh * .5, shY - 40], [cx + J.sh * .5, shY - 40], [cx + J.sh * .35, shY + 20], [cx - J.sh * .35, shY + 20]]));
  post.push(poly([[cx - J.sh * 1.35, shY + 6], [cx - J.sh * .45, shY - 26], [cx - J.sh * .5, shY + 76], [cx - J.sh * 1.05, shY + 104]]));
  // pelo liso a media melena + diadema
  post.push(path(`M${cx - J.headR * 1.25},${J.headCY + J.headR * 1.25} Q${cx - J.headR * 1.55},${J.headCY - J.headR * 1.5} ${cx + J.headR * .2},${J.headCY - J.headR * 1.45} Q${cx + J.headR * 1.5},${J.headCY - J.headR * 1.0} ${cx + J.headR * 1.25},${J.headCY + J.headR * 1.05} L${cx + J.headR * .7},${J.headCY + J.headR * .1} L${cx + J.headR * .1},${J.headCY - J.headR * .6} L${cx - J.headR * .55},${J.headCY + J.headR * .1} L${cx - J.headR * .8},${J.headCY + J.headR * 1.45} Z`));
  // florete en la cadera izquierda, la mano descansa en la empuñadura
  const sw = sword(cx - J.hp * 1.2, hipY + 20, -.3, .95, 470, 20, { grip: 70, guard: 130, gOff: 22 });
  post.push(...sw.s, path(`M${cx - J.hp * 1.2 - 55},${hipY + 36} q55,60 110,0`));
  d.push(line(cx - J.sh * .9, shY + 14, cx + J.sh * .5, hipY - 20, 5), line(cx, hipY, cx, FEET - 180, 4), circ(cx + J.sh * .3, shY + 4, 14).replace('<circle', '<circle fill="none" stroke-width="5"'), ...sw.d);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.casca = () => { // comandante: coraza ceñida, capa corta, falda de combate, botas altas, sable a la cadera
  const H = 1080, cx = 540, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .064, sh: .122, wa: .085, hp: .108, T: .82, legs: [5, 2, -5, -2], armL: [cx - 130, hip0 - 10], armR: [cx + 150, hip0 + 50], bendL: 1 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // vaina del sable (detrás) y capa corta
  pre.push(seg(cx - J.hp * 1.0, hipY, cx - J.hp * 2.9, hipY + 330, 36, 22), poly([[cx - J.hp * 2.9 - 26, hipY + 322], [cx - J.hp * 2.9 + 26, hipY + 322], [cx - J.hp * 2.95, hipY + 400]]));
  pre.push(path(`M${cx + J.sh * .4},${shY - 14} Q${cx + J.sh * 1.9},${shY + 40} ${cx + J.sh * 1.5},${hipY + 90} L${cx + J.sh * .9},${hipY + 40} L${cx + J.sh * .3},${hipY + 110} Z`));
  // coraza (pecho + cintura) y falda de combate
  post.push(poly([[cx - J.sh * .95, shY - 4], [cx + J.sh * .95, shY - 4], [cx + J.wa * 1.18, shY + 130], [cx + J.wa * .9, hipY - 20], [cx - J.wa * .9, hipY - 20], [cx - J.wa * 1.18, shY + 130]]));
  post.push(poly([[cx - J.wa * 1.0, hipY - 30], [cx + J.wa * 1.0, hipY - 30], [cx + J.hp * 1.85, hipY + 150], ...zig(cx + J.hp * 1.85, cx - J.hp * 1.85, hipY + 150, 8, 30, 1), [cx - J.hp * 1.85, hipY + 150]]));
  post.push(ell(cx - J.sh * .98, shY + 2, J.sh * .38, 34, -8), ell(cx + J.sh * .98, shY + 2, J.sh * .38, 34, 8));
  // botas altas con vuelta
  post.push(poly([[J.legL.kx - 60, J.legL.ky - 34], [J.legL.kx + 60, J.legL.ky - 34], [J.legL.kx + 66, J.legL.ky + 56], [J.legL.kx - 66, J.legL.ky + 56]]), poly([[J.legR.kx - 60, J.legR.ky - 34], [J.legR.kx + 60, J.legR.ky - 34], [J.legR.kx + 66, J.legR.ky + 56], [J.legR.kx - 66, J.legR.ky + 56]]));
  // pelo corto con mechón lateral y trenza fina
  post.push(path(`M${cx - J.headR * 1.1},${J.headCY + J.headR * .55} Q${cx - J.headR * 1.4},${J.headCY - J.headR * 1.4} ${cx + J.headR * .1},${J.headCY - J.headR * 1.35} Q${cx + J.headR * 1.5},${J.headCY - J.headR * 1.1} ${cx + J.headR * 1.2},${J.headCY + J.headR * .2} L${cx + J.headR * .55},${J.headCY - J.headR * .25} L${cx - J.headR * .3},${J.headCY - J.headR * .55} L${cx - J.headR * .75},${J.headCY + J.headR * .1} Z`));
  post.push(seg(cx - J.headR * 1.0, J.headCY + J.headR * .3, cx - J.headR * 1.45, J.headCY + J.headR * 2.8, 20, 12));
  d.push(curve(`M${cx - J.sh * .7},${shY + 56} q${J.sh * .7},${J.sh * .5} ${J.sh * 1.4},0`), line(cx, shY + 10, cx, hipY - 24, 5), line(cx - J.wa, hipY - 18, cx + J.wa, hipY - 18, 10),
    line(J.handR.hx - 22, J.handR.hy - 32, J.handR.hx + 22, J.handR.hy - 32, 8), line(J.legL.kx - 62, J.legL.ky + 22, J.legL.kx + 62, J.legL.ky + 22, 6), line(J.legR.kx - 62, J.legR.ky + 22, J.legR.kx + 62, J.legR.ky + 22, 6));
  const sw = sword(cx - J.hp * 1.0, hipY - 6, -.0, 1, 0, 14, { grip: 70, guard: 120, gOff: 10 });
  post.push(...sw.s);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};


SIL.judeau = () => { // lanzador de cuchillos: delgado, pañuelo en la cabeza, bandolera de dagas
  const H = 1090, cx = 520, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .06, sh: .125, wa: .09, hp: .1, T: .8, legs: [8, 3, -9, -4], armR: [cx + 130, sh0 - 120], armL: [cx - 150, hip0 + 40], bendR: 1, bendL: -1 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // dagas: la mano derecha lanza, tres en la bandolera
  const kn = sword(J.handR.hx, J.handR.hy, .2, -1, 130, 22, { grip: 40, guard: 54, gOff: 8 }); post.push(...kn.s);
  post.push(poly([[cx - J.sh * .9, shY - 6], [cx - J.sh * .55, shY - 12], [cx + J.sh * .9, hipY + 14], [cx + J.sh * .55, hipY + 28]]));
  for (let i = 0; i < 4; i++) { const t = (i + .5) / 4, x = cx - J.sh * .72 + t * J.sh * 1.5, y = shY + 6 + t * (hipY - shY) * .95; post.push(poly([[x - 11, y - 8], [x + 11, y - 8], [x + 8, y + 52], [x - 8, y + 52]])); }
  // pañuelo con cola, pelo corto, cuello abierto, faldón corto
  post.push(path(`M${cx - J.headR * .98},${J.headCY - J.headR * .1} Q${cx},${J.headCY - J.headR * 1.9} ${cx + J.headR * .98},${J.headCY - J.headR * .1} Z`), poly([[cx - J.headR * .9, J.headCY - J.headR * .5], [cx - J.headR * 2.4, J.headCY - J.headR * .1], [cx - J.headR * 2.1, J.headCY + J.headR * .5], [cx - J.headR * .8, J.headCY + J.headR * .1]]));
  post.push(poly([[cx - J.wa * 1.05, hipY - 20], [cx + J.wa * 1.05, hipY - 20], [cx + J.hp * 1.5, hipY + 120], [cx - J.hp * 1.5, hipY + 120]]));
  d.push(line(cx - J.hp * 1.1, hipY - 6, cx + J.hp * 1.1, hipY - 6, 9), curve(`M${cx - 30},${shY - 8} q30,50 60,0`), line(J.handL.hx - 20, J.handL.hy - 32, J.handL.hx + 20, J.handL.hy - 32, 7), ...kn.d);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.pippin = () => { // gigante corpulento: barriga redonda, escudo circular y martillo corto
  const H = 1150, cx = 540, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .06, sh: .22, wa: .2, hp: .16, T: 1.45, legs: [10, 5, -10, -5], armL: [cx - 300, hip0 - 40], armR: [cx + 290, hip0 - 10], boot: 1.3 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // escudo redondo en el brazo izquierdo y martillo en el derecho
  post.push(circ(J.handL.hx - 20, J.handL.hy - 40, 170));
  post.push(seg(J.handR.hx + 10, J.handR.hy + 90, J.handR.hx + 70, J.handR.hy - 250, 38, 32), poly([[J.handR.hx + 70 - 90, J.handR.hy - 330], [J.handR.hx + 70 + 80, J.handR.hy - 350], [J.handR.hx + 70 + 70, J.handR.hy - 210], [J.handR.hx + 70 - 90, J.handR.hy - 200]]));
  // barriga + peto de cuero + cuello ancho + cabeza rapada con barba corta
  post.push(ell(cx, hipY - 90, J.wa * 1.45, 200), poly([[cx - J.sh * .9, shY - 8], [cx + J.sh * .9, shY - 8], [cx + J.sh * .7, shY + 160], [cx - J.sh * .7, shY + 160]]));
  post.push(path(`M${cx - J.headR * 1.0},${J.headCY + J.headR * .35} Q${cx},${J.headCY + J.headR * 1.9} ${cx + J.headR * 1.0},${J.headCY + J.headR * .35} Z`), ell(cx, J.headCY - J.headR * .1, J.headR * 1.0, J.headR * 1.15));
  d.push(outl(circ(J.handL.hx - 20, J.handL.hy - 40, 170)), outl(circ(J.handL.hx - 20, J.handL.hy - 40, 118)), circ(J.handL.hx - 20, J.handL.hy - 40, 28).replace('<circle', '<circle fill="none"'), outl(ell(cx, hipY - 90, J.wa * 1.45, 200)), line(cx - J.hp * 1.5, hipY - 6, cx + J.hp * 1.5, hipY - 6, 12), line(cx - J.sh * .7, shY + 60, cx + J.sh * .7, shY + 60, 6));
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.corkus = () => { // joven fanfarrón y bajito: gorra, bufanda, rodela y sable curvo en alto
  const H = 900, cx = 500, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .08, sh: .14, wa: .11, hp: .115, T: 1.0, legs: [12, 6, -12, -6], armR: [cx + 190, sh0 - 120], armL: [cx - 150, hip0 - 60], bendR: 1 });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  const sb = sword(J.handR.hx, J.handR.hy, .35, -1, 330, 40, { grip: 70, guard: 100 }); post.push(...sb.s);
  post.push(circ(J.handL.hx - 14, J.handL.hy - 18, 92), path(`M${cx - J.headR * 1.15},${J.headCY - J.headR * .1} Q${cx},${J.headCY - J.headR * 2.1} ${cx + J.headR * 1.15},${J.headCY - J.headR * .1} L${cx + J.headR * 2.3},${J.headCY - J.headR * .02} L${cx + J.headR * 1.1},${J.headCY + J.headR * .25} Z`));
  post.push(ell(cx, shY - 14, J.sh * .66, 30), poly([[cx - J.sh * .3, shY], [cx - J.sh * .9, shY + 170], [cx - J.sh * .5, shY + 190], [cx - J.sh * .1, shY + 40]]));
  post.push(poly([[cx - J.wa * 1.1, hipY - 14], [cx + J.wa * 1.1, hipY - 14], [cx + J.hp * 1.65, hipY + 110], [cx - J.hp * 1.65, hipY + 110]]));
  d.push(outl(circ(J.handL.hx - 14, J.handL.hy - 18, 92)), outl(circ(J.handL.hx - 14, J.handL.hy - 18, 44)), line(cx - J.hp * 1.2, hipY - 4, cx + J.hp * 1.2, hipY - 4, 9), ...sb.d);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

SIL.zodd = () => { // inmortal colosal (arquetipo original): capucha con rendija, mantón de púas, hoja gigantesca
  const H = 1180, cx = 560, pre = [], post = [], d = [];
  const hip0 = FEET - H * .47, sh0 = FEET - H * .8;
  const base = human({ H, cx, head: .056, sh: .24, wa: .19, hp: .15, T: 1.6, shY: .79, legs: [11, 7, -11, -7], boot: 1.3, armR: [cx + 300, hip0 + 40], armL: [cx - 290, hip0 - 70] });
  const J = base.J, shY = J.shY, hipY = J.hipY;
  // hoja ancha apoyada hacia delante
  const sw = sword(J.handR.hx, J.handR.hy - 10, .22, 1, 470, 104, { grip: 130, guard: 230 }); pre.push(...sw.s);
  // capa raída por la espalda y mantón con púas
  pre.push(path(`M${cx - J.sh * 1.0},${shY - 20} Q${cx - J.sh * 1.9},${shY + 220} ${cx - J.sh * 1.7},${FEET - 120} L${cx - J.sh * 1.3},${FEET - 60} L${cx - J.sh * 1.05},${FEET - 150} L${cx - J.sh * .7},${FEET - 40} L${cx - J.sh * .4},${FEET - 180} L${cx},${hipY} Z`));
  post.push(path(`M${cx - J.sh * 1.35},${shY + 40} Q${cx - J.sh * 1.0},${shY - 70} ${cx},${shY - 54} Q${cx + J.sh * 1.0},${shY - 70} ${cx + J.sh * 1.35},${shY + 40} L${cx + J.sh * .9},${shY + 110} L${cx - J.sh * .9},${shY + 110} Z`));
  for (let i = -4; i <= 4; i++) { const x = cx + i * J.sh * .3, y = shY - 52 + Math.abs(i) * 18; post.push(poly([[x - 26, y + 10], [x + 26, y + 10], [x + i * 8, y - 105 + Math.abs(i) * 16]])); }
  // capucha cerrada con rendija de ojos y colmillos de tela
  post.push(path(`M${cx - J.headR * 1.6},${J.headCY + J.headR * 1.8} Q${cx - J.headR * 1.9},${J.headCY - J.headR * 1.7} ${cx},${J.headCY - J.headR * 2.5} Q${cx + J.headR * 1.9},${J.headCY - J.headR * 1.7} ${cx + J.headR * 1.6},${J.headCY + J.headR * 1.8} L${cx},${J.headCY + J.headR * 1.3} Z`));
  // peto de placas y faldón pesado
  post.push(poly([[cx - J.sh * .85, shY + 40], [cx + J.sh * .85, shY + 40], [cx + J.wa * 1.1, hipY - 10], [cx - J.wa * 1.1, hipY - 10]]));
  post.push(poly([[cx - J.hp * 1.5, hipY - 10], [cx + J.hp * 1.5, hipY - 10], [cx + J.hp * 1.9, hipY + 210], [cx - J.hp * 1.9, hipY + 210]]));
  d.push(line(cx - J.headR * .95, J.headCY - J.headR * .1, cx + J.headR * .95, J.headCY - J.headR * .1, 10), line(cx, shY + 50, cx, hipY - 10, 7), line(cx - J.sh * .8, shY + 120, cx + J.sh * .8, shY + 120, 7), line(cx - J.hp * 1.6, hipY + 30, cx + J.hp * 1.6, hipY + 30, 10), ...sw.d);
  return { pre, s: [...base.s, ...post], d: [...base.d, ...d] };
};

/* ───────── render ───────── */
const svgFor = c => {
  const all = [...c.pre, ...c.s].join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H0}" viewBox="0 0 ${W} ${H0}">
   <g fill="${RIM}" stroke="${RIM}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round">${all}</g>
   <g fill="${BASE}">${all}</g>
   <g stroke="${DET}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round">${c.d.join('')}</g></svg>`;
};

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H0 } });
await page.setContent(`<html><body style="margin:0;background:transparent"><div id="s"></div></body></html>`);
for (const [name, build] of Object.entries(SIL)) {
  const c = build();
  await page.evaluate(svg => { document.getElementById('s').innerHTML = svg; }, svgFor(c));
  await page.screenshot({ path: path_(name), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H0 } });
  console.log('✓', name + '.png');
}
await browser.close();
function path_(n) { return `${out}/${n}.png`; }
