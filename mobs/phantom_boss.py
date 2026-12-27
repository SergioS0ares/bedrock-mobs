"""Phantom Boss: o Phantom do jogo, cinco vezes maior e meio morto.

As cores são as do Phantom comum: índigo rasgado, espinha de osso, barriga cor de carne e olhos verdes. O que é só dele: a coroa de chifres, a boca que
abre, as garras embaixo e o peito aberto, com um coração de alma aceso entre as costelas. É o ponto fraco, e aparece mais quando ele empina para rugir.
Usa um ponto de pintura por medida, como os mobs do jogo: no dobro, uma asa destas não caberia numa folha razoável."""
import math
import random

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, retas, sempre
from .tinta import OSSO, nada

PELE = [(24, 28, 50), (31, 37, 63), (41, 47, 74), (55, 67, 119), (67, 81, 138), (80, 97, 164), (104, 122, 190)]
SOMBRA = [(20, 26, 42), (31, 37, 63), (45, 63, 86), (54, 68, 90), (66, 84, 108)]
CARNE = [(72, 50, 66), (98, 70, 88), (126, 98, 123), (166, 129, 121), (192, 156, 133), (213, 183, 148)]
ALMA = [(18, 58, 40), (30, 98, 56), (52, 146, 70), (80, 186, 76), (150, 236, 124), (226, 255, 204)]


# ---------- a pintura ----------

def pele(t, lado, cubo):
    """Couro índigo, com as mechas em pé que o Phantom do jogo tem."""
    faixa, a = t.ruido(1.6, 5), t.ruido(5)
    i = 2 + (faixa > .34) + (faixa > .56) + (faixa > .78) - (a < .3)
    if lado == "down":
        i = i - 1
    elif lado != "up":
        i = i - (t.y > t.h * .62)
    t.tons(PELE, i)
    t.tons(SOMBRA, 1 + (a > .5) + (faixa > .6), t.ruido(3, 5) > .74)


def dorso(t, lado, cubo):
    """A espinha de osso no meio das costas, com as costelas marcadas na pele."""
    pele(t, lado, cubo)
    meio = abs(t.x - (t.w - 1) / 2)
    t.tons(SOMBRA, 1 + (t.y % 4 > 1), (t.y % 4 < 1) & (meio < t.w * .36))
    onde = meio < max(1, t.w * .1)
    t.tons(OSSO, 4 + (meio < .8) - 2 * (t.y % 4 == 3), onde)
    t.tons(OSSO, 2 + (t.y % 2), (t.y % 4 == 1) & (meio < t.w * .22) & ~onde)


def barriga(t, lado, cubo):
    """Carne clara com as listras roxas."""
    a = t.ruido(3)
    t.tons(CARNE, 3 + (a > .4) + (a > .7))
    t.tons(CARNE, 1 + (a > .5), (t.y % 4 == 0) | (t.beira() == 0))


def couro_e_barriga(t, lado, cubo):
    pele(t, lado, cubo)
    t.tons(CARNE, 2 + (t.ruido(2) > .5), t.y >= t.h - 2)


def carne_viva(t, lado, cubo):
    a = t.ruido(2.5)
    t.tons(CARNE, (a > .35).astype(int) + (a > .7))


def osso_velho(t, lado, cubo):
    """Osso claro em cima e manchado embaixo, com trincas."""
    a, v = t.ruido(3), (t.y / max(1, t.h - 1)) if lado not in ("up", "down") else np.full((t.h, t.w), .2 if lado == "up" else .9)
    t.tons(OSSO, 5 - (v > .4) - (v > .8) - (a > .66) - (a > .86))
    if min(t.w, t.h) >= 4:
        t.cor(OSSO[1], (t.beira() == 0) & (t.ruido(3) > .45))


def dente(t, lado, cubo):
    v = t.y / max(1, t.h - 1) if t.h > t.w else np.zeros((t.h, t.w))
    t.tons(OSSO, 6 - (v > .5) - (t.x == t.w - 1))


def garra(t, lado, cubo):
    t.tons([(24, 20, 26), (40, 34, 42), (60, 52, 60), (88, 78, 84), (124, 112, 112)], 2 + (t.ruido(2) > .5) + (t.y == 0) - (t.y == t.h - 1))


