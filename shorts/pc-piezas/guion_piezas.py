"""Guion: cómo funciona un PC y qué hace cada pieza (analogía de la cocina, con modelos y precios) -> guion/guion.json

Precios aproximados en tiendas españolas, finales de noviembre de 2026 (mismas fuentes que el vídeo del PC calidad-precio;
disipador: LDLC / comparadores, 35-42 €).
En "voz" van las grafías que el sintetizador pronuncia bien (números en letra, nombres de modelo cortos).
"""
import json

S = []


def s(pose, texto, voz, clave, vis, **p):
    S.append({"id": f"s{len(S) + 1}", "pose": pose, "texto": texto, "voz": voz or texto, "clave": clave, "vis": vis, "p": p})


ROWS = [["CPU", "AMD Ryzen 5 7500F", "≈130 €"], ["DISIPADOR", "Thermalright PA120 SE", "≈40 €"],
        ["PLACA", "MSI B650 Gaming Plus WiFi", "≈160 €"], ["RAM", "Kingston FURY 2×8 GB", "≈400 €"],
        ["GRÁFICA", "Sapphire Pulse RX 9060 XT", "≈700 €"], ["SSD", "Kingston NV3 1 TB", "≈145 €"],
        ["FUENTE", "Corsair RM650e 80+ Gold", "≈85 €"], ["CAJA", "Montech XR", "≈75 €"]]

s("piensa+", "¿Sabes qué pasa dentro de tu PC cuando abres un juego?", "¿Sabes qué pasa dentro de tu pecé cuando abres un juego?",
  ["pasa", "dentro", "juego?"], "board", part="all", label="¿QUÉ PASA AQUÍ DENTRO?")
s("explica", "Hoy te explico qué hace cada pieza, con modelos reales y lo que cuestan.", None, ["cada", "pieza,", "cuestan."], "title",
  text="PIEZA A PIEZA", kicker="CÓMO FUNCIONA UN PC")
s("vamos", "Y para que se entienda fácil, imagina que tu PC es la cocina de un restaurante.",
  "Y para que se entienda fácil, imagina que tu pecé es la cocina de un restaurante.", ["cocina", "restaurante."], "title",
  text="TU PC ES UNA COCINA", kicker="LA IDEA")
# --- procesador
s("senala-arriba", "Primero, el procesador: es el jefe de cocina.", None, ["procesador:", "jefe"], "board", part="cpu",
  label="CPU = JEFE DE COCINA")
s("explica", "Lee cada orden y decide qué hay que hacer, miles de millones de veces por segundo.", None,
  ["orden", "decide", "millones"], "pipeline", steps=["ORDEN", "CPU DECIDE", "RESULTADO"], kicker="MILES DE MILLONES POR SEGUNDO",
  at=[2, 5, 9])
s("emocionado", "Un Ryzen 5 7500F cuesta unos 130 €. Tiene seis núcleos: como seis cocineros a la vez.",
  "Un Ryzen cinco, setenta y cinco cero cero efe, cuesta unos ciento treinta euros. Tiene seis núcleos: como seis cocineros a la vez.",
  ["7500F", "130", "seis", "núcleos:"], "chip", name="Ryzen 5 7500F", spec="6 núcleos · AM5", tag="CPU", price="≈130 €")
# --- refrigeración (va con el procesador)
s("encoge", "Y como el jefe trabaja tanto, se calienta: por eso lleva encima un extractor, el disipador.", None,
  ["calienta:", "extractor,", "disipador."], "board", part="cool", label="DISIPADOR = EXTRACTOR")
s("explica", "Uno bueno, como este Thermalright, ronda los 40 €.", "Uno bueno, como este Térmalrait, ronda los cuarenta euros.",
  ["Thermalright,", "40"], "part", kind="cooler", name="Peerless Assassin 120 SE", brand="THERMALRIGHT", spec="2 ventiladores · 6 heatpipes",
  price="≈40 €")
# --- RAM
s("senala-lado", "La memoria RAM es la encimera: donde se pone lo que estás usando ahora mismo.", None, ["RAM", "encimera:", "ahora"],
  "board", part="ram", label="RAM = ENCIMERA")
s("explica", "Cuanta más encimera, más cosas a la vez. Para jugar, dieciséis gigas van bien.", None, ["más", "encimera,", "dieciséis"], "ram",
  phase=1, model="Kingston FURY Beast 2×8 GB DDR5-6000 · ≈400 €")
s("para", "Pero ojo: cuando apagas el PC, la encimera se vacía.", "Pero ojo: cuando apagas el pecé, la encimera se vacía.",
  ["apagas", "vacía."], "warning", text="SE BORRA", sub="la RAM se vacía al apagar")
# --- almacenamiento
s("senala-arriba", "Por eso existe el almacenamiento: la despensa.", None, ["almacenamiento:", "despensa."], "board", part="ssd",
  label="SSD = DESPENSA")
s("explica", "Ahí se guarda todo aunque apagues. Un SSD Kingston de 1 TB cuesta unos 145 €.",
  "Ahí se guarda todo, aunque apagues. Un ese ese de Kingston, de un tera, cuesta unos ciento cuarenta y cinco euros.",
  ["guarda", "SSD", "145"], "part", kind="ssd", name="NV3 · 1 TB", brand="KINGSTON", spec="M.2 NVMe · hasta 6.000 MB/s", price="≈145 €")
