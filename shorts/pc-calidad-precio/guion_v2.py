"""Guion v2 (conversacional, con modelos y precios) -> guion/guion.json

Las grafías habladas de modelos están en PRON para cambiarlas en un sitio si el
experimento de voz encuentra una forma que se pronuncie mejor.
"""
import json
import sys

PRON = {
    "RX": "erre equis noventa sesenta equis te",
    "RTX": "erre te equis cincuenta sesenta ti",
    "CPU": "Raizen cinco siete mil quinientos efe",
    "AM5": "a eme cinco",
}
if len(sys.argv) > 1:
    PRON.update(json.loads(sys.argv[1]))
RX, RTX, CPU, AM5 = PRON["RX"], PRON["RTX"], PRON["CPU"], PRON["AM5"]

S = []


def s(pose, texto, voz, clave, vis, **p):
    S.append({"id": f"s{len(S) + 1}", "pose": pose, "texto": texto, "voz": voz or texto, "clave": clave, "vis": vis, "p": p})


ROWS = [["CPU", "AMD Ryzen 5 7500F", "≈130 €"], ["PLACA", "MSI B650 Gaming Plus WiFi", "≈160 €"],
        ["RAM", "Kingston FURY 2×8 GB DDR5", "≈400 €"], ["GRÁFICA", "Sapphire Pulse RX 9060 XT", "≈700 €"],
        ["SSD", "Kingston NV3 1 TB", "≈145 €"], ["FUENTE", "Corsair RM650e 80+ Gold", "≈85 €"], ["CAJA", "Montech XR", "≈75 €"]]

s("sorpresa+", "¿Montar un PC en 2026? Prepárate, porque cuesta muchísimo más que hace un año.",
  "¿Montar un pecé en dos mil veintiséis? Prepárate, porque cuesta muchísimo más que hace un año.", ["2026?", "muchísimo", "más"], "pricehook")
s("explica", "Pero tranquilo, que te voy a enseñar a sacarle el máximo a cada euro.", None, ["máximo", "euro."], "title",
  text="CADA EURO CUENTA", kicker="GUÍA CALIDAD-PRECIO 2026")
s("piensa", "Primero: ¿por qué está todo tan caro?", None, ["¿por", "qué"], "question", text="¿POR QUÉ?")
s("explica", "Pues por la inteligencia artificial.", None, ["inteligencia", "artificial."], "cube", label="IA", side="")
s("senala-lado", "Los centros de datos están comprando memoria a lo bestia…", "Los centros de datos están comprando memoria a lo bestia...",
  ["centros", "datos", "memoria", "bestia…"], "datacenter")
s("encoge", "…y los fabricantes les venden a ellos primero. A nosotros nos llega lo que sobra.",
  "y los fabricantes les venden a ellos primero. A nosotros, nos llega lo que sobra.", ["primero.", "sobra."], "pipeline",
  steps=["FÁBRICA", "CENTROS IA", "TU PC"], kicker="QUIÉN COMPRA PRIMERO", at=[1, 5, 12])
s("sorpresa", "Mira: 32 GB de RAM DDR5 costaban unos 100 € en 2025.",
  "Mira: treinta y dos gigas de RAM de de erre cinco costaban unos cien euros en dos mil veinticinco.", ["32", "GB", "100", "€"], "pricechart",
  item="RAM DDR5 · 32 GB", old="~100 €", oldlbl="2025", new="450–650 €", newlbl="HOY", phase=1)
s("facepalm+", "Hoy, en tiendas españolas, están entre 450 y 650 €. Una locura.",
  "Hoy, en tiendas españolas, están entre cuatrocientos cincuenta y seiscientos cincuenta euros. Una locura.", ["450", "650"], "pricechart",
  item="RAM DDR5 · 32 GB", old="~100 €", oldlbl="2025", new="450–650 €", newlbl="HOY", phase=2)
