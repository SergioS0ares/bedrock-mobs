"""Caranguejo-Eremita: pequeno, de rabo mole, e sempre com a casa de outro nas costas.

As três casas (a concha de náutilo, o capacete e o balde) existem ao mesmo tempo no modelo. Quem não está em uso, e o monte de areia, ficam encolhidos dentro do casco
dele: `MIOLO` é esse esconderijo. As casas não são filhas do corpo, para ele poder sair e deixar a concha parada no lugar."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, retas, sempre, silhueta
from .tinta import FERRUGEM, campo, onde

CASCO = [(72, 22, 24), (128, 38, 30), (180, 58, 34), (218, 86, 42), (240, 120, 58), (250, 162, 92), (255, 208, 148)]
CREME = [(120, 74, 60), (172, 118, 88), (212, 164, 122), (238, 202, 158), (250, 228, 194), (255, 244, 222)]
MOLE = [(150, 78, 74), (196, 116, 104), (226, 154, 134), (242, 188, 164), (252, 216, 194)]
CONCHA = [(92, 48, 38), (182, 140, 100), (222, 186, 140), (242, 214, 170), (252, 234, 202), (255, 248, 230)]
LISTRA = [(96, 26, 24), (128, 34, 28), (156, 46, 36)]
ACO = [(48, 48, 52), (92, 92, 96), (130, 130, 134), (164, 164, 168), (196, 196, 198), (222, 222, 222), (246, 246, 246)]
AREIA = [(142, 118, 78), (184, 160, 112), (208, 188, 140), (222, 206, 160), (234, 222, 182), (246, 238, 208)]
FUNDO = [(22, 14, 20), (40, 26, 32), (62, 42, 44)]
OLHO = [(16, 12, 20), (236, 232, 220), (255, 255, 250)]
LADOS = (("left", 1), ("right", -1))


# ---------- a pintura ----------

def carapaca(tom=3):
    """Laranja vivo, com sardas claras em cima, a sombra embaixo e a barriga creme. As garras são um tom mais claras que o casco, para saltarem na frente dele."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 2), campo(x, y, z, .7, 5)
        if lado == "down":
            t.tons(CREME, 2 + (a > .45))
            return
        v = t.y / max(1, t.h - 1)
        t.tons(CASCO, tom + (a > .52) + (lado == "up") + (lado != "up") * ((v < .2) * 1 - (v > .62) - (v > .86)))
        t.cor(CASCO[tom + 3], (b > .74) & ((lado == "up") | (v < .45)))
        if min(t.w, t.h) >= 6:
            t.cor(CASCO[0], t.beira() == 0)
    return pinta


def rosto(t, lado, cubo):
    """A frente do casco: a testa na sombra dos olhos e o queixo creme."""
    casco(t, lado, cubo)
    y = t.y / (t.h - 1)
    t.tons(CASCO, 2 - (y > .3), (y < .52) & (t.beira() > 0))
    t.tons(CREME, 3 - (y > .75), (y > .52) & (t.beira() > 0))
    t.cor(CASCO[0], (abs(y - .52) < .5 / t.h) & (t.beira() > 0))


def dedo(fio):
    """Um dedo da pinça: laranja, a ponta escura como a das patas, e creme na beira de dentro (`fio`: "up" ou "down"). Sem dentes: com eles a garra vira cabeça de jacaré."""
    def pinta(t, lado, cubo):
        garra(t, lado, cubo)
        z = onde(t, lado, cubo)[2]
        ate = (z - cubo["origin"][2]) / cubo["size"][2]       # 0 na ponta
        if lado == "north":
            return
        t.cor(CASCO[2], (ate < .3) & (t.beira() > 0))
        t.cor(CASCO[1], (ate < .15) & (t.beira() > 0))
        if lado == fio:
            t.cor(CREME[2], (t.beira() > 0) & (ate > .3))
        elif lado not in ("up", "down"):
            t.cor(CREME[3], ((t.y if fio == "up" else t.h - 1 - t.y) == 1) & (ate > .34))
    return pinta


def palma(t, lado, cubo):
    """O fundo da pinça, na sombra dos dois dedos."""
    garra(t, lado, cubo)
    t.tons(CASCO, t.y < t.h * .25, t.beira() > 0)


def unha(t, lado, cubo): t.tons(CASCO, 2 - (t.y > t.h * .3) - (t.y > t.h * .7))


def pata(t, lado, cubo):
    """Laranja no joelho, um anel creme no meio e a ponta escura."""
    v = t.y / max(1, t.h - 1) if lado not in ("up", "down") else np.full((t.h, t.w), float(lado == "down"))
    t.tons(CASCO, 4 - (v > .34) - (v > .52) - (v > .72) - (v > .86))
    t.cor(CASCO[1], t.y == 0)
    t.cor(CREME[2], (v > .4) & (v < .48))


def coxa(t, lado, cubo):
    """A parte de cima da pata, com um anel creme na junta de fora."""
    x, y, z = onde(t, lado, cubo)
    t.tons(CASCO, 3 + (lado == "up") - (lado == "down") + (campo(x, y, z, 1.2) > .55))
    t.cor(CREME[3], (abs(x) > 6.2) & (abs(x) < 6.8))


casco, garra = carapaca(2), carapaca(3)


def mole(t, lado, cubo):
    """A barriga mole, em gomos, que só aparece fora da concha."""
    x, y, z = onde(t, lado, cubo)
    prega = (z + .4 * (y > 5)) % 1.7
    t.tons(MOLE, 3 - (prega < .4) * 2 + (prega > 1.1) - (lado == "down"))


CENTRO, LARGO, CRESCE = (6.6, 3.4), 6.8, .11               # o meio da espiral (y, z), o raio dela na boca, e quanto encolhe a cada radiano
VOLTAS = ((3.4, 3.1, 10.1, -.9, 8.1), (3.1, 1.3, 11.2, .8, 6.4), (4, 1.1, 7.7, -2.2, .6))     # as placas da concha vistas de lado: (meia largura, y, y, z, z). A última é a boca


