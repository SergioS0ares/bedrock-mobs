"""Comprador Viajante: um aldeão de estrada que não vende nada. Ele olha, pesa, paga em esmeralda e joga a compra no saco.

A balança fica sempre no prumo: `prumo` desfaz o giro do tronco e do braço direito, e cada prato desfaz o do travessão. A mão esquerda é a livre."""
import math

import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .pose import rotacao, vezes
from .tinta import COURO, FERRO, MADEIRA, campo, liso, nada, onde

MOSTARDA = [(84, 50, 16), (128, 80, 22), (168, 110, 30), (200, 142, 42), (226, 174, 66), (246, 206, 108)]
FORRO = [(14, 38, 28), (22, 56, 40), (32, 78, 54), (48, 102, 70)]
LENCO = [(92, 32, 24), (136, 50, 34), (176, 74, 46), (208, 106, 66)]
CHAPEU = [(44, 28, 22), (66, 42, 30), (90, 58, 40), (114, 76, 52), (140, 98, 68)]
LATAO = [(96, 60, 16), (146, 96, 26), (194, 138, 40), (226, 176, 62), (248, 212, 108), (255, 238, 168)]
NARIZ = [(108, 52, 40), (172, 98, 74), (218, 146, 114), (238, 178, 146)]
PELE = [(116, 72, 54), (156, 104, 78), (188, 134, 102), (208, 156, 122), (226, 178, 146)]
ESMERALDA = [(8, 92, 48), (18, 144, 72), (42, 196, 98), (104, 234, 146), (206, 255, 222)]
JUTA = [(104, 78, 48), (146, 114, 72), (180, 148, 98), (206, 176, 124), (226, 200, 150)]
TRIGO = [(104, 96, 42), (176, 160, 78), (222, 206, 118), (246, 236, 168)]
LAPIS = [(20, 34, 96), (32, 58, 150), (48, 88, 200), (96, 142, 236), (176, 208, 255)]
VIDRO = [(112, 172, 204), (150, 204, 226), (240, 252, 255)]
CREME = [(176, 150, 108), (222, 202, 158), (246, 234, 202)]
CABELO = [(62, 54, 52), (112, 104, 98), (182, 176, 168), (222, 218, 210)]
NEGRO, POEIRA = (26, 20, 20), (168, 142, 104)
LADOS = (("left", 1), ("right", -1))
latao, madeira = liso(LATAO, 3, .58, 2.2), liso(MADEIRA, 3, .55, 3, True)
forro = liso(FORRO, 1, .55, 3)


def casaco(t, lado, cubo):
    """Lã mostarda, com as dobras em pé e a costura escura na beira."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y * .35, z, 1.9)
    t.tons(MOSTARDA, 2 + (a > .42) + (a > .64) + (lado == "up") - (lado == "down"))
    t.cor(MOSTARDA[0], t.beira() == 0)


def peito(t, lado, cubo):
    """A frente do casaco: as lapelas verdes, a camisa no meio delas, os botões, as alças da carga e o cinto."""
    casaco(t, lado, cubo)
    x, y, z = onde(t, lado, cubo)
    if lado == "north":
        abre = (y - 14.2) * .42
        t.cor(FORRO[0], (abs(x) < abre + 1.4) & (y > 14.2))
        t.tons(FORRO, 2 + (abs(x) > abre + .5), (abs(x) < abre + .9) & (y > 14.2))
        t.tons(CREME, 1 + (campo(x, y, z, 1.5) > .5), (abs(x) < abre) & (y > 14.2))
        t.cor(MOSTARDA[0], (abs(x) < .3) & (y < 14.4))
        t.cor(LATAO[4], (abs(x - 1.25) < .5) & (abs(y - 13.6) < .5))
    if lado in ("north", "up"):
        t.tons(COURO, 4 + (abs(x) < 4.2), (abs(x) > 3.6) & (abs(x) < 4.7) & (y > 12.6))
    if lado not in ("up", "down"):
        t.tons(COURO, 1 + (y > 11.6), (y > 10.9) & (y < 12.6))
        if lado == "north":
            t.tons(LATAO, 3 + (y > 11.8), (abs(x) < 1.3) & (y > 10.6) & (y < 12.9))
            t.cor(COURO[0], (abs(x) < .6) & (y > 11.2) & (y < 12.3))


def aba(t, lado, cubo):
    """Uma aba do casaco: forro verde por dentro e na dobra da frente, e a poeira da estrada na barra."""
    x, y, z = onde(t, lado, cubo)
    fora = {"north": z.mean() < 0, "south": z.mean() > 0, "west": x.mean() > 0, "east": x.mean() < 0}.get(lado, True)
    if not fora:
        forro(t, lado, cubo)
        return
    casaco(t, lado, cubo)
    if lado == "north":                                      # a ponta virada para fora
        vira = abs(x) < .4 + (10.6 - y) * .24
        t.cor(FORRO[0], abs(x) < .9 + (10.6 - y) * .24)
        t.tons(FORRO, 2 + (campo(x, y, z, 1.5) > .55), vira)
    t.cor(MOSTARDA[1], (t.y == t.h - 4) & (lado not in ("up", "down")))
    t.cor(POEIRA, (t.y > t.h - 3) & (t.ruido(1.6) > .55))


def bota(t, lado, cubo):
    """Couro gasto, com o cano virado em cima e a poeira subindo da sola."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.7, 5)
    t.tons(COURO, 2 + (a > .4) + (a > .62) + (lado == "up"))
    t.tons(MADEIRA, 3 + (a > .5), y > 5.4)
    t.cor(POEIRA, a * 3.4 > y + .5)
    t.cor(COURO[0], (y < .5) | ((y > 5) & (y < 5.5)))