s("encoge", "Con las gráficas, igual: la Radeon 9060 XT de 16 GB salió por unos 400 €…",
  f"Con las gráficas, igual: la {RX}, de dieciséis gigas, salió por unos cuatrocientos euros...", ["gráficas,", "400"], "pricechart",
  item="RX 9060 XT · 16 GB", old="~400 €", oldlbl="LANZAMIENTO", new="≈700 €", newlbl="HOY", phase=1)
s("sorpresa+", "…y ahora, nueva, anda por los 700.", "y ahora, nueva, anda por los setecientos.", ["700."], "pricechart",
  item="RX 9060 XT · 16 GB", old="~400 €", oldlbl="LANZAMIENTO", new="≈700 €", newlbl="HOY", phase=2)
s("para", "Así que vamos a lo importante: cinco reglas para no tirar el dinero.", None, ["cinco", "reglas"], "title",
  text="NO TIRES EL DINERO", kicker="5 REGLAS")
s("senala-arriba", "Regla uno: si es para jugar, la gráfica es lo que más importa.", None, ["Regla", "uno:", "gráfica"], "title",
  text="LA GRÁFICA MANDA", kicker="REGLA 1")
s("explica", "Dedícale más o menos el cuarenta por ciento del presupuesto.", None, ["cuarenta", "ciento"], "budget")
s("senala-arriba", "Regla dos: no te hace falta el procesador más caro.", None, ["Regla", "dos:", "procesador"], "title",
  text="CPU SUFICIENTE", kicker="REGLA 2")
s("explica", "Un Ryzen 5 7500F, que ronda los 130 €, mueve prácticamente cualquier juego.",
  f"Un {CPU}, que ronda los ciento treinta euros, mueve prácticamente cualquier juego.", ["7500F,", "130"], "chip",
  name="Ryzen 5 7500F", spec="6 núcleos · AM5", tag="CPU", price="≈130 €")
s("vamos", "Y como va en la plataforma AM5, mañana puedes cambiar solo el procesador.",
  f"Y como va en la plataforma {AM5}, mañana puedes cambiar solo el procesador.", ["AM5,", "procesador."], "pipeline",
  steps=["HOY: 7500F", "PLACA AM5", "MAÑANA: OTRA CPU"], kicker="ACTUALIZA SIN CAMBIAR TODO", at=[0, 6, 10])
s("senala-arriba", "Regla tres: con la RAM por las nubes, no te pases.", None, ["Regla", "tres:", "RAM"], "title", text="RAM JUSTA", kicker="REGLA 3")
s("explica", "Dieciséis gigas en dos módulos van sobrados para la mayoría de juegos.", None, ["Dieciséis", "dos", "módulos"], "ram",
  phase=1, model="Kingston FURY Beast 2×8 GB DDR5-6000 · ≈400 €")
s("emocionado", "Y cuando bajen los precios, amplías a treinta y dos.", None, ["bajen", "treinta", "dos."], "ram", phase=2)
s("senala-arriba", "Regla cuatro: en la gráfica, busca dieciséis gigas de memoria.", None, ["Regla", "cuatro:", "dieciséis"], "title",
  text="16 GB DE VRAM", kicker="REGLA 4")
s("encoge", "Las de ocho se quedan cortas en muchos juegos nuevos.", None, ["ocho", "cortas"], "warning", text="8 GB", sub="se quedan cortos")
s("explica", "Ahora mismo, la mejor opción es la Radeon 9060 XT de 16 GB, por unos 700 €.",
  f"Ahora mismo, la mejor opción es la {RX}, de dieciséis gigas, por unos setecientos euros.", ["mejor", "700"], "chip",
  name="RX 9060 XT", spec="16 GB GDDR6", tag="MEJOR VALOR", price="≈700 €")
s("para", "La de Nvidia, la RTX 5060 Ti, rinde algo más, pero suele ser bastante más cara.",
  "La de Nvidia, la erre te equis cincuenta sesenta ti, rinde algo más... pero suele ser bastante más cara.", ["rinde", "más", "cara."], "versus",
  l="RX 9060 XT", r="RTX 5060 Ti", mid="≈", lp="≈700 €", rp="≈800 €+", sub="+ rendimiento · + precio")
