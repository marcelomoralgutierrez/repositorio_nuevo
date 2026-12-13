# BERSERK · PARTE 2 — «La Banda del Halcón y la profecía» (Edad Dorada II)

> Etapa 1 · Historia completa en 12 partes · Vertical 9:16 · 1080×1920 · 30 fps · **87,4 s** · **246 palabras**

Cierre de la Parte 1 → gancho de la Parte 2: *«Otro hombre más le ofrece un hogar. Y por eso…»* → *«Todos los que seguían a Griffith estaban condenados desde el primer día.»*

---

## FASE 0 — Qué se ha hecho en este turno

- **Mismo sistema que la Parte 1** (motor SVG + Playwright + FFmpeg, voz guía TTS, subtítulos alineados con Whisper, mezcla con SFX procedurales). Todo se renderiza con `npm run render -- parte-02`.
- **Siluetas nuevas** en `public/characters/`: `judeau.png`, `pippin.png`, `corkus.png` y `zodd.png`. Son arquetipos originales (lanzador de cuchillos con bandolera, gigante con escudo redondo, fanfarrón con rodela y sable, coloso encapuchado con mantón de púas). Se reconocen por la **etiqueta de nombre** con color fijo, no por parecerse a ningún diseño existente.
- **Iconos genéricos nuevos** en el motor: corona (se agrieta) y amuleto en forma de huevo. El amuleto es una gema roja sin rostro: es un icono, no una réplica del objeto del manga.
- **Fuente japonesa ampliada** con los glifos de las cabeceras nuevas.

---

## FASE 1 — Verificación canónica

| Hecho del guion | Fuente | Confianza |
|---|---|---|
| Guts se une a la Banda del Halcón tras perder el duelo con Griffith | Resumen de la Edad Dorada (TV Tropes) | ✅ |
| Griffith le da el mando de la vanguardia | Hoja de ruta de la serie | ⚠️ Confirmar en el tomo (vol. 4) el cargo exacto |
| Casca lo detesta | Fichas de personaje (TV Tropes) | ✅ |
| Judeau y Pippin lo acogen; Corkus tarda más (más tarde intenta robarle) | Ficha de la Banda del Halcón (TV Tropes) | ✅ para Corkus. ⚠️ El trato inicial de Judeau y Pippin hay que confirmarlo en el tomo |
| Guerra de cien años de Midland contra el Imperio Tudor | Resúmenes de la Edad Dorada | ✅ guerra. ⚠️ confirmar el nombre «Imperio Tudor» en el tomo |
| Nosferatu Zodd, demonio inmortal, aparece en un campo de batalla y derrota a Guts | Wikiwand (Zodd), TV Tropes | ✅ |
| Zodd ve el Behelit de Griffith y se detiene | Wikiwand, MyAnimeList | ✅ |
| Zodd avisa a Guts: si el sueño de Griffith muere, será su perdición | Wikiwand (Zodd) | ✅ |
| Guts sobrevive solo gracias al Behelit | TV Tropes (Golden Age Arc) | ✅ |
| Behelit presentado en el vol. 3; Zodd en el vol. 5 («Nosferatu Zodd», episodios 1–4) | EBSCO (desglose de tomos) | ✅ tomos. ⚠️ número de capítulo exacto del primer encuentro |

> Los badges citan **tomo**, no capítulo, porque los números de capítulo del encuentro con Zodd no se pudieron confirmar desde este entorno. Cuando los tengas, se cambia el texto del badge en `episodio.mjs`.

**Términos japoneses de las cabeceras:** 宿命 (destino) · 予言 (profecía) · 入団 (ingreso en la banda) · 先鋒 (vanguardia) · 仲間 (compañeros) · カスカ (Casca) · 鷹の団 (Banda del Halcón) · 百年戦争 (guerra de cien años) · 夢 (sueño) · ゾッド (Zodd) · 敗北 (derrota) · ベヘリット (Behelit) · 伏線 (presagio narrativo) · 怪物 (monstruo).

**Cobertura de la Hoja de Ruta (Parte 2):** Guts integrado como líder de vanguardia ✅ · tensión con Casca ✅ · amistad con Judeau, Pippin y Corkus ✅ · ascenso militar al servicio de Midland ✅ · encuentro con Zodd ✅ · Zodd ve el Behelit y lanza la profecía ✅ · cierre hacia la Parte 3 («si el sueño se rompe, todos pagarán con su vida») ✅.

