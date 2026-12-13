# BERSERK · PARTE 1 — «El origen de Guts» (Edad Dorada I)

> Etapa 1 · Historia completa en 12 partes · Vertical 9:16 · 1080×1920 · 30 fps · **87,4 s** · **254 palabras**

---

## FASE 0 — Análisis de los 3 vídeos de referencia + auditoría de herramientas

### 0.1 Lo que he medido en los vídeos

Los he analizado con FFmpeg (fotogramas cada 3 s, detección de cortes, niveles de audio) y con Whisper (transcripción con tiempos palabra a palabra).

| Métrica | V1 (Garou vs Broly) | V2 (Sukuna vs Buggy) | V3 (Mahoraga vs Higuruma) | **Regla para Berserk** |
|---|---|---|---|---|
| Resolución / fps | 576×1024 · 30 fps | ídem | ídem | 1080×1920 · 30 fps |
| Duración total | 92,7 s | 92,4 s | 99,4 s | 85–100 s |
| Fin de la voz | 88,7 s | 88,7 s | 95,8 s | ~86–88 s + 1 s de cola |
| Palabras | 245 | 254 | 284 | 215–255 |
| Ritmo | ~166 ppm | ~172 ppm | ~178 ppm | ~170–175 ppm |
| Cortes duros | 29 | 19 | 9 | Pocos cortes. La sensación de cambio la dan los gráficos que entran sobre un escenario fijo |
| Giro a mitad | 53,2 s «Y aquí viene lo peor» | 42,3 s «Parece que eso tiene que matarlo. Pero…» | 60,1 s «Pero aquí viene lo importante» | Giro entre 45 y 55 s |
| Analogía real | — | Esponja de mar disociada (1907) | — | Fase 5 (en Etapa 2, obligatoria) |
| Micro-chiste | — | — | 11–18 s «Bueno, eso no pasaría, pero vamos a verlo bien» | Opcional |
| Cierre | «Veredicto…» + «Y por eso…» | ídem | ídem | Frase ancla + «Y por eso…» |
| Música en el giro | Baja de −15 a −26 dB durante ~0,3 s justo antes del giro | ídem | ídem | Corte seco de 0,3 s antes del giro |

**ADN visual extraído**

- **Escenario fijo por bloque.** Cada vídeo usa 1–3 escenarios: una sala, una ciudad de noche, un muelle. Los personajes se quedan de pie en el centro, encima de un suelo con líneas en perspectiva. La animación está casi toda en las capas que se superponen: barras, badges, contadores, sellos, lupas y vistas isométricas.
- **Cabecera.** Arriba hay un kanji o katakana pequeño con brillo, y debajo un título en mayúsculas con tipografía condensada (tipo Bebas o Oswald), en blanco y con resplandor. Ejemplos: 複写 / GAROU VS BROLY, 領域展開 / DOMINIO.
- **Badges.** Son píldoras oscuras con un borde fino de neón: «CAP. 117», «CAPS. 118–119», «PELÍCULA 2018».
- **Infografías.** Barras verticales a los lados (V1), contadores gigantes «CORTES 1→2→5 / PEDAZOS 64» (V2), una vista isométrica con el radio de 198 m (V2), sellos inclinados «PROHIBIDO» u «OTRO JUICIO» (V3), un expediente con el sello «CARGO» (V3) y split diagonal con una línea luminosa (V1).
- **Personajes.** Ilustración vectorial plana con contorno negro y sombreado en 2 tonos. Los secundarios aparecen como siluetas negras con borde de neón (las silueta roja de Vegeta en V1, Judgeman en V3).
- **Subtítulos.** Están a ~69 % de altura, en bloques de 2–5 palabras. Las palabras ya dichas salen en blanco y las pendientes en gris. La palabra que suena va en negrita y a veces con un recuadro. Fuente sans redondeada (tipo Poppins) con sombra.
- **Final.** «Y por eso…» empalma con la primera frase. La plataforma añade ~3 s de outro.

### 0.2 Herramientas activas en esta sesión y uso