def rosto(t, lado, cubo):
    """A cara: os dois olhos (o esquerdo fica atrás da lupa), o sorriso de lado com o dente de ouro, e o cabelo grisalho debaixo do chapéu."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 2.2, 3)
    t.tons(PELE, 2 + (a > .46) - (y < 24.6))
    if lado == "north":
        for s in (1, -1):
            t.cor(PELE[0], (x * s > 1.2) & (x * s < 3.8) & (y > 26) & (y < 28.5))
            t.cor((250, 250, 240), (x * s > 1.5) & (x * s < 3.5) & (y > 26.5) & (y < 28), True)
            t.cor(ESMERALDA[1], (x * s > 1.5) & (x * s < 2.5) & (y > 26.5) & (y < 28), True)
        t.cor((92, 40, 34), (y > 24.5) & (y < 25) & (abs(x) < 3) | (abs(x - 3.2) < .3) & (y > 25) & (y < 25.6))
        t.cor(LATAO[4], (x > 1.5) & (x < 2.1) & (y > 24) & (y < 24.6))
    else:
        t.tons(CABELO, (a > .5), (y > 26.4) & (z > -3) | (abs(z + 1.6) < 1.1) & (y > 24.6) | (lado == "south") & (y > 24.6))


def nariz(t, lado, cubo):
    """O narigão da família: mais corado que a cara, com a beira escura para saltar de frente."""
    t.tons(NARIZ, 2 + (t.y < 3) - (t.y > t.h - 4) - (lado in ("east", "west")) - (lado == "down"))
    t.cor(NARIZ[0], (t.y == t.h - 1) | (lado == "north") & ((t.x == 0) | (t.x == t.w - 1)))


def sobrancelha(t, lado, cubo): t.tons(CABELO, 3 - (t.y > 0) - (t.y == t.h - 1) - (t.ruido(1.5) > .66))


def lente(t, lado, cubo):
    """A lupa de joalheiro: aro de latão escuro e um vidro azulado, com o reflexo atravessado."""
    t.tons(LATAO, 1 + (t.y < 2))
    if lado in ("north", "south"):
        t.cor(LATAO[3], (t.beira() == 0) & (t.y == 0))
        t.tons(VIDRO, 0 + (t.x + t.y > 6), t.beira() > 0)
        t.cor(VIDRO[2], (t.beira() > 0) & (abs(t.x + t.y - 4.5) < 1), True)


def feltro(t, lado, cubo):
    """O chapéu de estrada: feltro escuro, com a fita cor de tijolo na copa."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 2.6, 7)
    t.tons(CHAPEU, 1 + (a > .4) + (a > .62) + (lado == "up") - (lado == "down"))
    t.cor(CHAPEU[0], t.beira() == 0)
    if lado not in ("up", "down"):
        t.tons(LENCO, 1 + (y > 32.7), (y > 31.8) & (y < 33.2))


def etiqueta(t, lado, cubo):
    """A etiqueta de preço enfiada na fita."""
    t.tons(CREME, 1 + (t.y < 2))
    if lado == "north":                                      # a esmeralda desenhada: a mesa clara no meio da lapidação
        t.tons(ESMERALDA, 1 + 2 * t.caixa(2, 2, 2, 3) + t.caixa(2, 2, 1, 1), t.caixa(1, 1, 4, 5))