**Definiciones de conceptos:** Behelit → «un amuleto con forma de huevo» (dicho y mostrado con la lupa). Zodd → «un demonio inmortal» (dicho y con el sello INMORTAL).

---

## FASE 2 — Guion maestro (246 palabras · voz 86,6 s · vídeo 87,4 s)

Tiempos de la voz guía. Las **negritas** marcan el énfasis.

**GANCHO (0:00–0:06)**
`0:00` Todos los que seguían a **Griffith** estaban **condenados** desde el primer día. `[PAUSA 0.3s]`
`0:03` Un **monstruo** se lo dijo a la cara. `[PAUSA 0.3s]`

**PLANTEAMIENTO (0:06–0:25)**
`0:06` **Guts** se une a la Banda del Halcón, derrotado por su líder.
`0:10` Griffith le da el mando de la **vanguardia**. Un recién llegado, por encima de **veteranos**.
`0:15` **Casca**, la mano derecha de Griffith, lo **detesta**.
`0:18` **Judeau** y **Pippin** lo acogen enseguida. **Corkus** tarda más.
`0:22` Para ellos, Griffith es mucho más que un jefe.

**ESCALADA (0:25–0:41)**
`0:25` Con Guts al frente, la banda gana batalla tras batalla.
`0:28` Combaten para **Midland**, en su guerra de **cien años** contra el Imperio Tudor.
`0:32` De mercenarios sin nombre a la banda más temida del reino.
`0:36` Suben como nadie. Griffith los usa de escalera para su **sueño**: un reino propio.

**CLÍMAX + GIRO (0:41–0:55)**
`0:41` Todo parecía bajo control. `[PAUSA 0.3s — CORTE SECO DE MÚSICA]`
`0:43` **Pero entonces** aparece **Nosferatu Zodd**, un demonio **inmortal**.
`0:47` Arrasa el campo de batalla. Guts se enfrenta a él. Y **pierde**. `[PAUSA 0.3s]`
`0:52` Zodd levanta la espada para rematarlo.

**CONSECUENCIA Y DETALLE OCULTO (0:55–1:14)**
`0:55` Pero ve, en el cuello de Griffith, un **Behelit**: un amuleto con forma de huevo. Y **se detiene**. `[PAUSA 0.3s]`
`1:01` Zodd avisa a Guts: si el sueño de Griffith muere, será su **perdición**.
`1:05` No es una **amenaza**. Es un **aviso**. Los inmortales no necesitan mentir.
`1:10` Guts descubre que no todo se vence con una espada.
`1:13` Y hay un **detalle** que casi nadie nota: Guts sigue vivo solo por ese **colgante**.

**CIERRE + BUCLE (1:18–1:27)**
`1:18` **El resultado:** un enemigo que no es de este mundo. `[PAUSA 0.3s]`
`1:21` Si ese sueño se rompe, todos los que lo siguen **pagarán con su vida**. `[PAUSA 0.3s]`
`1:25` Y por eso…

**Recuento:** 246 palabras (rango 215–255 ✅) · voz 86,6 s · ~170 ppm como las referencias · vídeo 87,4 s ✅.

**Demostración del bucle:**
> «…Si ese sueño se rompe, todos los que lo siguen pagarán con su vida. Y por eso… **→ 00:00 →** todos los que seguían a Griffith estaban condenados desde el primer día.»

El final repite la composición del primer fotograma: Griffith al centro con la banda alrededor y la corona intacta. Antes, en el segundo 82,4, la corona se agrieta y la banda cae en silueta, así el final recompone lo que se rompió.

**Giro:** `Todo parecía bajo control.` (0:41,5) → micro-negro y corte seco de música (0:43,45–0:43,75) → `Pero entonces aparece Nosferatu Zodd`. El giro cae algo antes del 0:45 que marca la plantilla porque la primera mitad es más corta. Si grabas la voz con más pausas, se desplaza solo.

---

## FASE 3 — Storyboard (implementado en `episodio.mjs`)