| Herramienta | Uso en este proyecto |
|---|---|
| **FFmpeg / FFprobe** | Métricas, hojas de contacto y cortes de los vídeos de referencia. Codifica el MP4 final y mezcla el audio |
| **Whisper** (faster-whisper, local) | Transcribe las referencias. Alinea palabra a palabra la voz → `palabras.json` y `subtitulos.srt` |
| **TTS Piper** (voz es_ES, local) | Voz guía para fijar tiempos (no es la voz final) |
| **Python + NumPy** | Diseño sonoro procedural: dron, pulso, corte seco, riser y 109 SFX sincronizados (`tools/mezcla_audio.py`) |
| **Motor SVG propio + Playwright/Chromium** | Animación programática determinista fotograma a fotograma (`engine/`), en el estilo de las referencias |
| **WebSearch** | Verificación canónica: capítulos y volúmenes |
| **Git / GitHub** | Versionado del proyecto en la rama de trabajo |
| Metricool / Posty (conectores sociales) | Disponibles para programar la publicación cuando lo apruebes. Posty no conectó en esta sesión |

No hay generador de imágenes ni de voz humana en este entorno. Por eso los personajes son **siluetas originales genéricas**. Funcionan como marcadores de posición con el lenguaje neón de las referencias, y se sustituyen por la ilustración propia del canal (ver Fase 4).

### 0.3 Entrega de este turno

**Parte 1 — Infancia y origen de Guts.** Gancho central: *«Todo el que le dio un hogar a Guts acabó intentando destruirlo.»* Es una tesis que sirve para toda la serie (Shisu → Gambino → Griffith). Además cierra el bucle: «Otro hombre más le ofrece un hogar. Y por eso… todo el que le dio un hogar a Guts acabó intentando destruirlo.»

---

## FASE 1 — Verificación canónica

| Hecho del guion | Fuente (manga, Kentaro Miura) | Confianza |
|---|---|---|
| Arco de la Edad Dorada (黄金時代篇), vols. 3–14 | Lista oficial de tomos: «The Golden Age (1)» va en el vol. 3 y los caps. (2)–(6) en el vol. 4 | ✅ Verificado |
| Nace bajo el cadáver ahorcado de su madre. Shisu lo recoge | Edad Dorada (1) · vol. 3 | ✅ |
| Shisu muere de peste cuando él tiene 3 años | Edad Dorada (1) · vol. 3 | ✅ (edad: revisar en el tomo) |
| Gambino (pareja de Shisu, jefe mercenario) lo culpa y lo cría con dureza. Espada desproporcionada. Primera batalla a los 6 | Edad Dorada (1) · vol. 3 | ✅ (edad: revisar en el tomo) |
| Con 9 años, vendido a Donovan por 3 monedas de plata. Guts lo mata en batalla | Edad Dorada (1) · vol. 3 | ✅ (edad: revisar en el tomo) |
| Gambino pierde la pierna por un cañonazo. Entra borracho en la tienda, lo culpa de Shisu y de la pierna, confiesa la venta y lo ataca. Guts lo mata en defensa propia | Edad Dorada (2) · vol. 4 | ✅ Verificado (resumen del cap. 2) |
| Huye. Salto de 4 años como mercenario solitario | Edad Dorada (3) · vol. 4 | ✅ Verificado (resumen del cap. 3) |
| A los 15 mata a Bazuso. Emboscada de la Banda del Halcón. Griffith lo derrota y lo reclama | Edad Dorada (3)–(5) · vol. 4 | ⚠️ El rango exacto (3–4 / 4–5) está pendiente de confirmar en el tomo |
| Trauma al contacto que reaparece más tarde | Reaparece en la relación con Casca (final de la Edad Dorada) | ✅. Por eso el badge cita «PARTE 4» de nuestra serie y no un capítulo |

> Las edades (3, 6, 9, 11 y 15) y el rango de capítulos de la emboscada son de memoria editorial. La web solo confirmó la distribución de los tomos y los caps. 2 y 3. Los marco para revisarlos en el tomo físico antes de publicar. Los badges se cambian editando un solo texto en `episodio.mjs`.