s("sorpresa", "Y es muchísimo más rápido que un disco duro de los de antes.", None, ["muchísimo", "rápido", "disco"], "versus",
  l="DISCO DURO", r="SSD NVMe", mid="vs", lp="≈150 MB/s", rp="≈6.000 MB/s", sub="hasta 40 veces más rápido")
# --- gráfica
s("senala-lado", "La tarjeta gráfica es el chef que emplata: dibuja cada imagen que ves.", None, ["gráfica", "emplata:", "imagen"],
  "board", part="gpu", label="GPU = CHEF QUE EMPLATA")
s("emocionado", "En un juego a sesenta fotogramas por segundo, dibuja sesenta imágenes cada segundo.", None,
  ["sesenta", "fotogramas", "imágenes"], "badges", items=[["60", "FPS"], ["1080p", "2 M píxeles"], ["×60", "cada segundo"], ["GPU", "miles de núcleos"]])
s("explica", "Una Radeon 9060 XT de 16 GB anda ahora por los 700 €.",
  "Una Radeon noventa sesenta equis te, de dieciséis gigas, anda ahora por los setecientos euros.", ["Radeon", "700"], "part",
  kind="gpu", name="RX 9060 XT · 16 GB", brand="SAPPHIRE PULSE", spec="16 GB GDDR6", price="≈700 €")
# --- placa base
s("vamos", "Todo esto va conectado a la placa base: los pasillos de la cocina.", None, ["placa", "base:", "pasillos"], "board", part="bus",
  label="PLACA = PASILLOS")
s("explica", "Por ella viajan los datos entre las piezas. Una MSI B650 cuesta unos 160 €.",
  "Por ella viajan los datos entre las piezas. Una eme ese i, be seiscientos cincuenta, cuesta unos ciento sesenta euros.",
  ["datos", "MSI", "160"], "part", kind="board", name="B650 Gaming Plus WiFi", brand="MSI", spec="socket AM5 · DDR5 · WiFi", price="≈160 €")
# --- fuente
s("senala-arriba", "La fuente de alimentación es la electricidad: reparte la energía a cada pieza.", None,
  ["fuente", "electricidad:", "energía"], "board", part="psu", label="FUENTE = ELECTRICIDAD")
s("para", "Y aquí, mejor no ahorrar: una buena, como esta Corsair de 650 W, ronda los 85 €.",
  "Y aquí, mejor no ahorrar: una buena, como esta Corsair de seiscientos cincuenta vatios, ronda los ochenta y cinco euros.",
  ["ahorrar:", "Corsair", "85"], "part", kind="psu", name="RM650e · 650 W", brand="CORSAIR", spec="80+ Gold · modular", price="≈85 €")
# --- caja
s("explica", "Y la caja es el local: lo protege todo y mueve el aire. Una caja Montech, por unos 75 €.",
  "Y la caja es el local: lo protege todo, y mueve el aire. Una caja Móntek, por unos setenta y cinco euros.",
  ["caja", "local:", "aire.", "75"], "part", kind="case", name="XR", brand="MONTECH", spec="ATX · 3 ventiladores", price="≈75 €")
# --- todo junto
s("vamos", "Ahora, todo junto: abres un juego, y sale de la despensa a la encimera.", None, ["juego,", "despensa", "encimera."],
  "pipeline", steps=["SSD", "RAM", "CPU"], kicker="ASÍ SE ABRE UN JUEGO", at=[3, 9, 12])
s("explica", "El jefe da las órdenes, y la gráfica lo dibuja en tu pantalla.", None, ["órdenes,", "gráfica", "pantalla."], "pipeline",
  steps=["CPU", "GPU", "PANTALLA"], kicker="…Y LLEGA A TU PANTALLA", at=[1, 6, 10])
s("encoge", "Y si una pieza se queda corta, frena a todas las demás: es el famoso cuello de botella.", None,
  ["corta,", "frena", "cuello", "botella."], "warning", text="CUELLO DE BOTELLA", sub="la pieza más lenta frena al resto")
s("emocionado", "Con todas estas piezas, el PC entero sale por unos 1.735 €.", "Con todas estas piezas, el pecé entero sale por unos mil setecientos treinta y cinco euros.",
  ["PC", "entero", "1.735"], "build", rows=ROWS, show=[0, 1, 2, 3, 4, 5, 6, 7], total="≈1.735 €", reveal_total=True,
  title="EL PC DE ESTE VÍDEO · NOV 2026")
s("saluda", "¿Qué pieza quieres que te explique más a fondo? Dímelo en comentarios.", None, ["pieza", "comentarios."], "comments",
  placeholder="Explícame…", wishes=["La gráfica", "El procesador", "La placa base"])
s("vamos", "Y sígueme en MarceTech para entender la tecnología sin complicaciones.",
  "Y sígueme en Marce Tec, para entender la tecnología sin complicaciones.", ["MarceTech"], "endcard", canal="MarceTech")

json.dump(S, open("guion/guion.json", "w"), ensure_ascii=False, indent=1)
bad = [(x["id"], c) for x in S for c in x["clave"] if c not in x["texto"].split()]
print(len(S), "frases,", sum(len(x["texto"].split()) for x in S), "palabras", "| claves no encontradas:", bad)
assert not any(" IA" in x["voz"] for x in S)
