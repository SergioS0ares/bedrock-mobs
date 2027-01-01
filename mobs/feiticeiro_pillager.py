"""Feiticeiro Pillager: o pillager que transforma os colegas em devastadores. É por isso que eles têm rosto de gente.

Ele veste o couro de um: a cabeça da fera, com os dois chifres para a frente, faz de capuz, o rosto dele olha por baixo da queixada de cima, e as quatro patas do couro
caem no peito e nas costas. O feitiço vaza: o braço esquerdo já virou pata, sai da manga rasgada com a pele dele e chega na mão com a da fera; quando a pata dá um repelão,
ele prende ela com a mão que segura o cajado. No estado `ritual` as runas do couro, os olhos e a poção acendem. As runas que voam e a cabeça de luz descansam escondidas dentro da túnica."""
import math

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import CARVAO, COURO, FERRO, MADEIRA, OSSO, aceso, liso, nada, onde

PELE = [(74, 82, 84), (98, 108, 108), (124, 134, 132), (148, 158, 154), (172, 180, 174)]
VIROU = [(40, 42, 46), (56, 60, 64), *PELE[:4]]              # a pele do braço: da fera, na mão, até a dele, no ombro
MORTA = [(70, 62, 56), (98, 88, 79), (124, 113, 101), (148, 136, 122), (170, 158, 142)]
FERA = [(46, 40, 36), (66, 58, 52), (90, 80, 71), (114, 103, 91), (138, 126, 111), (162, 149, 132)]
CRU = [(84, 62, 48), (108, 82, 63), (154, 122, 94)]          # o avesso do couro
CALCA = [(16, 36, 40), (24, 52, 56), (34, 70, 72), (46, 90, 90), (62, 110, 106)]
FEITICO = [(12, 62, 34), (22, 112, 46), (44, 170, 60), (96, 222, 84), (172, 250, 124), (234, 255, 204)]
CABACA = [(110, 70, 24), (150, 100, 34), (186, 134, 50), (214, 166, 74), (234, 196, 110)]
BOCA = [(70, 22, 30), (110, 36, 44), (150, 60, 64)]
SIGILO = ("##...........##", "##...........##", "###.........###", ".####.....####.", "..###########..", "...#..###..#...", "...##.###.##...", "...#########...", "....#.#.#.#....")
RUNAS = ("..#.. .###. #.#.# ..#.. ..#.. ..#.. ..#..", "#.... #.#.. #.#.# #.#.# #.#.# ..#.# ....#", "..#.. .#.#. #...# #.#.# #...# .#.#. ..#..",
         "#.#.# .###. ..#.. #.#.# .###. ..#.. ..#..", "#.#.# #.#.# ..... .###. ##### ##### .#.#.")     # a seta, a unhada, o olho, a galhada e a pegada da fera
TUFOS = np.array([0, 1, 3, 2, 0, 2, 3, 1, 0, 0, 2, 1, 3])    # quanto falta em cada fio da barra
LADOS = (("left", 1), ("right", -1))


def desenho(t, linhas, x, y):
    """Os pontos de um desenho escrito em linhas de `#`, com o canto em (x, y)."""
    forma = np.zeros((t.h, t.w), bool)
    for j, linha in enumerate(linhas):
        for i, ponto in enumerate(linha):
            forma |= t.caixa(x + i, y + j, 1, 1) & (ponto == "#")
    return forma


def pelagem(t, lado, tom=2):
    """Pelo comprido: em cada coluna os fios caem um por cima do outro, cada um com o seu tom, claro no alto e com a sombra na ponta."""
    i = np.zeros((t.h, t.w), int)
    for x in range(t.w):
        y = -t.sorte.randrange(8)
        while y < t.h:
            longo, claro = t.sorte.randrange(6, 11), t.sorte.randrange(2)
            i[max(0, y):max(0, y + longo), x] = claro
            i[max(0, y):max(0, y + 2), x] += 1
            i[max(0, y + longo - 1):max(0, y + longo), x] = -1
            y += longo
    t.tons(FERA, tom + i - (t.ruido(8) < .3) + (lado == "up") - (lado == "down"))


def couro_da_fera(estado, runas=None, tom=2, fim=None):
    """O couro do devastador: pelo cinza-marrom, e as runas: pó de osso, ou luz verde no ritual. `runas`: {lado: [(qual, x, y)]}, e sem `qual` é o sigilo da fera.
    `fim`: como a peça acaba embaixo, na `barra` roída, com o couro cru aparecendo, ou nas `unhas` da pata."""
    def pinta(t, lado, cubo):
        pelagem(t, lado, tom)
        for qual, x, y in (runas or {}).get(lado, ()):
            forma = desenho(t, SIGILO if qual is None else RUNAS[qual].split(), x, y)
            t.tons(FERA, 0, sum(np.roll(forma, k, e) for k in (1, -1) for e in (0, 1)) > 0)
            if estado == "ritual":
                t.tons(FEITICO, 3 + (t.ruido(2) > .5), forma, luz=True)
            else:
                t.tons(OSSO, 4 + (t.ruido(2) > .5), forma)
        if lado in ("up", "down"):
            return
        if fim == "unhas":
            t.tons(CARVAO, 4 * (t.y == t.h - 3), (t.y >= t.h - 3) & (t.x % 2 == 0))
            t.tons(FERA, 1, (t.y >= t.h - 3) & (t.x % 2 == 1))
        elif fim == "barra":
            falta = t.h - 1 - t.y - TUFOS[(onde(t, lado, cubo)[0] * 2).astype(int) % len(TUFOS)]
            t.tons(CRU, 1, falta <= 1)
            t.px[falta < 0] = 0
    return pinta


def avesso(estado, fim=None):
    """O lado de dentro do couro, cru."""
    fora = couro_da_fera(estado, fim=fim)

    def pinta(t, lado, cubo):
        fora(t, lado, cubo)
        t.tons(CRU, t.ruido(3, 6) > .6, t.px[..., 3] > 0)
    return pinta