def concha(t, lado, cubo):
    """A espiral do náutilo: um risco só, que dá duas voltas até o miolo, e listras de tigre inteiras, da borda até o risco."""
    x, y, z = onde(t, lado, cubo)
    v, u = y - CENTRO[0], z - CENTRO[1]
    r, a = np.hypot(v, u) + 1e-6, (np.arctan2(u, -v) + 1.4) % (2 * np.pi)      # `a` zero na boca, e cresce por baixo, por trás e por cima
    volta = np.maximum(0, (np.log(LARGO / r) / CRESCE - a) / (2 * np.pi))
    fase = volta % 1                                         # 0 na borda de fora de cada volta, 1 na de dentro
    de_lado = lado in ("east", "west")
    t.tons(CONCHA, 4 - (de_lado & (volta > 1)) - (lado == "down"))
    dente = (a * 1.273 + .3) % 1                             # oito listras por volta, e as da boca ficam de fora
    listra = (dente < np.where(de_lado, .56 - .3 * fase, .3 + .07 * abs(x))) & (volta < 1) & (a > .9)
    t.tons(LISTRA, 1 + (dente > .14), listra)
    if de_lado:
        t.cor(CONCHA[0], (volta > 0) & (volta < 2.05) & (r * (1 - np.exp(-2 * np.pi * CRESCE * (1 - fase))) < .6) | (r < .6))


def boca(t, lado, cubo):
    """A boca da concha: a beira grossa cor de creme e o escuro lá dentro."""
    t.tons(CONCHA, 5 - (t.y > t.h * .6))
    t.cor(CONCHA[1], t.beira() == 3)
    t.tons(FUNDO, (t.y > t.h * .7) + (t.beira() < 6), t.beira() > 3)
    t.cor(CONCHA[0], t.beira() == 0)


def ferro(ferrugem=.14, quina=True, amassado=False):
    """O ferro claro do jogo, com brilho atravessado e um pouco de ferrugem. Sem `quina`, a peça emenda na de cima e na de baixo."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b, v = campo(x, y, z, 2.6), campo(x, y, z, 1.1, 4), t.y / max(1, t.h - 1)
        deitado = lado in ("up", "down")
        t.tons(ACO, 4 + (lado == "up") - (lado == "down") * 2 + ((x + y - z) % 9 < 1.6) - (a < .36) - (not deitado) * (v > .7))
        t.tons(FERRUGEM, 2 + (b > .5) + (b > .68), campo(x, y, z, 2.1, 8) + .16 * (v > .6) > 1 - ferrugem)
        if amassado and lado == "west":                      # a pancada que aposentou o dono antigo
            d = np.hypot(y - 9.5, (z - 2.6) * .8)
            t.tons(ACO, 1 + (y < 9.6) + 2 * (y < 8.9), d < 1.4)
            t.cor(ACO[6], (d >= 1.4) & (d < 1.8) & (y < 9.4))
            t.cor(ACO[0], (abs(y - 9.7 - (z - 2.6) * .4) < .2) & (d < 1.2))
        if quina:
            t.cor(ACO[0], t.beira() == 0)
            t.cor(ACO[6], (t.beira() == 1) & (t.y == 1) & (lado != "down") & (t.h > 4))
        elif not deitado:
            t.cor(ACO[0], (t.x == 0) | (t.x == t.w - 1))
            t.cor(ACO[2], t.y == t.h - 1)
    return pinta


def cinta(t, lado, cubo):
    """A faixa grossa em volta do capacete, com a fila de rebites."""
    ferro(.05, False)(t, lado, cubo)
    if lado not in ("up", "down"):
        t.cor(ACO[6], (t.y == t.h // 2 - 1) & (t.x % 6 == 3))
        t.cor(ACO[1], (t.y == t.h // 2) & (t.x % 6 == 3) | (t.y == t.h - 1))


def crista(t, lado, cubo): t.tons(ACO, 4 + (lado in ("up", "north")) - 2 * (lado in ("east", "west")) - (t.x == 0) - (t.y == t.h - 1))


def sombra(t, lado, cubo):
    """O forro do capacete, que só se vê pelas aberturas."""
    t.tons(FUNDO, 1 + (t.y < 2) - (t.y > t.h * .6))


def vao(t, lado, cubo):
    """A boca do balde: a grossura da chapa e o escuro."""
    t.tons(ACO, 2 * (t.beira() > 0))
    t.tons(FUNDO, (t.beira() < 5) + (t.beira() < 3), t.beira() > 1)


def areia(t, lado, cubo):
    """Areia fofa, com uns grãos claros, e a sombra rente ao chão."""
    x, y, z = onde(t, lado, cubo)
    a, b = campo(x, y, z, 2.4), campo(x, y, z, .6, 7)
    t.tons(AREIA, 2 + (a > .42) + (a > .62) + (lado == "up") + (b > .78) - (b < .2))
    if lado not in ("up", "down"):
        t.cor(AREIA[0], t.y == t.h - 1)


def bola_do_olho(pesada):
    """Olho branco e redondo na ponta da haste. A pálpebra de um é mais caída: ele desconfia de todo mundo."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        casco(t, "up", cubo)
        if lado in ("up", "down", "south"):
            return
        alto = t.y >= t.h * pesada
        t.tons(OLHO, 1 + (t.y < t.h * .7), alto & (t.y < t.h - 1), luz=True)
        meio = abs(t.x - (t.w - 1) / 2) < 1.3 if lado == "north" else z < z.min() + .9
        t.cor(OLHO[0], alto & meio & (t.y < t.h - 1))
        t.cor(CASCO[0], t.y == int(np.ceil(t.h * pesada)) - 1)
    return pinta


def antena(t, lado, cubo): t.tons(CASCO, t.x == 0)