**Términos japoneses de las cabeceras:** 黄金時代篇 (arco de la Edad Dorada) · 誕生 (nacimiento) · シス (Shisu) · ガンビーノ (Gambino) · 傭兵 (mercenario) · 掟 (ley/regla) · 裏切り (traición) · ドノバン (Donovan) · 砲撃 (cañonazo) · 告白 (confesión) · 父殺し (matar al padre) · 教訓 (lección) · 逃亡 (huida) · 孤独 (soledad) · 心の傷 (herida emocional) · 伏線 (presagio narrativo) · 決闘 (duelo) · 鷹の団 (Banda del Halcón) · グリフィス (Griffith).

**Cobertura de la Hoja de Ruta (Parte 1):** nacimiento bajo la madre ahorcada ✅ · Shisu y la peste ✅ · crianza con Gambino y espada demasiado grande ✅ · venta a Donovan ✅ · Gambino pierde la pierna, intenta matarlo y muere en defensa propia ✅ · huida y años de mercenario solitario ✅ · encuentro con la Banda del Halcón y Griffith ✅ · cierre: primer duelo perdido contra un hombre que lo reclama ✅.

**Contenido sensible:** el abuso de Donovan se nombra **una sola vez**, sin detalle. En pantalla solo aparecen las monedas, el sello «VENDIDO» y un destello rojo. No se mencione en la descripción ni en los hashtags. Si ves que la cuenta pierde alcance, hay una alternativa canónica más suave: *«A Donovan, un soldado que le destrozó esa noche.»* Tiene el mismo número de palabras y el tiempo no cambia.

---

## FASE 2 — Guion maestro (254 palabras · voz ≈ 86,7 s · vídeo 87,4 s)

Los tiempos salen de la voz guía alineada con Whisper. Las **negritas** marcan el énfasis vocal.

**FASE 1 · GANCHO (0:00–0:07)**
`0:00` Todo el que le dio un **hogar** a Guts acabó intentando **destruirlo**. `[PAUSA 0.3s]`
`0:03` Empezó el día que nació: bajo el **cadáver ahorcado** de su madre.

**FASE 2 · PLANTEAMIENTO (0:07–0:24)**
`0:07` **Shisu**, una mercenaria, lo recogió del barro. Murió de **peste** cuando él tenía **tres años**.
`0:13` Su amante, **Gambino**, jefe de mercenarios, **culpó al niño**.
`0:16` Le dio una espada **demasiado grande** para él. Con **seis años** ya pisaba el campo de batalla.
`0:21` Una sola regla: **blandir o morir**.

**FASE 3 · ESCALADA (0:24–0:43)**
`0:24` Con nueve años, Gambino lo **vendió** por **tres monedas de plata**. A **Donovan**, un soldado que abusó de él esa noche.
`0:30` Poco después, en plena batalla, **Guts lo mató**.
`0:33` Luego un **cañonazo** le arranca una pierna a Gambino.
`0:36` Una noche entra **borracho** en su tienda. Le culpa de **Shisu**. De **la pierna**.
`0:41` Y le **confiesa** que fue él quien **lo vendió**.

**FASE 4 · CLÍMAX + GIRO (0:43–0:55)**
`0:43` **Levanta la espada.** Guts reacciona por **instinto**. Y mata al **único padre** que conoció. `[PAUSA 0.3s — CORTE SECO DE MÚSICA]`
`0:49` Parece que ese es el fondo del pozo. **Pero lo peor** no es lo que le hicieron. `[PAUSA 0.3s]` Es lo que **aprendió**.

**FASE 5 · CONSECUENCIA / DETALLE OCULTO (0:55–1:10)**
`0:55` **Huye** esa misma noche. Tiene **once años**.
`0:58` Durante **cuatro años** vende su espada al mejor postor. **No sigue a nadie.**
`1:03` Y no deja que **nadie le toque**: un roce en la espalda y **vuelve aquella noche**.
`1:07` Ese detalle **reaparecerá** muchos tomos después.