def cara_da_fera(estado, runas=None):
    """A cabeça da fera: na frente, o rosto quase de gente, morto, de sobrancelha pesada e olhos costurados; em volta, os dentes de cima."""
    couro = couro_da_fera(estado, runas)

    def pinta(t, lado, cubo):
        meio = abs(t.x - (t.w - 1) / 2)
        if lado == "north":
            a = t.ruido(4)
            pelo = t.y < 2 + (t.x % 3 == 1) + (meio > 10) * 2
            t.tons(MORTA, 2 + (a > .55) - (a < .3), ~pelo)
            t.tons(FERA, 2 + (t.x % 3 == 1) + (t.y == 0), pelo)
            t.tons(MORTA, 4, (t.y == 4) & (meio < 10))
            t.tons(MORTA, 0, (t.y == 5) & (meio < 10))
            t.tons(FERA, 0, (t.y == 7) & (meio > 2.5) & (meio < 9))
            t.tons(CRU, 2, (t.y >= 6) & (t.y <= 8) & (meio > 2.5) & (meio < 9) & (t.x % 3 == 0))
        else:
            couro(t, lado, cubo)
        t.tons(BOCA, 1, t.y == t.h - 3)
        dentes = (t.y >= t.h - 2) & (t.x % 3 != 0)
        t.tons(OSSO, 5 - (t.x % 3 == 1) - (t.y == t.h - 1), dentes)
        t.cor(BOCA[0], (t.y >= t.h - 2) & ~dentes)
    return pinta


def ceu_da_boca(t, lado, cubo):
    """Por baixo do capuz: o céu da boca, com os dentes em volta."""
    t.tons(BOCA, (t.ruido(3) > .5) + (t.x % 4 == 0))
    t.tons(OSSO, 4 + (t.ruido(2) > .5), (t.beira() == 0) & ((t.x + t.y) % 3 != 0))


def pele(t, lado, cubo):
    a = t.ruido(4)
    t.tons(PELE, 2 + (a > .6) - (a < .25) + (lado == "up") - (lado == "down"))


def rosto(estado):
    """A cara de illager: os olhos espremidos embaixo da sobrancelha, as olheiras, a boca caída, e uma presa que já cresceu do lado que está virando."""
    def pinta(t, lado, cubo):
        pele(t, lado, cubo)
        if lado != "north":
            return
        meio = abs(t.x - (t.w - 1) / 2)
        olho = (t.y >= 10) & (t.y <= 11) & (meio > 2) & (meio < 6)
        t.tons(PELE, 0, (t.y == 9) | (t.y == 12) & (meio > 2) & (meio < 6))
        if estado == "ritual":
            t.tons(FEITICO, 4 + (meio < 4), olho, luz=True)
        else:
            t.cor(OSSO[6], olho)
            t.cor(CARVAO[0], olho & (meio < 4))
        t.cor(CARVAO[1], ((t.y == 16) & (meio < 5)) | ((t.y == 17) & (meio > 4) & (meio < 6)))
        t.cor(OSSO[6], t.caixa(11, 14, 1, 3))
        t.tons(PELE, 1, t.y >= 19)
    return pinta


def tunica(t, lado, cubo):
    """A túnica de couro dos pillagers; na frente, o colar de dentes, maiores no meio."""
    a = t.ruido(4)
    t.tons(COURO, 2 + (a > .5) - (a < .25) - (t.y > t.h - 4) + (lado == "up") - (lado == "down"))
    if lado in ("up", "down"):
        return
    t.cor(COURO[0], t.y == t.h - 1)
    if lado == "north":
        meio = abs(t.x - (t.w - 1) / 2)
        t.cor(COURO[0], (meio < 1) & (t.y > 19))
        fio = np.round(14 - meio * meio * .05)
        t.cor(COURO[0], t.y == fio)
        dente = (t.x % 3 == 2) & (t.y > fio) & (t.y <= fio + 2 + (meio < 4) + (meio < 1.5)) & (meio < 8)
        t.tons(OSSO, 5 + (t.y == fio + 1), dente)
        t.cor(OSSO[2], dente & ~np.roll(dente, -1, 0))