def pontinha(t, lado, cubo): t.tons(CREME, 4 - (lado == "down"))


def haste(t, lado, cubo): t.tons(CREME, 3 + (t.x == 0) - (t.y > t.h * .6))


# ---------- o corpo ----------

MIOLO = (0, 5, -3)                                           # o meio do casco: o esconderijo
ABERTA = 28                                                  # quanto a pinça descansa aberta


def _pata(s, k):
    """As da frente abrem para a frente e as de trás para trás: os pés de trás chegam embaixo da casa."""
    n, z, vira, joga, mais = f"{'left' if s > 0 else 'right'}{k}", (-5.1, -4.5)[k], (26, -40)[k], (-10, 24)[k], .8 * k
    return [osso(f"leg_{n}", "body", (3.2 * s, 4.7, z), [par(s, coxa, [2.8, 3.9 + .2 * k, z - .8], [5.2 + mais, 1.6, 1.6])], (0, vira * s, -26 * s)),
            osso(f"shin_{n}", f"leg_{n}", ((7.4 + mais) * s, 4.8, z), [par(s, pata, [6.7 + mais, -1.9 + .1 * k, z - .7], [1.4, 7.2, 1.4])], (joga, 0, 14 * s))]


def _garra(s, k):
    """O braço, a mão com o dedo de baixo, e o dedo de cima, que abre e tem a ponta em gancho. A da direita dele é bem maior: é a porta da casa."""
    n = "left" if s > 0 else "right"
    w, h, d = 4.4 * k, 4.2 * k, 3.6 * k
    ponta = -7.8 - d                                         # onde acaba a mão
    return [
        osso(f"arm_{n}", "body", (2.6 * s, 4.4, -5.6), [par(s, coxa, [1.8, 3.5, -8.2], [1.8, 1.8, 3])], (0, -58 * s, 0)),
        osso(f"claw_{n}", f"arm_{n}", (2.7 * s, 4.4, -7.8), [par(s, garra, [2.7 - w / 2, 4.4 - h / 2, ponta], [w, h, d], north=palma), silhueta(par(s, dedo("up"), [2.7 - w * .29, 4.4 - h / 2 + .1, ponta - 3.3 * k], [w * .58, h * .36, 3.6 * k]))], (4, 34 * s, 0)),
        osso(f"pincer_{n}", f"claw_{n}", (2.7 * s, 4.4 + h * .1, ponta + .4), [silhueta(par(s, dedo("down"), [2.7 - w * .26, 4.4, ponta - 3.6 * k], [w * .52, h * .48, 4 * k])), par(s, unha, [2.7 - w * .22, 4.4 - h * .24, ponta - 3.5 * k], [w * .44, h * .28, 1.1 * k])], (-ABERTA, 0, 0))]


def corpo(estado=None):
    f, liso, emenda = ferro(), ferro(.05), ferro(.12, False)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", MIOLO, [c(casco, [-3.1, 3.2, -6.4], [6.2, 3.8, 6.2], north=rosto), c(casco, [-2.3, 6.4, -6.9], [4.6, 1.2, 4])]),
        osso("mouth", "body", (0, 4.6, -6.4), dois(pata, [.35, 2.7, -7.1], [1.1, 2.2, .9])),
        *[b for n, s in LADOS for b in (
            osso(f"eye_{n}", "body", (1.6 * s, 7, -5.9), [silhueta(par(s, haste, [1.1, 6.8, -6.4], [1, 4.4, 1]))], (8, 0, 9 * s)),
            osso(f"ball_{n}", f"eye_{n}", (1.6 * s, 11, -5.9), [silhueta(par(s, bola_do_olho(.2 if s > 0 else .42), [.25, 10.6, -7.3], [2.7, 2.7, 2.7]))]),
            osso(f"antenna_{n}", "body", (2.2 * s, 6.6, -6.6), [par(s, antena, [2, 6.4, -6.8], [.6, 5, .6]), par(s, pontinha, [2.05, 11.2, -6.75], [.5, 1.6, .5])], (24, 0, 50 * s)))],
        *_garra(-1, 1.18), *_garra(1, .72), *[b for _, s in LADOS for k in (0, 1) for b in _pata(s, k)],
        osso("tail", "body", (0, 5, -.4), [c(mole, [-2.4, 3.3, -.6], [4.8, 3.6, 3.4])]),
        osso("tail_mid", "tail", (0, 5, 2.6), [c(mole, [-1.9, 3.5, 2.4], [3.8, 3, 2.8])], (24, 0, 0)),
        osso("tail_tip", "tail_mid", (0, 5, 5), [c(mole, [-1.3, 3.9, 4.8], [2.6, 2.2, 2.4])], (46, 0, 0)),
        osso("shell", "root", (0, 5, -1), [
            *[c(concha, [-g, y0, z0], [2 * g, y1 - y0, z1 - z0], **({"north": boca} if g == 4 else {})) for g, y0, y1, z0, z1 in VOLTAS], c(concha, [-3.9, 4.5, 1], [7.8, 4.7, 4.7])]),
        osso("helmet", "root", (0, 5, -1), [
            c(ferro(.16, False, True), [-4.8, 7.2, -1.6], [9.6, 3.6, 10]), c(emenda, [-3.7, 10.6, -.5], [7.4, 1.5, 7.8]), c(cinta, [-5.15, 6, -2.1], [10.3, 2, 10.6]), c(crista, [-.7, 7.9, -2.4], [1.4, 4.7, 11.2]),
            c(sombra, [-4.3, 2.5, -1.7], [8.6, 3.6, 9]), *dois(f, [3.3, 1.9, -1.2], [2.1, 4.3, 3.6]), c(f, [-4.7, 2.7, 6.4], [9.4, 3.5, 2.2])], (-5, 0, 4)),
        osso("bucket", "root", (0, 7, 0), [
            c(emenda, [-4, 9.6, -4], [8, 3, 8], up=f), c(emenda, [-4.6, 6.6, -4.6], [9.2, 3.2, 9.2]), c(emenda, [-5, 3.6, -5], [10, 3.2, 10]), c(liso, [-5.5, 2.4, -5.5], [11, 1.5, 11], down=vao)]),
        osso("handle", "bucket", (0, 3.2, 0), [silhueta(k) for k in (*dois(crista, [5.65, 2.7, -4.2], [.8, .9, 4.8]), *dois(crista, [4.3, 2.73, -8], [.8, .84, 4.6], (0, 38, 0)), c(crista, [-3.7, 2.65, -7.9], [7.4, 1, .9]))]),
        osso("mound", "root", (0, 0, 0), [
            # duas lajes em cruz, o quadrado que fecha os cantos, e a areia que sobe atrás, para onde o balde tomba
            c(areia, [-7.8, 0, -5.5], [15.6, 1.01, 11.3]), c(areia, [-5.5, .06, -8], [11, 1.1, 15.6]), c(areia, [-6.5, .8, -6.4], [13, 1.2, 12.9]), c(areia, [-5.6, 1.6, 3.4], [11.2, 1.7, 3.6])])]


