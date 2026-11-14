"""PASO 4 (opcional): acorta AUTOMATICAMENTE las traducciones que no caben (estado "no_cabe").
Quita palabras de poco peso, de menos a mas dano, hasta que quepa en los bytes y el ancho del juego.
Uso:
   python 4_compactar.py              nivel 2 (recomendado)
   python 4_compactar.py --nivel 1    SOLO ortografia: don't -> dont, going to -> gonna, and -> &  (no se pierde ninguna palabra)
   python 4_compactar.py --nivel 3    + estilo telegrafico
   python 4_compactar.py --nivel 4    + recorta frases largas (puede dejarlas incompletas)
Despues ejecuta  python 3_inyectar.py  para meterlas en el juego.
Niveles:  1 = SOLO ortografia: contracciones, sin apostrofo (dont, Im, thats), gonna/wanna, &
          2 = + quita palabras de poco peso (really, very, just, the...)
          3 = + estilo telegrafico (quita "It's", ", right?"...)
          4 = + recorta hasta la ultima frase completa que quepa (marca 'truncado')
No toca lo escrito a mano ni las frases curadas."""
import json, re, argparse, collections, os
from juego_lib import limpiar_en, bytes_en, pulir_en, anc

ap = argparse.ArgumentParser()
ap.add_argument("--nivel", type=int, default=2)
ap.add_argument("--archivo", default="guion_traducido.json")
a = ap.parse_args()

def envolver(t, primera):
    pal, lin, act = t.split(), [], ""
    for p in pal:
        lim = primera if not lin else 20
        if anc(p) > 20: return None
        if not act: act = p
        elif anc(act) + 1 + anc(p) <= lim: act += " " + p
        else: lin.append(act); act = p
    if act: lin.append(act)
    if not lin or anc(lin[0]) > primera or len(lin) > 3: return None
    return "\n".join(lin)

# ---- ETAPA A: solo ORTOGRAFIA (la frase queda igual, solo se escribe mas corto) ----
CONTRAC = [(r"\b(do not)\b", "don't"), (r"\b(does not)\b", "doesn't"), (r"\b(did not)\b", "didn't"), (r"\b(is not)\b", "isn't"),
      (r"\b(are not)\b", "aren't"), (r"\b(was not)\b", "wasn't"), (r"\b(will not)\b", "won't"), (r"\b(cannot|can not)\b", "can't"),
      (r"\b(could not)\b", "couldn't"), (r"\b(would not)\b", "wouldn't"), (r"\b(have not)\b", "haven't"),
      (r"\b(I am)\b", "I'm"), (r"\b(you are)\b", "you're"), (r"\b(we are)\b", "we're"), (r"\b(they are)\b", "they're"),
      (r"\b(it is)\b", "it's"), (r"\b(that is)\b", "that's"), (r"\b(there is)\b", "there's"), (r"\b(what is)\b", "what's"),
      (r"\b(I will)\b", "I'll"), (r"\b(you will)\b", "you'll"), (r"\b(we will)\b", "we'll"), (r"\b(I have)\b", "I've"),
      (r"\b(I would)\b", "I'd"), (r"\b(let us)\b", "let's")]
COLOQ = [(r"\b(going to)\b", "gonna"), (r"\b(want to)\b", "wanna"), (r"\b(have to|has to)\b", "gotta"), (r"\b(kind of)\b", "kinda"),
      (r"\b(let me)\b", "lemme"), (r"\b(give me)\b", "gimme"), (r"\b(I don't know)\b", "I dunno"), (r"\b(because)\b", "cuz"),
      (r"\b(though)\b", "tho"), (r"\b(through)\b", "thru"), (r"\b(okay|alright)\b", "ok"), (r"\b(a lot of)\b", "lots of"),
      (r"\b(however)\b", "but"), (r"\b(therefore)\b", "so"), (r"\b(approximately)\b", "about"), (r"\b(immediately)\b", "now"),
      (r"\band\b", "&")]
# quitar el apostrofo (don't -> dont). Solo donde NO se confunde con otra palabra (nada de I'll->Ill, we're->were, we'll->well...)
APOS = [(r"\bdon't\b", "dont"), (r"\bdoesn't\b", "doesnt"), (r"\bdidn't\b", "didnt"), (r"\bisn't\b", "isnt"), (r"\baren't\b", "arent"),
      (r"\bwasn't\b", "wasnt"), (r"\bcan't\b", "cant"), (r"\bcouldn't\b", "couldnt"), (r"\bwouldn't\b", "wouldnt"),
      (r"\bshouldn't\b", "shouldnt"), (r"\bhaven't\b", "havent"), (r"\bhasn't\b", "hasnt"), (r"\bI'm\b", "Im"),
      (r"\byou're\b", "youre"), (r"\bthey're\b", "theyre"), (r"\bthat's\b", "thats"), (r"\bwhat's\b", "whats"),
      (r"\bthere's\b", "theres"), (r"\bI've\b", "Ive"), (r"\byou've\b", "youve"), (r"\bhe's\b", "hes"), (r"\bshe's\b", "shes"),
      (r"\blet's\b", "lets"), (r"\bit's\b", "its"), (r"\bI'd\b", "Id")]