def cinto(t, lado, cubo):
    t.tons(CARVAO, 2 + (t.ruido(3) > .5) + (t.y == 0))
    if lado == "north":
        t.tons(FERRO, 4 + (t.y == 0), t.caixa(t.w // 2 - 2, 0, 4, t.h))
        t.cor(CARVAO[0], t.caixa(t.w // 2 - 1, 1, 2, t.h - 2))


def calca(t, lado, cubo):
    """A calça verde-petróleo dos pillagers, com a bota escura embaixo."""
    if lado == "down":
        t.tons(CARVAO, 1)
        return
    a = t.ruido(3, 5)
    t.tons(CALCA, 2 + (a > .55) - (a < .25))
    bota = t.y >= t.h - 7
    t.tons(CARVAO, 2 + (t.ruido(3) > .5) - (t.y >= t.h - 2), bota)
    t.cor(CARVAO[4], t.y == t.h - 7)


def manga(mao=False):
    """A manga de couro; no antebraço, o punho escuro e os quatro dedos fechados na vara do cajado."""
    def pinta(t, lado, cubo):
        a = t.ruido(3)
        t.tons(COURO, 3 + (a > .6) - (a < .3) + (lado == "up") - (lado == "down"))
        if not mao:
            return
        punho, dedos = (t.y >= t.h - 9) & (t.y < t.h - 7), t.y >= t.h - 7
        if lado == "down":
            t.tons(PELE, 3 - 3 * (t.y % 2))
        elif lado != "up":
            t.tons(COURO, 0, punho)
            t.tons(PELE, 2, dedos)
            if lado in ("east", "west"):
                t.tons(PELE, 3 - 3 * (t.x % 2), t.y >= t.h - 5)
    return pinta


def pata(estado, rasgo=False, veia=0, pelo=False):
    """O braço que virou: a pele dele no ombro, que sai da manga rasgada e escurece até a da fera na mão. `pelo`: o antebraço já peludo por fora.
    `veia`: até que altura o feitiço sobe da mão; no ritual ele sobe até o ombro."""
    def pinta(t, lado, cubo):
        y, a = onde(t, lado, cubo)[1], t.ruido(3, 4)
        t.tons(VIROU, (y - 6) * .27 + 1.4 + (a > .66) - (a < .22) + (lado == "up") - (lado == "down"))
        if lado in ("up", "down"):
            if rasgo:
                t.tons(COURO, 3)
            return
        if pelo and lado != "east":
            pele_dele = t.px.copy()
            pelagem(t, lado, 1)
            careca = t.y >= t.h - 2 - 2 * TUFOS[t.x % len(TUFOS)] - (lado == "north") * 2 * np.maximum(0, t.w - 3 - t.x)
            t.px[careca] = pele_dele[careca]
        x, pontos = t.w // 2 + t.sorte.randrange(-1, 2), []
        for k in range(t.h - 1, -3, -2):
            pontos.append((x, k))
            x = int(np.clip(x + t.sorte.choice((-1, 0, 1)), 1, t.w - 2))
        t.tons(FEITICO, 3 + (t.ruido(2) > .6), t.forma(pontos, True) & ((y < veia) | (estado == "ritual")), luz=True)
        if rasgo:
            resto = t.y < 8 + (t.x % 4 < 2) * 2 + (t.x % 5 == 0) * 2
            t.tons(COURO, 3 + (t.ruido(3) > .6) - (t.y > 6), resto)
            t.cor(COURO[0], resto & ~np.roll(resto, -1, 0))
    return pinta


def garra(t, lado, cubo):
    """Um dedo da fera, com a unha preta de ponta clara."""
    t.tons(VIROU, 1 + (t.ruido(2) > .5) + (lado == "up"))
    meio = (t.x > 0) & (t.x < t.w - 1)
    if lado == "down":
        t.tons(CARVAO, 1)
        t.tons(OSSO, 4, meio & (t.y > 0) & (t.y < t.h - 1))
    elif lado != "up":
        t.tons(CARVAO, t.y == t.h - 5, t.y >= t.h - 5)
        t.tons(OSSO, 4, meio & (t.y == t.h - 1))


def chifre(tom=2):
    """Chifre de devastador: anéis ao comprido, mais claro para a ponta."""
    def pinta(t, lado, cubo):
        t.tons(OSSO, tom + ((t.y if t.h > t.w else t.x) % 3 == 0) + (t.ruido(3) > .6) - (lado == "down"))
    return pinta


def chifres(x, y, z, longe, k=1, abre=8, sobe=(4, 42)):
    """O par de chifres do devastador, a `longe` do meio `x`: grosso na raiz e para a frente, e a ponta sobe. `k` é o tamanho."""
    sai, (a, b) = [], (math.radians(v) for v in (abre, sobe[0]))
    for s in (1, -1):
        px, r = x + s * longe, 7 * k
        fx, fy, fz = px + s * r * math.sin(a) * math.cos(b), y + r * math.sin(b), z - r * math.cos(a) * math.cos(b)
        sai += [c(chifre(2), [px - 1.5 * k, y - 1.5 * k, z - 8 * k], [3 * k, 3 * k, 8 * k], (-sobe[0], -abre * s, 0), (px, y, z)),
                silhueta(c(chifre(4), [fx - 1.05 * k, fy - 1.05 * k, fz - 6.5 * k], [2.1 * k, 2.1 * k, 6.5 * k], (-sobe[1], -abre * s, 0), (fx, fy, fz)))]
    return sai


def pau(t, lado, cubo):
    """Madeira torta e velha: os veios em pé e uns nós escuros."""
    fio = t.ruido(1.2, 7)
    t.tons(MADEIRA, 1 + (fio > .3) + (fio > .6) + (lado == "up"))
    t.cor(MADEIRA[0], fio < .12)


def gaiola(t, lado, cubo):
    """As grades da gaiola, com o vão de verdade entre elas."""
    if lado in ("up", "down"):
        t.tons(FERRO, 1 + (t.beira() > 1))
        t.cor(FERRO[0], t.beira() == 0)
        return
    t.tons(FERRO, 2 + (t.y == 0) - (t.y == t.h - 1) + (t.x % 3 == 0) * (t.y % 4 == 2), (t.x % 3 == 0) | (t.y < 2) | (t.y >= t.h - 2))


def cabaca(estado):
    """Uma cabaça de poção: a poção verde escorre da boca dela, e acende no ritual."""
    def pinta(t, lado, cubo):
        t.tons(CABACA, 2 + (t.ruido(3) > .5) + (t.y < t.h * .4) - (t.y >= t.h - 2) + (lado == "up") - (lado == "down"))
        if lado in ("up", "down"):
            return
        escorre = t.y < 1 + (t.x * 7 + t.w) % 4
        if estado == "ritual":
            t.tons(FEITICO, 3 + (t.y == 0), escorre, luz=True)
        else:
            t.tons(FEITICO, 1 + (t.y == 0), escorre)
    return pinta


def estandarte(t, lado, cubo):
    """Uma tira do estandarte da invasão: o pano claro, um pedaço da cara cinzenta, e a ponta rasgada."""
    t.tons(OSSO, 5 + (t.ruido(3) > .5) - (t.y > t.h - 4))
    t.cor(CARVAO[3], desenho(t, ("..##..", ".####.", "######", "#.##.#", "######", ".#..#.", "..##.."), 0, 3))
    t.cor(BOCA[1], t.y == 12)
    t.cor(OSSO[2], (t.y == t.h - 1) & (t.x % 2 == 0))


def espectro(t, lado, cubo):
    """A cabeça de devastador feita de luz: um contorno aceso, escura por dentro, e na frente os olhos fundos e os dentes."""
    a = t.ruido(3)
    t.tons(FEITICO, (a > .6) + 3 * (t.beira() == 0), luz=True)
    if lado == "north":
        meio = abs(t.x - (t.w - 1) / 2)
        t.tons(FEITICO, 1 + (a > .5), t.beira() > 0, luz=True)
        t.tons(FEITICO, 0, (t.y >= 6) & (t.y <= 10) & (meio > 2) & (meio < 7), luz=True)
        t.tons(FEITICO, 5, (t.y >= 7) & (t.y <= 8) & (meio > 3) & (meio < 6), luz=True)
        t.tons(FEITICO, 0, t.y >= t.h - 3, luz=True)
        t.tons(FEITICO, 5, (t.y >= t.h - 3) & (t.y < t.h - 1) & (t.x % 3 != 0), luz=True)


def queixo_de_luz(t, lado, cubo):
    """A queixada do espectro: os dentes de baixo para cima, e o contorno aceso."""
    t.tons(FEITICO, 1 + 2 * (t.beira() == 0), luz=True)
    if lado == "north":
        t.tons(FEITICO, 5, (t.y < 2) & (t.x % 3 == 0), luz=True)
    elif lado == "up":
        t.tons(FEITICO, 0, t.beira() > 0, luz=True)


def glifo(qual):
    """Uma runa solta, de luz."""
    def pinta(t, lado, cubo):
        t.tons(FEITICO, 1 + (t.beira() == 0), luz=True)
        t.tons(FEITICO, 5, desenho(t, RUNAS[qual].split(), 1, 0), luz=True)
    return pinta


dente, chama, cortica, morta = liso(OSSO, 5, .6, 2), aceso(FEITICO, 2), liso(MADEIRA, 3, .6, 2), liso(MORTA, 3, .6, 3)
luz_clara = aceso(FEITICO, 3)
# os giros de repouso: a mão direita segura o cajado em pé ao lado do ombro, longe do arco dos chifres, e a pata pende pesada do outro lado
BRACO_D, ANTEBRACO_D, CAJADO, GAIOLA = (17.8, 17.1, 31.9), (-95.9, 0, 0), (73.6, 41.9, -10.9), (0, 0, 10)
BRACO_E, ANTEBRACO_E, CURVADO = (-6, 0, -9), (-18, 0, 0), 7


def corpo(estado="normal"):
    couro = couro_da_fera(estado)
    costas = couro_da_fera(estado, {"south": [(None, 7, 3), (1, 3, 13), (2, 12, 15), (3, 21, 12)]})
    cara, cab, avesso_ = cara_da_fera(estado, {"east": [(4, 4, 2)], "west": [(4, 18, 2)]}), cabaca(estado), avesso(estado)
    unhas = couro_da_fera(estado, fim="unhas")
    return [
        osso("root", None, (0, 0, 0)),
        *[osso(f"leg_{n}", "root", (2 * s, 12, 0), [par(s, calca, [.05, 0, -2], [3.9, 12.2, 4])]) for n, s in LADOS],
        osso("body", "root", (0, 12, 0), [
            c(tunica, [-4.25, 9.5, -2.75], [8.5, 15, 5.5]), c(cinto, [-4.5, 11.5, -3], [9, 1.8, 6]), c(couro, [-7.6, 23.4, -2.5], [15.2, 1.8, 7]),
            *dois(unhas, [1.75, 18.4, -3.4], [2.45, 6.3, 1]),
            detalhe(c(cab, [-7, 8.6, -1.2], [2.6, 3, 2.6])), detalhe(c(cortica, [-6.2, 11.6, -.4], [1, 1, 1]))], (CURVADO, 0, 0)),
        osso("banner", "body", (-2.5, 11.6, -3.2), [c(estandarte, [-4, 3.2, -3.3], [3, 8.4, .25])], (-CURVADO, 0, 0)),
        osso("gourd", "body", (3.3, 12.6, -4.2), [c(cab, [1.6, 7, -5.8], [3.4, 3.8, 3.4]), c(cab, [2.4, 10.6, -5], [1.8, 1.6, 1.8])], (-CURVADO, 0, 0)),
        osso("cork", "gourd", (3.3, 11.8, -4.1), [detalhe(c(cortica, [2.8, 12.1, -4.6], [1, 1, 1]))]),
        osso("cloak", "body", (0, 24.5, 3.5), [c(costas, [-7.25, 13.4, 2.9], [14.5, 11, 1.4], north=avesso_)]),
        osso("cloak_low", "cloak", (0, 13.6, 3), [
            c(couro_da_fera(estado, fim="barra"), [-4.45, 5, 2.4], [8.9, 8.8, .9], north=avesso(estado, "barra"), down=nada),
            *dois(unhas, [3.6, 3.8, 2.7], [3.4, 10.4, 1.2], (0, 0, -12), (5.3, 14, 3), north=avesso_)], (-6, 0, 0)),
        osso("head", "body", (0, 24, 0), [
            c(rosto(estado), [-4, 24, -5], [8, 10, 8]), silhueta(c(pele, [-1, 25.2, -7], [2, 3.6, 2.2])), c(liso(CARVAO, 1, .6, 2), [-4.25, 29.5, -5.7], [8.5, 1.5, 1.4]),
            c(couro, [-5.9, 24.5, -.9], [11.8, 7.9, 6.3])], (-3, 0, 0)),
        osso("hood", "head", (0, 32.5, 5.5), [
            c(couro_da_fera(estado, {"up": [(2, 10, 10)]}), [-6.25, 32, -7.5], [12.5, 6.5, 13.25], north=cara, east=cara, west=cara, down=ceu_da_boca), c(morta, [-1.5, 32.7, -8.8], [3, 3, 1.5]),
            *[detalhe(k) for k in dois(dente, [4.4, 30.4, -7.2], [1.4, 1.8, 1.4])], *chifres(0, 36.3, -1.2, 7.4)]),
        osso("arm_right", "body", (-6, 22.5, 0), [c(manga(), [-8, 16, -2], [4, 8, 4])], BRACO_D),
        osso("forearm_right", "arm_right", (-6, 16.5, 0), [c(manga(True), [-7.9, 9.5, -1.9], [3.8, 7.5, 3.8])], ANTEBRACO_D),
        osso("staff", "forearm_right", (-6, 11, 0), [
            c(pau, [-6.75, -6, -.75], [1.5, 28.2, 1.5]), c(pau, [-6.7, 21.6, -.7], [1.4, 9.6, 1.4], (0, 0, -9), (-6, 22, 0)), c(pau, [-8.06, 30.5, -.65], [1.3, 8.8, 1.3], (0, 0, 10), (-7.41, 30.89, 0)),
            c(liso(COURO, 2, .6, 2), [-7.45, 37.4, -1.5], [3, 2.6, 3]), silhueta(c(pau, [-10.9, 32.6, -.5], [3.6, 1, 1])), *chifres(-5.95, 38.7, 0, 1.6, .75, 30, (14, 58))], CAJADO),
        osso("cage", "staff", (-10.3, 32.8, 0), [silhueta(c(liso(FERRO, 1, .6, 2), [-10.6, 29.4, -.3], [.6, 3.6, .6])), c(gaiola, [-12.8, 23.6, -2.5], [5, 6, 5])], GAIOLA),
        osso("flame", "cage", (-10.3, 24.4, 0), [c(chama, [-11.4, 24.4, -1.1], [2.2, 2.7, 2.2]), c(chama, [-10.8, 26.9, -.5], [1, 1.1, 1])]),
        osso("arm_left", "body", (6.8, 22.5, 0), [c(pata(estado, rasgo=True), [4.3, 15.5, -2.8], [5.6, 9.6, 5.6])], BRACO_E),
        osso("forearm_left", "arm_left", (7.2, 16, 0), [
            c(pata(estado, veia=12, pelo=True), [4, 10.4, -3.2], [6.4, 7, 6.4]), c(pata(estado, veia=12), [3.7, 7.4, -3.6], [7, 3.8, 7]),
            *[silhueta(c(garra, [3.75 + 2.6 * k, 3.6, -3.9], [1.7, 4.6, 2], (-22, 0, 0), (7, 8, -2.7))) for k in range(3)],
            detalhe(c(garra, [2.3, 5.6, -2.4], [1.9, 4.2, 2.1], (-14, 0, 0), (3.2, 9, -1)))], ANTEBRACO_E),
        *[osso(f"glyph_{i}", "body", (0, 18.5, z), [c(glifo(i), [-1.75, 16.5, z - .12], [3.5, 4, .25])]) for i, z in enumerate((-1, 0, 1))],
        osso("ghost", "body", (0, 16, 0), [
            c(espectro, [-3.9, 12.2, -1.7], [7.8, 8.2, 4.3]), c(chama, [-1.15, 13.4, -2.55], [2.3, 4.1, 1.2]), c(luz_clara, [-4.05, 17.2, -2.3], [8.1, 1.4, 1])]),
        osso("ghost_jaw", "ghost", (0, 12.3, 2), [c(queixo_de_luz, [-3.3, 10.4, -1.6], [6.6, 2.4, 4])]),
        *[osso(f"ghost_horn_{n}", "ghost", (1.5 * s, 15, 0), [par(s, luz_clara, [.5, 14, -1.55], [2, 2, 4.1]), par(s, luz_clara, [.7, 15.5, -1.9], [1.6, 4.2, 1.6], (8, 0, 0))]) for n, s in LADOS]]


CAJADADA, RUGIR, BEBER, TRANSFORMAR = 1.8, 2.4, 2.8, 3.6
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
INCLINA, DESCE, AVANCA = 12, -1, -1.5                         # o tronco enquanto o feitiço acontece: ele fica parado nessa pose, e as runas e a cabeça de luz são filhas dele
ALVO = -40                                                   # onde a cabeça de luz nasce: dois blocos e meio à frente


def _do_tronco(pivo, x, y, z):
    """O deslocamento que leva um osso do tronco, de pivô `pivo`, até um ponto do mundo, com o tronco na pose do feitiço."""
    a, y, z = math.radians(CURVADO + INCLINA), y - 12 - DESCE, z - AVANCA
    return (x - pivo[0], round(math.cos(a) * y - math.sin(a) * z + 12 - pivo[1], 2), round(math.sin(a) * y + math.cos(a) * z - pivo[2], 2))


# de tempos em tempos, parado, a pata dá um repelão e agarra o cajado, e ele larga o que estava olhando e prende ela ali com a mão boa: quanto cada osso gira, e a janela,
# que abre e fecha macia. Ela conta pela vida do bicho, e não pela animação, para as ações saberem dela e descontarem o mesmo giro; andando, ela nem abre.
# No meio do caminho o antebraço ergue o cajado, para ele sair do chão e fincar de novo em vez de escorregar
JANELA, VIRA = "v.agarra", "v.vira"
# as duas contas que as ações mais repetem: o jogo faz cada uma uma vez só por quadro, antes das animações, e elas leem o resultado
CONTAS = {JANELA: "math.sin(math.clamp(2.2 - math.abs(math.mod(q.life_time, 8) - 6.5) * 1.6, 0, 1) * 90) * math.max(0, 1 - q.modified_move_speed * 4)", VIRA: OLHAR[1]}
SEGURA = {"body": (4, 12, 0), "head": (f"14 - {OLHAR[0]}", f"-1 * {VIRA}", 0), "banner": (-9, 0, 0), "arm_right": (-64, -31, -29), "forearm_right": (f"50 - 80 * (1 - {JANELA})", 0, 0),
          "staff": (-4, -21, 23), "arm_left": (-39, 26, 35), "forearm_left": (25, 0, 0)}


def _segurando(nome, giro, sinal="+"):
    """O giro de um osso com o de quando ele segura a pata, somado ou descontado."""
    return [f"{v} {sinal} {JANELA} * ({s})" if s else v for v, s in zip(giro, SEGURA[nome])]


def _acao(dura, ossos):
    """Uma ação em que ele não obedece ao repelão: só a primeira e a última chave ficam como estão."""
    for nome in SEGURA:
        giros = ossos.setdefault(nome, {}).setdefault("rotation", chaves((0, O), (.2, O), (dura - .3, O), (dura, O)))
        for quando in list(giros)[1:-1]:
            giros[quando]["post"] = _segurando(nome, giros[quando]["post"], "-")
    return gesto(dura, ossos)


def movimentos():
    treme = f"{JANELA} * math.sin(q.anim_time * 1900)"
    parado = {                                               # apoiado no cajado: respira curvado, a gaiola balança, e o braço que virou não fica quieto
        "body": {"rotation": _segurando("body", (onda(.7, 60), 0, 0))}, "head": {"rotation": _segurando("head", (OLHAR[0], VIRA, 0))}, "hood": {"rotation": [onda(.8, 60, 50), 0, 0]},
        "cloak": {"rotation": [onda(1.2, 60, 90), 0, 0]}, "cloak_low": {"rotation": [onda(2, 60, 40), 0, 0]}, "banner": {"rotation": _segurando("banner", (onda(2.5, 75), 0, onda(1.5, 50)))}, "gourd": {"rotation": [onda(2, 75, 60), 0, onda(3, 70, 30)]},
        "cage": {"rotation": [onda(4, 95), 0, onda(7, 80, 50)]}, "flame": {"scale": [onda(.12, 560, 0, 1), onda(.2, 430, 60, 1.05), onda(.12, 560, 0, 1)]},
        **{o: {"rotation": _segurando(o, (0, 0, 0))} for o in ("arm_right", "forearm_right", "staff")},
        "arm_left": {"rotation": _segurando("arm_left", (f"{onda(1.2, 60, 120)} + {treme} * 1.5", 0, 0))}, "forearm_left": {"rotation": _segurando("forearm_left", (f"{treme} * 2", 0, 0))}}
    manca, solta, vai = passo(1, 90), f"math.max(0, {passo(-1, 90)})", passo(1)      # `manca`: +1 com o peso na perna direita, a ruim, e o cajado no chão; `solta`: o cajado no ar
    andar = {                                                # manca: a perna direita mal dobra, o corpo tomba para o lado dela, e o cajado sai do chão, vai na frente e finca de novo junto com ela
        "body": {"rotation": [4, passo(4), f"math.max(0, {manca}) * -5"]},
        "leg_left": {"rotation": [passo(26), 0, 0]}, "leg_right": {"rotation": [passo(-14), 0, 0]}, "head": {"rotation": [f"math.max(0, {manca}) * 4 - 2", 0, f"math.max(0, {manca}) * 4"]},
        "arm_right": {"rotation": [f"{vai} * 26 - 2 - {solta} * 4", f"{solta} * 25", f"{vai} * 3 + {solta} * 6"]}, "forearm_right": {"rotation": [f"{vai} * -13 + 2 - {solta} * 26", 0, 0]},
        "staff": {"rotation": [f"{vai} * -15 - 4 + {solta} * 45", f"{solta} * 12", f"{vai} * -12 + {solta} * 11"]}, "cage": {"rotation": [passo(14, 70), 0, 0]},
        "arm_left": {"rotation": [passo(-9), 0, 0]}, "forearm_left": {"rotation": [passo(-7, -50), 0, 0]},
        "cloak": {"rotation": [f"12 + {passo(4, 0, 80)}", 0, 0]}, "cloak_low": {"rotation": [f"10 + {passo(7, -60, 80)}", 0, 0]},
        "banner": {"rotation": [f"math.min(0, {passo(-14)}) * 1.2", 0, 0]}, "gourd": {"rotation": [f"math.min(0, {passo(26)}) * 0.8", 0, 0]}}
    cajadada = {                                             # leva o cajado por cima do ombro e crava os chifres dele no chão, com o corpo inteiro
        "body": {"rotation": chaves((0, O), (.5, (-12, 14, 0)), (.72, (20, -8, 0)), (1.1, (18, -8, 0)), (CAJADADA, O)), "position": chaves((0, O), (.5, (0, .5, 1.5)), (.72, (0, -1.5, -3)), (1.1, (0, -1.5, -3)), (CAJADADA, O))},
        "head": {"rotation": chaves((0, O), (.5, (-8, -10, 0)), (.72, (-14, 8, 0)), (1.1, (-14, 8, 0)), (CAJADADA, O))}, "hood": {"rotation": chaves((0, O), (.5, (-5, 0, 0)), (.72, (7, 0, 0)), (.85, (-5, 0, 0)), (1.0, O), (CAJADADA, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-86, 5, -12)), (.72, (-36, -7, -10)), (.82, (-36, -7, -10)), (1.1, (-31, -8, -10)), (CAJADADA, O))}, "forearm_right": {"rotation": chaves((0, O), (.5, (16, 0, 0)), (.72, (-7, 0, 0)), (1.1, (-10, 0, 0)), (CAJADADA, O))},
        "staff": {"rotation": chaves((0, O), (.5, (53, 1, 29)), (.72, (113, -30, 6)), (.82, (111, -30, 6)), (1.1, (114, -31, 5)), (CAJADADA, O))}, "banner": {"position": chaves((0, O), (.5, (0, 0, -1.4)), (.72, O), (CAJADADA, O))}, "cage": {"rotation": chaves((0, O), (.5, (38, -3, 5)), (.72, (-112, 9, 23)), (.9, (-84, 0, 25)), (1.1, (-100, 0, 25)), (CAJADADA, O))},
        "arm_left": {"rotation": chaves((0, O), (.5, (-40, 0, -20)), (.72, (50, 0, -24)), (1.1, (44, 0, -22)), (CAJADADA, O))}, "forearm_left": {"rotation": chaves((0, O), (.5, (-30, 0, 0)), (.72, (-8, 0, 0)), (1.1, (-10, 0, 0)), (CAJADADA, O))},
        "leg_left": {"rotation": chaves((0, O), (.5, (6, 0, 0)), (.72, (-24, 0, 0)), (1.1, (-24, 0, 0)), (CAJADADA, O))}, "leg_right": {"rotation": chaves((0, O), (.5, (-4, 0, 0)), (.72, (14, 0, 0)), (1.1, (14, 0, 0)), (CAJADADA, O))},
        "cloak": {"rotation": chaves((0, O), (.78, (18, 0, 0)), (1.15, (5, 0, 0)), (CAJADADA, O))}, "cloak_low": {"rotation": chaves((0, O), (.5, (-3, 0, 0)), (.84, (24, 0, 0)), (1.25, (5, 0, 0)), (CAJADADA, O))}}
    urro = [(.7 + .2 * k, 1 if k % 2 else -1) for k in range(5)]                    # o vai e vem de quando ele urra
    rugir = {                                                # enche o peito, a queixada do capuz escancara por cima da cabeça dele, o cajado abre para fora, e a pata bate no peito
        "body": {"rotation": chaves((0, O), (.45, (-12, 0, 0)), (.7, (8, 0, 0)), (1.6, (6, 0, 0)), (RUGIR, O)), "position": chaves((0, O), (.45, (0, .6, 1)), (.7, (0, -1, -1.5)), (1.6, (0, -1, -1.5)), (RUGIR, O))},
        "head": {"rotation": chaves((0, O), (.45, (-16, 0, 0)), *((t, (-26, 7 * s, 0)) for t, s in urro), (1.75, (-10, 0, 0)), (RUGIR, O))},
        "hood": {"rotation": chaves((0, O), (.45, (-6, 0, 0)), *((t, (-44 - 3 * s, 0, 0)) for t, s in urro), (1.72, (-30, 0, 0)), (1.86, (5, 0, 0)), (2.0, O), (RUGIR, O))},
        "leg_left": {"rotation": chaves((0, O), (.7, (0, 0, -8)), (1.6, (0, 0, -8)), (RUGIR, O))}, "leg_right": {"rotation": chaves((0, O), (.7, (0, 0, 8)), (1.6, (0, 0, 8)), (RUGIR, O))},
        "arm_right": {"rotation": chaves((0, O), (.45, (-20, -2, -1)), (.7, (23, 46, 35)), *((t + .05, (23 + 3 * s, 46, 35)) for t, s in urro[1:]), (RUGIR, O))}, "forearm_right": {"rotation": chaves((0, O), (.45, (17, 0, 0)), (.7, (-5, 0, 0)), (1.55, (-5, 0, 0)), (RUGIR, O))},
        "staff": {"rotation": chaves((0, O), (.45, (18, -1, 8)), (.7, (-8, 21, -58)), (1.55, (-8, 21, -58)), (RUGIR, O))}, "cage": {"rotation": chaves((0, O), (.7, (-10, 0, 9)), *((t + .08, (12 * s, 0, 9 + 14 * s)) for t, s in urro[1:]), (1.9, (0, 0, -8)), (RUGIR, O))},
        "arm_left": {"rotation": chaves((0, O), (.45, (-47, 13, 5)), *((.7 + .1 * k, (-26, 36, -23) if k % 2 else (-40, 8, -16)) for k in range(9)), (1.75, (-14, 2, -2)), (RUGIR, O))},
        "forearm_left": {"rotation": chaves((0, O), (.45, (-40, 0, 0)), *((.7 + .1 * k, (-77 if k % 2 else -66, 0, 0)) for k in range(9)), (1.75, (-34, 0, 0)), (RUGIR, O))},
        "cloak": {"rotation": chaves((0, O), (.75, (15, 0, 0)), (1.6, (12, 0, 0)), (1.9, (-1, 0, 0)), (RUGIR, O))}, "cloak_low": {"rotation": chaves((0, O), (.8, (20, 0, 0)), *((t + .1, (16 + 4 * s, 0, 0)) for t, s in urro[1:]), (2.0, (-3, 0, 0)), (RUGIR, O))}}
    treme_z = [(1.55 + .1 * k, 1 if k % 2 else -1) for k in range(8)]                 # o arrepio depois do gole
    beber = {                                                # a pata tira a cabaça do cinto e ele já vira ela na boca, porque a poção acende logo; guarda, e o arrepio sobe pelo corpo
        "gourd": {"position": chaves((0, O), (.14, O), (.28, (-.3, 6.5, -6)), (.45, (-3.3, 14.2, .1)), (.68, (-3.3, 14.5, .3)), (.9, (-3.3, 14.7, .5)), (1.15, (-.3, 6.5, -6)), (1.35, O), (BEBER, O)),
                  "rotation": chaves((0, O), (.14, O), (.28, (-25, 0, 0)), (.45, (-98, 0, 0)), (.68, (-104, 0, 0)), (.9, (-110, 0, 0)), (1.15, (-25, 0, 0)), (1.35, O), (BEBER, O))},
        "cork": {"scale": retas((0, UM), (.2, UM), (.3, SOME), (1.1, SOME), (1.2, UM), (BEBER, UM))},
        "head": {"rotation": chaves((0, O), (.14, (10, -10, 0)), (.45, (-26, 0, 0)), (.68, (-30, 0, 0)), (.9, (-34, 0, 0)), (1.15, (-6, 0, 0)), (1.35, (6, 0, 0)), (1.65, (-14, 0, 0)), (2.3, (-12, 0, 0)), (BEBER, O))},
        "body": {"rotation": chaves((0, O), (.2, O), (1.4, O), *((t, (-9, 0, 3 * s)) for t, s in treme_z), (2.45, (-3, 0, 0)), (BEBER, O)), "position": chaves((0, O), (1.4, O), (1.65, (0, .8, .5)), (2.25, (0, .8, .5)), (BEBER, O))},
        "arm_left": {"rotation": chaves((0, O), (.14, (46, 26, 7)), (.28, (-2, 18, -7)), (.45, (-38, 23, -13)), (.68, (-42, 23, -11)), (.9, (-47, 23, -9)), (1.15, (-2, 18, -7)), (1.35, (46, 26, 7)), *((t, (-12 + 4 * s, 0, -20)) for t, s in treme_z), (2.5, (-4, 0, -6)), (BEBER, O))},
        "forearm_left": {"rotation": chaves((0, O), (.14, (-55, 0, 0)), (.28, (-48, 0, 0)), (.45, (-75, 0, 0)), (.68, (-75, 0, 0)), (.9, (-74, 0, 0)), (1.15, (-48, 0, 0)), (1.35, (-55, 0, 0)), *((t, (-50 - 8 * s, 0, 0)) for t, s in treme_z), (2.5, (-10, 0, 0)), (BEBER, O))},
        "arm_right": {"rotation": chaves((0, O), (.2, O), (1.4, O), *((t, (-13, -5, -2 - 2 * s)) for t, s in treme_z), (2.5, O), (BEBER, O))}, "forearm_right": {"rotation": chaves((0, O), (.2, O), (1.4, O), (1.65, (19, 0, 0)), (2.25, (19, 0, 0)), (2.5, O), (BEBER, O))},
        "hood": {"rotation": chaves((0, O), (1.4, O), *((t, (-8 + 5 * s, 0, 0)) for t, s in treme_z), (2.4, O), (BEBER, O))},
        "cloak": {"rotation": chaves((0, O), (1.4, O), (1.7, (14, 0, 0)), (2.25, (11, 0, 0)), (2.55, (-1, 0, 0)), (BEBER, O))}, "cloak_low": {"rotation": chaves((0, O), (1.45, O), (1.8, (20, 0, 0)), (2.3, (14, 0, 0)), (2.6, (-3, 0, 0)), (BEBER, O))},
        "flame": {"scale": chaves((0, UM), (1.4, UM), (1.7, (1.7, 1.15, 1.7)), (2.25, (1.5, 1.1, 1.5)), (BEBER, UM))}, "cage": {"rotation": chaves((0, O), (1.45, O), *((t + .05, (0, 0, 14 * s)) for t, s in treme_z), (2.5, O), (BEBER, O))}}
    em_pe = (-CURVADO - INCLINA, 0, 0)                       # o giro que desfaz a curva do tronco

    def runa(i):
        """Sai da gaiola, voa em arco até o chão lá na frente, e afunda nele."""
        sai, pivo, de, para = 1.1 + .16 * i, (0, 18.5, i - 1), (-15, 26, -28), (5 * (i - 1), 3, ALVO + 2 * abs(i - 1))
        voo = [(sai + .12 * k, _do_tronco(pivo, *(a + (b - a) * k / 5 + (6.4 * k * (5 - k) / 6.25 if e == 1 else 0) for e, (a, b) in enumerate(zip(de, para))))) for k in range(6)]
        chega, fundo = sai + .6, _do_tronco(pivo, para[0] * .3, 1, ALVO)
        return {"position": retas((0, O), (sai - .01, O), *voo, (chega + .3, fundo), (chega + .31, O), (TRANSFORMAR, O)),
                "scale": retas((0, UM), (sai - .02, UM), (sai - .01, SOME), (sai + .1, (1.2, 1.2, 1.2)), (chega, (1.7, 1.7, 1.7)), (chega + .3, SOME), (chega + .32, UM), (TRANSFORMAR, UM)),
                "rotation": retas((0, O), (sai - .01, O), (sai, em_pe), (chega, (em_pe[0], 360, 0)), (chega + .3, (em_pe[0], 540, 0)), (chega + .31, O), (TRANSFORMAR, O))}
    nasce, pivo = 1.9, (0, 16, 0)
    chao, alto, some = (_do_tronco(pivo, 0, y, ALVO) for y in (3, 15, 24))
    aponta = (.95, 2.0, 2.9)                                 # do golpe para a frente até a cabeça de luz sumir, ele não sai da pose
    transformar = {                                          # bate o cajado no chão e aponta: as runas saem da gaiola, e lá na frente a cabeça de um devastador sobe do chão, cresce, urra e se desfaz
        "body": {"rotation": chaves((0, O), (.4, (-8, 0, 0)), (.6, (9, 0, 0)), (.72, (7, 0, 0)), *((t, (INCLINA, 0, 0)) for t in aponta), (3.25, (3, 0, 0)), (TRANSFORMAR, O)),
                 "position": chaves((0, O), (.4, (0, .5, .5)), (.6, (0, -.8, -.5)), *((t, (0, DESCE, AVANCA)) for t in aponta), (TRANSFORMAR, O))},
        "head": {"rotation": chaves((0, O), (.4, (-10, 0, 0)), (.6, (10, 0, 0)), (.95, (2, 0, 0)), (1.9, (8, 0, 0)), (2.6, (-10, 0, 0)), (2.9, (-12, 0, 0)), (TRANSFORMAR, O))},
        "hood": {"rotation": chaves((0, O), (.4, (-4, 0, 0)), (.6, (6, 0, 0)), (.72, (-4, 0, 0)), (.95, (-10, 0, 0)), (2.9, (-12, 0, 0)), (3.2, (3, 0, 0)), (TRANSFORMAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.4, (-31, 12, -2)), (.6, (-7, 13, -4)), (.72, (-9, 13, -4)), (.95, (-68, 2, -6)), (1.9, (-68, 2, -6)), (2.5, (-74, 8, -8)), (2.9, (-74, 8, -8)), (TRANSFORMAR, O))},
        "forearm_right": {"rotation": chaves((0, O), (.4, (-4, 0, 0)), (.6, (-9, 0, 0)), (.72, (-9, 0, 0)), (.95, (12, 0, 0)), (1.9, (12, 0, 0)), (2.5, (4, 0, 0)), (2.9, (4, 0, 0)), (TRANSFORMAR, O))},
        "staff": {"rotation": chaves((0, O), (.4, (54, -2, 20)), (.6, (11, 1, -1)), (.72, (15, 0, 1)), (.95, (107, -16, 19)), (1.9, (107, -16, 19)), (2.5, (114, -16, 21)), (2.9, (114, -16, 21)), (TRANSFORMAR, O))},
        "cage": {"rotation": chaves((0, O), (.4, (3, 0, 1)), (.6, (-14, 0, 1)), (.8, (10, 0, 0)), (1.0, (-62, -3, -6)), (1.3, (-34, -3, -6)), (1.7, (-44, -3, -6)), (2.5, (-56, -4, -7)), (2.9, (-53, -4, -7)), (3.3, (10, 0, 0)), (TRANSFORMAR, O))},
        "flame": {"scale": chaves((0, UM), (.6, UM), (.95, (1.6, 1.15, 1.6)), (1.6, (1.5, 1.1, 1.5)), (1.9, UM), (TRANSFORMAR, UM))},
        "arm_left": {"rotation": chaves((0, O), (.4, (30, 0, -14)), (.6, (20, 0, -18)), (.95, (-70, 0, -14)), (1.9, (-74, 0, -12)), (2.4, (-88, 0, -16)), (2.9, (-84, 0, -14)), (TRANSFORMAR, O))},
        "forearm_left": {"rotation": chaves((0, O), (.4, (-30, 0, 0)), (.95, (-8, 0, 0)), (1.9, (-12, 0, 0)), (2.4, (-4, 0, 0)), (2.9, (-8, 0, 0)), (TRANSFORMAR, O))},
        "leg_left": {"rotation": chaves((0, O), (.6, (-6, 0, 0)), (.95, (-14, 0, 0)), (2.9, (-14, 0, 0)), (TRANSFORMAR, O))}, "leg_right": {"rotation": chaves((0, O), (.6, (4, 0, 0)), (.95, (9, 0, 0)), (2.9, (9, 0, 0)), (TRANSFORMAR, O))},
        "cloak": {"rotation": chaves((0, O), (.66, (12, 0, 0)), (.95, (5, 0, 0)), (1.9, (8, 0, 0)), (2.5, (17, 0, 0)), (2.7, (13, 0, 0)), (2.9, (16, 0, 0)), (3.3, (-1, 0, 0)), (TRANSFORMAR, O))},
        "cloak_low": {"rotation": chaves((0, O), (.7, (14, 0, 0)), (1.0, (5, 0, 0)), (1.9, (9, 0, 0)), (2.55, (22, 0, 0)), (2.75, (15, 0, 0)), (2.95, (20, 0, 0)), (3.35, (-3, 0, 0)), (TRANSFORMAR, O))},
        **{f"glyph_{i}": runa(i) for i in range(3)},
        "ghost": {"position": retas((0, O), (nasce - .01, O), (nasce, chao), (2.5, alto), (2.95, alto), (3.2, some), (3.21, some), (3.22, O), (TRANSFORMAR, O)),
                  "scale": retas((0, UM), (nasce - .02, UM), (nasce - .01, SOME), (nasce, (.3, .3, .3)), (2.4, (2.35, 2.35, 2.35)), (2.5, (2.15, 2.15, 2.15)), (2.62, (2.3, 2.3, 2.3)), (2.95, (2.2, 2.2, 2.2)), (3.2, (.05, 3.6, .05)), (3.21, SOME), (3.23, UM), (TRANSFORMAR, UM)),
                  "rotation": retas((0, O), (nasce - .01, O), (nasce, (em_pe[0], -180, 0)), (2.45, em_pe), (2.62, (em_pe[0] - 14, 0, 0)), (2.9, (em_pe[0] - 10, 0, 0)), (3.21, em_pe), (3.22, O), (TRANSFORMAR, O))},
        "ghost_jaw": {"rotation": retas((0, O), (2.45, O), (2.6, (30, 0, 0)), (2.9, (26, 0, 0)), (3.1, O), (TRANSFORMAR, O))},
        **{f"ghost_horn_{n}": {"position": retas((0, O), (nasce, O), (nasce + .3, (3.3 * s, 2.6, -2.6)), (3.05, (3.3 * s, 2.6, -2.6)), (3.2, O), (TRANSFORMAR, O)), "rotation": retas((0, O), (nasce, O), (nasce + .3, (16, -6 * s, 0)), (3.05, (16, -6 * s, 0)), (3.2, O), (TRANSFORMAR, O))} for n, s in LADOS}}
    return {"parado": sempre(parado), "andar": sempre(andar), "cajadada": _acao(CAJADADA, cajadada), "rugir": _acao(RUGIR, rugir), "beber_pocao": _acao(BEBER, beber), "transformar": _acao(TRANSFORMAR, transformar)}


MOB = Mob(
    nome="feiticeiro_pillager", titulo={"pt_BR": "Feiticeiro Pillager", "en_US": "Pillager Sorcerer"}, corpo=corpo, movimentos=movimentos, contas=CONTAS, estados=("normal", "ritual"),
    faz="O feiticeiro dos pillagers: veste o couro de um devastador e transforma os colegas em devastadores. Quando bebe a poção, as runas do couro e os olhos dele acendem.",
    no_estado={"beber_pocao": "ritual"},
    acoes={"transformar": (TRANSFORMAR, "minecraft:totem_of_undying"), "rugir": (RUGIR, "minecraft:goat_horn"), "cajadada": (CAJADADA, "minecraft:stick"), "beber_pocao": (BEBER, "minecraft:glass_bottle")},
    melhor={"transformar": .76, "rugir": .4, "cajadada": .4, "beber_pocao": .26}, ovo=("#5E5A52", "#60DE54"), caixa=(.8, 2.2), limites=(9, 5, 2), vida=40)
