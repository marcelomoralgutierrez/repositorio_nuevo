// PARTE 1 — Infancia y origen de Guts (Edad Dorada I)
// Storyboard ejecutable: cada escena = encabezado bilingüe + badge + capas animadas.
// Tiempos sincronizados con la voz guía (audio/voz_guia_lineas.json + palabras.json).
// Al grabar la locución humana: re-alinear palabras.json y ajustar los t de esta tabla.

// Personajes: PNG externos en public/characters/<img>.png (ver README · «Personajes»).
// Provisionales = siluetas genéricas; se sustituyen dejando el mismo nombre de archivo.
const pj = (img, o) => ({ tipo: 'pj', img, ...o });
const FEET = 1600;
const EDADES = { tipo: 'edades', edades: [0, 3, 6, 9, 11, 15], color: 'carmesi', y: 645 };

// Composición del gancho = composición del final (bucle perfecto)
const gancho = (tCasas, grieta) => [
  { tipo: 'suelo', y: FEET },
  { tipo: 'columnaLuz', x: 540, w: 420, color: 'carmesi' },
  pj('griffith', { x: 540, y: 1340, h: 760, silueta: true, op: .55, z: 1, flota: 14, sombra: false, seed: 3, etiqueta: false }),
  pj('shisu', { x: 185, y: FEET, h: 900, silueta: true, op: .8, z: 2, flota: 10, seed: 1, rol: false }),
  pj('gambino', { x: 895, y: FEET, h: 920, silueta: true, op: .8, z: 2, flota: 10, seed: 2, flip: true, rol: false }),
  pj('guts_adulto', { x: 540, y: FEET + 20, h: 1150, z: 3, seed: 4 }),
  { tipo: 'hogares', grieta, casas: [{ x: 185, y: 720, t: tCasas[0] }, { x: 540, y: 640, t: tCasas[1] }, { x: 895, y: 720, t: tCasas[2] }] },
];

