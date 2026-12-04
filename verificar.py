"""PASO 3b: comprueba filedata_traducido.bin ANTES de probarlo en el emulador.
Uso: python verificar.py
Revisa: (1) mismos mensajes y presupuestos que el original, (2) nada cambiado fuera del guion,
(3) el ingles no tiene restos tipo <0E84>, {0A} ni caracteres fuera de SEGUROS, (4) lineas/paginas dentro del limite.
Que pase esto NO basta: despues hay que ver el juego en un emulador (ver LECCIONES.md)."""
import json, re, sys
from juego_lib import *

orig, nuevo = open("filedata.bin", "rb").read(), open("filedata_traducido.bin", "rb").read()
fallos = []
if len(orig) != len(nuevo): sys.exit("tamano distinto: no usar")
if len(orig) < BLOQUE[1]: sys.exit("filedata.bin mas corto que BLOQUE: el juego/revision no es el esperado")
kanji = cargar_kanji()
a = {m["inicio"]: [p[1] for p in m["paginas"]] for m in mensajes(orig, kanji)}
b = {m["inicio"]: [p[1] for p in m["paginas"]] for m in mensajes(nuevo, kanji)}
if a != b: fallos.append(f"mensajes/paginas distintos: {len(set(a) ^ set(b))} offsets, {sum(1 for k in a if k in b and a[k] != b[k])} con presupuesto cambiado")
fuera = sum(1 for i in list(range(BLOQUE[0])) + list(range(BLOQUE[1], len(orig))) if orig[i] != nuevo[i])
if fuera: fallos.append(f"{fuera} bytes cambiados fuera del guion")
for e in json.load(open("guion_traducido.json", encoding="utf-8")):
    pags = e["en_manual"] or (e["en"] if e["estado"] == "ok" else None)
    for p in pags or []:
        l = p.split("\n")
        if re.search(r"<[0-9A-F]{4}>|\{[0-9A-F]{2}\}|\b[0-9A-F]{4}\b", re.sub(PH, "", p)): fallos.append(f"id {e['id']}: resto hexadecimal en el ingles: {p!r}")
        if any(c not in SEGUROS for c in re.sub(PH, "", p)): fallos.append(f"id {e['id']}: caracteres fuera de SEGUROS: {p!r}")
        if len(l) > 3 or anc(l[0]) > 19 or any(anc(x) > 20 for x in l[1:]): fallos.append(f"id {e['id']}: lineas demasiado largas: {p!r}")
print(f"{len(a)} mensajes en el original, {len(b)} en el traducido.")
print("TODO BIEN en datos. Ahora mira el juego en el emulador." if not fallos else f"{len(fallos)} problemas:")
for f in fallos[:50]: print(" -", f)
sys.exit(1 if fallos else 0)