| Tiempo | Locución | Cabecera JP / ES · Badge | Visual e infografía | SFX |
|---|---|---|---|---|
| 0:00–3,65 | Todos los que seguían… | 宿命 / CONDENADOS · `BERSERK · EDAD DORADA` | Griffith al centro, la banda en silueta de colores y una **corona** dorada que se **agrieta** en «condenados» | Hit, grieta, sacudida |
| 3,65–6,2 | Un monstruo se lo dijo… | 予言 / UNA ADVERTENCIA · `EDAD DORADA · VOL. 5` | Silueta colosal de Zodd en magenta, sin nombre todavía. **Sello «UN MONSTRUO»** | Whoosh, hit, sello |
| 6,2–10,04 | Guts se une… | 入団 / EL RECLUTA · `VOL. 4` | Guts entra deslizándose. Emblema de ave dorado. **Flujo** `DERROTADO → RECLUTA` | Whoosh, pops |
| 10,04–12,45 | Griffith le da el mando… | 先鋒 / LA VANGUARDIA | **Split** carmesí/oro. **Barra MANDO** 10 % → 100 % | Hit, barra |
| 12,45–15,17 | Un recién llegado… | 仲間 / POR ENCIMA DE VETERANOS | Guts al frente, veteranos en silueta. **Sello «RECIÉN LLEGADO»** | Sello |
| 15,17–18,02 | Casca lo detesta | カスカ / CASCA | Split carmesí/rosa. **Barra CONFIANZA** 50 % → 5 %. **Sello «LO DETESTA»** | Barra, sello |
| 18,02–22,39 | Judeau y Pippin… Corkus | 仲間 / LOS COMPAÑEROS | Tres personajes entran escalonados. **Flujo** `JUDEAU · PIPPIN · CORKUS` | 3 pops |
| 22,39–25,16 | Para ellos… | 鷹の団 / MÁS QUE UN JEFE | Griffith en el centro y la banda en silueta dorada. Emblema de ave | Whoosh |
| 25,16–28,44 | Con Guts al frente… | 先鋒 / GANAN SIN PARAR | **Flujo** `BATALLA → VICTORIA → BATALLA`. **Barra PRESTIGIO** | Pops, barra |
| 28,44–32,5 | Combaten para Midland… | 百年戦争 / GUERRA DE CIEN AÑOS | Split oro/ámbar con `MIDLAND` e `IMPERIO TUDOR`. **Contador 0 → 100 «AÑOS DE GUERRA»** | Ticks, pop |
| 32,5–35,83 | De mercenarios sin nombre… | 鷹の団 / LA BANDA MÁS TEMIDA | **Flujo** `SIN NOMBRE → LA MÁS TEMIDA`. **Barra FAMA** | Pops |
| 35,83–41,49 | Suben como nadie… | 夢 / UN REINO PROPIO | Griffith y una **corona** dorada. **Flujo** `LA BANDA → ESCALERA → UN REINO` | 3 pops |
| 41,49–43,73 | Todo parecía bajo control | 仲間 / TODO BAJO CONTROL | La banda al completo, relajada, luz cálida. **Riser** | Riser |
| 43,45–43,75 | *(silencio)* | — | **Negro de 0,3 s** | **Corte seco de música** |
| 43,73–47,39 | Pero entonces aparece… | ゾッド / NOSFERATU ZODD | Zodd aparece con fundido y explosión. **Sello «INMORTAL»** | Boom, hit |
| 47,39–51,39 | Arrasa… Guts se enfrenta | 百年戦争 / CAMPO DE BATALLA | Split carmesí/magenta. **Barras GUTS vs ZODD** al 100 % | Boom, clang |
| 51,39–52,87 | Y pierde | 敗北 / DERROTA | Guts cae. **Barra GUTS** 100 % → 6 %. **Sello «PIERDE»** | Hit, sello |
| 52,87–55,65 | Zodd levanta la espada… | ゾッド / EL REMATE | Zodd amenaza y un **tajo** lo corta en el último instante | Clang |
| 55,65–59,81 | …un Behelit… | ベヘリット / EL BEHELIT · `VOL. 3` | **Lupa** con una gema roja que late sobre el pecho de Griffith. Texto «AMULETO EN FORMA DE HUEVO» | Zoom, latidos |
| 59,81–61,47 | Y se detiene | ゾッド / SE DETIENE | Zodd congelado, **sello «SE DETIENE»** | Hit |
| 61,47–64,94 | Zodd avisa… | 予言 / LA PROFECÍA | Split carmesí/magenta. **Corona** que se **agrieta**. **Flujo** `SUEÑO ROTO → PERDICIÓN` | Grieta, pops |
| 64,94–67,81 | No es una amenaza… | 予言 / UN AVISO | **Tarjeta de giro**: «UNA AMENAZA» tachada → «UN AVISO» | Tachón, hit |
| 67,81–70,53 | Los inmortales… | ゾッド / NO NECESITA MENTIR | Zodd frontal. Texto «LOS INMORTALES NO MIENTEN» | Hit |
| 70,53–73,43 | Guts descubre… | 敗北 / NO TODO SE VENCE | Icono de espada tachado con una **X** | Pop, clang |
| 73,43–77,99 | …Guts sigue vivo… | 伏線 / DETALLE OCULTO · `PISTA · VOLVERÁ EN LA PARTE 4` | **Lupa** con la gema. **Sello «VIVO POR UN COLGANTE»** | Zoom, latidos, sello |
| 77,99–81,49 | El resultado… | 怪物 / EL RESULTADO | Silueta colosal de Zodd sobre Guts, diminuto. «NO ES DE ESTE MUNDO». Entra la capa de tensión | Hit |
| 81,49–85,41 | Si ese sueño se rompe… | 宿命 / CONDENADOS | Corona que se agrieta, la banda en silueta y **sello «PAGARÁN CON SU VIDA»** | Grieta, sello |
| 85,41–87,4 | Y por eso… | 宿命 / CONDENADOS | **Recomposición exacta del gancho**: corona intacta | — |