# ---------- como se mexe ----------

O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
MUDAR, ENTREGAR, SAIR, RECOLHER = 5.2, 8, 5.4, 4.8
PATAS = tuple((f"{n}{k}", s, k) for n, s in LADOS for k in (0, 1))
PIVO = {"shell": (0, 5, -1), "helmet": (0, 5, -1), "bucket": (0, 7, 0), "mound": (0, 0, 0)}
CHAO = {"shell": -1.1, "helmet": -1.2}                       # quanto a casa desce para ficar largada no chão


def _guarda(casa, corpo=O):
    """Onde a casa fica escondida: encolhida no meio do casco, com o corpo fora do lugar por `corpo`."""
    return tuple(m - p + b for m, p, b in zip(MIOLO, PIVO[casa], corpo))


NA_AREIA, FORA = (0, .5, 4.7), (0, 0, -11)                    # o corpo dentro do balde, e o corpo inteiro fora da casa
# a pose de cada estado: tudo que está fora do lugar do modelo
VESTE = {
    "nautilo": {k: {"position": _guarda(k), "scale": SOME} for k in ("helmet", "bucket", "mound")},
    "capacete": {k: {"position": _guarda(k), "scale": SOME} for k in ("shell", "bucket", "mound")},
    "enterrado": {
        **{k: {"position": _guarda(k, NA_AREIA), "scale": SOME} for k in ("shell", "helmet")}, "body": {"position": NA_AREIA}, "bucket": {"position": (0, -.4, 1), "rotation": (-14, 0, 3)}, "handle": {"rotation": (-47, 0, 0)},
        **{f"arm_{n}": {"scale": (.16,) * 3} for n, _ in LADOS}, **{f"leg_{n}": {"scale": (.16,) * 3} for n, *_ in PATAS}, "tail": {"scale": (.08,) * 3}, **{f"antenna_{n}": {"scale": SOME} for n, _ in LADOS},
        **{f"eye_{n}": {"position": (.5 * s, -4.7, -3.4), "rotation": (50, 0, 0)} for n, s in LADOS}, **{f"ball_{n}": {"rotation": (-48, 0, -8 * s)} for n, s in LADOS}}}


def _segura(passos):
    """Firma as pausas: entre dois valores iguais, a curva macia ainda balançaria com o embalo dos vizinhos."""
    sai = []
    for (t, v), (t2, v2) in zip(passos, passos[1:]):
        sai += [(t, v), (t + .04, v), (t2 - .04, v)] if tuple(v) == tuple(v2) and t2 - t > .12 else [(t, v)]
    return [*sai, passos[-1]]


def _cena(dura, de, para, passos):
    """Uma ação escrita nas medidas do modelo, com o meio de cada canal. O começo é a pose do estado `de` e o fim é a do estado `para`, que já está tocando por baixo: aqui sai só a diferença."""
    corpo, ossos = [(0, VESTE[de].get("body", {}).get("position", O)), *passos["body"]["position"], (dura, VESTE[para].get("body", {}).get("position", O))], {}
    passos = {k: {"position": _dentro(k, corpo, 0, dura)} for k in PIVO if k not in passos} | passos       # as casas que não entram na história vão junto, no esconderijo
    for o, canais in passos.items():
        for canal, meio in canais.items():
            tamanho = canal == "scale"
            antes, base = (VESTE[e].get(o, {}).get(canal, UM if tamanho else O) for e in (de, para))
            curva = retas if tamanho or (o in PIVO and canal == "position") else chaves       # as casas trocam de lugar num instante
            ossos.setdefault(o, {})[canal] = curva(*((t, [round(a / b if tamanho else a - b, 3) for a, b in zip(v, base)]) for t, v in _segura([(0, antes), *meio, (dura, base)])))
    return gesto(dura, ossos)


def _dentro(casa, corpo, de, ate):
    """A casa escondida acompanhando o corpo, que anda por `corpo`, do instante `de` ao `ate`."""
    horas, valores = [t for t, _ in corpo], list(zip(*(v for _, v in corpo)))
    return [(t, _guarda(casa, [float(np.interp(t, horas, v)) for v in valores])) for t in sorted({de, ate, *(t for t in horas if de < t < ate)})]


def _corre(*trechos):
    """As patas correndo em cada trecho (de, até): duas no ar e duas no chão."""
    sai = {}
    for n, s, k in PATAS:
        passos = []
        for de, ate in trechos:
            m = max(2, round((ate - de) / .13))
            vai = [(-1) ** (i + k + (s < 0)) * (0 < i < m) for i in range(m + 1)]
            passos += [(de + (ate - de) * i / m, (0, 15 * v, -20 * s * (v > 0))) for i, v in enumerate(vai)]
        sai[f"leg_{n}"] = {"rotation": passos}
    return sai


