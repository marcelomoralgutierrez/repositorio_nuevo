"""Alinea las palabras del guion con la transcripción real de la voz.

Entrada:  guion/guion.json, guion/tiempos-frases.json, guion/transcripcion.json (de `hyperframes transcribe`)
Salida:   guion/palabras.json  [{id, s, text, start, end, clave}]

Las palabras que la transcripción reconoce toman su tiempo real; las que no
(nombres en inglés, siglas) se interpolan entre sus vecinas dentro de la frase.
"""
import difflib
import json
import re
import unicodedata

G = json.load(open("guion/guion.json"))
T = {t["id"]: t for t in json.load(open("guion/tiempos-frases.json"))}
raw = json.load(open("guion/transcripcion.json"))
tr = raw.get("words", raw) if isinstance(raw, dict) else raw
tr = [{"text": w.get("text", w.get("word", "")), "start": float(w["start"]), "end": float(w["end"])} for w in tr]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def syl(w):
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", w.lower())))


words = []
matched_total = 0
for s in G:
    t0, t1 = T[s["id"]]["start"], T[s["id"]]["end"]
    disp = s["texto"].split()
    cand = [w for w in tr if t0 - 0.25 <= (w["start"] + w["end"]) / 2 <= t1 + 0.25]
    a = [norm(w) for w in disp]
    b = [norm(w["text"]) for w in cand]
    times = [None] * len(disp)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (cand[blk.b + k]["start"], cand[blk.b + k]["end"])
    matched_total += sum(1 for x in times if x)
    # interpolar huecos por sílabas entre anclas conocidas
    anchors = [(-1, t0, t0)] + [(i, *x) for i, x in enumerate(times) if x] + [(len(disp), t1, t1)]
    for (ia, _, ea), (ib, sb, _) in zip(anchors, anchors[1:]):
        gap = list(range(ia + 1, ib))
        if not gap:
            continue
        wts = [syl(disp[i]) for i in gap]
        tot = sum(wts)
        t = ea
        span = max(0.05, sb - ea)
        for i, wt in zip(gap, wts):
            d = span * wt / tot
            times[i] = (t, t + d * 0.9)
            t += d
    for w, (st, en) in zip(disp, times):
        words.append({"id": f"w{len(words)}", "s": s["id"], "text": w, "start": round(st, 3), "end": round(en, 3),
                      "clave": w in s["clave"]})

json.dump(words, open("guion/palabras.json", "w"), ensure_ascii=False, indent=0)
print(f"{len(words)} palabras, {matched_total} con tiempo real de la transcripción")
