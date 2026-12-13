# Serie viral BERSERK: motor de producción 9:16

Pipeline reproducible para producir los 12 episodios de la Etapa 1 y los vídeos de la Etapa 2. Replica el formato de los 3 vídeos de referencia: infografía narrativa con siluetas neón, cabecera bilingüe, badges canónicos, subtítulos karaoke y bucle final con «Y por eso…».

- **Parte 1 (en revisión):** [`parte-01/guion.md`](parte-01/guion.md). Incluye análisis, verificación canónica, guion, storyboard y paquete de publicación.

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
