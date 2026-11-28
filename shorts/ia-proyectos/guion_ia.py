"""Guion: 5 proyectos que puedes hacer hoy con IA (conversacional, con herramientas y precios)."""
import json

S = []


def s(pose, texto, voz, clave, vis, **p):
    S.append({"id": f"s{len(S) + 1}", "pose": pose, "texto": texto, "voz": voz or texto, "clave": clave, "vis": vis, "p": p})


s("sorpresa+", "¿Sabías que hoy puedes tener tu propio asistente de inteligencia artificial trabajando para ti las veinticuatro horas?", None,
  ["asistente", "inteligencia", "veinticuatro", "horas?"], "chat", title="Mi agente",
  msgs=[["yo", "¿Qué tengo hoy?"], ["bot", "Reunión a las 10 y 3 correos importantes 📌".replace(" 📌", "")], ["yo", "Resúmemelos"], ["bot", "Hecho ✓"]])
s("explica", "Te enseño cinco proyectos que puedes montar ahora mismo, y lo que cuestan.", None, ["cinco", "proyectos", "cuestan."],
  "title", text="5 PROYECTOS CON IA", kicker="EN 2026")
s("senala-arriba", "Proyecto uno: tu propio agente personal.", None, ["Proyecto", "uno:", "agente"], "title", text="AGENTE PERSONAL", kicker="PROYECTO 1")
s("explica", "Le escribes por Telegram o WhatsApp, y te organiza la agenda, te resume correos o te busca información.",
  "Le escribes por Telegram o Guasap, y te organiza la agenda, te resume correos, o te busca información.",
  ["Telegram", "WhatsApp,", "agenda,", "correos"], "chat", title="Agente · Telegram",
  msgs=[["yo", "Apúntame dentista el jueves"], ["bot", "Listo: jueves 17:00 ✓"], ["yo", "¿Algún correo urgente?"], ["bot", "Sí, uno de tu banco. Te lo resumo:"]])
s("piensa", "Herramientas como OpenClaw lo hacen posible: es de código abierto, y por detrás puedes usar Claude, GPT o Gemini.",
  "Herramientas como Open Clo lo hacen posible: es de código abierto, y por detrás puedes usar Clod, Chat ge pe te, o Yémini.",
  ["OpenClaw", "código", "abierto,"], "badges", items=[["OpenClaw", "código abierto"], ["Claude", "Anthropic"], ["GPT", "OpenAI"], ["Gemini", "Google"]])
s("senala-lado", "Y si lo conectas con n8n, hace cosas de verdad: manda emails, guarda archivos o publica en redes.",
  "Y si lo conectas con ene ocho ene, hace cosas de verdad: manda emails, guarda archivos, o publica en redes.",
  ["n8n,", "emails,", "archivos", "redes."], "pipeline", steps=["TÚ", "AGENTE", "n8n"], kicker="EL AGENTE DECIDE, n8n EJECUTA", at=[3, 9, 15])
s("explica", "¿Y cuánto cuesta? El software es gratis: pagas el modelo que uses y, si lo quieres siempre encendido, un servidor pequeño.",
  "¿Y cuánto cuesta? El software es gratis: pagas el modelo que uses, y si lo quieres siempre encendido, un servidor pequeño.",
  ["gratis:", "modelo", "servidor"], "build", title="AGENTE PERSONAL · COSTES",
  rows=[["AGENTE", "OpenClaw", "gratis"], ["AUTOMAT.", "n8n autoalojado", "gratis"], ["AUTOMAT.", "n8n Cloud Starter", "20 €/mes"],
        ["IA", "Claude Pro / ChatGPT Plus", "≈22 €/mes"], ["IA", "API de pago por uso", "variable"]], show=[0, 1, 2, 3, 4])
s("senala-arriba", "Proyecto dos: un canal hecho con inteligencia artificial, como este.", None, ["Proyecto", "dos:", "canal"], "title", text="CANAL CON IA", kicker="PROYECTO 2")
s("emocionado", "Guion investigado, voz sintética, animaciones hechas con código y un personaje propio.", None, ["Guion", "voz", "animaciones", "personaje"],
  "pipeline", steps=["GUION", "VOZ IA", "VÍDEO"], kicker="ASÍ SE HACE ESTE VÍDEO", at=[0, 3, 6])
s("para", "Pero ojo: YouTube no te desmonetiza por usar inteligencia artificial, sino por subir contenido repetitivo o sin valor.",
  "Pero ojo: Yutub no te desmonetiza por usar inteligencia artificial, sino por subir contenido repetitivo, o sin valor.", ["repetitivo", "valor."], "warning",
  text="OJO", sub="contenido repetitivo = sin monetizar")
s("explica", "Para monetizar necesitas mil suscriptores y cuatro mil horas, o diez millones de vistas en Shorts en noventa días.", None,
  ["mil", "suscriptores", "diez", "millones"], "badges", items=[["1.000", "suscriptores"], ["4.000 h", "de visualización"], ["10 M", "vistas en Shorts"], ["90", "días"]])