def la(t, lado, cubo):
    """O lenço do pescoço, enrolado."""
    t.tons(LENCO, 1 + ((t.x + t.y) % 5 < 2) + (lado == "up") - (t.y == t.h - 1))
    t.cor(LENCO[0], t.y == t.h // 2)


def gema(t, lado, cubo):
    """Esmeralda lapidada: a mesa clara, a faceta de cima mais clara ainda e a de baixo escura."""
    t.tons(ESMERALDA, 2 + (t.y < t.h / 2) - (t.y == t.h - 1) + ((t.x == 1) & (t.y == 1)), luz=True)


def monte(t, lado, cubo):
    """As esmeraldas dentro do cofre."""
    x, y, z = onde(t, lado, cubo)
    k = (np.floor(x / 1.3) * 5 + np.floor(z / 1.3) * 3 + np.floor(y / 1.3) * 2) % 4
    t.tons(ESMERALDA, 1 + k * .7 + (t.grao() > .86), luz=True)


def broche(t, lado, cubo):
    latao(t, lado, cubo)
    if lado == "north":
        t.tons(ESMERALDA, 2 + (t.x + t.y < 3), t.beira() > 0, True)


def cofre(t, lado, cubo):
    """Madeira com cintas de ferro, e a chapa da fechadura na frente."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x * .3, y, z * .3, 1.1, 2)
    t.tons(MADEIRA, 3 + (a > .45) + (a > .66) - (lado == "down"))
    cinta = (abs(abs(x) - 3.7) < .6) if lado in ("north", "south", "up", "down") else abs(z - 8.2) < .6
    t.tons(FERRO, 3 + (t.y < 2) * 2, cinta)
    t.cor(FERRO[1], t.beira() == 0)
    if lado == "north" and y.min() < 34:
        t.tons(LATAO, 3, (abs(x) < 1.1) & (y > 33))
        t.cor(NEGRO, (abs(x) < .6) & (y > 33.5) & (y < 34.6))


def estopa(t, lado, cubo):
    """Saco de juta murcho: as pregas descem do nó e continuam de um pedaço para o outro, a sombra junta debaixo de cada dobra, e tem um remendo atrás."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y * .5, z, 2.2, 1)
    lugar = x if lado in ("north", "south") else z
    prega = np.sin((lugar - .5) * (2.3 - (16.5 - y) * .09) + np.sin(y * .8) * .7)
    if lado in ("up", "down"):
        t.tons(JUTA, 2 + (a > .5) - 2 * (lado == "down"))
    else:
        t.tons(JUTA, 2 + (prega > .3) + (a > .62) - (prega < -.55) - (t.y < 2) - (t.y > t.h - 3) - ((t.x < 1) | (t.x > t.w - 2)))
        if lado == "south" and t.w > 24:
            remendo = (x > -5) & (x < -1.4) & (y > 11.4) & (y < 15)
            t.tons(LENCO, 1 + (a > .5), remendo)
            t.cor(CREME[1], (x > -5.5) & (x < -.9) & (y > 10.9) & (y < 15.5) & ~remendo & ((t.x + t.y) % 2 == 0))


def boca_do_saco(t, lado, cubo):
    """O babado em cima do cordão, aberto: por ele a compra entra."""
    t.tons(JUTA, 3 + (t.x % 4 < 2) - 2 * (t.x % 4 == 3))
    t.cor(NEGRO, (lado == "up") & (t.beira() > 1))


def corda(t, lado, cubo): t.tons(CREME, (t.x + t.y) % 3)


def tora(t, lado, cubo):
    """Casca de carvalho, com os anéis nas pontas e a corda que prende ela na travessa."""
    if lado in ("north", "south"):
        t.tons(MADEIRA, 6 - np.floor(t.beira() - .5) % 2 * 2)
        t.cor(MADEIRA[1], t.beira() == 0)
    else:
        t.tons(MADEIRA, 1 + (t.ruido(5, 1.1) > .45))
        x, y, z = onde(t, lado, cubo)
        t.tons(CREME, (t.x + t.y) % 2, abs(z - 6.3) < .5)


def trigo(t, lado, cubo):
    """Um punhado de trigo de cabeça para baixo: os talos em cima, e embaixo a espiga, com os grãos em fila e o escuro entre eles."""
    t.tons(TRIGO, 1 + (t.x % 2))
    if lado in ("up", "down"):
        return
    k = t.y - t.h * .5
    t.tons(TRIGO, 3 - (t.x == t.w - 1) - 3 * ((t.y + t.x) % 3 == 0), k > 0)


def abaco(t, lado, cubo):
    """A moldura, o fundo escuro, e três arames com as contas separadas em dois grupos."""
    madeira(t, lado, cubo)
    if lado == "north":
        t.cor(NEGRO, t.beira() > 0)
        for k, cor in enumerate((LENCO[3], ESMERALDA[2], LATAO[4])):
            fila = (t.y - 1) // 3 == k
            t.cor(LATAO[1], fila & (t.y % 3 == 2) & (t.beira() > 0))
            t.cor(cor, fila & (t.y % 3 != 0) & ((t.x % 2 == 1) & (t.x < (4, 4, 6)[k]) | (t.x % 2 == 0) & (t.x > (9, 5, 7)[k]) & (t.x < 11)))


def bolsa(t, lado, cubo):
    """Couro estufado de moedas, com as pregas que descem do cordão."""
    a = t.ruido(2.4)
    t.tons(COURO, 5 + (a > .4) + (a > .62) - 2 * (t.y > t.h - 3) - (t.x % 3 == 0) * (t.y < 3))
    t.cor(COURO[1], (t.beira() == 0) & (t.y > 0))


def gargalo(t, lado, cubo):
    """A boca da bolsa: o babado de couro, com o cordão claro embaixo."""
    t.tons(COURO, 6 - 3 * (t.x % 3 == 0))
    t.tons(CREME, 1 + (t.x % 2), t.y == t.h - 2)


def moeda(t, lado, cubo):
    t.tons(LATAO, 4 + (t.y == 0) - 2 * (t.beira() == 0) * (t.x > 0))


def minerio(t, lado, cubo):
    """A mercadoria: um torrão de lápis-lazúli, a única coisa azul dele."""
    a = t.ruido(1.6)
    t.tons(LAPIS, 1 + (a > .35) + (a > .6) + (lado == "up") + (t.x + t.y < 3))
    t.cor(LAPIS[0], (t.y == t.h - 1) | (t.x == t.w - 1))


def prato(t, lado, cubo):
    latao(t, lado, cubo)
    if lado == "up":
        t.tons(LATAO, 1 + (t.beira() > 2), t.beira() > 0)
    elif lado != "down":
        t.tons(LATAO, 4 - 3 * (t.y == t.h - 1))


def mao(t, lado, cubo):
    t.tons(PELE, 2 + (t.ruido(2) > .5) + (lado in ("north", "up")))
    t.cor(PELE[0], (t.x % 2 == 1) & (t.y > t.h - 4) & (lado in ("north", "south")) | (t.y % 2 == 1) & (lado == "down") & (t.x > 0))


def barra(t, lado, cubo):
    """O lingote de ferro: claro, com a beira escura e a corda dando a volta no meio."""
    x, y, z = onde(t, lado, cubo)
    t.tons(FERRO, 5 + (y > 25.9) + (lado == "up"))
    t.cor(FERRO[2], t.y == t.h - 1)
    t.cor(FERRO[3], (t.x == 0) | (t.x == t.w - 1))
    t.tons(CREME, (t.x + t.y) % 2, abs(x + 9) < .5)


# ---------- o corpo ----------

TRONCO, BRACO, ANTEBRACO = (4, 0, 0), (-46, 16, 18), (-60, 4, -2)   # o braço que segura a balança
LIVRE, DOBRA = (-45, 45, -61), (-67, 3, 27)                  # e o outro, com a mão no ábaco


def prumo(*giros):
    """O giro que deixa a balança em pé, depois dos giros de quem carrega ela."""
    m = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for g in giros:
        m = vezes(m, rotacao(g))
    m = tuple(zip(*m))                                       # a inversa de um giro é a transposta
    return tuple(round(math.degrees(v), 2) for v in (-math.atan2(m[2][1], m[2][2]), math.asin(m[2][0]), math.atan2(m[1][0], m[0][0])))


def manga(s):
    return [par(s, casaco, [4.7, 14.9, -1.9], [3.8, 7.2, 3.8])]


def antebraco(s):
    return [par(s, casaco, [4.5, 10, -2.1], [4.2, 5.9, 4.2]), par(s, liso(FORRO, 2), [4.2, 9.1, -2.4], [4.8, 1.6, 4.8]), par(s, mao, [5, 6.4, -1.2], [3.2, 2.9, 2.4])]


def corpo(estado=None):
    pontas = {"up": nada, "down": nada}                     # as que ficam enfiadas em outra peça
    atras = {"south": nada, "east": nada}                    # a coxa atrás do casaco
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 10.5, 0)),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "body", (2.3 * s, 10.5, 0), [par(s, liso(CHAPEU, 2), [.5, 5.6, -1.7], [3.5, 5.2, 3.4], **pontas, **atras)]),
            osso(f"shin_{n}", f"leg_{n}", (2.3 * s, 6, 0), [par(s, bota, [.3, 1.8, -2], [4, 5, 4], up=nada), par(s, bota, [.2, 0, -4.1], [4.2, 2.6, 6.3])]))],
        osso("skirt_back", "body", (0, 10.8, 3.2), [c(aba, [-4.8, 2.6, 2.9], [9.6, 8.4, .7], up=nada)], (-9, 0, 0)),
        *[b for n, s in LADOS for b in (
            osso(f"skirt_{n}", "body", (2.5 * s, 10.8, -3.2), [par(s, aba, [.15, 2.8, -3.6], [4.75, 8.2, .7], up=nada)], (8, 0, -2 * s)),
            osso(f"side_{n}", "body", (4.7 * s, 10.8, 0), [par(s, aba, [4, 3, -2.9], [1.05, 8, 5.9], up=nada)], (0, 0, -8 * s)))],
        osso("torso", "body", (0, 11, 0), [
            c(peito, [-5, 10, -3.6], [10, 7.2, 7.2]), c(peito, [-4.6, 17.1, -3.1], [9.2, 5.6, 6.2], up=nada), c(la, [-4.4, 21.3, -4.4], [8.8, 2.4, 8.6]), c(broche, [-1.25, 19.9, -4.9], [2.5, 2.5, 1.2], south=nada),
            *dois(liso(COURO, 4, .58, 2), [3.7, 22, -3.4], [1.5, 1.1, 9], south=nada, down=nada)], TRONCO),      # as alças, que passam por cima do ombro até a armação
        osso("purse", "torso", (5.2, 11.4, -3.8), [
            c(bolsa, [3, 5.8, -6.6], [4.4, 3.6, 3.7]), c(gargalo, [3.9, 9.3, -6], [2.7, 1.9, 2.5], down=nada), c(moeda, [4.1, 11.1, -5.9], [2.1, 1.1, 1.9], [0, 0, -12], down=nada)]),
        osso("abacus", "torso", (-1, 11.4, -3.8), [c(abaco, [-4, 5.9, -4.95], [6, 5.5, 1], south=nada)]),
        osso("beads", "abacus", (-1, 9.1, -4.9), [detalhe(c(liso(LENCO, 3), [-1.5, 9.9, -5.2], [.5, 1, .5], south=nada, east=nada, west=nada, up=nada, down=nada))]),
        osso("head", "torso", (0, 22.6, 0), [c(rosto, [-4, 22.6, -4], [8, 9, 8]), silhueta(c(nariz, [-1.4, 22.9, -6.9], [2.8, 4.9, 3.1]))], (-4, 0, 0)),
        osso("brow", "head", (0, 29, -4.2), [silhueta(c(sobrancelha, [-3.7, 28.1, -5.1], [7.4, 1.5, 1.3], south=nada, up=nada))]),
        osso("hat", "head", (0, 31, 0), [
            c(feltro, [-7, 30.4, -6.8], [14, 1, 10.9]), c(feltro, [-4.2, 31.3, -4.4], [8.4, 3.5, 8.4]),
            detalhe(c(etiqueta, [-4.4, 31.9, -4.9], [2.8, 3.4, .6], [0, 0, 14], down=nada)), silhueta(c(latao, [2.8, 32.1, -7.5], [.7, .7, 3.2]))], (-4, 0, 0)),
        osso("loupe", "hat", (3.15, 32.5, -7.2), [silhueta(c(latao, [2.85, 28.7, -7.45], [.6, 4.1, .6], **pontas)), silhueta(c(lente, [1.4, 25.4, -7.7], [3.5, 3.5, 1.3]))]),
        # a armação: do cinto até atrás do chapéu, com o cofre em cima, o saco embaixo e as amostras penduradas na travessa
        osso("pack", "torso", (0, 11, 4), [
            *dois(madeira, [4.7, 8.2, 4.4], [1.2, 23.8, 1.3], **pontas), c(madeira, [-5.7, 9, 3.6], [11.4, 1.1, 9.8]), c(madeira, [-6.1, 31, 4.2], [12.2, 1, 8]), silhueta(c(madeira, [-14.6, 28.4, 5.6], [25.6, 1.1, 1.1])),
            c(liso(COURO, 5, contorno=True), [-4.8, 13.5, 3.2], [9.6, 6, 1.6], north=nada, down=nada)], (-4, 0, 0)),
        osso("sack", "pack", (0, 10, 9.5), [
            c(estopa, [-6.8, 9.7, 5.9], [13.6, 6.1, 7.6], [0, 0, 4]), c(estopa, [-3.3, 15.2, 6.8], [8.2, 4.8, 5.7], [4, 0, -10], down=nada), c(liso(COURO, 1), [1, 19.4, 7.8], [3.6, 1.7, 3.6], [0, 0, -12], up=nada, down=nada), c(boca_do_saco, [.6, 20.8, 7], [5.2, 1.9, 5.2], [6, 0, -14])]),
        osso("strongbox", "pack", (0, 32, 8.6), [c(cofre, [-5.5, 32, 5.3], [11, 3.4, 5.8], down=nada), c(monte, [-4.9, 34.5, 5.8], [9.8, 1.7, 4.6], down=nada, south=nada)]),
        osso("box_lid", "strongbox", (0, 35.4, 11.1), [c(cofre, [-5.75, 35.4, 5], [11.5, 1.9, 6.3])], (-26, 0, 0)),
        osso("ingot", "pack", (-9, 28.8, 6.2), [silhueta(c(corda, [-9.35, 25.8, 5.85], [.7, 2.9, .7], **pontas)), silhueta(c(barra, [-11.8, 24.5, 4.8], [5.6, 1.4, 2.8])), detalhe(c(barra, [-11.2, 25.85, 5.15], [4.4, 1.2, 2.1], down=nada))]),
        osso("wheat", "pack", (-13.6, 28.6, 6.2), [
            *[silhueta(c(trigo, [-14.4 + .1 * abs(k), 19.4 + .4 * abs(k), 5.4 + .15 * k], [1.6 - .2 * abs(k), 9.4 - .8 * abs(k), 1.6 - .1 * abs(k)], [0, 0, 19 * k] if k else None, [-13.6, 25.4, 6.2], up=nada)) for k in (0, 1, -1)],
            c(liso(LENCO, 2), [-14.8, 24.8, 5], [2.4, 1.2, 2.4], up=nada, down=nada)]),
        osso("log", "pack", (10, 28.6, 6.2), [silhueta(c(tora, [8.3, 25, 3.6], [3.4, 3.5, 5.4]))]),
        # a mão livre; a peça e a esmeralda que ela mostra descansam dentro dela
        osso("arm_left", "torso", (6.3, 21.2, 0), manga(1), LIVRE),
        osso("forearm_left", "arm_left", (6.6, 15.5, 0), antebraco(1), DOBRA),
        osso("hand_goods", "forearm_left", (6.6, 7.9, 0), [c(minerio, [5.4, 6.9, -.95], [2.4, 2, 1.9])]),
        osso("hand_gem", "forearm_left", (6.6, 7.9, 0), [c(gema, [5.85, 6.85, -.7], [1.5, 2.1, 1.4])]),
        # a mão da balança: o punho fecha no cabo, com o travessão do cabo por cima dele
        osso("arm_right", "torso", (-6.3, 21.2, 0), manga(-1), BRACO),
        osso("forearm_right", "arm_right", (-6.6, 15.5, 0), antebraco(-1), ANTEBRACO),
        osso("scale", "forearm_right", (-6.6, 7.8, 0), [silhueta(c(latao, [-7.05, 3, -.45], [.9, 7.2, .9], **pontas)), silhueta(c(latao, [-8.2, 9.8, -.6], [3.2, 1, 1.2]))], prumo(TRONCO, BRACO, ANTEBRACO)),
        osso("beam", "scale", (-6.6, 3.2, 0), [silhueta(c(latao, [-13.3, 2.75, -.5], [13.4, .95, 1])), c(latao, [-7.6, 2.2, -.9], [2, 2, 1.8])]),
        *[osso(f"pan_{n}", "beam", (-6.6 + 6.2 * s, 3.1, 0), [
            *[silhueta(c(latao, [-6.8 + 6.2 * s, -2.1, -.2 - .05 * k], [.4, 5.4, .4], [0, 0, 22 * k], [-6.6 + 6.2 * s, 3.1, 0], **pontas)) for k in (1, -1)], c(prato, [-9 + 6.2 * s, -2.8, -2.4], [4.8, 1, 4.8]), carga])
          for n, s, carga in (("left", 1, c(gema, [-1.5, -1.85, .25], [2.2, 2.8, 2])), ("right", -1, silhueta(c(minerio, [-14.2, -1.85, .25], [2.8, 2.3, 2.1]))))],
        # o que cai nos pratos descansa dentro da peça maior que já está lá
        osso("pan_goods", "pan_right", (-12.8, -.75, 1.3), [c(minerio, [-14, -1.75, .35], [2.4, 2, 1.9])]),
        *[osso(f"pan_gem_{k}", "pan_left", (-.4, -.5, 1.25), [detalhe(c(gema, [-1.2 + .1 * k, -1.6 + .1 * k, .45 + .1 * k], [1.5, 2.1, 1.4], down=nada))]) for k in range(3)]]