**FASE 6 · CIERRE + BUCLE (1:10–1:27)**
`1:10` **El resultado:** con **quince años** mata a **Bazuso**, un caballero legendario.
`1:14` Esa noche le emboscan los mercenarios de la **Banda del Halcón**.
`1:18` Su líder, **Griffith**, lo vence. Y decide que, desde hoy, Guts **le pertenece**. `[PAUSA 0.3s]`
`1:23` **Otro hombre más** le ofrece un **hogar**. `[PAUSA 0.3s]`
`1:25` Y por eso…

**Recuento:** 254 palabras (límite 215–255 ✅) · voz 86,75 s · ~176 ppm, igual que las referencias · duración 87,4 s ✅.

**Demostración del bucle:**
> «…Otro hombre más le ofrece un hogar. Y por eso… **→ 00:00 →** todo el que le dio un hogar a Guts acabó intentando destruirlo.»

La frase se lee de corrido y repite la palabra ancla «hogar». La imagen final es la composición del fotograma 0: tres siluetas, tres casas doradas intactas y la misma cabecera y badge. El salto visual entre el final y el principio es nulo.

**Por qué no hay micro-chiste:** V3 lo usa con una premisa hipotética. Una historia trágica en primera persona pierde credibilidad con un gag en el segundo 3. El re-enganche lo hacen el corte seco y la tarjeta «LO QUE LE HICIERON → LO QUE APRENDIÓ».

---

## FASE 3 — Guion técnico / storyboard (implementado en `episodio.mjs`)

Cámara por defecto: deriva lenta (zoom 1,00→1,05 en cada escena), partículas de ceniza o brasa ascendentes y viñeta. Al entrar en cada escena hay un barrido de luz diagonal y un fundido de 0,22 s.