def crista(t, lado, cubo):
    """A testa: osso por cima, pele nas beiras."""
    osso_velho(t, lado, cubo)
    if lado == "up":
        onde = t.ruido(3) + (abs(t.x - (t.w - 1) / 2) / t.w) > .92
        t.tons(PELE, 2 + (t.ruido(2) > .5), onde)


def olho(t, lado, cubo):
    longe = abs(t.x - (t.w - 1) / 2) / t.w + abs(t.y - (t.h - 1) / 2) / t.h
    t.tons(ALMA, 3 + (longe < .5) + (longe < .25), luz=True)


def alma(t, lado, cubo):
    """O coração: chama de alma presa, com veias escuras por cima."""
    a = t.ruido(2.6)
    t.tons(ALMA, 2 + (a > .3) + (a > .5) + (a > .72), luz=True)
    veia = abs(t.ruido(3) - .5) < .05
    t.cor(ALMA[0], veia)


def goela(t, lado, cubo):
    a = t.ruido(3)
    t.tons(ALMA, 1 + (a > .5) + (a > .75), luz=True)
    t.tons(CARNE, a > .4, t.beira() == 0)


def _recorte(cubo, w, d, afina, dentes, buracos):
    """Quais pontos da membrana existem, medidos a partir do corpo (u) e da frente (v): o mesmo desenho em cima e embaixo."""
    sorte = random.Random(f"{abs(cubo['origin'][0] + (cubo['size'][0] if cubo['origin'][0] < 0 else 0)):.1f} {cubo['origin'][2]} {w} {d}")
    longo, u = np.zeros(w), 0
    while u < w:                                             # tiras de 2 ou 3 pontos, cada uma rasgada num lugar
        largo, k = sorte.choice((2, 2, 3)), u / max(1, w - 1)
        arco = 1 - .2 * math.sin(math.pi * k)                # entre um osso e outro, a pele encolhe
        longo[u:u + largo] = d * arco * (1 - (1 - afina) * k) - sorte.uniform(0, dentes)
        u += largo
    v, uu = np.mgrid[0:d, 0:w]
    tem = v < longo[None, :]
    for _ in range(buracos):
        a, b, ra, rb = sorte.uniform(.15, .85) * w, sorte.uniform(.35, .8) * d, sorte.uniform(1, 2.2), sorte.uniform(1.6, 4)
        tem &= ((uu - a) / ra) ** 2 + ((v - b) / rb) ** 2 > 1
    return tem, v, uu, longo


def membrana(afina=1.0, dentes=7, buracos=3, riscos=3):
    """A pele da asa: tiras em tons de índigo, veias que saem do osso, e a beira de trás toda rasgada."""
    def pinta(t, lado, cubo):
        if lado not in ("up", "down"):
            return
        tem, v, u, longo = _recorte(cubo, t.w, t.h, afina, dentes, buracos)
        fundo = v / np.maximum(1, longo)[None, :]
        tira = np.array([random.Random(f"{k // 2} {cubo['origin']}").random() for k in range(t.w)])[None, :]
        if lado == "up":
            i = 4 + (tira > .6) - (tira < .3) - (fundo > .55) - (fundo > .82)
            cores = np.array(PELE, np.uint8)[np.clip(i, 0, 6)]
        else:
            i = 3 - (tira < .4) - (fundo > .6) + (tira > .8)
            cores = np.array(SOMBRA, np.uint8)[np.clip(i, 0, 4)]
        for k in range(1, riscos + 1):                       # veias
            linha = abs(u - (t.w * k / (riscos + 1) + v * .22)) < .6
            cores[linha & (fundo < .85)] = CARNE[2] if lado == "down" else PELE[1]
        beira = tem & ~np.pad(tem, ((0, 1), (0, 0)))[1:]     # a última linha de cada tira
        cores[beira] = SOMBRA[0]
        ao_contrario = cubo["origin"][0] < 0                 # na asa da direita dele, o corpo fica do outro lado do desenho
        for m in (tem, cores):
            if ao_contrario:
                m[:] = m[:, ::-1].copy()
            if lado == "up":                                 # em cima, a frente fica embaixo no desenho
                m[:] = m[::-1].copy()
        t.px[tem, :3], t.px[tem, 3] = cores[tem], 255
    return pinta