s("senala-arriba", "Y regla cinco: mira gráficas reacondicionadas con garantía.", "Y regla cinco: mira gráficas re-acondicionadas, con garantía.", ["regla", "cinco:", "reacondicionadas"], "title",
  text="REACONDICIONADOS", kicker="REGLA 5")
s("emocionado", "Pueden salir muchísimo más baratas que una nueva.", None, ["muchísimo", "baratas"], "badges",
  items=[["✓", "con garantía"], ["−€", "más barata"], ["2ª", "vida útil"], ["OJO", "tienda fiable"]])
s("piensa", "Ah, y compara siempre con PCs ya montados: a veces salen más baratos que por piezas.",
  "Ah, y compara siempre con pecés ya montados: a veces salen más baratos que por piezas.", ["compara", "montados:", "baratos"], "versus",
  l="POR PIEZAS", r="PREMONTADO", mid="?")
s("vamos", "Vale, pues con todo esto, este es el PC que yo me montaría.", "Vale, pues con todo esto, este es el pecé que yo me montaría.",
  ["PC", "montaría."], "title", text="MI PC RECOMENDADO", kicker="CALIDAD-PRECIO")
s("explica", "De procesador, el Ryzen que te decía. De placa, una MSI B650. Y de RAM, dieciséis gigas de Kingston.",
  "De procesador, el Ryzen que te decía. De placa, una eme ese i, be seiscientos cincuenta. Y de RAM, dieciséis gigas de Kingston.",
  ["procesador,", "placa,", "RAM,"], "build", rows=ROWS, show=[0, 1, 2], total="≈1.700 €")
s("emocionado", "De gráfica, la Sapphire Pulse de 16 GB, y un SSD Kingston de 1 TB.",
  "De gráfica, la Safáier Puls de dieciséis gigas, y un ese ese de Kingston, de un tera.", ["gráfica,", "SSD"], "build",
  rows=ROWS, show=[3, 4], total="≈1.700 €")
s("explica", "Y para terminar, fuente Corsair y caja Montech.", "Y para terminar, fuente Corsair, y caja Móntek.",
  ["fuente", "caja"], "build", rows=ROWS, show=[5, 6], total="≈1.700 €")
s("sorpresa+", "Total: unos 1.700 €.", "Total: unos mil setecientos euros.", ["1.700"], "build", rows=ROWS, show=[], total="≈1.700 €",
  reveal_total=True)
s("vamos", "Con él juegas muy bien en 1080p y con soltura en 1440p.",
  "Con él juegas muy bien en mil ochenta pe, y con soltura en mil cuatrocientos cuarenta pe.", ["1080p", "1440p."], "badges",
  items=[["1080p", "muy bien"], ["1440p", "con soltura"], ["AM5", "ampliable"], ["16 GB", "de VRAM"]])
s("senala-arriba", "Último consejo: aunque veas ofertas, no compres por impulso.", None, ["ofertas,", "impulso."], "warning",
  text="OJO", sub="no compres por impulso")
s("explica", "Mira el historial de precios, que muchas ofertas no son tan buenas como parecen.", None, ["historial", "ofertas"], "history")
s("para", "Y recuerda: los precios cambian cada semana, así que compruébalos antes de comprar.", None, ["cambian", "compruébalos"], "warning",
  text="PRECIOS", sub="aprox. en España · finales de nov. 2026")
s("saluda", "¿Cuál es tu presupuesto? Déjalo en comentarios y te ayudo a elegir.", None, ["presupuesto?", "comentarios"], "comments",
  placeholder="Mi presupuesto es…", wishes=["600 €", "1.000 €", "1.500 €"])
s("vamos", "Y sígueme en MarceTech para más guías como esta.", "Y sígueme en Marce Tec, para más guías como esta.", ["MarceTech"], "endcard",
  canal="MarceTech")

json.dump(S, open("guion/guion.json", "w"), ensure_ascii=False, indent=1)
bad = [(x["id"], c) for x in S for c in x["clave"] if c not in x["texto"].split()]
print(len(S), "frases,", sum(len(x["texto"].split()) for x in S), "palabras", "| claves no encontradas:", bad)