# ele se contorce, sai da casa em três arrancos, e ela cai no chão atrás dele
SAI = [(0, O), (.2, (0, -.2, .9)), (.45, (0, .4, -3)), (.6, (0, 0, -3.6)), (.85, (0, .4, -7.5)), (1, (0, 0, -8)), (1.25, (0, .3, -11)), (1.4, FORA)]


def _estica(*trechos):
    """O rabo reto em cada trecho (de, até): enrolado, ele não passa na boca da casa."""
    return {o: {"rotation": [k for de, ate in trechos for k in ((de - .15, O), (de, (reto, 0, 0)), (ate, (reto, 0, 0)), (ate + .2, O))]} for o, reto in (("tail_mid", -26), ("tail_tip", -48))}


def _larga(casa): return [(.9, O), (1.05, (0, CHAO[casa], 0)), (1.15, (0, CHAO[casa] + .9, 0)), (1.27, (0, CHAO[casa], 0))]


def _acha(casa, corpo, t, giro, patas, reto=()):
    """A casa nova cai atrás dele no instante `t`. Ele leva um susto, olha, entra de costas, ergue ela e se ajeita. `corpo`, `giro`, `patas` e `reto` (o rabo) são o que ele fez até ali."""
    chao = CHAO[casa]
    corpo += [(t + .35, FORA), (t + .48, (0, 2.4, -11.6)), (t + .66, FORA), (t + 1.1, FORA), (t + 1.35, (0, .3, -7)), (t + 1.7, (0, .2, -2)), (t + 1.9, (0, .5, .6)), (t + 2.05, O)]
    giro += [(t + .7, O), (t + .95, (0, 30, 0)), (t + 1.1, (0, 24, 0)), (t + 1.35, (0, -6, 0)), (t + 1.7, (0, 6, 0)), (t + 2.05, O), (t + 2.2, (0, 9, 4)), (t + 2.4, (0, -9, -4)), (t + 2.6, (0, 6, 2)), (t + 2.8, O)]
    return {
        "body": {"position": corpo, "rotation": giro}, **_corre(*patas, (t + 1.05, t + 2.05), (t + 2.1, t + 2.7)),
        casa: {"position": [*_dentro(casa, corpo, 0, t - .01), (t, (0, 13, 1)), (t + .35, (0, chao, 1)), (t + .46, (0, chao + 1.6, 1)), (t + .6, (0, chao, 1)), (t + 1.4, (0, chao, 0)), (t + 1.65, (0, chao + 3.6, 0)), (t + 1.9, (0, 1.2, 0)), (t + 2.05, O)],
               "scale": [(t, SOME), (t + .1, UM)], "rotation": [(t - .01, O), (t + .01, (0, 0, -30)), (t + .35, (8, 0, 0)), (t + .47, (-6, 0, 6)), (t + .6, O), (t + 1.4, O), (t + 1.65, (-22, 0, 0)), (t + 1.9, (6, 0, 0)), (t + 2.05, O), (t + 2.2, (0, 0, -8)), (t + 2.4, (0, -5, 8)), (t + 2.6, (0, 4, -5)), (t + 2.8, O)]},
        "tail": {"rotation": [(.9, O), *[(1.1 + .25 * i, (8, 14 * (-1) ** i, 0)) for i in range(int((t + .1) / .25))], (t + 1.2, (-7, 0, 0)), (t + 1.75, (-7, 0, 0)), (t + 2, O)]}, **_estica(*reto, (t + 1.15, t + 1.85)),
        **{f"eye_{n}": {"rotation": [(t + .3, O), (t + .48, (-16, 0, -10 * s)), (t + .75, (-6, 0, 0)), (t + 1.1, (-20, 0, 0)), (t + 1.6, (-24, 0, 0)), (t + 2.05, O)], "scale": [(t + .35, UM), (t + .48, (1, 1.3, 1)), (t + .7, UM)]} for n, s in LADOS},
        "arm_right": {"rotation": [(t + .35, O), (t + .48, (-30, 0, 0)), (t + .7, O), (t + 2.75, O), (t + 2.9, (-22, 0, 0)), (t + 3.05, (-10, 0, 0))]}, "pincer_right": {"rotation": [(t + 2.75, O), (t + 2.88, (-26, 0, 0)), (t + 2.96, (14, 0, 0)), (t + 3.05, (-14, 0, 0))]}}