---

## FASE 4 — Producción

```
npm run render -- parte-02
→ parte-02/render/parte-02_final.mp4
```

Archivos propios de esta parte: `locucion.txt`, `locucion_tts.txt`, `palabras.json`, `bloques.json`, `subtitulos.srt`, `episodio.mjs`, `audio/` (voz guía, líneas, `sfx.json`).

Para usar tu propia voz: grábala siguiendo `locucion.txt`, saca los tiempos con Whisper, ejecuta `python tools/alinear_subtitulos.py parte-02/locucion.txt <whisper_words.json> parte-02` y renderiza con `npm run render -- parte-02 tu_voz.wav`.

---

## FASE 5 — Paquete de publicación

### Títulos / portada
1. **El monstruo que condenó a la Banda del Halcón | Berserk Parte 2**. Portada: silueta colosal magenta y corona agrietada.
2. **Guts perdió contra un inmortal… y lo salvó un colgante | Berserk Parte 2**. Portada: lupa con la gema roja y barra de GUTS casi vacía.
3. **Todos los que seguían a Griffith estaban condenados | Berserk Parte 2**. Portada: Griffith al centro, la banda en silueta y la corona rota.

### Descripción SEO
> La historia completa de Berserk en 12 partes. Parte 2: Guts entra en la Banda del Halcón, hace amigos y enemigos y conoce a Nosferatu Zodd, un demonio inmortal que ve el Behelit de Griffith y lanza una advertencia (Edad Dorada, vol. 4–5, Kentaro Miura).
> ¿Qué personaje de la banda es tu favorito: Guts, Casca, Judeau, Pippin o Corkus? 👇

### Hashtags
`#Berserk #Guts #Griffith #Casca #KentaroMiura #EdadDorada #BandaDelHalcon #Zodd #manga #anime #mangaespañol #resumenanime #seinen #fyp #parati`

### Comentario fijado
> En la Parte 3 Griffith le encarga a Guts un asesinato… y algo entre los dos empieza a romperse. 🦅
> PD: ¿habías notado lo del colgante? Hay un vídeo entero sobre cómo Griffith manipuló a toda la banda sin amenazarlos. ¿Lo queréis?

(Siembra la curiosidad nº 6 de la Etapa 2, «La ingeniería psicológica de Griffith».)

### Checklist de calidad
- [x] 1080×1920 · 30 fps · 87,4 s (rango 85–100 s)
- [x] 246 palabras (rango 215–255) · ~170 ppm
- [x] Cambio visual cada 2–4 s: 27 escenas con barras, flujos, sellos, lupas y contadores
- [x] Cabecera bilingüe y badge desde el fotograma 0
- [x] Giro con micro-negro y corte seco de música (0:43,45–0:43,75)
- [x] Bucle: el final recompone el fotograma 0
- [x] Etiquetas de nombre con color fijo y rol en la primera aparición
- [x] Conceptos definidos al aparecer (Behelit y Zodd)
- [x] Hoja de ruta de la Parte 2 cubierta al completo
- [ ] Pendiente: confirmar en el tomo los datos marcados con ⚠️, voz humana, SFX de librería e ilustración final de personajes
