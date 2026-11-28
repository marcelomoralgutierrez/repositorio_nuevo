# Investigación: proyectos que puedes hacer hoy con IA (nov. 2026)

## Agente personal de IA
- OpenClaw: agente personal de código abierto; se conecta a WhatsApp/Telegram y a un modelo (Anthropic por defecto, también GPT, Gemini, Llama). Para tenerlo siempre encendido: un VPS pequeño. Fuentes: fast.io, getopenclaw.ai, lobster.shahine.com (guías, no docs oficiales).
- Patrón habitual: el agente decide y n8n ejecuta (n8n: automatización visual, +400 integraciones). Proyectos: openclaw-n8n-stack (Docker), n8n-claw (agente dentro de n8n con Claude + PostgreSQL, por Telegram).
- Opción sin montar nada: asistentes tipo Claude Cowork.

## Canal automatizado con IA
- YouTube (2026): no desmonetiza por usar IA ni por no salir en cámara; sí por contenido repetitivo/intercambiable ("inauthentic content"). Hace falta perspectiva propia, dirección editorial y variedad. Personajes IA en temas sensibles (médico, finanzas) no monetizan. Etiquetar contenido realista generado con IA.
- Enero 2026: YouTube cerró 16 canales (35 M de suscriptores) por contenido no auténtico (dato de blogs; verificar).
- Requisitos YPP citados: 1.000 suscriptores + 4.000 h, o 10 M de vistas de Shorts en 90 días.
- Nuestro propio flujo es un ejemplo real: guion investigado + voz IA + animación por código (HyperFrames) + personaje propio.

## Domótica con IA local
- Home Assistant + Ollama (modelos Gemma, Qwen, Llama 3.1 8B) en un mini PC o una Raspberry Pi 5; todo en local, sin nube.
- Ejemplos: control por voz con intenciones validadas, resumen matutino leído por un altavoz, ESP32 + MQTT con sensores decidiendo con un LLM local.

## Precios (España, aprox., nov. 2026)
- ChatGPT Plus ≈ 23 €/mes (Go ≈ 8 €); Claude Pro ≈ 22 €/mes (20 $); Google AI Pro 21,99 €/mes (AI Plus 4,99 €).
- n8n Cloud Starter 20 €/mes anual (≈24 € mensual), 2.500 ejecuciones; autoalojado gratis (pagas el servidor).
- ElevenLabs Starter 6 $/mes (Creator 22 $); HeyGen Creator 29 $/mes.
- Raspberry Pi 5 8 GB: ≈ 146–235 € según tienda (lanzamiento 79,95 €; subida por la crisis de memoria).

## Fuentes
- https://fast.io/resources/openclaw-personal-assistant-agent/
- https://github.com/freddy-schuetz/n8n-claw
- https://github.com/caprihan/openclaw-n8n-stack
- https://agentfred.ai/blog/non-developer-guide-ai-agent-platforms-2026/
- https://easyviral.ai/blog/can-you-monetize-ai-generated-videos-on-youtube
- https://faceless.my/youtube/youtube-inauthentic-content-policy-faceless-ai-2026/
- https://www.promptquorum.com/smart-home/local-llm-smart-home-complete-guide
- https://www.howtogeek.com/local-llm-has-become-key-part-of-my-smart-home/
- https://www.cuantocuestahoy.es/cuanto-cuesta/suscripcion-inteligencia-artificial
- https://klumb.es/herramientas/claude-planes-precios-espana-si
- https://ranquia.com/precios/google-ai-pro-precio-espana/
- https://www.jetadmin.io/blog/n8n-pricing/
- https://www.nocode.mba/articles/elevenlabs-pricing
- https://pricespy.es/product.php?p=12270296
- https://www.globerada.com/precios/raspberry-pi-5-8gb.html