def trapo(t, lado, cubo):
    """Um pedaço de pele pendurado, rasgado embaixo."""
    pele(t, lado, cubo)
    if lado in ("up", "down"):
        return
    longo = np.array([t.h * (.95 - .55 * random.Random(f"{k // 2} {cubo['origin'][1:]}").random()) for k in range(t.w)])
    if lado in ("west", "south"):
        longo = longo[::-1]
    t.px[t.y >= longo[None, :]] = 0


# ---------- o corpo ----------

ALTO = 27                                                    # a altura das asas


def _asa(s):
    """Três partes, como um braço: do corpo ao punho, do punho ao dedo, e a ponta. Cada uma leva o osso na frente e a pele atrás dele."""
    n, y = "left" if s > 0 else "right", ALTO
    return [
        osso(f"wing_{n}", "torso", (10 * s, y, -9), [
            par(s, osso_velho, [9, y - 1.75, -12], [31, 4, 4.5]), par(s, pele, [9.1, y - 2.25, -10], [14, 5, 6]),
            par(s, membrana(1, 6, 3), [9, y, -8], [31, .5, 34]),
            par(s, osso_velho, [24, y - .75, -9], [1.75, 1.75, 30], [0, -8, 0], [25, y, -9])], (0, 4 * s, -15 * s)),
        osso(f"forearm_{n}", f"wing_{n}", (39.5 * s, y, -9.75), [
            par(s, osso_velho, [39, y - 1.25, -11.5], [35, 3.25, 3.5]), par(s, osso_velho, [37.25, y - 2, -12.75], [5, 4.75, 5.5]),
            par(s, membrana(.92, 8, 4), [39.5, y + .1, -8.5], [34.5, .5, 33]),
            par(s, osso_velho, [39, y - .6, -9], [1.5, 1.5, 32], [0, -5, 0], [40, y, -9]), par(s, osso_velho, [57, y - .5, -9], [1.25, 1.25, 30], [0, -14, 0], [57.5, y, -9]),
            par(s, garra, [39, y - 1.25, -20], [2.5, 2.75, 8], [-14, 0, 0], [40, y, -12]), par(s, garra, [39.4, y - 1, -25], [1.75, 2, 6], [-34, 0, 0], [40, y - 1, -19])], (0, -12 * s, 17 * s)),
        osso(f"wingtip_{n}", f"forearm_{n}", (73.5 * s, y, -9.75), [
            par(s, osso_velho, [73, y - .75, -11], [31, 2.25, 2.5]), par(s, osso_velho, [71.75, y - 1.25, -11.75], [3.75, 3.25, 4]),
            par(s, membrana(.16, 6, 2, 2), [73.75, y + .2, -8.75], [30, .5, 30]),
            par(s, osso_velho, [73.25, y - .4, -9], [1.25, 1.25, 28], [0, -8, 0], [74, y, -9]), par(s, osso_velho, [103, y - .5, -10.5], [6, 1.5, 1.5], [0, -16, 0], [103, y, -10])], (0, -16 * s, 10 * s))]


def _chifre(s, nome, x, y, z, gomos):
    """Gomos que saem um da ponta do outro: (grossura, comprimento, quanto levanta, quanto abre)."""
    pai, sai = "head", []
    for k, (g, longo, sobe, abre) in enumerate(gomos):
        sai.append(osso(f"{nome}{k}_{'left' if s > 0 else 'right'}", pai, (x * s, y, z), [par(s, osso_velho, [x - g / 2, y - g / 2, z - 1], [g, g, longo + 1])], (sobe, abre * s, 0)))
        pai, z = sai[-1]["name"], z + longo
    return sai


CAUDA = [(10, 8.5, 11, -4), (8.25, 7, 11, -3), (6.5, 5.75, 10, 2), (5, 4.5, 10, 4), (3.5, 3.25, 10, 6)]   # largura, altura, comprimento e giro de cada gomo


