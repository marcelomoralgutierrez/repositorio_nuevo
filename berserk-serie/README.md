# Serie viral BERSERK: motor de producción 9:16

Pipeline reproducible para producir los 12 episodios de la Etapa 1 y los vídeos de la Etapa 2. Replica el formato de los 3 vídeos de referencia: infografía narrativa con siluetas neón, cabecera bilingüe, badges canónicos, subtítulos karaoke y bucle final con «Y por eso…».

- **Parte 1 (en revisión):** [`parte-01/guion.md`](parte-01/guion.md). Incluye análisis, verificación canónica, guion, storyboard y paquete de publicación.
- **Parte 2 (en revisión):** [`parte-02/guion.md`](parte-02/guion.md). La Banda del Halcón y la profecía de Zodd. Se renderiza con `npm run render -- parte-02`.

## Render en local (un comando)
```bash
cd berserk-serie
npm install            # instala Playwright
npm run setup          # descarga Chromium para Playwright (solo la primera vez)
pip install numpy      # mezcla de audio
npm run render -- parte-01
# → parte-01/render/parte-01_final.mp4  (1080×1920 · 30 fps · 87,4 s · voz + música + SFX)
```
Con tu propia locución: `npm run render -- parte-01 ruta/a/tu_voz.wav` (realinea antes los subtítulos, ver abajo).
Revisión rápida de fotogramas con zonas seguras: `npm run fotos`.

## Personajes (`public/characters/`)
Cada personaje es un PNG externo que el storyboard (`parte-NN/episodio.mjs`, capa `pj`) referencia por nombre:
`guts_nino.png · guts_15.png · guts_adulto.png · shisu.png · gambino.png · gambino_herido.png · donovan.png · bazuso.png · griffith.png · casca.png · judeau.png · pippin.png · corkus.png · zodd.png`

- Los incluidos son **siluetas provisionales originales** (arquetipos con ropa, capas, armaduras y props; 1080×1400, fondo transparente), generadas con `npm run siluetas`. Se reconocen por su **etiqueta de nombre**, no por parecerse a ningún diseño existente.
- **Etiquetas de nombre:** cada episodio define `nombres` en `episodio.mjs` (`nombre`, `rol`, `color`, `primera`). El color es fijo por personaje en toda la serie (Guts rojo, Shisu ámbar, Gambino naranja, Donovan violeta, Bazuso azul, Griffith oro, Casca rosa) y el rol se muestra 3 s la primera vez que aparece. `etiqueta: false` / `rol: false` en una capa `pj` las oculta.
- Para cambiar uno basta con reemplazar el archivo manteniendo el nombre. No hay que tocar código: el render lee el tamaño real de cada PNG.
- Encuadre esperado: figura de cuerpo entero, **pies sobre el borde inferior**, centrada en horizontal y con fondo transparente. Cualquier resolución vale; se recomienda 1080×1400.
- `gambino_herido.png` es opcional (escenas tras el cañonazo). Si falta, se usa `gambino.png`.
- Animaciones aplicadas a cada PNG: entrada (`pop`, `desliza`, `fundido`), escala (`crece`), flotación (`flota`) y respiración, sombra de contacto, aura de color, modo silueta o fantasma, golpe, amenaza, caída y rodilla. Se configuran en la capa `pj`, documentada en `engine/engine.js`.

## Requisitos
- Node 22 y Playwright (Chromium), FFmpeg, Python 3 con NumPy
- Opcional: `faster-whisper` (alineado de subtítulos) y `piper-tts` con la voz `es_ES-davefx-medium` (voz guía)

## Producir un episodio
```bash
# 1) voz guía (o graba la locución humana)
python tools/tts_guia.py parte-01/locucion_tts.txt es_ES-davefx-medium.onnx parte-01/audio/voz_guia_tts.wav 0.97
# 2) subtítulos palabra a palabra (whisper_words.json = [{w,s,e}] sacado de la voz)
python tools/alinear_subtitulos.py parte-01/locucion.txt whisper_words.json parte-01
# 3) fotogramas sueltos de revisión (--safe superpone las zonas seguras)
node engine/render.mjs parte-01 --fotos 0,10,49.6 --safe
# 4) vídeo completo + mapa de SFX (audio/sfx.json)
node engine/render.mjs parte-01
# 5) música + SFX + voz, y mux
python tools/mezcla_audio.py parte-01/audio/sfx.json parte-01/audio/voz_guia_tts.wav parte-01/audio/mezcla_guia.wav
ffmpeg -i parte-01/render/video_mudo.mp4 -i parte-01/audio/mezcla_guia.wav -c:v copy -c:a aac -b:a 192k -shortest parte-01/render/berserk_p01_animatic.mp4
```

Cada episodio nuevo es una carpeta `parte-NN/` con su `episodio.mjs`. Las capas disponibles (fig, lupa, contador, sello, flujo, barra, edades, split, tajo, explosion, giro, hogares, corro, icono, regla, etc.) están documentadas en `engine/engine.js`.

Los personajes son siluetas originales genéricas que sirven de marcador de posición. La ilustración final debe ser diseño propio del canal.
