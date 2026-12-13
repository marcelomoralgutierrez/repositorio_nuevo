"""Alinea las palabras EXACTAS del guion con los tiempos que da Whisper sobre la voz
(guía TTS o locución humana final) y genera:
  - palabras.json  -> [{w, s, e}] palabra a palabra (para el karaoke del motor)
  - subtitulos.srt -> bloques dinámicos de 2-5 palabras
Uso: python alinear_subtitulos.py <locucion.txt> <whisper_words.json> <dir_salida>
"""
import sys, json, re, difflib, unicodedata

def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-zñ0-9]", "", w)

src, wjson, outdir = sys.argv[1:4]
script = [w for line in open(src, encoding="utf-8")
          for w in re.sub(r"\[P\]", "", line).split()]
heard = json.load(open(wjson, encoding="utf-8"))
a = [norm(w) for w in script]
b = [norm(x["w"]) for x in heard]
times = [None] * len(script)
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
        for k in range(i2 - i1):
            times[i1 + k] = (heard[j1 + k]["s"], heard[j1 + k]["e"])
    elif tag == "replace":  # repartir el tramo proporcionalmente
        s, e = heard[j1]["s"], heard[j2 - 1]["e"]
        n = i2 - i1
        for k in range(n):
            times[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
# rellenar huecos por interpolación
for i, t in enumerate(times):
    if t is None:
        prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
        nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.3)
        times[i] = (prev, min(nxt, prev + 0.3))
words = [{"w": w, "s": round(float(t[0]), 3), "e": round(float(t[1]), 3)} for w, t in zip(script, times)]
json.dump(words, open(f"{outdir}/palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# bloques de 2-5 palabras: cortar en puntuación fuerte, pausa >0.25s o 5 palabras
blocks, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
    weak = norm(w["w"]) in {"de","el","la","a","su","que","un","una","y","en","al","del","los","las","por","con","le","lo","se","no"}
    if (len(cur) >= 5 and not (weak and len(cur) < 6)) or (len(cur) >= 2 and (re.search(r"[.:?!…,]$", w["w"]) or gap > 0.25)) \
       or re.search(r"[.?!…]$", w["w"]):
        blocks.append(cur); cur = []
if cur: blocks.append(cur)

def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int(round((s % 1) * 1000)) % 1000:03}"

with open(f"{outdir}/subtitulos.srt", "w", encoding="utf-8") as f:
    for n, bl in enumerate(blocks, 1):
        end = bl[-1]["e"]
        if n < len(blocks):
            end = min(blocks[n][0]["s"], bl[-1]["e"] + 0.35)
        f.write(f"{n}\n{ts(bl[0]['s'])} --> {ts(end)}\n{' '.join(w['w'] for w in bl)}\n\n")
idx = {id(w): i for i, w in enumerate(words)}
json.dump([[idx[id(w)] for w in bl] for bl in blocks],
          open(f"{outdir}/bloques.json", "w"), separators=(",", ":"))
print(f"{len(words)} palabras, {len(blocks)} bloques")