def _cauda():
    pai, y, z, sai = "abdomen", 24.5, 15.5, []
    for i, (w, h, longo, sobe) in enumerate(CAUDA):
        cubos = [c(couro_e_barriga, [-w / 2, y - h / 2, z - .75], [w, h, longo + .75], up=dorso, down=barriga),
                 c(osso_velho, [-.9, y + h / 2 - .75, z + longo * .4], [1.8, 4.2 - .5 * i, 2.4], [-28, 0, 0])]
        if i == len(CAUDA) - 1:                              # o leque rasgado e o ferrão
            cubos += [cb for s in (1, -1) for cb in (par(s, membrana(.35, 5, 1, 2), [1, y + .1 * s, z + 1], [15, .5, 20], [0, -34, 0], [1, y, z + 1]), par(s, osso_velho, [1, y - .5, z], [1.25, 1.25, 19], [0, 26, 0], [1, y, z]))]
            cubos += [c(osso_velho, [-1.25, y - 1.25, z + longo - 1], [2.5, 2.5, 9]), c(garra, [-.75, y - .75, z + longo + 7], [1.5, 1.5, 7])]
        sai.append(osso(f"tail{i}", pai, (0, y, z), cubos, (sobe, 0, 0)))
        pai, z = f"tail{i}", z + longo
    return sai


def _perna(s):
    n = "left" if s > 0 else "right"
    dedos = [par(s, garra, [2.6 + 1.9 * k, 4.6, 7.2 - .6 * (k == 1)], [1.6, 1.8, 5.5], [0, 10 * (1 - k), 0], [3.4 + 1.9 * k, 5.5, 12]) for k in range(3)]
    pontas = [par(s, garra, [2.9 + 1.9 * k, 2, 5.7 - .6 * (k == 1)], [1.1, 4, 1.8], [22, 0, 0]) for k in range(3)]
    return [
        osso(f"leg_{n}", "abdomen", (5 * s, 20, 11), [par(s, pele, [2.5, 13, 8.5], [5, 8.5, 5.5])], (46, 0, -8 * s)),
        osso(f"shin_{n}", f"leg_{n}", (5 * s, 13.5, 11.5), [par(s, osso_velho, [3.75, 6, 10], [2.5, 8.5, 2.75])], (-20, 0, 0)),
        osso(f"claw_{n}", f"shin_{n}", (5 * s, 6, 11.5), [par(s, garra, [3, 4.5, 9.5], [4, 2.25, 4]), *dedos, *pontas, par(s, garra, [4.25, 3.6, 13], [1.5, 1.8, 4.5], [-24, 0, 0])], (34, 0, 0))]


