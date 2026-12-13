// Genera los PNG provisionales de public/characters/ (1080×1400, fondo transparente).
// Siluetas genéricas: pies en el borde inferior, centradas. Sustitúyelos por tus PNG
// con el mismo nombre y encuadre (personaje de pie, pies abajo, fondo transparente).
// Uso: node tools/generar_siluetas.mjs
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(path.join(execSync('npm root -g').toString().trim(), 'playwright'))); }

const here = path.dirname(fileURLToPath(import.meta.url));
const out = path.resolve(here, '..', 'public', 'characters');
fs.mkdirSync(out, { recursive: true });
const W = 1080, H = 1400, PIES = 1385;

// pose de cada marcador (formas del motor: joven, nino, mujer, mercenario, cojo, caballero, lider, soldado)
const SILUETAS = {
  guts_nino:     { kind: 'nino', h: 1000, armR: 25, armaR: 'espada', armaRAng: 165, armaRSize: 820, x: 450 },
  guts_15:       { kind: 'joven', h: 1000, espaldaEspada: 600, armR: 18 },
  guts_adulto:   { kind: 'joven', h: 1030, espaldaEspada: 620, capa: true, armR: 20 },
  shisu:         { kind: 'mujer', h: 1230, armL: 55, armR: -55, fardo: true },
  gambino:       { kind: 'mercenario', h: 1220, armR: 12, armaR: 'espadaCorta', armaRAng: 8, armaRSize: 430 },
  gambino_herido:{ kind: 'cojo', h: 1220, armR: 8, armaR: 'muleta', armaRAng: 6, armaRSize: 590, armL: -20 },
  donovan:       { kind: 'mercenario', h: 1200, armR: 8, armaR: 'hacha', armaRAng: 4, armaRSize: 400, x: 470 },
  bazuso:        { kind: 'caballero', h: 1100, armR: 8, armaR: 'hacha', armaRAng: 4, armaRSize: 400, x: 470 },
  griffith:      { kind: 'lider', h: 1230, capa: true, armR: 14, armaR: 'espadaCorta', armaRAng: 10, armaRSize: 520 },
  casca:         { kind: 'mujer', h: 1200, armR: 22, armaR: 'espadaCorta', armaRAng: 18, armaRSize: 480, capa: true },
};

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H } });
await page.setContent(`<html><body style="margin:0;background:transparent"><div id="s"></div></body></html>`);
await page.addScriptTag({ path: path.join(here, '..', 'engine', 'engine.js') });
for (const [name, p] of Object.entries(SILUETAS)) {
  await page.evaluate(([p, W, H, PIES]) => {
    const b = figureBuilder(p, 0);
    document.getElementById('s').innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">
      <g transform="translate(${p.x ?? W / 2},${PIES})">${b(8, '#3b3742')}${b(0, '#0e0d11')}</g></svg>`;
  }, [p, W, H, PIES]);
  await page.screenshot({ path: path.join(out, name + '.png'), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  console.log('✓', name + '.png');
}
await browser.close();
