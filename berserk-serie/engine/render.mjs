// Render del episodio: Playwright (Chromium) → PNG por fotograma → FFmpeg (H.264 1080x1920)
// Uso: node engine/render.mjs parte-01 [--desde 0] [--hasta 87.4] [--fps 30] [--escala 1] [--fotos 0,5.6,27.5] [--safe]
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(path.join(execSync('npm root -g').toString().trim(), 'playwright'))); }
const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const parte = args[0] || 'parte-01';
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : undefined; };
const dir = path.resolve(here, '..', parte);
const ep = (await import(pathToFileURL(path.join(dir, 'episodio.mjs')))).default;
ep.palabras = JSON.parse(fs.readFileSync(path.join(dir, 'palabras.json')));
ep.bloques = JSON.parse(fs.readFileSync(path.join(dir, 'bloques.json')));
// Personajes: todos los PNG de public/characters/ (tamaño leído de la cabecera PNG)
const charsDir = path.resolve(here, '..', 'public', 'characters');
ep.pj = {};
for (const f of fs.existsSync(charsDir) ? fs.readdirSync(charsDir) : []) {
  if (!f.toLowerCase().endsWith('.png')) continue;
  const b = fs.readFileSync(path.join(charsDir, f)).subarray(0, 24);
  ep.pj[f.slice(0, -4)] = { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
ep.charsBase = pathToFileURL(charsDir).href + '/';
const faltan = [...new Set(ep.escenas.flatMap(s => (s.capas || []).filter(c => c.tipo === 'pj').map(c => c.img)))]
  .filter(n => !ep.pj[n] && !ep.pj[(ep.alias || {})[n]]);
if (faltan.length) console.warn('⚠ Faltan PNG en public/characters/:', faltan.join(', '));
const fps = +(opt('fps') || ep.fps), desde = +(opt('desde') || 0), hasta = +(opt('hasta') || ep.duracion);
const escala = +(opt('escala') || 1);
const out = path.join(dir, 'render');
fs.mkdirSync(out, { recursive: true });

// ── mapa de SFX derivado del storyboard (cada gráfico = su sonido) ──
const sfx = [];
ep.escenas.forEach((sc, i) => {
  if (sc.t0 > 0) sfx.push([sc.t0 - .05, 'whoosh']);
  if (sc.header) sfx.push([(sc.headerT ?? sc.t0) + .02, 'hit']);
  (sc.capas || []).forEach(c => {
    if (c.tipo === 'sello') sfx.push([c.t, 'sello']);
    if (c.tipo === 'contador') { const n = Math.min(Math.abs(c.a - (c.de ?? 0)), 8); for (let k = 0; k < n; k++) sfx.push([c.t + k * (c.dur ?? .6) / n, 'tick']); sfx.push([c.t + (c.dur ?? .6), 'pop']); }
    if (c.tipo === 'flujo') c.items.forEach(it => sfx.push([it.t, 'pop']));
    if (c.tipo === 'tajo') sfx.push([c.t, 'clang']);
    if (c.tipo === 'explosion') sfx.push([c.t, 'boom']);
    if (c.tipo === 'lupa') { sfx.push([c.t, 'zoom']); if (c.latido) for (let k = 0; k < 3; k++) sfx.push([c.t + .3 + k * .85, 'latido']); }
    if (c.tipo === 'icono' || c.tipo === 'badge') sfx.push([c.t, 'pop']);
    if (c.tipo === 'barra') sfx.push([c.anim ?? c.t, 'barra']);
    if (c.tipo === 'monedasLluvia') for (let k = 0; k < 6; k++) sfx.push([c.t + k * .4, 'moneda']);
    if (c.tipo === 'memoria') sfx.push([c.t - .1, 'latido']);
    if (c.tipo === 'hogares' && c.grieta != null) sfx.push([c.grieta, 'grieta']);
    if (c.tipo === 'hogares') c.casas.forEach(h => h.t != null && sfx.push([h.t, 'pop']));
    if (c.tipo === 'giro') { sfx.push([c.tachar, 'tachar']); sfx.push([c.t2, 'hit']); }
  });
});
(ep.riser || []).forEach(r => sfx.push([r, 'riser']));
fs.writeFileSync(path.join(dir, 'audio', 'sfx.json'), JSON.stringify({ duracion: ep.duracion, corteMusica: ep.corteMusica, climax: ep.climaxMusica, cues: sfx.sort((a, b) => a[0] - b[0]) }, null, 0));

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: escala });
await page.goto(pathToFileURL(path.join(here, 'stage.html')).href);
await page.evaluate(([e, safe]) => { window.loadEpisode(e); window.__SAFE = safe; }, [ep, args.includes('--safe')]);
await page.evaluate(() => document.fonts.ready);
await page.evaluate(() => window.__ready);

const fotos = opt('fotos');
if (fotos) { // fotogramas sueltos para revisión
  for (const t of fotos.split(',').map(Number)) {
    await page.evaluate(t => window.renderAt(t), t);
    await page.screenshot({ path: path.join(out, `foto_${String(t).replace('.', '_')}.png`) });
  }
  await browser.close(); process.exit(0);
}
const W = 1080 * escala, H = 1920 * escala;
const mp4 = path.join(out, opt('salida') || `video_mudo.mp4`);
const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
  '-vf', `scale=${W}:${H}`, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
const n = Math.round((hasta - desde) * fps);
const t0 = Date.now();
for (let i = 0; i < n; i++) {
  const t = desde + i / fps;
  await page.evaluate(t => window.renderAt(t), t);
  const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (i % 150 === 0) console.log(`fotograma ${i}/${n} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await browser.close();
console.log('OK →', mp4);