def corpo(estado=None):
    costelas = [z for z in (-15, -10.75, -6.5, -2.25, 2)]
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 24, 0)),
        osso("torso", "body", (0, 24, 2), [
            c(pele, [-9, 22, -17], [18, 7, 22], up=dorso), *dois(pele, [6.5, 23.25, -15], [6, 5, 14]),
            c(carne_viva, [-7.5, 20.5, -15.5], [15, 2, 19]),
            *[cb for z in costelas for cb in dois(osso_velho, [7.75, 13.25, z], [1.75, 9.5, 2.25], [0, 0, -9])],
            *[cb for z in costelas for cb in dois(osso_velho, [1.25, 11.4, z + .1], [6.6, 1.75, 2], [0, 0, 14])],
            c(osso_velho, [-2, 10.75, -15.5], [4, 2, 20]),
            c(trapo, [9.2, 14.5, -14.9], [.5, 8.5, 11], [0, 0, -9]), c(trapo, [-9.7, 15.5, -5], [.5, 7.5, 9], [0, 0, 9]),
            *[c(osso_velho, [-1.25, 28.25, z], [2.5, 5.5 - .3 * k, 2.75], [-26, 0, 0]) for k, z in enumerate((-14, -8.5, -3, 2))]], core=(0, 17, -5)),
        osso("heart", "torso", (0, 20.5, -5), [
            c(alma, [-3.5, 14, -9], [7, 6.5, 8]), c(alma, [-2.5, 13.1, -7.5], [5, 1.25, 5]), c(carne_viva, [-1.25, 20, -11], [2.5, 1.5, 3]), c(carne_viva, [.5, 19.5, -3], [2, 2, 2.5])]),
        *_asa(1), *_asa(-1),
        osso("abdomen", "torso", (0, 24.5, 4), [
            c(couro_e_barriga, [-7, 19.5, 3.5], [14, 9, 12.5], up=dorso, down=barriga),
            *[c(osso_velho, [-1, 28, z], [2, 4.2, 2.5], [-28, 0, 0]) for z in (7, 12)]], (-3, 0, 0)),
        *_cauda(), *_perna(1), *_perna(-1),
        osso("neck", "torso", (0, 25, -16), [
            c(couro_e_barriga, [-6, 20.5, -23], [12, 8, 8], up=dorso, down=barriga),
            *[par(s, membrana(.5, 4, 0, 1), [2, 28.6, -21], [13, .5, 14], [16, 14, -18], [2, 28, -21]) for s in (1, -1)],         # a gola de trapos
            *[par(s, membrana(.5, 4, 0, 1), [4, 24, -21], [12, .5, 13], [4, 18, -42], [4, 24, -21]) for s in (1, -1)]], (4, 0, 0)),
        osso("head", "neck", (0, 25, -22), [
            c(pele, [-10, 20.75, -38], [20, 7, 17], up=crista, down=carne_viva), c(crista, [-6.5, 27, -37], [13, 2, 14]),
            c(osso_velho, [-7.5, 19.5, -42], [15, 3.75, 5]), c(osso_velho, [-3, 22.75, -41], [6, 3, 5]),                          # o focinho
            *dois(carne_viva, [1.75, 21.2, -42.4], [1.5, 1.25, 1]),
            *dois(osso_velho, [2.75, 26.7, -39.5], [9, 2.25, 9], [0, 0, -16]), *dois(osso_velho, [9.25, 19.5, -36], [1.75, 5, 12]),   # as sobrancelhas e as maçãs do rosto
            *dois(dente, [5.25, 16.5, -41.5], [1.75, 4.25, 1.75]), *[c(dente, [x, 18, -41.75], [1.25, 2.5, 1.25]) for x in (-3.9, -1.6, .4, 2.7)],
            *[cb for z in (-37, -33.5, -30) for cb in dois(dente, [8.4, 17.4, z], [1.25, 3.25, 1.75])],
            *[c(osso_velho, [x - 1, 28.25, z], [2, a, 2.25], [-24, 0, -x * 3.2]) for x, z, a in ((0, -36, 6.5), (4, -34, 5), (-4, -34, 5))]], (6, 0, 0)),
        osso("eyes", "head", (0, 23.75, -38), dois(olho, [3.1, 23.2, -38.75], [6.25, 3, 1.25], [0, 0, -14])),
        osso("jaw", "head", (0, 20.5, -24), [
            c(osso_velho, [-8.5, 16, -38.5], [17, 3, 17], up=goela), c(osso_velho, [-5, 15, -40.5], [10, 3, 4]), c(carne_viva, [-6.5, 15.4, -35], [13, 1.25, 12]),
            *dois(dente, [3.2, 17.75, -40.25], [1.5, 3.5, 1.5]), *[cb for z in (-35.5, -32, -28.5) for cb in dois(dente, [7, 18.75, z], [1.25, 2.5, 1.5])]], (15, 0, 0)),
        *[b for s in (1, -1) for b in _chifre(s, "horn", 8, 26.5, -26, [(5, 8, 22, 46), (4, 8, 10, -8), (3, 8, 16, -22), (2, 7, 18, -22)])]]


# ---------- como se mexe ----------

MERGULHO, RUGIDO, RAJADA, AGARRAR, MORTE = 3.0, 2.8, 2.4, 2.4, 4.0
O = (0, 0, 0)
DOIS = (("left", 1), ("right", -1))