# ---- ETAPA A2: ortografia extra + sinonimos cortos (sin perder ideas) ----
ING = r"(do|go|look|think|talk|try|say|feel|wait|work|wonder|worry|know|tell|stay|play|eat|hold|help|nothing|something|anything|everything)ing"
ORT2 = [(r"\bright now\b", "now"), (r"\bthank you\b", "thanks"), (r"\bI'?m sorry\b", "sorry"), (r"\ba little\b", "a bit"),
      (r"\bplease\b", "pls"), (r"\b" + ING + r"\b", r"\1in"), (r"\byour\b", "ur"), (r"\byou\b", "u")]
# ---- ETAPA B: QUITAR palabras (mas dano) ----
N2 = [(r"^(Well|Oh|Hey|Um|Uh|Yeah|Yes|So|Now|Okay|OK|Hmm|Anyway|Ah)[,.!]?\s+(?=\w+\s+\w+)", ""),
      (r"\b(really|very|quite|actually|also|even|simply|rather)\s+", ""), (r"\b(just)\s+", ""), (r",? you know\b", ""),
      (r"\b(I think|I guess|I suppose) that\b", r"\1"), (r"\s+please\b", ""), (r"^(Then|Now),?\s+", ""),
      (r"\b(of the)\b", "of"), (r"\b(the)\s+(?=[a-z])", ""), (r"\b(a|an)\s+(?=[a-z]+\s+[a-z]+)", "")]
N3 = [(r",? (right|okay|OK|ok|you see)\?", "?"), (r"^(It's|Its|That's|Thats|There's|Theres|This is|That is)\s+(a |an )?", ""),
      (r"\bsomeone\b", "one"), (r"\bsomething\b", "stuff"), (r"\b(everyone|everybody)\b", "all")]
NIVELES = {1: CONTRAC + COLOQ + APOS, 2: CONTRAC + COLOQ + APOS + N2, 3: CONTRAC + COLOQ + APOS + N2 + ORT2 + N3}
NA = len(CONTRAC + COLOQ + APOS); NB = NA + len(N2)

def ajustar(t, pres, primera, nivel):
    t = pulir_en(limpiar_en(re.sub(r"\s+", " ", t)).strip())
    env = envolver(t, primera)
    if env and len(bytes_en(env)) <= pres: return env, 0
    for i, (pat, rep) in enumerate(NIVELES[min(nivel, 3)]):
        n = pulir_en(re.sub(pat, rep, t, flags=re.I).strip())
        n = re.sub(r"\s+([,.!?])", r"\1", n)
        if n != t:
            t = n
            env = envolver(t, primera)
            if env and len(bytes_en(env)) <= pres: return env, 1 + (i >= NA) + (i >= NB)
    if nivel >= 4:                                   # recorte hasta la ultima frase completa que quepa
        fr = re.split(r"(?<=[.!?])\s+", t)
        while len(fr) > 1:
            fr.pop(); c = " ".join(fr); env = envolver(c, primera)
            if env and len(bytes_en(env)) <= pres: return env, 4
    return None, None

guion = json.load(open(a.archivo, encoding="utf-8"))
est = collections.Counter(); niv = collections.Counter(); muestras = []
for e in guion:
    if e.get("estado") != "no_cabe" or not e.get("en") or e.get("en_manual") or e.get("en_curado"): continue
    pags, mx = [], 0
    for i, (src, pres) in enumerate(zip(e["en"], e["presupuesto"])):
        r, lv = ajustar(src, pres, 19 if i == 0 else 20, a.nivel)
        if r is None: pags = None; break
        pags.append(r); mx = max(mx, lv)
    if pags is None: est["siguen sin caber"] += 1; continue
    e["en_compacto"] = pags; e["estado"] = "compacto" if mx < 4 else "truncado"; e["nivel"] = mx
    est[e["estado"]] += 1; niv[mx] += 1
    if len(muestras) < 12: muestras.append((e["jp"][0].replace("\n", "/")[:26], e["en"][0].replace("\n", " "), pags[0].replace("\n", " ")))
tmp = a.archivo + ".tmp"
json.dump(guion, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.replace(tmp, a.archivo)
print("RESULTADO:", dict(est), "| por nivel:", dict(niv))
print("\nEjemplos (japones | traduccion larga -> compactada):")
for j, o, n in muestras: print(f"  {j:26} | {o} -> {n}")
print("\n-> guion actualizado. Ahora ejecuta:  python 3_inyectar.py")