| Timestamp | Locución | Cabecera JP / ES · Badge | Visual y composición | Infografía / animación / cámara | Música y SFX |
|---|---|---|---|---|---|
| 0:00–0:03,5 | «Todo el que le dio un hogar… destruirlo.» | 黄金時代篇 / EL ORIGEN DE GUTS · `BERSERK · EDAD DORADA` | Fondo carmesí radial. Joven protagonista en el centro (silueta, neón rojo, espada colosal a la espalda). Tres siluetas fantasma: mujer (ámbar) a la izquierda, mercenario (ascua) a la derecha y líder (oro) al fondo | Tres casas doradas flotando sobre cada figura. En «destruirlo» (2,3 s) se **agrietan**, se parten en dos y se vuelven rojas. Sacudida | Hit sub-grave en el fotograma 0. Grieta y sacudida. Dron de Re grave a −20 dB |
| 0:03,5–0:07,7 | «Empezó el día que nació…» | 誕生 / NACIMIENTO · `EDAD DORADA (1) · VOL. 3` | Noche azul, luna y árbol con soga que se balancea (sin cuerpo, solo su sombra). Fardo de bebé con brillo azul en el barro | **Lupa** sobre el fardo (5,6 s) con un pulso de latido | Whoosh, hit, zoom y 3 latidos |
| 0:07,7–0:13,4 | «Shisu… peste… tres años.» | シス / SHISU · `EDAD DORADA (1)` | Ámbar cálido con columna de luz. Mujer mercenaria que entra desde la izquierda con el fardo en brazos | **Línea de edades** (0·3·6·9·11·15) en píldora. **Sello «PESTE»** (11,4 s). La figura se vuelve fantasma (opacidad 30 %) y la edad avanza a 3 | Whoosh, hit, sello |
| 0:13,4–0:16,5 | «Su amante, Gambino… culpó al niño.» | ガンビーノ / GAMBINO · `EDAD DORADA (1)` | Mercenario corpulento entrando desde la derecha y señalando a un niño pequeño | **Flujo** `SHISU MUERE → CULPA AL NIÑO` | Whoosh, hit, 2 pops |
| 0:16,5–0:21,6 | «Le dio una espada demasiado grande…» | 傭兵 / NIÑO MERCENARIO · `EDAD DORADA (1)` | Horizonte de batalla con lanzas y estandartes. Niño con una espada más alta que él | **Regla de alturas** NIÑO vs ESPADA. **Contador** 0→6 «AÑOS EN SU PRIMERA BATALLA». La edad avanza a 6 | Whoosh, hit, 6 ticks y pop |
| 0:21,6–0:24,3 | «Una sola regla: blandir o morir.» | 掟 / BLANDIR O MORIR · `LA ÚNICA REGLA` | **Split diagonal** blanco/carmesí con línea luminosa | Icono de espada + «BLANDIR» (22,9 s). Calavera + «MORIR» (23,5 s). Dos sacudidas | Clang metálico ×2 (lo cubren los pops de icono) |
| 0:24,3–0:30,8 | «Con nueve años… vendió… tres monedas… Donovan…» | 裏切り / VENDIDO · `EDAD DORADA (1)` | Gambino a la izquierda con la mano extendida | **Lupa** sobre 3 monedas que giran. **Contador** «3 MONEDAS DE PLATA». **Sello «VENDIDO»** (27,3 s). Silueta roja de un soldado (28,1 s). **Destello rojo** de la tienda (29,9 s). Sin más representación | Zoom, ticks, sello, latido |
| 0:30,8–0:33,5 | «Poco después… Guts lo mató.» | ドノバン / DONOVAN · `EDAD DORADA (1)` | Campo de batalla. Niño en blanco contra soldado en rojo | **Tajo** diagonal (32,45 s), destello y sacudida. El soldado cae y aparece la **X** roja | Whoosh, hit, clang |
| 0:33,5–0:36,4 | «Luego un cañonazo…» | 砲撃 / CAÑONAZO · `EDAD DORADA (2) · VOL. 4` | Gambino en el campo | **Explosión** (34,5 s) con destello blanco. Gambino reaparece con muleta y una sola pierna. **Barra ODIO** 35 %→100 % | Boom, barra |
| 0:36,4–0:43,9 | «Una noche entra borracho… Shisu… pierna… lo vendió.» | 告白 / LA CONFESIÓN · `EDAD DORADA (2)` | Interior de tienda con lámpara titilante. Niño dormido y Gambino con muleta y botella | **Flujo** acumulativo `SHISU → PIERNA → VENDIDO` en tres golpes de voz. Barra ODIO al 100 % | 3 pops sincronizados |
| 0:43,9–0:49,2 | «Levanta la espada… instinto… único padre.» | 父殺し / EL ÚNICO PADRE · `EDAD DORADA (2)` | **Split** carmesí/ascua. Gambino levanta la espada (44 s) | El niño golpea por instinto (46,25 s): **tajo**, destello blanco y sacudida. Gambino cae (47,5 s). **Sello «DEFENSA PROPIA»** | Clang, sello, **riser** de 47,3 a 49,2 s |
| 0:49,2–0:49,5 | *(silencio)* | — | **Negro total 0,3 s** | — | **Corte seco de música** |
| 0:49,5–0:55,3 | «Parece que ese es el fondo… lo que aprendió.» | 教訓 / LA LECCIÓN · `PUNTO DE NO RETORNO` | Negro con brasas carmesí | **Tarjeta de giro**: «LO QUE LE HICIERON» (50,2 s), que se **tacha** (53,1 s), y luego «LO QUE APRENDIÓ» en carmesí (54 s) | Hit, tachón y hit. La música vuelve |
| 0:55,3–0:58,8 | «Huye esa misma noche. Tiene once años.» | 逃亡 / LA HUIDA · `EDAD DORADA (3) · VOL. 4` | Noche azul con luna y montes | El niño **corre** de izquierda a derecha (ciclo de carrera). **Contador** 9→11. La edad avanza a 11 | Whoosh, hit, ticks |
| 0:58,8–1:03 | «Durante cuatro años… No sigue a nadie.» | 孤独 / ESPADA DE ALQUILER · `EDAD DORADA (3)` | Campo de batalla gris acero | El joven **crece** (escala 1→1,32) y caen monedas. **Contador** «4 AÑOS VENDIENDO SU ESPADA». **Barra CONFIANZA** 60 %→0 % en «nadie» | Monedas, ticks, barra |
| 1:03–1:07,5 | «Y no deja que nadie le toque…» | 心の傷 / LA HERIDA · `SECUELA DE LA PARTE 1` | Joven de espaldas en primer plano | **Lupa** sobre la espalda con una mano que se acerca y un latido. **Destello de memoria** con la tienda en rojo (66,1 s) | Zoom, latidos |
| 1:07,5–1:10,4 | «Ese detalle reaparecerá…» | 伏線 / DETALLE OCULTO · `PISTA · VOLVERÁ EN LA PARTE 4` | Igual que la escena anterior | **Sello «VOLVERÁ»** | Sello |
| 1:10,4–1:15 | «El resultado: con quince años… Bazuso…» | 決闘 / BAZUSO · `EDAD DORADA (3) · VOL. 4` | Campo ámbar. Caballero con casco cornudo y hacha gigante | La edad llega a 15. **Contador** 11→15. **Tajo** (72,95 s), destello y caída del caballero | Clang, entra la capa de tensión musical (clímax) |
| 1:15–1:18,3 | «Esa noche le emboscan… Banda del Halcón.» | 鷹の団 / BANDA DEL HALCÓN · `EDAD DORADA (3–4)` | Noche con partículas doradas | **Corro** de 7 siluetas con neón oro que se cierra alrededor del joven. **Emblema de ave** genérico | Whoosh, hit, pop |
| 1:18,3–1:23,1 | «Su líder, Griffith, lo vence… le pertenece.» | グリフィス / GRIFFITH · `EDAD DORADA (4–5)` | **Split** carmesí/oro. Líder de pelo largo y capa en neón blanco-dorado | Golpe del líder (79,55 s): **tajo**, destello y el joven **hinca la rodilla**. **Sello «LE PERTENECE»** dorado (82 s) | Clang, sello |
| 1:23,1–1:27,4 | «Otro hombre más le ofrece un hogar. Y por eso…» | 黄金時代篇 / EL ORIGEN DE GUTS · `BERSERK · EDAD DORADA` | Recomposición exacta del gancho | Las 3 casas reaparecen intactas una a una (83,7 / 84,2 / 84,8 s). El último fotograma es idéntico al 0 | 3 pops. La música sigue para enlazar con el hit del 0:00 |

