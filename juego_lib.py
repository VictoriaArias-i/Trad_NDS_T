"""Libreria comun (no hace falta ejecutarla). Lee el texto del juego dentro de filedata.bin."""
import json, os, re

BLOQUE = (0x249C85C, 0x28B7228)                 # zona de filedata.bin con el guion
FIN = (b"\x8f\x1f\x8e", b"\x8f\x1f\x0a")        # marcadores de fin de mensaje
PAG = 0x1F                                      # cambio de pagina dentro de un mensaje
CTRL = {0x1D: "\n", 0x81: "、", 0x82: "。", 0x84: "々", 0x86: "ー", 0x88: "…", 0x7E: "～"}

def cargar_kanji(ruta="kanji_codigos.json"):
    with open(ruta, encoding="utf-8") as f:
        return {int(c, 16): ch for c, ch in json.load(f).items()}

def kana(c):
    """codigo (0x1xx) -> kana. None si es un simbolo que no conocemos."""
    if c == 0x100: return "\u3000"
    if 0x101 <= c <= 0x10A: return "あぁいぃうぅぇえぉお"[c - 0x101]
    if 0x10B <= c <= 0x153: return chr(c + 0x2F40)
    if 0x160 <= c <= 0x16A: return "ァアィイゥウヴェエォオ"[c - 0x160]
    if c == 0x16B: return "ヵ"
    if 0x16C <= c <= 0x171: return chr(c + 0x2F3F)
    if c == 0x172: return "ヶ"
    if 0x173 <= c <= 0x1B5: return chr(c + 0x2F3E)
    return None

def tokens(seg):
    i, out = 0, []
    while i < len(seg):
        x = seg[i]
        if x == 0x19 and i + 2 < len(seg):
            out.append(("V", (seg[i + 1] << 8) | seg[i + 2], i, 3)); i += 3
        elif x == 1 and i + 1 < len(seg) and 0 <= seg[i + 1] <= 0xB8:
            out.append(("K", 0x100 | seg[i + 1], i, 2)); i += 2
        elif 2 <= x <= 15 and i + 1 < len(seg):
            out.append(("J", (x << 8) | seg[i + 1], i, 2)); i += 2
        else:
            out.append(("C", x, i, 1)); i += 1
    return out

def decodificar(seg, kanji):
    """bytes -> (texto, kanji_desconocidos[lista de codigos], raro[bool])"""
    txt, desc, raro = [], [], False
    prev = None                                   # CONTEXTO_086C: 0E84+086C se lee 絶対, el resto 石
    for t, c, _, _ in tokens(seg):
        if t == "J" and c == 0x086C and prev == 0x0E84:
            txt.append("対"); prev = c; continue
        prev = c if t == "J" else None
        if t == "K":
            k = kana(c)
            if k is None: raro = True; txt.append("?")
            else: txt.append(k)
        elif t == "J":
            if c in kanji: txt.append(kanji[c])
            else: desc.append(c); txt.append("<%04X>" % c)
        elif t == "V": txt.append("{19:%04X}" % c)
        else:
            if c in CTRL: txt.append(CTRL[c])
            elif 0x20 <= c <= 0x7E: txt.append(chr(c))
            else: raro = True; txt.append("{%02X}" % c)
    return "".join(txt), desc, raro

def mensajes(d, kanji):
    """Recorre el guion y devuelve los mensajes que parecen texto de verdad.
    Cada uno: dict(inicio, paginas=[(ini_rel, largo, bytes)], span)
    Criterio: al menos un kana valido y suficiente proporcion de kana; sin tablas de ceros;
    sin series de 'kanji' con los dos bytes iguales (son datos graficos)."""
    A, B = BLOQUE
    blk = d[A:B]
    pos, res = 0, []
    while pos < len(blk):
        c = [(blk.find(m, pos), m) for m in FIN if blk.find(m, pos) >= 0]
        if not c: break
        e, m = min(c)
        seg, ini = blk[pos:e], A + pos
        pos = e + len(m)
        if not (2 <= len(seg) <= 700): continue
        if b"\x00\x00\x00" in seg: continue
        tk = tokens(seg)
        txt = [t for t in tk if t[0] in "KJ"]
        if not txt: continue
        kv = sum(1 for t in txt if t[0] == "K" and kana(t[1]) is not None)
        if kv < 1 or kv / len(txt) < 0.2: continue
        # series de 'kanji' con bytes iguales (0606, 0808...) = datos graficos
        rep = sum(1 for x, y in zip(txt, txt[1:]) if x[0] == y[0] == "J" and x[1] == y[1] and (x[1] >> 8) == (x[1] & 255))
        if rep >= 1: continue
        ctrl = sum(1 for t in tk if t[0] == "C" and t[1] not in CTRL and not (0x20 <= t[1] <= 0x7E) and t[1] != PAG)
        if ctrl > len(tk) * 0.4: continue
        l = txt[-1][2] + 2
        keep = 0
        for q in range(l, len(seg)):
            if seg[q] == 0x8F: keep = len(seg) - q; break
        span = seg[: len(seg) - keep]
        cortes = [t[2] for t in tokens(span) if t[0] == "C" and t[1] == PAG]
        bordes = [-1] + cortes + [len(span)]
        pags = [(bordes[i] + 1, bordes[i + 1] - bordes[i] - 1, span[bordes[i] + 1: bordes[i + 1]])
                for i in range(len(bordes) - 1)]
        res.append({"inicio": ini, "span": span, "paginas": pags})
    return res

# ---------- ingles -> bytes ----------
SEGUROS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ,.!?'-:&%…\n")
PH = r"(\{19:[0-9A-F]{4}\})"

def anc(w):
    """ancho visible: el nombre {19:hhll} cuenta como 6 letras"""
    return len(re.sub(PH, "xxxxxx", w))

def limpiar_en(t):
    return "".join(p if i % 2 else _limpia(p) for i, p in enumerate(re.split(PH, t)))

def _limpia(t):
    t = (t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", "'").replace("\u201d", "'")
          .replace('"', "'").replace(";", ",").replace("\u2026", "…").replace("...", "…")
          .replace("(", "").replace(")", "").replace("/", " ").replace("~", "-").replace("\u2014", "-")
          .replace("\u2013", "-"))
    return "".join(ch for ch in t if ch in SEGUROS)

def bytes_en(t):
    t = t.replace("\n", "\x1d").replace("…", "\x88")     # primero esto: el codigo {19:hhll} puede contener 0A
    t = re.sub(r"\{19:([0-9A-F]{2})([0-9A-F]{2})\}", lambda m: "\x19" + chr(int(m[1], 16)) + chr(int(m[2], 16)), t)
    return t.encode("latin1")


def pulir_en(t):
    """Arregla lo tipico de la traduccion automatica: mayusculas al inicio / tras punto, 'i' -> 'I'."""
    t = re.sub(r"\bi\b", "I", t)
    t = re.sub(r"\bi'(m|ll|ve|d)\b", lambda m: "I'" + m.group(1), t)
    for i, ch in enumerate(t):
        if ch.isalpha(): t = t[:i] + ch.upper() + t[i + 1:]; break
    t = re.sub(r"([.!?\u2026][ \n]+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t