export default {
  titulo: 'Berserk · Parte 1 · El origen de Guts',
  fps: 30, duracion: 87.4,
  claves: ['guts', 'hogar', 'cadáver', 'shisu', 'peste', 'gambino', 'espada', 'morir', 'vendió', 'plata', 'donovan', 'mató', 'pierna', 'padre', 'aprendió', 'once', 'nadie', 'noche', 'quince', 'bazuso', 'halcón', 'griffith', 'pertenece'],
  marcaAgua: '',
  alias: { gambino_herido: 'gambino' }, // si falta un PNG, usa este en su lugar
  // Etiqueta de nombre: color FIJO por personaje en toda la serie. `primera` = segundo en que
  // aparece por primera vez en este episodio (ahí se muestra el rol durante 3 s).
  nombres: {
    guts_nino:      { nombre: 'GUTS',     rol: 'EL NIÑO',              color: 'carmesi', primera: 13.9 },
    guts_15:        { nombre: 'GUTS',     rol: 'MERCENARIO SOLITARIO', color: 'carmesi', primera: 59.5 },
    guts_adulto:    { nombre: 'GUTS',     rol: null,                   color: 'carmesi' },
    shisu:          { nombre: 'SHISU',    rol: 'MADRE ADOPTIVA',       color: 'ambar',   primera: 7.75 },
    gambino:        { nombre: 'GAMBINO',  rol: 'JEFE MERCENARIO',      color: 'ascua',   primera: 13.45 },
    gambino_herido: { nombre: 'GAMBINO',  rol: null,                   color: 'ascua' },
    donovan:        { nombre: 'DONOVAN',  rol: 'SOLDADO',              color: 'violeta', primera: 28.1 },
    bazuso:         { nombre: 'BAZUSO',   rol: 'CABALLERO',            color: 'azul',    primera: 70.45 },
    griffith:       { nombre: 'GRIFFITH', rol: 'LÍDER DEL HALCÓN',     color: 'oro',     primera: 78.35 },
    casca:          { nombre: 'CASCA',    rol: 'COMANDANTE',           color: 'rosa',    primera: 75.4 },
  },
  sacudidas: [2.3, 22.9, 23.5, 27.8, 32.5, 34.5, 46.3, 47.5, 73.0, 79.6, 82.0],
  destellos: [{ t: 32.5, i: .5 }, { t: 34.5, i: .9 }, { t: 46.3, i: .9 }, { t: 73.0, i: .6 }, { t: 79.6, i: .8 }],
  silencioVisual: [49.2, 49.5],
  corteMusica: [49.2, 49.5],   // silencio seco de 0.3 s antes del giro
  climaxMusica: 70.4,          // la música sube (capa de tensión) desde 'El resultado:'
  riser: [47.3],               // riser de 1.9 s que muere en el corte // micro-negro sincronizado con el corte seco de música

  escenas: [
    // ───────── FASE 1 · GANCHO ─────────
    { t0: 0, t1: 3.55, paleta: 'carmesi', header: { jp: '黄金時代篇', es: 'EL ORIGEN DE GUTS' }, badge: 'BERSERK · EDAD DORADA',
      capas: gancho([null, null, null], 2.3) },
    { t0: 3.55, t1: 7.75, paleta: 'noche', particulas: 'azul', header: { jp: '誕生', es: 'NACIMIENTO' }, badge: 'EDAD DORADA (1) · VOL. 3', badgeColor: 'azul',
      capas: [{ tipo: 'luna', x: 800, y: 720, r: 90 }, { tipo: 'suelo', y: 1540, color: 'azul' }, { tipo: 'arbol', x: 760, y: 1540 },
        { tipo: 'fig', kind: 'bebe', color: 'azul', x: 470, y: 1545, h: 90, t: 4.4 },
        { tipo: 'lupa', x: 470, y: 1030, r: 200, t: 5.6, contenido: 'fardo', latido: true }] },
    // ───────── FASE 2 · PLANTEAMIENTO ─────────
    { t0: 7.75, t1: 13.45, paleta: 'ambar', header: { jp: 'シス', es: 'SHISU' }, badge: 'EDAD DORADA (1) · VOL. 3', badgeColor: 'ambar',
      capas: [{ tipo: 'suelo', y: FEET, color: 'ambar' }, { tipo: 'columnaLuz', x: 540, w: 360, color: 'ambar' },
        pj('shisu', { x: 540, y: FEET, h: 1050, color: 'ambar', entra: -360, t: 7.75, fantasma: 12.2, opFantasma: .35, flota: 6 }),
        { ...EDADES, t: 8.3, marcas: [[8.3, 0], [12.2, 1]] },
        { tipo: 'sello', texto: 'PESTE', t: 11.4, color: 'carmesi', y: 1010 }] },
    { t0: 13.45, t1: 16.55, paleta: 'ambar', header: { jp: 'ガンビーノ', es: 'GAMBINO' }, badge: 'EDAD DORADA (1) · VOL. 3', badgeColor: 'ambar',
      capas: [{ tipo: 'suelo', y: FEET, color: 'ambar' },
        pj('gambino', { x: 720, y: FEET, h: 1050, color: 'ascua', entra: 320, t: 13.45, flip: true, amenaza: 15.2 }),
        pj('guts_nino', { x: 260, y: FEET, h: 620, color: 'carmesi', t: 13.9, z: 2 }),
        { tipo: 'flujo', y: 700, color: 'ambar', items: [{ texto: 'SHISU MUERE', t: 14.1 }, { texto: 'CULPA AL NIÑO', t: 15.2, color: 'carmesi' }] }] },
    { t0: 16.55, t1: 21.65, paleta: 'acero', particulas: 'blanco', header: { jp: '傭兵', es: 'NIÑO MERCENARIO' }, badge: 'EDAD DORADA (1) · VOL. 3', badgeColor: 'blanco',
      capas: [{ tipo: 'lanzas', y: FEET },
        pj('guts_nino', { x: 520, y: FEET, h: 1000, color: 'carmesi', entra: -260, t: 16.55 }),
        { tipo: 'badge', texto: 'ESPADA DEMASIADO GRANDE', t: 17.6, y: 1180, color: 'blanco' },
        { tipo: 'contador', t: 19.3, de: 0, a: 6, label: 'AÑOS EN SU PRIMERA BATALLA', y: 900, size: 200, out: 21.6 },
        { ...EDADES, t: 16.55, marcas: [[16.55, 1], [19.4, 2]] }] },
    { t0: 21.65, t1: 24.35, paleta: 'carmesi', header: { jp: '掟', es: 'BLANDIR O MORIR' }, badge: 'LA ÚNICA REGLA',
      capas: [{ tipo: 'split', t: 21.65, izq: 'blanco', der: 'carmesi' },
        pj('guts_nino', { x: 540, y: FEET + 40, h: 900, silueta: true, color: 'blanco', op: .35, sombra: false }),
        { tipo: 'icono', icono: 'espada', x: 300, y: 950, t: 22.9, color: 'blanco', s: 1.1 },
        { tipo: 'texto', texto: 'BLANDIR', x: 300, y: 1220, t: 22.9, size: 90 },
        { tipo: 'icono', icono: 'calavera', x: 790, y: 950, t: 23.5, color: 'carmesi', s: 1.1 },
        { tipo: 'texto', texto: 'MORIR', x: 790, y: 1220, t: 23.5, size: 90, color: 'carmesi' }] },
    // ───────── FASE 3 · ESCALADA ─────────
    { t0: 24.35, t1: 30.8, paleta: 'carmesi', header: { jp: '裏切り', es: 'VENDIDO' }, badge: 'EDAD DORADA (1) · VOL. 3',
      capas: [{ tipo: 'suelo', y: FEET },
        pj('gambino', { x: 300, y: FEET, h: 2300, busto: .42, color: 'ascua', out: 27.9 }),
        { ...EDADES, t: 24.35, marcas: [[24.35, 2], [24.7, 3]] },
        { tipo: 'lupa', x: 650, y: 1030, r: 190, t: 25.9, contenido: 'monedas', out: 27.3 },
        { tipo: 'contador', t: 26.3, de: 0, a: 3, label: 'MONEDAS DE PLATA', y: 900, size: 190, color: 'blanco', out: 27.3 },
        { tipo: 'sello', texto: 'VENDIDO', t: 27.3, y: 1000, color: 'carmesi' },
        pj('donovan', { x: 620, y: FEET, h: 1150, color: 'carmesi', t: 28.1, entra: 320 }),
        { tipo: 'memoria', t: 29.9 }] },
    { t0: 30.8, t1: 33.5, paleta: 'carmesi', header: { jp: 'ドノバン', es: 'DONOVAN' }, badge: 'EDAD DORADA (1) · VOL. 3',
      capas: [{ tipo: 'lanzas', y: FEET, flag: '#3a0508' },
        pj('donovan', { x: 770, y: FEET, h: 1100, color: 'carmesi', flip: true, cae: { t: 32.6, dir: 1 } }),
        pj('guts_nino', { x: 280, y: FEET, h: 760, color: 'blanco', entra: -220, t: 30.8, golpe: { t: 32.45, dx: 180 }, z: 2 }),
        { tipo: 'tajo', t: 32.45, x1: 880, y1: 900, x2: 600, y2: 1420 },
        { tipo: 'icono', icono: 'equis', x: 780, y: 1100, t: 32.8, color: 'carmesi', s: .9 }] },
    { t0: 33.5, t1: 36.45, paleta: 'ambar', header: { jp: '砲撃', es: 'CAÑONAZO' }, badge: 'EDAD DORADA (2) · VOL. 4', badgeColor: 'ambar',
      capas: [{ tipo: 'lanzas', y: FEET },
        pj('gambino', { x: 580, y: FEET, h: 1150, color: 'ascua', out: 34.5 }),
        pj('gambino_herido', { x: 580, y: FEET, h: 1150, color: 'ascua', t: 34.55, entrada: 'fundido' }),
        { tipo: 'explosion', t: 34.5, x: 600, y: 1350 },
        { tipo: 'barra', label: 'ODIO', x: 110, y: 760, de: .35, a: 1, t: 33.8, anim: 35.0, dur: 1.2, color: 'ascua' }] },
    { t0: 36.45, t1: 43.9, paleta: 'ambar', header: { jp: '告白', es: 'LA CONFESIÓN' }, badge: 'EDAD DORADA (2) · VOL. 4', badgeColor: 'ambar',
      capas: [{ tipo: 'tienda' },
        pj('guts_nino', { x: 290, y: FEET, h: 640, silueta: true, color: 'carmesi', op: .9, z: 1 }),
        pj('gambino_herido', { x: 720, y: FEET, h: 1150, color: 'ascua', flip: true, entra: 260, t: 36.45, amenaza: 41.5, z: 2 }),
        { tipo: 'barra', label: 'ODIO', x: 110, y: 760, de: 1, a: 1, t: 36.45, color: 'ascua' },
        { tipo: 'flujo', y: 700, color: 'ambar', items: [{ texto: 'SHISU', t: 39.5 }, { texto: 'PIERNA', t: 40.6 }, { texto: 'VENDIDO', t: 42.9, color: 'carmesi' }] }] },
    // ───────── FASE 4 · CLÍMAX + GIRO ─────────
    { t0: 43.9, t1: 49.2, paleta: 'carmesi', header: { jp: '父殺し', es: 'EL ÚNICO PADRE' }, badge: 'EDAD DORADA (2) · VOL. 4',
      capas: [{ tipo: 'split', t: 43.9, izq: 'carmesi', der: 'ascua' },
        pj('gambino_herido', { x: 790, y: FEET, h: 1150, color: 'ascua', flip: true, amenaza: 44.0, cae: { t: 47.5, dir: 1 } }),
        pj('guts_nino', { x: 280, y: FEET, h: 800, color: 'carmesi', golpe: { t: 46.25, dx: 200 }, z: 2 }),
        { tipo: 'tajo', t: 46.25, x1: 420, y1: 1450, x2: 900, y2: 900 },
        { tipo: 'sello', texto: 'DEFENSA PROPIA', t: 47.9, y: 1020, size: 84, color: 'blanco', rot: -7 }] },
    { t0: 49.2, t1: 55.35, paleta: 'negro', particulas: 'carmesi', header: { jp: '教訓', es: 'LA LECCIÓN' }, headerT: 49.55, badge: 'PUNTO DE NO RETORNO',
      capas: [pj('guts_nino', { x: 540, y: FEET + 80, h: 1000, silueta: true, color: 'carmesi', op: .3, t: 49.6, entrada: 'fundido', sombra: false }),
        { tipo: 'giro', t1: 50.2, tachar: 53.1, l1: 'LO QUE LE HICIERON', t2: 54.0, l2: 'LO QUE APRENDIÓ' }] },
    // ───────── FASE 5 · CONSECUENCIA / DETALLE OCULTO ─────────
    { t0: 55.35, t1: 58.85, paleta: 'noche', particulas: 'azul', header: { jp: '逃亡', es: 'LA HUIDA' }, badge: 'EDAD DORADA (3) · VOL. 4', badgeColor: 'azul',
      capas: [{ tipo: 'luna', x: 280, y: 780, r: 80 }, { tipo: 'montes', y: FEET },
        pj('guts_nino', { x: 180, y: FEET, h: 700, color: 'azul', correr: true, moverA: { t: 55.35, d: 3.4, x: 880 } }),
        { ...EDADES, t: 55.35, marcas: [[55.35, 3], [57.5, 4]] },
        { tipo: 'contador', t: 57.4, de: 9, a: 11, label: 'AÑOS', y: 920, size: 200, dur: .4 }] },
    { t0: 58.85, t1: 63.05, paleta: 'acero', particulas: 'blanco', header: { jp: '孤独', es: 'ESPADA DE ALQUILER' }, badge: 'EDAD DORADA (3) · VOL. 4', badgeColor: 'blanco',
      capas: [{ tipo: 'lanzas', y: FEET }, { tipo: 'monedasLluvia', t: 59.6 },
        pj('guts_nino', { x: 560, y: FEET, h: 850, color: 'carmesi', out: 59.55 }),
        pj('guts_15', { x: 560, y: FEET, h: 1150, color: 'carmesi', t: 59.5, entrada: 'pop', crece: { a: 1.04, t: 59.5, d: 3.5 } }),
        { tipo: 'contador', t: 59.2, de: 0, a: 4, label: 'AÑOS VENDIENDO SU ESPADA', y: 900, size: 180 },
        { tipo: 'barra', label: 'CONFIANZA', x: 110, y: 760, de: .6, a: 0, t: 59.0, anim: 61.7, dur: .8, color: 'azul' }] },
    { t0: 63.05, t1: 67.55, paleta: 'carmesi', header: { jp: '心の傷', es: 'LA HERIDA' }, badge: 'SECUELA DE LA PARTE 1',
      capas: [{ tipo: 'suelo', y: FEET }, pj('guts_15', { x: 540, y: FEET, h: 1150, color: 'carmesi', flota: 6 }),
        { tipo: 'lupa', x: 540, y: 1000, r: 210, t: 64.7, contenido: 'espalda', latido: true },
        { tipo: 'memoria', t: 66.1 }] },
    { t0: 67.55, t1: 70.45, paleta: 'carmesi', header: { jp: '伏線', es: 'DETALLE OCULTO' }, badge: 'PISTA · VOLVERÁ EN LA PARTE 4',
      capas: [{ tipo: 'suelo', y: FEET }, pj('guts_15', { x: 540, y: FEET, h: 1150, color: 'carmesi', flota: 6 }),
        { tipo: 'sello', texto: 'VOLVERÁ', t: 68.2, y: 1000, color: 'carmesi' }] },
    // ───────── FASE 6 · CIERRE + BUCLE ─────────
    { t0: 70.45, t1: 75.0, paleta: 'ambar', header: { jp: '決闘', es: 'BAZUSO' }, badge: 'EDAD DORADA (3) · VOL. 4', badgeColor: 'ambar',
      capas: [{ tipo: 'lanzas', y: FEET }, { ...EDADES, t: 70.45, marcas: [[70.45, 4], [71.8, 5]] },
        { tipo: 'contador', t: 71.7, de: 11, a: 15, label: 'AÑOS', y: 900, size: 180, out: 72.9, dur: .5 },
        pj('bazuso', { x: 780, y: FEET, h: 1050, color: 'ascua', flip: true, entra: 300, t: 70.45, cae: { t: 73.2, dir: 1 } }),
        pj('guts_15', { x: 290, y: FEET, h: 1050, color: 'carmesi', golpe: { t: 72.95, dx: 200 }, z: 2 }),
        { tipo: 'tajo', t: 72.95, x1: 900, y1: 950, x2: 620, y2: 1450 }] },
    { t0: 75.0, t1: 78.35, paleta: 'noche', particulas: 'oro', header: { jp: '鷹の団', es: 'BANDA DEL HALCÓN' }, badge: 'EDAD DORADA (3–4) · VOL. 4', badgeColor: 'oro',
      capas: [{ tipo: 'icono', icono: 'halcon', x: 540, y: 880, t: 76.9, color: 'oro', s: 1.3, op: .7 }, { tipo: 'suelo', y: FEET, color: 'oro' },
        { tipo: 'corro', t: 75.7, n: 7, color: 'oro' },
        pj('guts_15', { x: 290, y: FEET, h: 1050, color: 'carmesi', z: 2 }),
        pj('casca', { x: 790, y: FEET, h: 1050, color: 'oro', entra: 320, t: 75.4, z: 2 })] },
    { t0: 78.35, t1: 83.15, paleta: 'oro', particulas: 'oro', header: { jp: 'グリフィス', es: 'GRIFFITH' }, badge: 'EDAD DORADA (4–5) · VOL. 4', badgeColor: 'oro',
      capas: [{ tipo: 'split', t: 78.35, izq: 'carmesi', der: 'oro' },
        pj('guts_15', { x: 280, y: FEET, h: 1050, color: 'carmesi', rodilla: 79.8, z: 2 }),
        pj('griffith', { x: 790, y: FEET, h: 1150, color: 'oro', flip: true, entra: 300, t: 78.35, golpe: { t: 79.55, dx: 180 } }),
        { tipo: 'tajo', t: 79.55, x1: 700, y1: 950, x2: 380, y2: 1350 },
        { tipo: 'sello', texto: 'LE PERTENECE', t: 82.0, y: 1010, color: 'oro', size: 90 }] },
    { t0: 83.15, t1: 999, paleta: 'carmesi', header: { jp: '黄金時代篇', es: 'EL ORIGEN DE GUTS' }, badge: 'BERSERK · EDAD DORADA',
      capas: gancho([83.7, 84.2, 84.8], null) },
  ],
};