**Subtítulos:** bloques de 2–5 palabras centrados en x=505, siempre dentro de los 800 px seguros, a ~69 % de altura. Las palabras pendientes salen en gris y las dichas en blanco. La palabra que suena se escala ×1,07, y las 23 palabras clave (hogar, Gambino, vendió, padre, Griffith…) se pintan en carmesí al pronunciarse.

**Zonas seguras:** el 15 % superior, el 20 % inferior y el 15 % derecho quedan libres de texto. Se comprueba con `--safe` (ver `render/foto_*.png`).

---

## FASE 4 — Producción técnica

```
berserk-serie/
├─ engine/
│  ├─ engine.js      motor SVG determinista: renderAt(t) → fotograma exacto
│  ├─ stage.html     lienzo 1080×1920 + fuentes (Bebas Neue, Poppins, Noto Sans JP)
│  ├─ render.mjs     Playwright → FFmpeg (H.264). Genera además audio/sfx.json
│  └─ fonts/
├─ tools/
│  ├─ tts_guia.py            voz guía Piper con pausas controladas
│  ├─ alinear_subtitulos.py  guion exacto + Whisper → palabras.json, bloques.json, .srt
│  └─ mezcla_audio.py        música procedural, 109 SFX y voz → mezcla
└─ parte-01/
   ├─ locucion.txt / locucion_tts.txt  guion limpio / guion con marcas [P]
   ├─ episodio.mjs                     storyboard ejecutable
   ├─ palabras.json · bloques.json · subtitulos.srt
   ├─ audio/  voz_guia_tts.wav · mezcla_guia.wav · sfx.json · voz_guia_lineas.json
   └─ render/ berserk_p01_animatic_720p.mp4 (en git) · _1080p.mp4 y foto_*.png (regenerables) · hoja_contacto.png
```