def movimentos():
    def fica(estado): return {o: {canal: list(v) for canal, v in canais.items()} for o, canais in VESTE[estado].items()}

    def parado(estado, casa):
        """Um olho procura de cada vez, as antenas dão uns trancos, a garra grande abre e fecha, e a casa balança."""
        vez = "math.sin(q.anim_time * 38)"
        return sempre({
            **fica(estado), casa: {"rotation": [onda(1, 55), 0, onda(1.8, 40)]}, "body": {"position": [0, onda(.18, 110), 0]},
            **{f"eye_{n}": {"rotation": [f"math.max(0, {vez} * {s}) * math.sin(q.anim_time * 170) * 9 + q.target_x_rotation * 0.3", 0, f"math.max(0, {vez} * {s}) * math.sin(q.anim_time * 120) * 16 + math.clamp(q.target_y_rotation, -50, 50) * 0.2"]} for n, s in LADOS},
            **{f"antenna_{n}": {"rotation": [f"{onda(4, 95, 60 * s)} - math.max(0, math.sin(q.anim_time * 190 + {80 * s}) - 0.75) * 90", 0, onda(4 * s, 70)]} for n, s in LADOS},
            "claw_right": {"rotation": [onda(3, 80), 0, 0]}, "pincer_right": {"rotation": ["math.max(0, math.sin(q.anim_time * 80)) * -13", 0, 0]}, "pincer_left": {"rotation": ["math.max(0, math.sin(q.anim_time * 230) - 0.5) * -40", 0, 0]},
            "mouth": {"rotation": [onda(7, 260), 0, 0]}})

    anda = "q.modified_distance_moved * 260"

    def andar(casa):
        """De banda, ligeiro, com a casa sacudindo atrasada."""
        return sempre({
            "root": {"rotation": [0, 34, f"4 + math.sin({anda}) * 2"], "position": [0, f"math.abs(math.sin({anda})) * 0.6", 0]}, casa: {"rotation": [f"math.sin({anda} * 2 - 60) * 2.5", 0, f"math.sin({anda} - 70) * 5"], "position": [0, f"math.abs(math.sin({anda} - 50)) * 0.5", 0]},
            **{f"leg_{n}": {"rotation": [0, f"{9 * k * s} + math.sin({anda} + {180 * k + 90 * (s < 0)}) * 15", f"math.max(0, math.cos({anda} + {180 * k + 90 * (s < 0)})) * {-20 * s}"]} for n, s, k in PATAS},
            **{f"eye_{n}": {"rotation": [f"math.sin({anda} - 90) * 5", 0, 0]} for n, _ in LADOS}, **{f"antenna_{n}": {"rotation": [f"math.sin({anda} - 120) * 10 - 14", 0, 0]} for n, _ in LADOS}})

    fundo = VESTE["enterrado"]
    enterrado = fica("enterrado") | {                        # só os olhos andam, um de cada vez, e o balde sobe um fio quando ele respira
        "bucket": {"position": [0, onda(.12, 50, 0, fundo["bucket"]["position"][1]), 1], "rotation": [onda(.8, 50, 0, -14), 0, 3]},
        **{f"eye_{n}": {"position": [f"{x}", f"{y} - math.max(0, math.sin(q.anim_time * 31 + {90 * s}) - 0.8) * 9", f"{z}"], "rotation": [50, 0, f"math.sin(q.anim_time * 47 + {60 * s}) * 9"]} for n, s in LADOS for x, y, z in (fundo[f"eye_{n}"]["position"],)}}

    # ---- mudar de casa: a concha tomba para o lado e some, e o capacete cai do céu
    corpo, chao = list(SAI), CHAO["shell"]
    mudar = _acha("helmet", corpo, 2.0, [(.2, (4, 0, 0)), (.45, (0, 6, 0)), (.85, (0, -6, 0)), (1.25, O)], [(.25, 1.4)], [(.35, 1.2)]) | {
        "shell": {"position": [*_larga("shell"), (1.5, (0, chao, 0)), (1.7, (6, .8, 0)), (1.88, (12.5, -.6, 1)), (2.7, (12.5, -.6, 1)), (2.95, (12.5, -4, 1)), *_dentro("shell", corpo, 2.96, MUDAR)],
                  "rotation": [(1.45, O), (1.7, (0, 0, 50)), (1.88, (0, 0, 92)), (2, (0, 0, 84)), (2.12, (0, 0, 90)), (2.95, (0, 0, 90)), (2.97, O)], "scale": [(2.7, UM), (2.95, SOME)]}}

    def entregar(casa, estado):
        """Sai, dá a volta por trás, empurra a casa para quem deu o balde, entra nele de costas, e o balde vira por cima. Os olhos saem por último, um e depois o outro."""
        chao, z = CHAO[casa], {"shell": 23, "helmet": 24.4}[casa]       # `z`: onde a garra encosta nas costas da casa
        corpo = [*SAI, (1.6, FORA), (1.85, (7, .3, -10)), (2.1, (14, .2, -2)), (2.4, (15.5, .3, 11)), (2.7, (11, .2, z)), (2.95, (4, .2, z + 2)), (3.15, (3, 0, z)), (3.25, (3, 0, z)), (3.65, (3, 0, z - 7)), (4.05, (3, 0, z - 14)), (4.2, (3.4, 0, z - 13.4)),
                 (4.5, (10, .2, 8)), (4.8, (14.5, .3, -2)), (5.15, (7, .3, -12)), (5.4, FORA), (5.7, (0, .5, -6)), (6.1, (0, 1.2, 1)), (6.25, NA_AREIA)]
        def some(t, quanto): return {"scale": [(t, UM), (t + .2, quanto)]}
        return _cena(ENTREGAR, estado, "enterrado", {
            "body": {"position": corpo, "rotation": [(.2, (4, 0, 0)), (.45, (0, 6, 0)), (.85, (0, -6, 0)), (1.25, O), (1.7, O), (2.1, (0, -12, 0)), (2.7, (0, 8, 0)), (3.1, O), (3.25, (5, 0, 0)), (4.05, (5, 0, 0)), (4.3, O), (5.4, O), (5.7, (0, -6, 0)), (6, (0, 5, 0)), (6.25, O)],
                     "scale": [(5.95, UM), (6.1, (.68,) * 3), (6.6, (.68,) * 3), (6.9, UM)]},      # encolhe para caber no balde que vira
            **{o: v | some(5.95, (.16,) * 3) for o, v in _corre((.25, 1.4), (1.65, 3.15), (3.25, 4.05), (4.2, 5.4), (5.5, 6)).items()},
            casa: {"position": [*_larga(casa), (3.25, (0, chao, 0)), (3.65, (0, chao, -7)), (4.05, (0, chao, -14)), (4.4, (0, chao, -14)), (4.75, (0, 5, -22)), *_dentro(casa, corpo, 4.76, ENTREGAR)], "scale": [(4.4, UM), (4.75, SOME)], "rotation": [(3.25, O), (3.4, (0, 5, 0)), (3.65, (0, -3, 0)), (3.85, (0, 5, 0)), (4.05, O)]},
            "bucket": {"position": [*_dentro("bucket", corpo, 0, 4.6), (4.61, (0, 14, 1)), (4.9, (0, -1.5, 1)), (5, (0, .2, 1)), (5.12, (0, -1.5, 1)), (6.2, (0, -1.5, 1)), (6.38, (0, 1, 1)), (6.52, (0, -2, 1)), (6.9, (0, -1.6, 1)), (7.3, (0, -.4, 1))],
                       "rotation": [(4.6, O), (4.62, (-50, 0, 0)), (4.9, (-90, 0, 0)), (6.15, (-90, 0, 0)), (6.38, (-40, 0, 0)), (6.52, (0, 0, 0)), *[(6.65 + .11 * i, (-2 * i, 8 * (-1) ** i, 3 * (-1) ** i)) for i in range(6)], (7.4, (-14, 0, 3))], "scale": [(4.61, SOME), (4.72, UM)]},
            "mound": {"position": [*_dentro("mound", corpo, 0, 6.52), (6.53, O)], "scale": [(6.53, SOME), (6.54, (.7, .05, .7)), (6.8, (.86, .8, .86)), (6.9, (.84, .6, .84)), (7.2, (1.04, 1.12, 1.04)), (7.35, UM)]},
            "handle": {"rotation": [(4.6, O), (6.15, (30, 0, 0)), (6.52, (-90, 0, 0)), (6.7, (-40, 0, 0)), (6.9, (-47, 0, 0))]},
            "claw_right": {"rotation": [(2.7, O), (3.1, (-6, -24, 0)), (4.05, (-6, -24, 0)), (4.35, O)]}, "pincer_right": {"rotation": [(2.7, O), (3.1, (ABERTA + 3, 0, 0)), (4.05, (ABERTA + 3, 0, 0)), (4.15, (-10, 0, 0)), (4.35, O)]},
            "arm_right": some(5.9, (.16,) * 3), "arm_left": some(5.9, (.16,) * 3), **_estica((.35, 1.2), (5.45, 6.3)),
            "tail": {"rotation": [(.9, O), *[(1.1 + .25 * i, (8, 14 * (-1) ** i, 0)) for i in range(16)], (5.45, (-7, 0, 0)), (6, O)]} | some(5.95, (.08,) * 3), **{f"antenna_{n}": some(5.75, SOME) for n, _ in LADOS},
            **{f"eye_{n}": {"position": [(5.7, O), (6.1, (0, -1.5, 1)), (7.2 + d, (.5 * s, -4.7, 0)), (7.4 + d, (.5 * s, -4.7, -3.7))], "rotation": [(2.9, O), (3.2, (-10, 0, 0)), (3.6, (-10, 0, 8)), (4.05, (-10, 0, -8)), (4.3, O), (5.7, O), (6, (70, 0, 0)), (7.2, (50, 0, 0))], "scale": [(5.85, UM), (6.05, (.3,) * 3), (7.25 + d, (.3,) * 3), (7.4 + d, UM)]} for n, s in LADOS for d in (.4 * (s < 0),)},
            **{f"ball_{n}": {"rotation": [(5.8, O), (7, (-48, 0, -8 * s))]} for n, s in LADOS}})

    # ---- sair da areia: sacode, joga o balde para trás, e acha outra concha
    corpo = [(0, NA_AREIA), (1.22, NA_AREIA), (1.5, (0, 5, -3)), (1.75, (0, 3, -9)), (1.9, FORA)]
    cresce = {"scale": [(1.22, (.16,) * 3), (1.38, UM)]}
    sair = _acha("shell", corpo, 2.2, [(1.22, O), (1.5, (-14, 0, 0)), (1.86, O), *[(1.92 + .08 * i, (0, 8 * (-1) ** i, 5 * (-1) ** i)) for i in range(5)], (2.35, O)], [(1.5, 1.95)])
    for o, v in ({f"leg_{n}": cresce for n, *_ in PATAS} | {f"arm_{n}": cresce for n, _ in LADOS} | {"tail": {"scale": [(1.22, (.08,) * 3), (1.38, UM)]}} | {f"antenna_{n}": {"scale": [(1.3, SOME), (1.45, UM)]} for n, _ in LADOS}).items():
        sair[o] = sair.get(o, {}) | v
    for n, s in LADOS:
        olho = sair[f"eye_{n}"]
        olho["position"] = [(.2, (.5 * s, -4.7, -3.4)), (.35, (.5 * s, -4.7, -.5)), (1.2, (0, -1, 1)), (1.4, O)]
        olho["rotation"] = [(1.15, (50, 0, 0)), (1.42, O), *olho["rotation"]]
        olho["scale"] = [(.2, UM), (.4, (.3,) * 3), (1.22, (.2,) * 3), (1.4, UM), *olho["scale"]]
        sair[f"ball_{n}"] = {"rotation": [(1.15, (-48, 0, -8 * s)), (1.42, O)]}
    sair |= {
        "handle": {"rotation": [(1, (-47, 0, 0)), (1.4, (-60, 0, 0)), (1.9, O)]},
        "bucket": {"position": [*[(.15 + .1 * i, (.4 * (-1) ** i, -.4 + .5 * (i % 2), 1)) for i in range(9)], (1.1, (0, -1, 1)), (1.32, (0, 10, 2)), (1.6, (1, 17, 12)), (1.95, (2, 6, 24)), *_dentro("bucket", corpo, 1.96, SAIR)],
                   "rotation": [*[(.15 + .1 * i, (-10, 8 * (-1) ** i, 5 * (-1) ** i)) for i in range(9)], (1.1, (-8, 0, 0)), (1.32, (-30, 0, 0)), (1.95, (-250, 20, 0)), (1.96, O)], "scale": [(1.65, UM), (1.95, SOME)]},
        "mound": {"position": [(2.1, O), *_dentro("mound", corpo, 2.11, SAIR)], "scale": [(.15, UM), (.35, (1.06, .75, 1.06)), (.5, (1.02, .95, 1.02)), (.8, (1.12, .5, 1.12)), (1.1, (1.16, .4, 1.16)), (1.4, (1.22, .12, 1.22)), (1.9, (1.22, .1, 1.22)), (2.1, SOME)]}}

    # ---- a porta: o corpo escorrega para dentro por trás da garra grande, que fica atravessada na boca da concha com o braço escondido dentro da mão, e um olho espia por cima dela
    dentro, porta = (0, -1, 7.5), (-.6, -.6, 2.8)          # o corpo lá dentro, e o ombro da garra com ela encostada na boca
    vai = ((.12, (0, 1.2, -.5), (0, 1.2, -.5)), (.25, O, (0, .2, 0)), (.55, dentro, porta), (3.4, dentro, porta), (3.75, (0, .5, -.8), (0, .5, -.8)), (3.95, O, O))       # (instante, o corpo, o ombro), os dois no mundo
    # a pinça aperta dez graus a mais: o parado continua abrindo ela por baixo, e assim mesmo a porta fica fechada
    def puxa(t, volta=3.6, quanto=.1): return {"scale": [(t, UM), (t + .15, (quanto,) * 3), (volta, (quanto,) * 3), (volta + .2, UM)]}
    recolher = {
        "body": {"position": [(t, b) for t, b, _ in vai]}, **{f"leg_{n}": puxa(.2) | {"position": [(.2, O), (.4, (-1.2 * s, 0, 0)), (3.55, (-1.2 * s, 0, 0)), (3.8, O)]} for n, s, _ in PATAS}, "arm_left": puxa(.18), "tail": puxa(.2, 3.6, .06), **{f"antenna_{n}": puxa(.15, 3.75, .05) for n, _ in LADOS},
        "shell": {"position": [(.45, O), (.6, (0, chao, 0)), (.7, (0, chao + .8, 0)), (.8, (0, chao, 0)), (3.4, (0, chao, 0)), (3.6, (0, .8, 0)), (3.8, O)], "rotation": [(.5, O), (.68, (-5, 0, 4)), (.85, (3, 0, -3)), (1, O), (3.4, O), (3.7, (0, 0, -6)), (3.95, (0, 0, 7)), (4.2, (0, 0, -5)), (4.45, O)]},
        "arm_right": {"scale": [(.2, UM), (.5, (1.2,) * 3), (3.4, (1.2,) * 3), (3.7, UM)], "position": [(t, tuple(o - b for o, b in zip(ombro, corpo))) for t, corpo, ombro in vai], "rotation": [(.15, O), (.45, (0, -58, 0)), (3.4, (0, -58, 0)), (3.75, O)]},
        "claw_right": {"rotation": [(.15, O), (.45, (-4, -56, 0)), (3.4, (-4, -56, 0)), (3.75, O)], "position": [(.15, O), (.45, (-1.1, 0, 0)), (3.4, (-1.1, 0, 0)), (3.7, O)]}, "pincer_right": {"rotation": [(.2, O), (.55, (ABERTA + 10, 0, 0)), (3.4, (ABERTA + 10, 0, 0)), (3.6, (-8, 0, 0)), (3.85, O)], "position": [(.2, O), (.55, (0, -.58, 0)), (3.4, (0, -.58, 0)), (3.6, O)]},
        "eye_right": puxa(.12, 3.65) | {"rotation": [(.1, O), (.3, (70, 0, 0)), (3.6, (70, 0, 0)), (3.85, O)]},
        "eye_left": {"scale": [(.12, UM), (.27, (.1,) * 3), (1.6, (.1,) * 3), (1.8, UM), (2.7, UM), (2.85, (.1,) * 3), (3.65, (.1,) * 3), (3.85, UM)], "position": [(1.4, O), (1.6, (0, -1.4, -6)), (1.8, (0, 0, -6)), (2.65, (0, 0, -6)), (2.85, (0, -1.4, -6)), (3, O)],
                     "rotation": [(.1, O), (.3, (70, 0, 0)), (1.4, (70, 0, 0)), (1.6, O), (1.8, O), (2.05, (0, 0, 14)), (2.3, (0, 0, 14)), (2.45, (0, 0, -14)), (2.6, (0, 0, -14)), (2.85, O)]}}
    return {
        "parado": parado("nautilo", "shell"), "andar": andar("shell"), "parado_capacete": parado("capacete", "helmet"), "andar_capacete": andar("helmet"), "enterrado": sempre(enterrado),
        "mudar_de_casa": _cena(MUDAR, "nautilo", "capacete", mudar), "entregar_concha": entregar("shell", "nautilo"), "entregar_capacete": entregar("helmet", "capacete"), "desenterrar": _cena(SAIR, "enterrado", "nautilo", sair), "recolher": _cena(RECOLHER, "nautilo", "nautilo", recolher)}