s("explica", "Y una voz realista de ElevenLabs cuesta desde seis dólares al mes, aunque también hay opciones gratis.",
  "Y una voz realista de Ílevenlabs cuesta desde seis dólares al mes, aunque también hay opciones gratis.", ["ElevenLabs", "seis", "gratis."], "build",
  title="CANAL CON IA · COSTES", rows=[["VOZ", "ElevenLabs Starter", "6 $/mes"], ["AVATAR", "HeyGen Creator", "29 $/mes"],
                                       ["VOZ", "IA local (Chatterbox)", "gratis"], ["VÍDEO", "HyperFrames / Remotion", "gratis"]], show=[0, 1, 2, 3])
s("senala-arriba", "Proyecto tres: una casa inteligente, con todo en local y sin nube.", None, ["Proyecto", "tres:", "casa"], "title", text="CASA CON IA LOCAL", kicker="PROYECTO 3")
s("explica", "Con Home Assistant y Ollama, un modelo en tu propio ordenador entiende lo que le dices y controla luces, enchufes o la calefacción.",
  "Con Jom Asístant y Olama, un modelo en tu propio ordenador entiende lo que le dices, y controla luces, enchufes, o la calefacción.",
  ["Home", "Ollama,", "luces,"], "pipeline", steps=["TU VOZ", "OLLAMA", "HOME ASSISTANT"], kicker="TODO EN TU CASA", at=[0, 3, 15])
s("emocionado", "Todo se queda en tu casa: más privacidad y sin cuotas.", None, ["privacidad", "cuotas."], "badges",
  items=[["🔒".replace("🔒", "100%"), "privado"], ["0 €", "sin cuotas"], ["OFF", "sin internet"], ["OPEN", "código abierto"]])
s("explica", "Te vale un mini PC o una Raspberry Pi 5, que ahora anda entre ciento cincuenta y doscientos treinta euros.",
  "Te vale un mini pecé, o una Ráspberri Pai cinco, que ahora anda entre ciento cincuenta y doscientos treinta euros.",
  ["Raspberry", "ciento", "cincuenta"], "chip", name="Raspberry Pi 5", spec="8 GB RAM", tag="HARDWARE", price="≈150–230 €")
s("senala-arriba", "Proyecto cuatro: tu propio chat de inteligencia artificial, privado y gratis.", None, ["Proyecto", "cuatro:", "privado"], "title", text="TU CHATGPT PRIVADO", kicker="PROYECTO 4")
s("explica", "Con Ollama y Open WebUI ejecutas modelos como Llama, Qwen o Gemma en tu PC, sin conexión.",
  "Con Olama y Open web iu ai, ejecutas modelos como Llama, Kuen, o Yema, en tu pecé, sin conexión.", ["Ollama", "Llama,", "Qwen", "Gemma"],
  "badges", items=[["Llama", "Meta"], ["Qwen", "Alibaba"], ["Gemma", "Google"], ["WebUI", "interfaz"]])
s("encoge", "Eso sí, para que vaya fluido conviene una gráfica con bastante memoria, como la del vídeo anterior.", None, ["gráfica", "memoria,"], "chip",
  name="RX 9060 XT", spec="16 GB VRAM", tag="RECOMENDADA", price="≈700 €")
s("senala-arriba", "Y proyecto cinco: ganar dinero ayudando a negocios con inteligencia artificial.", None, ["proyecto", "cinco:", "dinero"], "title", text="SERVICIOS CON IA", kicker="PROYECTO 5")
s("explica", "Muchos negocios pequeños pagan por automatizar sus redes, atender clientes con un chatbot o crear contenido.", None,
  ["redes,", "chatbot", "contenido."], "checklist", items=["Gestión de redes", "Chatbot de atención", "Creación de contenido"], mark="€")
s("vamos", "Con un solo cliente fijo, ya cubres de sobra lo que cuestan las herramientas.", None, ["cliente", "fijo,", "sobra"], "versus",
  l="HERRAMIENTAS", r="1 CLIENTE", mid="<", lp="≈50 €/mes", rp="cuota mensual")
s("piensa", "¿Cuál montarías tú primero? Te leo en comentarios.", None, ["primero?", "comentarios."], "comments",
  placeholder="Yo montaría…", wishes=["Agente personal", "Canal con IA", "Casa con IA"])
s("vamos", "Y sígueme en MarceTech para más proyectos como estos.", "Y sígueme en Marce Tec, para más proyectos como estos.", ["MarceTech"], "endcard", canal="MarceTech")

json.dump(S, open("guion/guion.json", "w"), ensure_ascii=False, indent=1)
bad = [(x["id"], c) for x in S for c in x["clave"] if c not in x["texto"].split()]
print(len(S), "frases,", sum(len(x["texto"].split()) for x in S), "palabras | claves no encontradas:", bad)