def _bate(forca, volta):
    """A batida de asa: cada parte chega um pouco depois da outra, e o corpo sobe quando a asa desce."""
    return {
        "body": {"position": [0, onda(-.16 * forca, volta, 30), 0]},
        **{f"wing_{n}": {"rotation": [onda(.3 * forca, volta, 90), 0, onda(-forca * s, volta)]} for n, s in DOIS},
        **{f"forearm_{n}": {"rotation": [0, 0, onda(-forca * .85 * s, volta, -55)]} for n, s in DOIS},
        **{f"wingtip_{n}": {"rotation": [0, 0, onda(-forca * s, volta, -105)]} for n, s in DOIS}}


def _asas(**tempos):
    """{parte: {t: (x, y, z)}} escrito para a asa esquerda, para as duas."""
    return {f"{parte}_{n}": {"rotation": chaves(*((t, (v[0], v[1] * s, v[2] * s)) for t, v in passos))} for parte, passos in tempos.items() for n, s in DOIS}


def movimentos():
    parado = {
        **_bate(17, 170),
        "torso": {"rotation": [onda(2, 170, 60, -5), 0, 0]}, "neck": {"rotation": [onda(2, 170, 100, 2), 0, 0]}, "head": {"rotation": OLHAR},
        "jaw": {"rotation": [onda(4, 85), 0, 0]}, "heart": {"scale": onda(.07, 400, 0, 1)}, "eyes": {"scale": [1, "math.mod(q.anim_time, 5) > 4.86 ? 0.15 : 1", 1]},
        **{f"tail{i}": {"rotation": [onda(3 + i, 170, -40 * i), onda(2 + 1.5 * i, 70, -35 * i), 0]} for i in range(len(CAUDA))},
        **{f"leg_{n}": {"rotation": [onda(4, 170, 40 * s), 0, 0]} for n, s in DOIS}, **{f"claw_{n}": {"rotation": [onda(8, 120, 60 * s), 0, 0]} for n, s in DOIS}}
    andar = {                                                # planando para a frente: o corpo deita e a cauda estica
        "torso": {"rotation": [9, 0, 0]}, "neck": {"rotation": [-6, 0, 0]}, "abdomen": {"rotation": [-4, 0, 0]},
        **{f"wing_{n}": {"rotation": [0, -6 * s, 3 * s]} for n, s in DOIS}, **{f"leg_{n}": {"rotation": [26, 0, 0]} for n, _ in DOIS}}
    mergulho = {                                             # sobe, fecha as asas, cai de cabeça e abre tudo para frear
        "body": {"position": chaves((0, O), (.6, (0, 14, 6)), (1, (0, 16, 4)), (1.5, (0, -6, -14)), (1.9, (0, -8, -20)), (2.4, (0, 4, -6)), (MERGULHO, O)),
                 "rotation": chaves((0, O), (.6, (-34, 0, 0)), (1, (-6, 0, 0)), (1.35, (62, 0, 0)), (1.75, (52, 0, 0)), (2.15, (-26, 0, 0)), (MERGULHO, O))},
        **_asas(wing=[(0, O), (.6, (0, 0, -34)), (1.05, (0, -40, -14)), (1.4, (0, -58, 6)), (1.8, (0, -54, 4)), (2.15, (0, 14, -30)), (MERGULHO, O)],
                forearm=[(0, O), (.6, (0, 0, -14)), (1.05, (0, 34, 0)), (1.4, (0, 30, -10)), (1.8, (0, 26, -10)), (2.15, (0, 4, -16)), (MERGULHO, O)],
                wingtip=[(0, O), (.6, (0, 0, -20)), (1.4, (0, -34, 0)), (1.8, (0, -30, 0)), (2.15, (0, 6, -22)), (MERGULHO, O)]),
        "head": {"rotation": chaves((0, O), (.6, (18, 0, 0)), (1.35, (-34, 0, 0)), (1.8, (-30, 0, 0)), (2.15, (16, 0, 0)), (MERGULHO, O))},
        "jaw": {"rotation": chaves((0, O), (1.1, O), (1.5, (30, 0, 0)), (1.9, (34, 0, 0)), (2.1, (-12, 0, 0)), (MERGULHO, O))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (1, (20, 0, 0)), (1.8, (24, 0, 0)), (2.15, (-60, 0, 0)), (MERGULHO, O))} for n, _ in DOIS}}
    rugido = {                                               # empina, abre as asas e a boca, e o coração estufa no peito aberto
        "body": {"rotation": chaves((0, O), (.45, (14, 0, 0)), (.85, (-46, 0, 0)), (2, (-42, 0, 0)), (RUGIDO, O)), "position": chaves((0, O), (.45, (0, -3, 0)), (.85, (0, 5, 2)), (2, (0, 5, 2)), (RUGIDO, O))},
        "neck": {"rotation": chaves((0, O), (.45, (10, 0, 0)), (.85, (14, 0, 0)), (1.4, (12, 8, 0)), (1.8, (12, -8, 0)), (2.1, (14, 0, 0)), (RUGIDO, O))},
        "head": {"rotation": chaves((0, O), (.45, (12, 0, 0)), (.85, (10, 0, 0)), (1.2, (12, 0, 4)), (1.6, (10, 0, -4)), (2, (10, 0, 0)), (RUGIDO, O))},
        "jaw": {"rotation": chaves((0, O), (.45, (-14, 0, 0)), (.85, (38, 0, 0)), (1.3, (33, 0, 0)), (1.6, (39, 0, 0)), (2.05, (36, 0, 0)), (RUGIDO, O))},
        "heart": {"scale": chaves((0, (1, 1, 1)), (.6, (.85, .85, .85)), (.9, (1.35, 1.35, 1.35)), (1.2, (1.1, 1.1, 1.1)), (1.5, (1.38, 1.38, 1.38)), (1.8, (1.12, 1.12, 1.12)), (RUGIDO, (1, 1, 1)))},
        **_asas(wing=[(0, O), (.45, (0, -16, 14)), (.85, (0, 12, -34)), (2, (0, 10, -30)), (RUGIDO, O)], forearm=[(0, O), (.45, (0, 10, 16)), (.85, (0, 8, -8)), (2, (0, 8, -6)), (RUGIDO, O)],
                wingtip=[(0, O), (.45, (0, -10, 12)), (.85, (0, 10, -12)), (2, (0, 8, -10)), (RUGIDO, O)]),
        **{f"leg_{n}": {"rotation": chaves((0, O), (.85, (-40, 0, -14 * s)), (2, (-36, 0, -14 * s)), (RUGIDO, O))} for n, s in DOIS},
        **{f"tail{i}": {"rotation": chaves((0, O), (.85, (12, 0, 0)), (2, (10, 0, 0)), (RUGIDO, O))} for i in range(3)}}
    rajada = {                                               # duas batidas para a frente, que empurram quem está no chão
        "body": {"rotation": chaves((0, O), (.45, (-30, 0, 0)), (.75, (-14, 0, 0)), (1.2, (-32, 0, 0)), (1.5, (-14, 0, 0)), (RAJADA, O)),
                 "position": chaves((0, O), (.45, (0, -2, 0)), (.75, (0, 6, 3)), (1.2, (0, 2, 2)), (1.5, (0, 8, 4)), (RAJADA, O))},
        **_asas(wing=[(0, O), (.45, (-20, -16, -52)), (.75, (18, 34, 30)), (1.2, (-20, -16, -52)), (1.5, (18, 34, 30)), (RAJADA, O)],
                forearm=[(0, O), (.45, (0, 0, -22)), (.75, (0, 20, 22)), (1.2, (0, 0, -22)), (1.5, (0, 20, 22)), (RAJADA, O)],
                wingtip=[(0, O), (.45, (0, 0, 26)), (.75, (0, 12, -26)), (1.2, (0, 0, 26)), (1.5, (0, 12, -26)), (RAJADA, O)]),
        "head": {"rotation": chaves((0, O), (.45, (20, 0, 0)), (1.5, (16, 0, 0)), (RAJADA, O))}}
    agarrar = {                                              # joga as garras para a frente, fecha e sobe com quem pegou
        "body": {"rotation": chaves((0, O), (.5, (-20, 0, 0)), (.85, (-50, 0, 0)), (1.3, (-44, 0, 0)), (AGARRAR, O)), "position": chaves((0, O), (.5, (0, 6, 4)), (.85, (0, -2, -8)), (1.3, (0, 2, -6)), (1.8, (0, 12, 0)), (AGARRAR, O))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.5, (24, 0, 0)), (.85, (-66, 0, 8 * s)), (1.3, (-50, 0, 4 * s)), (AGARRAR, O))} for n, s in DOIS},
        **{f"claw_{n}": {"rotation": chaves((0, O), (.5, (-40, 0, 0)), (.85, (-52, 0, 0)), (1.05, (40, 0, 0)), (1.8, (40, 0, 0)), (AGARRAR, O))} for n, _ in DOIS},
        "head": {"rotation": chaves((0, O), (.85, (34, 0, 0)), (1.3, (30, 0, 0)), (AGARRAR, O))},
        **_asas(wing=[(0, O), (.5, (0, 0, -30)), (.85, (0, -14, -40)), (1.3, (0, 10, 26)), (1.7, (0, 0, -34)), (2, (0, 0, 24)), (AGARRAR, O)], forearm=[(0, O), (.85, (0, 0, -20)), (1.3, (0, 0, 20)), (1.7, (0, 0, -16)), (AGARRAR, O)])}
    morte = {                                                # se contorce, o coração apaga, e ele cai de lado
        "body": {"rotation": chaves((0, O), (.4, (-36, 0, 10)), (.8, (-30, 0, -12)), (1.2, (-34, 0, 8)), (2, (24, 30, 40)), (2.6, (6, 44, 14)), (MORTE, (4, 44, 12))),
                 "position": chaves((0, O), (.4, (0, 5, 0)), (1.2, (0, 6, 0)), (2.1, (0, -10, -6)), (2.3, (0, -9, -6)), (MORTE, (0, -10, -6)))},
        **_asas(wing=[(0, O), (.4, (0, 0, -40)), (.8, (0, 10, 10)), (1.2, (0, 0, -44)), (2, (0, -20, -30)), (2.7, (0, -30, 14)), (MORTE, (0, -32, 16))], forearm=[(0, O), (1.2, (0, 0, -20)), (2, (0, 20, -30)), (2.8, (0, 34, -4)), (MORTE, (0, 34, -4))],
                wingtip=[(0, O), (1.2, (0, 0, -20)), (2.8, (0, -44, 0)), (MORTE, (0, -46, 0))]),
        "heart": {"scale": chaves((0, (1, 1, 1)), (.4, (1.5, 1.5, 1.5)), (.8, (.8, .8, .8)), (1.2, (1.6, 1.6, 1.6)), (1.8, (.4, .4, .4)), (2.4, (.1, .1, .1)), (MORTE, (.04, .04, .04)))},
        "jaw": {"rotation": chaves((0, O), (.4, (36, 0, 0)), (1.2, (38, 0, 0)), (2.4, (16, 0, 0)), (MORTE, (18, 0, 0)))}, "head": {"rotation": chaves((0, O), (.4, (-10, 14, 0)), (.8, (-6, -14, 0)), (2.4, (16, 0, 14)), (MORTE, (18, 0, 16)))},
        "eyes": {"scale": retas((0, (1, 1, 1)), (1.8, (1, 1, 1)), (2.4, (1, .05, 1)), (MORTE, (1, .05, 1)))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "mergulho": gesto(MERGULHO, mergulho), "rugido": gesto(RUGIDO, rugido), "rajada": gesto(RAJADA, rajada), "agarrar": gesto(AGARRAR, agarrar),
            "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="phantom_boss", titulo={"pt_BR": "Phantom Boss", "en_US": "Phantom Boss"}, corpo=corpo, movimentos=movimentos, densidade=1,
    faz="Chefe voador: mergulha, derruba com o vento das asas e agarra. O ponto fraco é o coração, que aparece quando ele ruge.",
    acoes={"mergulho": (MERGULHO, "minecraft:feather"), "rugido": (RUGIDO, "minecraft:bone"), "rajada": (RAJADA, "minecraft:stick"), "agarrar": (AGARRAR, "minecraft:lead"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"mergulho": .48, "rugido": .32, "rajada": .19, "agarrar": .38, "morte": .7}, ovo=("#37437A", "#50BA4C"), caixa=(3.6, 2.2), limites=(18, 12, 2.5), longe=40, vida=300, voa=True)