AVALIAR, PESAR, PAGAR, RECUSAR = 4.8, 7.3, 4.0, 4.4
O, UM = (0, 0, 0), (1, 1, 1)
TRAZ = ((-26, 9, 25), (-95, -14, -6))                        # o braço da balança, quando ele chega ela para perto da mão livre


def _menos(a, b): return tuple(round(x - y, 2) for x, y in zip(a, b))


def firme(dura, *passos):
    """O tronco e o braço da balança, com ela sempre no prumo: (tempo, quanto o tronco gira, os giros do braço e do antebraço ou nada)."""
    passos = [(0, O, None), *passos, (dura, O, None)]
    cheios = [(t, tuple(a + b for a, b in zip(TRONCO, tronco)), *(braco or (BRACO, ANTEBRACO))) for t, tronco, braco in passos]
    parado = prumo(TRONCO, BRACO, ANTEBRACO)
    return {"torso": {"rotation": chaves(*[(t, _menos(a, TRONCO)) for t, a, _, _ in cheios])}, "arm_right": {"rotation": chaves(*[(t, _menos(b, BRACO)) for t, _, b, _ in cheios])},
            "forearm_right": {"rotation": chaves(*[(t, _menos(f, ANTEBRACO)) for t, _, _, f in cheios])}, "scale": {"rotation": chaves(*[(t, _menos(prumo(a, b, f), parado)) for t, a, b, f in cheios])}}


