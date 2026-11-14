from juego_lib import anc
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