**Pipeline para la versión final (cuando des el visto bueno):**
1. **Locución humana.** Graba `locucion.txt` respetando las pausas.
2. `python tools/alinear_subtitulos.py parte-01/locucion.txt <whisper_words.json> parte-01` vuelve a sincronizar los subtítulos con tu voz. Después se desplazan los `t` de `episodio.mjs` si alguna frase cambia más de 0,2 s.
3. **Ilustración.** Sustituye las siluetas marcadoras por los personajes del canal: diseños propios en vector plano con contorno negro y sombreado a 2 tonos, sin calcar viñetas del manga. Basta con cambiar la capa `fig` por una capa `img` que apunte al SVG o PNG con el mismo anclaje en los pies.
4. `node engine/render.mjs parte-01`, luego `python tools/mezcla_audio.py …` y por último el mux con FFmpeg.
5. SFX de librería sobre los mismos tiempos de `audio/sfx.json`: whoosh grave, hit sub-bass, clang de acero, latido, pop o clic, riser y moneda.

---

## FASE 5 — Paquete de publicación

### Títulos / portada (gancho + «| Parte 1»)
1. **Lo vendieron por 3 monedas de plata con 9 años | Berserk Parte 1**. Portada: contador «3» plateado gigante y sello «VENDIDO».
2. **Mató al único padre que tuvo… con 11 años | Berserk Parte 1**. Portada: split diagonal y sello «DEFENSA PROPIA».
3. **Nació bajo un cadáver. Y fue lo menos malo | Berserk Parte 1**. Portada: árbol con soga, luna y lupa sobre el fardo.

### Descripción SEO
> La historia completa de Berserk en 12 partes, sin saltarse nada. Parte 1: la infancia de Guts, de Shisu y Gambino hasta su primer duelo con Griffith y la Banda del Halcón (Edad Dorada, vols. 3–4 de Kentaro Miura).
> ¿Quién crees que le hizo más daño a Guts: Gambino o Griffith? 👇

### Hashtags
`#Berserk #Guts #Griffith #KentaroMiura #EdadDorada #BandaDelHalcon #manga #anime #mangaespañol #animeespañol #historiasdeanime #resumenanime #seinen #fyp #parati`

### Comentario fijado
> En la Parte 2 Guts entra en la Banda del Halcón… y conoce a un inmortal que hace una profecía sobre Griffith. 🦅
> PD: ¿habías notado lo de la espalda? Hay un vídeo entero sobre todo lo que Guts va perdiendo sin que casi nadie lo note. ¿Lo queréis?

(Siembra la curiosidad nº 5 de la Etapa 2.)

### Checklist de calidad
- [x] Formato 1080×1920 · 30 fps · 87,4 s (rango 85–100 s)
- [x] 254 palabras (rango 215–255) · ~176 ppm, igual que las referencias
- [x] Cambio visual cada 2–4 s: 20 escenas y más de 60 eventos gráficos, con micro-animación constante
- [x] Gancho con cabecera bilingüe visible en el fotograma 0
- [x] Badge canónico en cada bloque · ⚠️ confirmar en el tomo los marcados en la Fase 1
- [x] Giro en 0:49,5 con corte seco de música de 0,3 s y riser previo
- [x] Bucle: la composición y la frase finales empalman con el 00:00
- [x] Zonas seguras 9:16 verificadas con superposición
- [x] Todos los puntos obligatorios de la Hoja de Ruta de la Parte 1 cubiertos
- [ ] Pendiente: voz humana, ilustración final de personajes y SFX de librería
