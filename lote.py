"""lote.py sacar N  -> escribe lote.txt con las N frases mas cercanas a caber (sin en_manual)
   lote.py meter     -> lee lote_es.json {id: [paginas]} y las guarda como en_manual si caben"""
import json, sys
from juego_lib import bytes_en
from compactar_lib import envolver
G = "guion_traducido.json"
g = json.load(open(G, encoding="utf-8"))
if sys.argv[1] == "sacar":
    n = int(sys.argv[2])
    c = [e for e in g if e["estado"] == "no_cabe" and not e.get("en_manual")]
    lim = lambda e: [min(p, 59 if i else 58) for i, p in enumerate(e["presupuesto"])]
    c = [e for e in c if any(len(bytes_en(x)) > l for x, l in zip(e["en"], lim(e)))]
    c.sort(key=lambda e: (-e["id"] if False else max(len(bytes_en(x)) - l for x, l in zip(e["en"], lim(e))), e["id"]))
    with open("lote.txt", "w", encoding="utf-8") as f:
        for e in c[:n]:
            f.write(f"{e['id']}|{lim(e)}|{' // '.join(j.replace(chr(10),'/') for j in e['jp'])}|{' // '.join(x.replace(chr(10),' ') for x in e['en'])}\n")
    print(len(c), "pendientes de rescate; lote de", min(n, len(c)))
else:
    r = json.load(open("lote_es.json", encoding="utf-8")); por = {e["id"]: e for e in g}; ok = mal = 0
    for k, pags in r.items():
        e = por[int(k)]; env = [envolver(p, 19 if i == 0 else 20) for i, p in enumerate(pags)]
        if len(pags) == len(e["presupuesto"]) and all(env) and all(len(bytes_en(x)) <= p for x, p in zip(env, e["presupuesto"])):
            e["en_manual"] = env; e["estado"] = "manual"; ok += 1
        else: mal += 1; print("NO CABE id", k, [len(bytes_en(x)) for x in env if x], e["presupuesto"])
    json.dump(g, open(G + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    import os; os.replace(G + ".tmp", G); print("guardadas", ok, "| rechazadas", mal)