def mao_livre(dura, *passos):
    """O braço esquerdo: (tempo, giro do braço, giro do antebraço), nas medidas do corpo."""
    passos = [(0, LIVRE, DOBRA), *passos, (dura, LIVRE, DOBRA)]
    return {"arm_left": {"rotation": chaves(*[(t, _menos(b, LIVRE)) for t, b, _ in passos])}, "forearm_left": {"rotation": chaves(*[(t, _menos(f, DOBRA)) for t, _, f in passos])}}


def leva(dura, *trechos):
    """O caminho de uma peça escondida. Em cada trecho ela sai do esconderijo no primeiro (tempo, lugar) e volta depois do último, de uma vez: nesses instantes a mão, o saco ou a bolsa cobrem ela."""
    return {"position": retas((0, O), *[p for tr in trechos for p in ((tr[0][0] - .01, O), *tr, (tr[-1][0] + .01, O))], (dura, O))}


def movimentos():
    def vez(ini, fim):
        """1 entre os segundos `ini` e `fim` de cada volta de 10, e 0 no resto."""
        t = "math.mod(q.anim_time, 10)"
        return f"(math.clamp(({t} - {ini}) * 4, 0, 1) - math.clamp(({t} - {fim}) * 4, 0, 1))"
    conta, espia, ajeita = vez(1.5, 3.7), vez(5, 6.6), vez(8.2, 8.7)
    parado = {                                               # conta no ábaco, espia pela lupa e dá um tranco para ajeitar a carga
        "torso": {"rotation": [onda(.7, 80), 0, f"{ajeita} * 2"]}, "head": {"rotation": [f"math.clamp(q.target_x_rotation, -8, 45) * 0.4 + {conta} * 5", "math.clamp(q.target_y_rotation, -45, 45) * 0.42", f"{espia} * -5"]},   # olha menos que os outros: a aba do chapéu não pode bater na armação
        "beam": {"rotation": [0, 0, onda(3.5, 95)]}, **{f"pan_{n}": {"rotation": [onda(3, 120, 60 * s), 0, onda(-3.5, 95)]} for n, s in LADOS},
        "forearm_left": {"rotation": [f"{conta} * (math.sin(q.anim_time * 900) * 5 - 3)", 0, 0]},
        "beads": {"position": [f"{conta} * (math.floor(math.mod(q.anim_time, 10) * 1.25) - 1) * 0.5", 0, 0]},
        "loupe": {"position": [0, 0, f"{espia} * -0.8"], "rotation": [onda(1.5, 200), 0, 0]}, "brow": {"position": [0, f"{espia} * 0.35", 0]}, "pack": {"position": [0, f"{ajeita} * 1.2", 0], "rotation": [0, 0, onda(.8, 55)]},
        "ingot": {"rotation": [onda(4, 85), 0, onda(3, 70)]}, "wheat": {"rotation": [onda(4, 75, 50), 0, onda(3, 90)]}, "log": {"rotation": [onda(2, 80, 90), 0, onda(3, 65)]}, "purse": {"rotation": [onda(2, 80, 30), 0, 0]}}
    v = 52
    andar = {                                                # gingado de quem leva peso: a carga pula depois do passo, e tudo que pende balança
        "body": {"position": [0, f"math.abs({passo(1, 0, v)}) - 0.4", 0], "rotation": [0, passo(4, 0, v), passo(2.5, 90, v)]}, "torso": {"rotation": [4, passo(-5, 0, v), 0]}, "head": {"rotation": [1, passo(1, 0, v), passo(-2, 90, v)]},
        **{f"leg_{n}": {"rotation": [passo(30 * s, 0, v), 0, 0]} for n, s in LADOS}, **{f"shin_{n}": {"rotation": [f"math.max(0, {passo(34 * s, -90, v)})", 0, 0]} for n, s in LADOS},
        **{f"skirt_{n}": {"rotation": [f"math.min(0, {passo(26 * s, 0, v)})", 0, 0]} for n, s in LADOS}, "skirt_back": {"rotation": [f"math.abs({passo(45, 0, v)})", 0, 0]},
        "arm_left": {"rotation": [passo(-4, 0, v), 0, 0]}, "forearm_left": {"rotation": [f"{passo(-5, 0, v)} - 9", 0, 0]}, "arm_right": {"rotation": [passo(3, 0, v), 0, 0]},
        "pack": {"position": [0, f"math.abs({passo(1.1, -35, v)})", 0], "rotation": [0, 0, passo(-2.5, 60, v)]}, "sack": {"rotation": [f"math.abs({passo(2.5, -60, v)})", 0, passo(2, 30, v)]}, "box_lid": {"rotation": [f"math.abs({passo(7, -50, v)}) * -1", 0, 0]},
        "beam": {"rotation": [0, 0, passo(7, 40, v)]}, **{f"pan_{n}": {"rotation": [passo(14, 30 * s, v), 0, passo(-7, 40, v)]} for n, s in LADOS}, "loupe": {"rotation": [f"math.abs({passo(5, 0, v)}) * -1", 0, 0]},
        "purse": {"rotation": [f"math.abs({passo(8, 20, v)}) * -1", 0, passo(5, 0, v)]}, "abacus": {"rotation": [f"math.abs({passo(10, 60, v)}) * -1", 0, 0]},
        "ingot": {"rotation": [passo(16, 20, v), 0, passo(9, 60, v)]}, "wheat": {"rotation": [passo(16, 50, v), 0, passo(9, 90, v)]}, "log": {"rotation": [passo(8, 70, v), 0, passo(10, 30, v)]}}

    dedos, no_saco, na_boca, metade = (0, -3.1, 0), (-3.3, -.6, -6.8), (-2.2, -2.7, -.2), (.6,) * 3   # a peça na ponta dos dedos, no fundo do saco e em cima da boca dele, por onde ela passa. A esmeralda sobe pela bolsa menor, para não furar o couro
    saco, volta, olho, colhe = ((60, 36, -24), (33, -8, 71)), ((20, 25, -62), (-20, -20, 40)), ((-28, 5, -13), (-76, 8, 2)), ((-29, 67, -80), (-87, -6, -6))
    avaliar = {                                              # tira a peça do saco, baixa a lupa, vira ela de um lado para o outro, aprova e joga de volta
        **firme(AVALIAR, (.5, (0, -12, 0), None), (.8, (0, -12, 0), None), (1.3, (6, 0, 0), None), (1.8, (9, 4, 0), None), (3.5, (9, 4, 0), None), (3.95, (0, -12, 0), None), (4.2, (0, -12, 0), None)),
        **mao_livre(AVALIAR, (.25, *volta), (.5, *saco), (.8, *saco), (1.05, *volta), (1.35, *olho), (3.45, *olho), (3.72, *volta), (3.95, *saco), (4.2, *saco), (4.5, *volta)),
        "hand_goods": {**leva(AVALIAR, ((.56, no_saco), (.68, na_boca), (.8, dedos), (3.95, dedos), (4.03, na_boca), (4.14, no_saco))), "scale": retas((0, UM), (.78, UM), (1, (1.6,) * 3), (3.7, (1.6,) * 3), (3.92, UM), (AVALIAR, UM)), "rotation": retas((0, O), (1.45, O), (1.75, (0, 90, 0)), (2.1, (0, 90, 0)), (2.4, (0, 180, 0)), (2.75, (0, 180, 0)), (3.05, (0, 270, 0)), (4.14, (0, 270, 0)), (4.15, O), (AVALIAR, O))},
        "loupe": {"rotation": chaves((0, O), (.4, (-120, 0, 0)), (1.35, (-120, 0, 0)), (1.6, (6, 0, 0)), (1.75, O), (AVALIAR, O)), "position": chaves((0, O), (1.8, O), (2.1, (0, 0, -1)), (3.3, (0, 0, -1)), (3.6, O), (AVALIAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (4, -16, 0)), (.9, (4, -10, 0)), (1.4, (8, -4, 0)), (2.1, (11, -4, -8)), (2.45, (11, -4, 8)), (2.8, (11, -4, 0)), (3, (-2, -4, 0)), (3.18, (13, -4, 0)), (3.36, (-2, -4, 0)), (3.55, (9, -4, 0)), (3.95, (2, -8, 0)), (AVALIAR, O))},
        "brow": {"position": chaves((0, O), (1.6, O), (1.9, (0, .4, 0)), (2.7, (0, .4, 0)), (3, (0, -.4, 0)), (3.5, O), (AVALIAR, O))}}

    # os três pingos no prato: de cada vez a mão vai à bolsa, solta a esmeralda e o travessão sobe um tanto
    acima, solta = ((-35, 14, -17), (-61, 22, 11)), ((-44, 11, -21), (-71, 21, 7))
    pingadas = (2.0, 2.8, 3.6)
    desce, sobe = 19, (12.5, 6, 0)
    pesa = [(0, 0), (1.38, 0), (1.58, desce + 4), (1.76, desce - 3), (1.92, desce)] + [p for t, a, b in zip(pingadas, (desce, *sobe), sobe) for p in ((t + .62, a), (t + .76, b - 3), (t + .9, b))] + [(4.7, -1), (4.85, 0), (5.38, 0), (5.5, 7), (5.62, -20), (5.86, 7), (6.1, -2), (6.4, 0), (PESAR, 0)]
    # a peça voa da mão para o prato e, no fim, o tranco da balança joga ela de volta para a mão, que guarda no saco; as esmeraldas voltam para a bolsa
    pingos = {"pan_goods": leva(PESAR, ((1.05, (12.1, 9.1, -5.7)), (1.17, (8, 11, -5)), (1.29, (3.5, 7.5, -3.8)), (1.4, (0, 0, -2.6)), (5.54, (0, 0, -2.6)), (5.66, (3, 10, -3.5)), (5.78, (8, 13, -5)), (5.9, (12.1, 9.1, -5.7))))}
    pingos |= {f"pan_gem_{k}": leva(PESAR, ((t + .5, solto), (t + .63, (x, -.2, -2.5)), (4.95, (x, -.2, -2.5)), (5.1, (2.7, 4.1, -2.5)))) for k, (t, x, solto) in enumerate(zip(pingadas, (1.55, -1.55, 0), ((.3, 1.8, -5.5), (0, 2.4, -5.6), (-.2, 3, -5.7))))}
    braco = [p for t in pingadas for p in ((t + .05, *colhe), (t + .38, *acima), (t + .5, *acima))]
    pesar = {
        **firme(PESAR, (.45, (0, -12, 0), TRAZ), (.7, (0, -12, 0), TRAZ), (1.0, (2, 14, 0), TRAZ), *[p for t in pingadas for p in ((t + .05, (3, 14, 0), TRAZ), (t + .45, (0, 18, 0), TRAZ))], (4.8, (0, 8, 0), TRAZ), (5.35, (4, 10, 0), TRAZ), (5.48, (6, 10, 0), ((-22, 9, 25), (-87, -14, -6))), (5.62, (-4, 6, 0), ((-32, 9, 25), (-103, -14, -6))), (5.9, (0, 6, 0), TRAZ), (6.1, (0, 0, 0), TRAZ), (6.45, (0, -12, 0), None), (6.7, (0, -12, 0), None)),
        **mao_livre(PESAR, (.22, *volta), (.45, *saco), (.75, *saco), (.9, *volta), (1.02, *solta), (1.15, *solta), *braco, (4.4, LIVRE, DOBRA), (4.7, LIVRE, DOBRA), (4.95, *acima), (5.1, *acima), (5.35, *colhe), (5.48, *colhe), (5.82, *solta), (5.95, *solta), (6.2, *volta), (6.45, *saco), (6.7, *saco), (6.98, *volta)),
        "beam": {"rotation": chaves(*[(t, (0, 0, -g)) for t, g in pesa])}, **pingos, **{f"pan_{n}": {"rotation": chaves(*[(t, (0, 0, g)) for t, g in pesa])} for n, _ in LADOS},
        "hand_goods": leva(PESAR, ((.52, no_saco), (.63, na_boca), (.75, dedos), (1.05, dedos)), ((5.91, dedos), (6.45, dedos), (6.53, na_boca), (6.64, no_saco))), "hand_gem": leva(PESAR, *[((t - .03, (-2.8, -4.2, 1.7)), (t + .04, (-1.4, -2.5, .2)), (t + .1, (-.5, -.5, -1)), (t + .16, (-.5, -.8, -.2)), (t + .3, dedos), (t + .5, dedos)) for t in pingadas]) | {
            "scale": retas((0, UM), *[p for t in pingadas for p in ((t - .04, UM), (t - .03, metade), (t + .04, metade), (t + .12, UM))], (PESAR, UM))},
        "head": {"rotation": chaves((0, O), (.5, (0, -14, 0)), (1, (4, 6, 0)), (1.3, (10, 14, 0)), (2, (8, -4, 0)), (4.3, (8, -4, 0)), (4.6, (14, 0, 0)), (4.75, (2, 0, 0)), (4.9, (10, 0, 0)), (5.4, (8, 6, 0)), (5.62, (-2, 10, 0)), (5.9, (5, 0, 0)), (6.45, (2, -12, 0)), (6.7, (2, -12, 0)), (PESAR, O))},
        "brow": {"position": chaves((0, O), (1.2, O), (1.4, (0, .4, 0)), (2, O), (5.45, O), (5.6, (0, .4, 0)), (6, (0, .4, 0)), (6.4, O), (PESAR, O))},
        "sack": {"scale": chaves((0, UM), (6.55, UM), (6.64, (1.05, .92, 1.05)), (6.78, (.98, 1.03, .98)), (6.9, UM), (PESAR, UM))}}
    oferta, mostra = ((-33, 7, -15), (-62, 6, 7)), ((-23, -12, -22), (-116, -12, 5))
    pagar = {                                                # tira a esmeralda da bolsa, mostra, e entrega na palma com uma reverência
        **firme(PAGAR, (.4, (4, 14, 0), None), (.65, (4, 14, 0), None), (1.1, (-4, 0, 0), None), (1.4, (-4, 0, 0), None), (1.9, (13, 0, 0), None), (2.7, (13, 0, 0), None), (3.3, (3, 0, 0), None)),
        **mao_livre(PAGAR, (.4, *colhe), (.65, *colhe), (1.1, *mostra), (1.4, *mostra), (1.9, *oferta), (2.9, *oferta), (3.3, (-40, 20, -35), (-66, 5, 15))),
        "hand_gem": {**leva(PAGAR, ((.5, (-1.7, -4.9, .7)), (.6, (-.3, -2.9, -.55)), (.66, (-.5, -.8, -.7)), (.72, (-.8, -.9, 0)), (.92, dedos), (1.4, dedos), (1.75, (0, -.2, -4.6)), (1.95, (0, -.2, -2.8)), (2.3, (0, -.2, -3.3)), (2.7, (0, -.2, -2.8)), (3.1, (0, -9, -4)))), "rotation": retas((0, O), (1.4, O), (3.1, (0, 0, 540)), (3.11, O), (PAGAR, O)),
                     "scale": retas((0, UM), (.49, UM), (.5, metade), (.6, metade), (.7, UM), (.92, UM), (1.05, (1.4,) * 3), (1.4, (1.4,) * 3), (1.9, (1.8,) * 3), (2.7, (1.8,) * 3), (3.1, (.05,) * 3), (3.11, UM), (PAGAR, UM))},
        "head": {"rotation": chaves((0, O), (.45, (14, -8, 0)), (1.1, (4, 0, 0)), (1.4, (2, 0, 6)), (1.9, (6, 0, 0)), (2.6, (6, 0, 0)), (3.1, (-6, 0, 0)), (PAGAR, O))}, "brow": {"position": chaves((0, O), (.9, O), (1.2, (0, .4, 0)), (1.6, O), (2.8, O), (3, (0, .4, 0)), (3.5, (0, .4, 0)), (PAGAR, O))}}

    aceno, alto, tampa, pula = ((-21, -13, -22), (-124, -19, 11)), ((0, 26, -118), (20, 0, 0)), ((0, 26, -152), (59, 2, -4)), ((0, 26, -140), (46, 2, -4))
    segura = (2.05, 2.35, 2.7, 3)                                       # enquanto a carga fica tombada para o ombro, com o cofre ao alcance da mão
    recusar = {                                              # "isto eu não compro": abana a mão, tomba a carga para o ombro e dá duas palmadas na tampa do cofre, que depois abre de novo sozinha
        **firme(RECUSAR, (.35, (-7, 0, 0), None), (1.4, (-5, 0, 0), None), (2.1, (-2, 0, 0), None), (3, (-2, 0, 0), None)),
        **mao_livre(RECUSAR, (.35, *aceno), *[(.5 + .2 * k, aceno[0], (-124, -19, -21 if k % 2 else 43)) for k in range(5)], (1.45, *aceno), (1.75, (-10, 5, -75), (-40, 0, 0)), (2.02, *alto), (2.2, *pula), (2.32, *tampa), (2.46, *pula), (2.6, *tampa), (2.95, *tampa), (3.2, *alto), (3.6, (-15, 15, -80), (-40, 0, 0))),
        "head": {"rotation": chaves((0, O), (.3, (-4, 0, 0)), *[(.5 + .2 * k, (0, -20 if k % 2 else 20, 0)) for k in range(5)], (1.6, O), (2.05, (10, 7, 2)), (3, (10, 7, 2)), (3.5, (4, 0, 0)), (RECUSAR, O))}, "brow": {"position": chaves((0, O), (.3, (0, -.45, 0)), (3, (0, -.45, 0)), (3.5, O), (RECUSAR, O))},
        "pack": {canal: chaves((0, O), (1.6, O), *[(t, v) for t in segura], (3.45, tuple(-.08 * k for k in v)), (3.7, O), (RECUSAR, O)) for canal, v in (("position", (0, -4.5, 1)), ("rotation", (5, 0, 10)))},
        "strongbox": {"scale": chaves((0, UM), (2.3, UM), (2.36, (1.05, .92, 1.05)), (2.47, UM), (2.58, UM), (2.64, (1.05, .92, 1.05)), (2.78, UM), (RECUSAR, UM))},
        "box_lid": {"rotation": retas((0, O), (2.2, O), (2.32, (26, 0, 0)), (2.46, (17, 0, 0)), (2.6, (26, 0, 0)), (3.7, (26, 0, 0)), (4.1, (-5, 0, 0)), (4.25, (3, 0, 0)), (RECUSAR, O))}}
    recusar["arm_left"]["position"] = chaves((0, O), (1.6, O), *[(t, (1.7, 1.5, .5)) for t in segura], (3.5, O), (RECUSAR, O))
    return {"parado": sempre(parado), "andar": sempre(andar), "avaliar": gesto(AVALIAR, avaliar), "pesar": gesto(PESAR, pesar), "pagar": gesto(PAGAR, pagar), "recusar": gesto(RECUSAR, recusar)}


MOB = Mob(
    nome="mercador_comprador", titulo={"pt_BR": "Comprador Viajante", "en_US": "Wandering Buyer"}, corpo=corpo, movimentos=movimentos,
    faz="Um mercador que não vende: ele compra. Avalia o que você traz, pesa na balança e paga em esmeraldas.",
    acoes={"avaliar": (AVALIAR, "minecraft:spyglass"), "pesar": (PESAR, "minecraft:raw_iron"), "pagar": (PAGAR, "minecraft:emerald"), "recusar": (RECUSAR, "minecraft:rotten_flesh")},
    melhor={"avaliar": .5, "pesar": .4, "pagar": .5, "recusar": .59}, ovo=("#C88E2A", "#2AC462"), caixa=(.8, 2.1), limites=(5, 4.4, 1.5), vida=20)
