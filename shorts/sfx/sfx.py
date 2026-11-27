"""Descarga efectos de sonido reales (grabaciones, no sintetizados) desde Openverse.

Busca cada efecto en la API de audio de Openverse (sobre todo clips de Freesound),
prefiere CC0 (sin atribución) y si no hay, CC BY (requiere crédito). Guarda los
archivos en esta carpeta y apunta licencia y crédito en CREDITOS.md y sfx.json.

Uso:
  python3 sfx.py "whoosh" "pop" "keyboard typing"
  python3 sfx.py --por-defecto        # biblioteca básica para vídeos
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse

DIR = os.path.dirname(os.path.abspath(__file__))
API = "https://api.openverse.org/v1/audio/"
POR_DEFECTO = ["whoosh", "swoosh fast", "swipe whoosh", "pop", "bubble pop", "mouse click", "keyboard typing",
               "glitch", "digital glitch", "impact hit", "cinematic riser", "error buzzer", "camera shutter",
               "notification ding", "page flip", "switch click", "data beep computer"]


def curl_json(url):
    out = subprocess.run(["curl", "-sS", "--fail", url], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return json.loads(out.stdout)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def elegir(resultados):
    """Clip corto (<= 6 s, idealmente <= 3 s), CC0 antes que CC BY, en el orden de relevancia de Openverse."""
    buenos = []
    for i, r in enumerate(resultados):
        dur = (r.get("duration") or 0) / 1000
        lic = (r.get("license") or "").lower()
        if lic not in ("cc0", "by") or not r.get("url") or dur <= 0 or dur > 6:
            continue
        coste = i + (0 if lic == "cc0" else 4) + (0 if dur <= 3 else 3)
        buenos.append((coste, r))
    return min(buenos, key=lambda x: x[0])[1] if buenos else None


def main(cues):
    os.makedirs(DIR, exist_ok=True)
    idx_path = os.path.join(DIR, "sfx.json")
    idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    for cue in cues:
        q = urllib.parse.urlencode({"q": cue, "license": "cc0,by", "page_size": 20})
        try:
            res = curl_json(f"{API}?{q}")["results"]
        except Exception as e:
            print(f"✗ {cue}: búsqueda fallida ({e})")
            continue
        r = elegir(res)
        if not r:
            print(f"✗ {cue}: sin resultados cortos con licencia libre")
            continue
        ext = os.path.splitext(urllib.parse.urlparse(r["url"]).path)[1] or ".mp3"
        name = slug(cue) + ext
        dest = os.path.join(DIR, name)
        ok = subprocess.run(["curl", "-sS", "--fail", "-L", "-o", dest, r["url"]], timeout=120).returncode == 0
        if not ok:
            print(f"✗ {cue}: descarga fallida")
            continue
        lic = r["license"].lower()
        credit = "" if lic == "cc0" else (r.get("attribution") or f'"{r.get("title")}" by {r.get("creator")} (CC BY)')
        idx[slug(cue)] = {"archivo": name, "busqueda": cue, "titulo": r.get("title"), "autor": r.get("creator"),
                          "licencia": lic, "duracion_s": round((r.get("duration") or 0) / 1000, 2),
                          "fuente": r.get("foreign_landing_url"), "credito": credit}
        print(f"✓ {cue} -> {name} ({lic.upper()}, {idx[slug(cue)]['duracion_s']} s) «{r.get('title')}»")
    json.dump(idx, open(idx_path, "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(DIR, "CREDITOS.md"), "w") as f:
        f.write("# Créditos de efectos de sonido\n\nDescargados de Openverse (openverse.org). Los CC0 no requieren atribución; "
                "los CC BY sí: copia su línea en la descripción del vídeo.\n\n")
        for k, v in sorted(idx.items()):
            f.write(f"- `{v['archivo']}` — «{v['titulo']}» de {v['autor']} — {v['licencia'].upper()} — {v['fuente']}"
                    + (f"\n  - Crédito: {v['credito']}" if v["credito"] else "") + "\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    main(POR_DEFECTO if (not args or args == ["--por-defecto"]) else args)