MOB = Mob(
    nome="caranguejo_eremita", titulo={"pt_BR": "Caranguejo-Eremita", "en_US": "Hermit Crab"}, corpo=corpo, movimentos=movimentos, densidade=3,
    estados=("nautilo", "capacete", "enterrado"), repouso={"capacete": "parado_capacete", "enterrado": "enterrado"}, passeio={"capacete": "andar_capacete"},
    no_estado={"mudar_de_casa": "capacete", "entregar_concha": "enterrado", "entregar_capacete": "enterrado"},
    acoes={"mudar_de_casa": (MUDAR, "minecraft:iron_helmet"), "entregar_concha": (ENTREGAR, "minecraft:bucket"), "entregar_capacete": (ENTREGAR, "minecraft:water_bucket"), "desenterrar": (SAIR, "minecraft:nautilus_shell"), "recolher": (RECOLHER, "minecraft:stick")},
    melhor={"mudar_de_casa": .5, "entregar_concha": .47, "entregar_capacete": .47, "desenterrar": .27, "recolher": .45},
    faz="Mora na casa que achar: uma concha de náutilo ou um capacete velho. Dê um balde, e ele entrega o que tem nas costas e se enterra na areia.",
    ovo=("#DA562A", "#ECD6B8"), caixa=(.7, .7), limites=(5, 3, 1), vida=8)
