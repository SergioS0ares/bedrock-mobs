"""Zumbi Costurado: o Frankenstein dos zumbis. Quase três blocos e meio de pedaços de outros mobs, presos com linha e grampo.

O tronco é metade zumbi e metade piglin; a testa é de afogado; o braço esquerdo é de zumbi do deserto até o cotovelo e de afogado dali para baixo, com a algema quebrada de onde ele
fugiu; a canela direita também é de piglin; um olho é de enderman; e o braço direito é de golem de ferro. Quem dá vida a ele é o raio: dois para-raios de cobre
saem das costas e dois parafusos do pescoço. No estado `carregado`, as costuras acendem e a faísca pula de um para-raios para o outro."""
import math
from functools import lru_cache

import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .pose import Transf, espelha, osso as lugar, rotacao, vezes
from .tinta import COURO, FERRO, OSSO, campo, escuro, onde

ZUMBI = [(30, 52, 32), (46, 78, 42), (62, 102, 54), (80, 128, 68), (102, 152, 86), (130, 178, 110)]
AFOGADO = [(22, 54, 56), (34, 82, 82), (50, 112, 108), (72, 142, 134), (104, 172, 158), (142, 200, 182)]
DESERTO = [(64, 52, 34), (94, 78, 50), (124, 104, 70), (152, 130, 90), (178, 156, 112), (202, 182, 138)]
PORCO = [(92, 44, 46), (132, 68, 66), (168, 96, 90), (196, 124, 114), (218, 152, 140), (236, 182, 168)]
GOLEM = [(82, 74, 70), (118, 108, 102), (150, 140, 132), (178, 168, 158), (200, 192, 182), (222, 214, 204)]
CAMISA = [(10, 52, 60), (16, 78, 88), (24, 106, 116), (36, 134, 142), (60, 160, 164)]
CALCA = [(28, 26, 66), (42, 38, 94), (56, 52, 122), (74, 70, 148), (96, 92, 170)]
CABELO = [(16, 16, 20), (28, 28, 34), (42, 42, 50), (60, 60, 70)]
COBRE = [(92, 44, 30), (142, 70, 46), (188, 98, 66), (222, 130, 92), (246, 172, 132)]
VERDETE = [(40, 96, 84), (62, 132, 112), (94, 168, 142)]
MUSGO = [(44, 74, 34), (68, 106, 44), (98, 142, 60)]
RAIO = [(44, 96, 214), (92, 174, 255), (176, 230, 255), (255, 255, 255)]
LINHA, CARNE_VIVA = (24, 16, 18), (112, 26, 32)
LADOS = (("left", 1), ("right", -1))


# ---------- a pintura ----------

def pele(base, *retalhos, aceso=False):
    """A pele de um mob, com pedaços de outros por cima. Cada retalho é (tabela, dentro, ao longo): `dentro(x, y, z)` é a distância até a costura, positiva no
    pedaço novo, e `ao longo` diz para onde a costura anda, para os pontos saírem atravessados nela. Sem `ao longo`, é pano rasgado: sem linha."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 2.6, 3), campo(x, y, z, 1.2, 14)
        tom = 2 + (a > .42) + (a > .64) - (b > .74) + (lado == "up") - (lado == "down")
        beira = (t.beira() == 0) & (min(t.w, t.h) >= 4)
        t.tons(base, tom)
        t.cor(base[0], beira)
        for tabela, dentro, ao_longo in retalhos:
            d = dentro(x, y, z)
            t.tons(tabela, np.where(beira, 0, tom), d > 0)
            if ao_longo is None:
                t.cor(tabela[0], (d > 0) & (d < .5))
                continue
            linha, ponto = abs(d) < .3, (abs(d) < 1.3) & (ao_longo(x, y, z) % 2.5 < .55)
            t.cor(CARNE_VIVA, abs(d) < .75)
            t.cor(RAIO[1] if aceso else LINHA, linha | ponto, aceso)
            if aceso:
                t.cor(RAIO[2], linha, True)
    return pinta


def _rasgo(x, y, z): return (campo(x, y, z, 1.6, 7) - .5) * 5


def _tronco(aceso):
    return pele(ZUMBI, (PORCO, lambda x, y, z: x - 1.2 + .42 * (y - 36), lambda x, y, z: y), (DESERTO, lambda x, y, z: 2.6 - np.maximum(abs(x + 4), abs(y - 26.6)) - 9 * (z > 0), lambda x, y, z: x + y),
                (CAMISA, lambda x, y, z: np.minimum(np.maximum(abs(x) - 8, z + 3.4), y - 31.5) + _rasgo(x, y, z) * .6, None), aceso=aceso)


def cranio(aceso):
    """A cara: a testa de outro dono, grampeada; um olho grande de enderman e o outro amarelo, meio fechado; e os dentes de cima."""
    base = pele(ZUMBI, (AFOGADO, lambda x, y, z: y - 49.6 - .18 * x, lambda x, y, z: x + z), (PORCO, lambda x, y, z: np.minimum(-x - 3.2, 46.6 - y) + .3, lambda x, y, z: x + y + z), aceso=aceso)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        x, y, z = onde(t, lado, cubo)
        franja = 52 - 1.6 * (np.floor((x + z) / 1.5) % 2) - (lado == "south") * 5
        t.tons(CABELO, 1 + (campo(x, y, z, 1, 5) > .5), y > franja)
        if lado == "down":
            t.cor((34, 12, 16), t.beira() > 0)
        if lado != "north":
            return
        dono, vesgo = (abs(x - 2.9) < 1.8) & (abs(y - 46.4) < 1.5), (abs(x + 2.8) < 1.3) & (abs(y - 46.2) < 1)
        t.cor((20, 18, 22), (abs(x - 2.9) < 2.3) & (abs(y - 46.4) < 1.9) | (abs(x + 2.8) < 1.8) & (abs(y - 46.2) < 1.5))
        t.cor(RAIO[1] if aceso else (196, 92, 236), dono, True)
        t.cor(RAIO[3] if aceso else (246, 196, 255), dono & (abs(x - 2.9) < .8) & (abs(y - 46.6) < .8), True)
        t.cor(RAIO[2] if aceso else (236, 196, 70), vesgo, True)
        t.cor(RAIO[3] if aceso else (120, 60, 20), vesgo & (abs(x + 2.6) < .4), True)
        t.cor(OSSO[5], (y < 43.6) & (abs(x) < 5) & (t.x % 3 != 0))
        t.cor((34, 12, 16), (y < 43.6) & (abs(x) < 5) & (t.x % 3 == 0))
    return pinta


def queixo(t, lado, cubo):
    pele(ZUMBI, (DESERTO, lambda x, y, z: x - 1.4, lambda x, y, z: y + z))(t, lado, cubo)
    if lado == "up":
        t.cor((48, 14, 20), t.beira() > 1)
    elif lado == "north":
        t.cor((34, 12, 16), t.y == 0)


def cabelo(t, lado, cubo):
    """O topete chato: reto em cima, picotado embaixo."""
    x, y, z = onde(t, lado, cubo)
    t.tons(CABELO, 1 + (campo(x, y, z, 1.1, 5) > .5) + (lado == "up"))
    t.cor(CABELO[3], (lado == "up") & (t.ruido(5, 1.4) > .72))
    t.cor(CABELO[0], t.beira() == 0)


def calca(t, lado, cubo):
    """A calça roxa de zumbi, com o joelho rasgado e um remendo."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 2.2, 6)
    t.tons(CALCA, 2 + (a > .45) - (a < .3) + (lado == "up") - (lado == "down"))
    t.cor(CALCA[0], (t.beira() == 0) | (y < 11 + _rasgo(x, y, z) * .4) & (y > 10.4 + _rasgo(x, y, z) * .4))
    t.tons(ZUMBI, 2 + (a > .5), y <= 10.4 + _rasgo(x, y, z) * .4)
    if lado == "north" and cubo["origin"][0] > 0:
        t.tons(CAMISA, 3, t.caixa(3, 5, 6, 6))
        t.cor(OSSO[4], t.caixa(3, 5, 6, 6) & ~t.caixa(4, 6, 4, 4) & ((t.x + t.y) % 2 == 0))


def bacia(t, lado, cubo):
    """A calça e a corda que segura ela, com o nó na frente."""
    calca(t, lado, cubo)
    x, y, z = onde(t, lado, cubo)
    if lado not in ("up", "down"):
        t.tons(OSSO, 1 + ((t.x + t.y) % 3 > 0) * 2, abs(y - 21) < 1)
        t.tons(OSSO, 4, (abs(x - 2) < 1.2) & (abs(y - 21) < 1.5) & (lado == "north"))
        t.tons(OSSO, 2, (abs(x - 2.6) < .5) & (y < 20) & (lado == "north"))


def canela(t, lado, cubo):
    """A canela de piglin: carne rosa com o osso de fora na frente."""
    pele(PORCO, (ZUMBI, lambda x, y, z: y - 8.2, lambda x, y, z: x + z))(t, lado, cubo)
    if lado in ("north", "west"):
        x, y, z = onde(t, lado, cubo)
        meio = abs(x + 4.6) if lado == "north" else abs(z)
        t.cor(CARNE_VIVA, (meio < 1.6) & (y < 7.4) & (y > 3.4))
        t.tons(OSSO, 4 + (meio < .5), (meio < 1) & (y < 7) & (y > 3.8))


def bota(t, lado, cubo):
    t.tons(COURO, 2 + (t.ruido(3) > .5) + (lado == "up"))
    t.cor(COURO[0], (t.beira() == 0) | (t.y >= t.h - 2) & (lado not in ("up", "down")))
    if lado == "north":
        t.tons(FERRO, 4 - (t.y > 3), t.caixa(4, 2, t.w - 8, 3))


def pe(t, lado, cubo):
    """O pé descalço de afogado, com os dedos riscados."""
    pele(AFOGADO)(t, lado, cubo)
    if lado in ("north", "up"):
        t.cor(AFOGADO[0], (t.x % 5 == 4) & ((t.y > 2) if lado == "north" else (t.y > t.h - 5)))


def ferro(t, lado, cubo):
    """O braço de golem de ferro: claro, rachado e com um ramo subindo."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 2.4, 9)
    t.tons(GOLEM, 2 + (a > .4) + (a > .62) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 4:
        t.cor(GOLEM[5], (t.beira() == 1) & (t.y == 1))
        t.cor(GOLEM[0], t.beira() == 0)
    if lado in ("north", "west"):
        s = x if lado == "north" else z - 15.6
        t.cor(GOLEM[0], (abs(s + 14.6 + 1.2 * np.sin(y * 1.9)) < .3) & (y < 26) & (y > 15))
        ramo = 1.5 * np.sin(y * .7)
        t.tons(MUSGO, 0 + (y % 3 < 1), abs(s + 17.4 - ramo) < .3)
        t.tons(MUSGO, 1 + (y % 3 < 1.5), (abs(s + 17.4 - ramo) < 1.2) & (y % 3 < 1.6))


def dedos(t, lado, cubo):
    ferro(t, lado, cubo)
    if lado == "north":
        t.cor(GOLEM[0], (t.x % 5 == 4) & (t.y > 3))


def ombreira(t, lado, cubo):
    """A pele esticada por cima do ferro, com rebites: é aqui que o braço do golem foi preso."""
    pele(ZUMBI)(t, lado, cubo)
    if lado not in ("up", "down"):
        t.cor(CARNE_VIVA, t.y >= t.h - 2)
        t.tons(FERRO, 5 - (t.y % 2) * 2, (t.x % 4 < 2) & (t.y >= t.h - 4) & (t.y < t.h - 2))


def manga(t, lado, cubo):
    x, y, z = onde(t, lado, cubo)
    pele(DESERTO, (CAMISA, lambda x, y, z: y - 36.6 + _rasgo(x, y, z) * .6, None))(t, lado, cubo)


def cobre(t, lado, cubo):
    """Cobre com um começo de verdete."""
    a = t.ruido(2.5)
    t.tons(COBRE, 2 + (a > .5) + (lado == "up") - (lado == "down"))
    t.tons(VERDETE, 1 + (a > .85), a > .74)
    if min(t.w, t.h) >= 4:
        t.cor(COBRE[0], t.beira() == 0)


def grampo(t, lado, cubo): t.tons(FERRO, 5 + (t.x == 0) - (lado == "down") * 2)
def presa(t, lado, cubo): t.tons(OSSO, 4 + (t.y < 2))
def raio(t, lado, cubo): t.tons(RAIO, 2 + (t.grao() > .5), luz=True)


# ---------- o corpo ----------

def _faisca(pontos, grosso):
    """Um raio: barrinhas emendadas em zigue-zague, no plano da frente."""
    sai = []
    for k, ((x0, y0, z), (x1, y1, _)) in enumerate(zip(pontos, pontos[1:])):
        longo, g = math.hypot(x1 - x0, y1 - y0) + grosso * .6, grosso - (.06 if grosso > .5 else .045) * k
        sai.append(detalhe(c(raio, [(x0 + x1) / 2 - longo / 2, (y0 + y1) / 2 - g / 2, z - g / 2], [longo, g, g], [0, 0, -math.degrees(math.atan2(y1 - y0, x1 - x0))])))
    return sai


PEITO = (0, 35, 0)
CABO = {"left": (13, 39, 0), "right": (-13.5, 39, 0)}         # os ombros
COTOVELO = {"left": (15, 28, 0), "right": (-15.6, 27.5, 0)}


def corpo(estado="normal"):
    aceso = estado == "carregado"
    tronco = _tronco(aceso)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 19, 0), [c(bacia, [-8.5, 17.5, -4.4], [17, 6, 8.8])]),
        osso("torso", "body", (0, 22, 0), [
            c(tronco, [-8.75, 22.5, -5], [17.5, 8, 10]), c(tronco, [-12, 29.5, -6.5], [24, 13.5, 13]), silhueta(c(tronco, [-8, 40, 1], [16, 6, 7])),
            # os grampos da costura do peito
            *[detalhe(c(grampo, [1.2 - .42 * (y - 36) - 1.75, y - .4, -7], [3.5, .8, .8], [0, 0, 22])) for y in (32.2, 36, 39.8)],
            # os dois para-raios
            *[p for s in (1, -1) for p in (silhueta(par(s, cobre, [4.4, 45.5, 4], [1.2, 9, 1.2])), silhueta(par(s, cobre, [3.5, 54, 3.1], [3, 3, 3])), detalhe(par(s, cobre, [3.4, 45.8, 3], [3.2, 1.5, 3.2])))]], (5, 0, 0)),
        osso("arc", "torso", (0, 55.5, 4.6), _faisca([(-4, 55.5, 4.6), (-2.2, 57.6, 4.6), (-.4, 54.4, 4.6), (1.6, 57, 4.6), (4, 55.5, 4.6)], .7)),
        # os raios da descarga descansam encolhidos dentro do peito
        *[osso(f"bolt_{k}", "torso", PEITO, _faisca([(.6 * s, 35 + e, z), (2.2 * s, 35.9 + e, z), (3.4 * s, 34.6 + e, z), (5.2 * s, 35.6 + 2 * e, z)], .24), (0, g, 0)) for k, (s, e, z, g) in enumerate(((1, .3, .2, 0), (-1, -.3, -.2, 0), (1, -.5, -.6, 80), (-1, .5, .6, 70)))],
        osso("head", "torso", (0, 41, -4), [
            c(cranio(aceso), [-6, 42.5, -12.5], [12, 10.5, 11.5]), c(cabelo, [-6.6, 52, -13.1], [13.2, 2.6, 12.7]), c(pele(ZUMBI), [-5.4, 48.1, -13.5], [10.8, 1.6, 1.5]), detalhe(c(pele(ZUMBI), [-.9, 43.9, -13.4], [1.8, 2.6, 1.2])),
            *[detalhe(c(grampo, [x, 49 + .18 * x, -13.8], [.7, 2.4, .7])) for x in (-3.6, 3.4)],
            # os parafusos do pescoço
            *dois(cobre, [5.8, 43.4, -5.9], [2.8, 1.5, 1.5]), *[silhueta(p) for p in dois(cobre, [8.5, 42.6, -6.7], [1.8, 3.1, 3.1])]]),
        osso("jaw", "head", (0, 43, -5), [c(queixo, [-5.5, 38.8, -13.2], [11, 3.8, 10]), *[detalhe(par(s, presa, [2.6, 42.4, -13.5], [1.3, 1.9, 1])) for s in (1, -1)]]),
        # o braço do golem
        osso("arm_right", "torso", CABO["right"], [par(-1, ferro, [12.1, 27, -3.5], [7, 13, 7]), par(-1, ombreira, [11.6, 38, -4.2], [8.2, 4.6, 8.4])]),
        osso("forearm_right", "arm_right", COTOVELO["right"], [par(-1, ferro, [11.6, 12.5, -4], [8, 15.5, 8]), par(-1, dedos, [11.1, 8.5, -4.6], [9, 5, 9.2])]),
        # o braço que sai
        osso("arm_left", "torso", CABO["left"], [c(manga, [11.8, 27.5, -3], [6.2, 14, 6])]),
        osso("forearm_left", "arm_left", COTOVELO["left"], [
            c(pele(AFOGADO, (DESERTO, lambda x, y, z: y - 25.6, lambda x, y, z: x + z), aceso=aceso), [12.2, 14, -2.75], [5.5, 14.2, 5.5]), c(pe, [11.9, 10.5, -3.1], [6.1, 4, 6.2]), c(escuro(tom=2), [11.8, 15, -3.2], [6.3, 2, 6.4])]),
        osso("chain", "forearm_left", (18.4, 16, 0), [detalhe(c(escuro(tom=2), [18, 13.4, -.4], [.8, 2.6, .8])), detalhe(c(escuro(tom=3), [17.7, 10.4, -.7], [1.4, 3, 1.4]))]),
        osso("leg_left", "root", (4.8, 19, 0), [c(calca, [1.1, 9.5, -3.7], [7.3, 10.5, 7.4]), c(pele(ZUMBI), [1.6, 3, -3.2], [6.3, 7, 6.4])]),
        osso("foot_left", "leg_left", (4.8, 3.5, 0), [c(bota, [.9, 0, -5.8], [7.8, 3.8, 9.6])]),
        osso("leg_right", "root", (-4.8, 19, 0), [c(calca, [-8.4, 9.5, -3.7], [7.3, 10.5, 7.4]), c(canela, [-7.4, 3, -2.8], [5.6, 7, 5.6])]),
        osso("foot_right", "leg_right", (-4.8, 3.5, 0), [c(pe, [-8.2, 0, -5.2], [7, 3.4, 8.6])])]


# ---------- como se mexe ----------

MURRO, DESCARGA, BRACADA, DESPERTAR, MORTE = 1.7, 2.8, 3.4, 3.2, 2.6
O, UM = (0, 0, 0), (1, 1, 1)
OSSOS = {b["name"]: b for b in corpo()}
PASSO = 28


def _onde(nome, mexe):
    """Onde um osso foi parar, com os pais, na pose `mexe` ({osso: (giro, lugar)})."""
    b = OSSOS[nome]
    gira, anda = mexe.get(nome, (O, O))
    aqui = lugar(espelha(b["pivot"]), [a + g for a, g in zip(b.get("rotation", O), gira)], anda)
    return _onde(b["parent"], mexe) @ aqui if b.get("parent") else aqui


def _angulos(m):
    """Os três giros [x, y, z] de uma matriz: o contrário de `rotacao`."""
    return tuple(round(math.degrees(v), 2) + 0 for v in (-math.atan2(m[2][1], m[2][2]), math.asin(max(-1, min(1, m[2][0]))), math.atan2(m[1][0], m[0][0])))


def _poe(nome, mexe, giro, ponto, preso=None):
    """(giro, lugar) para o osso ficar virado em `giro` (graus ou matriz, no mundo) com o ponto `preso` dele (o pivô, se não vier) em `ponto`, estando os pais na pose `mexe`."""
    b, pai = OSSOS[nome], _onde(OSSOS[nome]["parent"], mexe)
    volta = tuple(zip(*pai.r))                               # a inversa de um giro é a transposta
    r = vezes(volta, giro if isinstance(giro[0], tuple) else rotacao(giro))
    de = Transf(volta)(tuple(a - t for a, t in zip(espelha(ponto), pai.t)))
    pivo = espelha(b["pivot"])
    braco = Transf(r)(tuple(a - p for a, p in zip(espelha(preso or b["pivot"]), pivo)))
    return tuple(a - g for a, g in zip(_angulos(r), b.get("rotation", O))), tuple(round(v, 2) + 0 for v in espelha(tuple(d - k - p for d, k, p in zip(de, braco, pivo))))


def _pisca(*vezes_, ate):
    """A faísca acende e apaga: (começo, fim) de cada clarão, do tamanho `quanto`."""
    passos = [(0, UM)]
    for t0, t1, quanto in vezes_:
        passos += [(t0 - .01, UM), (t0, (quanto,) * 3), (t1, (quanto * 1.1,) * 3), (t1 + .01, UM)]
    return retas(*passos, (ate, UM))


def _bracada():
    """Arranca o próprio braço esquerdo com a mão de ferro, bate com ele duas vezes no chão e encaixa de volta."""
    mao, pulso = (-15.6, 11, 0), (14.95, 14, 0)
    # o caminho do braço de ferro e o do esquerdo enquanto está no lugar: (tempo, giro do ombro, giro do cotovelo)
    ferro_ = ((0, O, O), (.45, (-60, -44, 0), (-38, 0, 0)), (.75, (-60, -44, 0), (-38, 0, 0)), (.95, (-70, -4, 0), (-26, 0, 0)), (1.25, (-168, 0, 0), (-12, 0, 0)), (1.4, (-172, 0, 0), (-14, 0, 0)), (1.56, (-34, 0, 0), (-4, 0, 0)), (1.7, (-38, 0, 0), (-6, 0, 0)),
              (2, (-164, 10, 0), (-14, 0, 0)), (2.14, (-168, 10, 0), (-14, 0, 0)), (2.3, (-34, 8, 0), (-4, 0, 0)), (2.45, (-38, 8, 0), (-6, 0, 0)), (2.75, (-60, -44, 0), (-38, 0, 0)), (2.95, (-60, -44, 0), (-38, 0, 0)), (3.2, (-6, 0, 0), O), (BRACADA, O, O))
    solto = ((0, O, O), (.45, (-52, -14, 0), (-46, 0, 0)), (.75, (-52, -14, 0), (-46, 0, 0)), (2.95, (-52, -14, 0), (-46, 0, 0)), (3.2, (-4, 0, 0), O), (BRACADA, O, O))

    def em(caminho, t, k):
        antes, depois = [p for p in caminho if p[0] <= t][-1], next((p for p in caminho if p[0] > t), caminho[-1])
        s = 0 if depois[0] == antes[0] else (t - antes[0]) / (depois[0] - antes[0])
        s = s * s * (3 - 2 * s)
        return tuple(a + (b - a) * s for a, b in zip(antes[k], depois[k]))
    # a clava: o braço arrancado sai do punho para a frente e um pouco para baixo
    clava = rotacao((97, 0, 0))
    horas = [round(.05 * k, 2) for k in range(int(BRACADA / .05) + 1)]
    dir_, coto, esq, ante, anda = [], [], [], [], []
    for t in horas:
        a, b = em(ferro_, t, 1), em(ferro_, t, 2)
        dir_.append((t, a))
        coto.append((t, b))
        em_pe, no_pulso = em(solto, t, 1), em(solto, t, 2)
        quanto = 0 if t <= .75 or t >= 2.95 else min(1, (t - .75) / .2, (2.95 - t) / .25)
        if quanto:
            mexe = {"arm_right": (a, O), "forearm_right": (b, O)}
            punho = _onde("forearm_right", mexe)
            giro, vai = _poe("arm_left", mexe, vezes(punho.r, clava), espelha(punho(espelha(mao))), pulso)
            giro = tuple(g - 360 * round((g - e) / 360) for g, e in zip(giro, esq[-1][1]))      # pelo caminho mais curto desde a chave de antes
            em_pe, vai, no_pulso = (tuple(p + (q - p) * quanto for p, q in zip(de, ate)) for de, ate in ((em_pe, giro), (O, vai), (no_pulso, O)))
        else:
            vai = O
        esq.append((t, em_pe))
        ante.append((t, no_pulso))
        anda.append((t, vai))
    puxa = [(t, (-3, 10 if k % 2 else 4, 0)) for k, t in enumerate((.5, .58, .66, .74))]
    return {
        "arm_right": {"rotation": retas(*dir_)}, "forearm_right": {"rotation": retas(*coto)}, "arm_left": {"rotation": retas(*esq), "position": retas(*anda)}, "forearm_left": {"rotation": retas(*ante)},
        "torso": {"rotation": chaves((0, O), (.45, (4, 6, 0)), *puxa, (.95, (-8, -12, 0)), (1.35, (-14, 0, 0)), (1.56, (30, 0, 0)), (1.72, (26, 0, 0)), (2.08, (-14, 4, 0)), (2.3, (30, 4, 0)), (2.46, (26, 4, 0)), (2.8, (4, 6, 0)), (2.95, (2, 8, 0)), (3.2, (-3, 0, 0)), (BRACADA, O))},
        "head": {"rotation": chaves((0, O), (.45, (14, -28, 0)), (.8, (10, -24, 6)), (1, (-4, 6, 0)), (1.35, (6, 0, 0)), (1.56, (-20, 0, 0)), (2.08, (6, 0, 0)), (2.3, (-20, 0, 0)), (2.75, (12, -28, 0)), (3, (12, -28, 6)), (3.25, (0, 0, -6)), (BRACADA, O))},
        "jaw": {"rotation": chaves((0, O), (.7, (4, 0, 0)), (.95, (20, 0, 0)), (1.35, (10, 0, 0)), (1.56, (26, 0, 0)), (2.08, (8, 0, 0)), (2.3, (26, 0, 0)), (2.7, O), (BRACADA, O))},
        "body": {"position": chaves((0, O), (1.35, O), (1.56, (0, -.6, -2)), (2.3, (0, -.6, -2)), (2.75, O), (BRACADA, O))},
        "chain": {"rotation": chaves((0, O), (.95, (40, 0, 30)), (1.35, (-60, 0, 0)), (1.6, (70, 0, 0)), (2.08, (-60, 0, 0)), (2.35, (70, 0, 0)), (2.9, (-10, 0, 0)), (BRACADA, O))}}


def _morte():
    """As costuras arrebentam: cai um braço, cai o outro, a cabeça rola para a frente e o corpo desaba sentado."""
    def tudo(t):
        """O tronco em cada tempo, e onde cada pedaço solto está."""
        return {0: {}, .5: {"torso": ((-6, 0, 3), O)}, .9: {"body": (O, (0, -5, 0)), "torso": ((8, 0, -4), O)}, 1.3: {"body": (O, (0, -15.5, 0)), "torso": ((20, 0, -3), O)}, 1.6: {"body": (O, (0, -17.4, 0)), "torso": ((34, 0, 0), O)}, 2: {"body": (O, (0, -17.4, 0)), "torso": ((38, 0, 2), O)}, MORTE: {"body": (O, (0, -17.4, 0)), "torso": ((38, 0, 2), O)}}[t]
    # (tempo, giro no mundo, onde fica o pivô)
    cai = {"arm_left": ((.9, (-30, 0, -20), (15, 25, -3)), (1.3, (-80, -10, -10), (18, 4.5, -4)), (1.6, (-90, -26, 0), (20, 3.4, -5)), (2, (-90, -30, 0), (20.5, 3.2, -5)), (MORTE, (-90, -30, 0), (20.5, 3.2, -5))),
           "arm_right": ((.9, (0, 0, 10), (-14.5, 33, 0)), (1.3, (-76, 20, 6), (-18, 13, 2)), (1.6, (-88, 30, 0), (-19.5, 4.8, 3)), (2, (-90, 34, 0), (-20, 4.7, 3)), (MORTE, (-90, 34, 0), (-20, 4.7, 3))),
           "head": ((.9, (26, 0, 10), (0, 36, -7)), (1.3, (80, 0, 20), (1, 19, -18)), (1.6, (200, 0, 40), (4, 16, -27)), (2, (350, 0, 74), (9, 10.2, -29)), (MORTE, (350, 0, 74), (9, 10.2, -29)))}
    sai = {}
    for nome, passos in cai.items():
        giros, lugares, antes = [(0, O), (.5, O)], [(0, O), (.5, O)], O
        for t, giro, ponto in passos:
            g, p = _poe(nome, tudo(t), giro, ponto)
            g = tuple(a - 360 * round((a - b) / 360) for a, b in zip(g, antes))
            antes = g
            giros.append((t, g))
            lugares.append((t, p))
        sai[nome] = {"rotation": retas(*giros), "position": retas(*lugares)}
    tempos = (0, .5, .9, 1.3, 1.6, 2, MORTE)
    return {**sai, "torso": {"rotation": retas(*[(t, tudo(t).get("torso", (O, O))[0]) for t in tempos])}, "body": {"position": retas(*[(t, tudo(t).get("body", (O, O))[1]) for t in tempos])},
            "jaw": {"rotation": chaves((0, O), (.5, (24, 0, 0)), (1.6, (10, 0, 0)), (MORTE, (10, 0, 0)))}, "forearm_right": {"rotation": chaves((0, O), (1.6, (-4, 0, 0)), (MORTE, (-4, 0, 0)))}, "forearm_left": {"rotation": chaves((0, O), (.6, (-20, 0, 0)), (1.6, O), (MORTE, O))},
            **{f"leg_{n}": {"rotation": chaves((0, O), (.5, O), (.9, (-24, 0, -6 * s)), (1.1, (-60, -10 * s, 0)), (1.3, (-82, -14 * s, 0)), (1.6, (-86, -18 * s, 0)), (MORTE, (-86, -18 * s, 0))), "position": retas((0, O), (.9, (0, 0, 0)), (1.1, (0, -6, 0)), (1.3, (0, -12.5, 0)), (1.6, (0, -15.2, 0)), (MORTE, (0, -15.2, 0)))} for n, s in LADOS},
            "chain": {"rotation": chaves((0, O), (1, (-30, 0, 0)), (1.6, O), (MORTE, O))}}


@lru_cache(maxsize=None)                                     # a prévia e os testes pedem os movimentos a cada pose: faz as contas uma vez só
def movimentos():
    treme = "math.floor(q.anim_time * 14)"
    parado = {                                               # respira aos trancos, com a cabeça dando um tique de tempos em tempos
        "torso": {"rotation": [onda(1.4, 70), 0, onda(1.2, 38)]},
        "head": {"rotation": ["q.target_x_rotation * 0.5 + math.sin(q.anim_time * 70 - 40) * 1.5", "math.clamp(q.target_y_rotation, -55, 55) * 0.7", f"{onda(2, 38, 60)} + (math.mod(q.anim_time, 3.7) > 3.45 ? 9 : 0)"]},
        "jaw": {"rotation": [onda(3, 70, 30, 4), 0, 0]}, "arm_right": {"rotation": [onda(2, 38, 90), 0, onda(1, 70)]}, "arm_left": {"rotation": [onda(-3, 38, 60), 0, onda(-1.5, 70, 0, -3)]}, "forearm_left": {"rotation": [onda(3, 55, 20, -8), 0, 0]},
        "chain": {"rotation": [onda(8, 55, -40), 0, onda(5, 47)]}, "arc": {"rotation": [f"{treme} * 97", 0, 0], "scale": [1, f"1 + math.sin({treme} * 131) * 0.5", 1]}}
    andar = {                                                # o andar de Frankenstein: braços esticados para a frente e pernas duras
        "body": {"position": [0, f"math.abs(math.sin(q.modified_distance_moved * {PASSO})) * 0.8 - 0.4", 0], "rotation": [0, 0, passo(4, 0, PASSO)]}, "torso": {"rotation": [3, passo(5, 0, PASSO), passo(2, 40, PASSO)]}, "head": {"rotation": [-4, 0, passo(-5, 0, PASSO)]},
        "arm_left": {"rotation": [f"-80 + {passo(5, 30, PASSO)}", 4, 0]}, "arm_right": {"rotation": [f"-66 + {passo(6, 200, PASSO)}", -4, 0]}, "forearm_left": {"rotation": [8, 0, 0]}, "forearm_right": {"rotation": [-8, 0, 0]}, "chain": {"rotation": [72, 0, passo(16, 0, PASSO)]},
        **{f"leg_{n}": {"rotation": [passo(19 * s, 0, PASSO), 0, 0], "position": [0, f"math.max(0, math.cos(q.modified_distance_moved * {PASSO}) * {s}) * 1.8", 0]} for n, s in LADOS}, **{f"foot_{n}": {"rotation": [passo(-19 * s, 0, PASSO), 0, 0]} for n, s in LADOS}}
    murro = {                                                # joga o braço de ferro lá atrás e solta tudo num murro só
        "torso": {"rotation": chaves((0, O), (.45, (-6, -34, 0)), (.62, (-7, -38, 0)), (.78, (16, 34, 0)), (.95, (14, 30, 0)), (1.3, (2, 6, 0)), (MURRO, O))}, "body": {"position": chaves((0, O), (.55, (0, -.6, 2)), (.78, (0, -.8, -4)), (1, (0, -.6, -4)), (1.4, (0, 0, -1)), (MURRO, O))},
        "arm_right": {"rotation": chaves((0, O), (.45, (56, 0, 24)), (.62, (62, 0, 26)), (.78, (-92, 6, 0)), (.95, (-86, 6, 0)), (1.3, (-20, 0, 0)), (MURRO, O))}, "forearm_right": {"rotation": chaves((0, O), (.45, (-74, 0, 0)), (.62, (-80, 0, 0)), (.78, (4, 0, 0)), (.95, O), (1.3, (-16, 0, 0)), (MURRO, O))},
        "arm_left": {"rotation": chaves((0, O), (.5, (-46, 0, -10)), (.78, (36, 0, -18)), (1, (30, 0, -14)), (MURRO, O))}, "forearm_left": {"rotation": chaves((0, O), (.5, (-30, 0, 0)), (.78, (-20, 0, 0)), (MURRO, O))},
        "head": {"rotation": chaves((0, O), (.5, (4, 28, 0)), (.78, (-8, -26, 0)), (1, (-6, -24, 0)), (MURRO, O))}, "jaw": {"rotation": chaves((0, O), (.55, (6, 0, 0)), (.78, (28, 0, 0)), (1.1, (20, 0, 0)), (1.5, O), (MURRO, O))},
        "leg_left": {"rotation": chaves((0, O), (.55, (6, 0, 0)), (.78, (-16, 0, 0)), (1, (-16, 0, 0)), (MURRO, O))}, "foot_left": {"rotation": chaves((0, O), (.55, (-6, 0, 0)), (.78, (16, 0, 0)), (1, (16, 0, 0)), (MURRO, O))},
        "leg_right": {"rotation": chaves((0, O), (.55, (-6, 0, 0)), (.78, (14, 0, 0)), (1, (14, 0, 0)), (MURRO, O))}, "foot_right": {"rotation": chaves((0, O), (.55, (6, 0, 0)), (.78, (-14, 0, 0)), (1, (-14, 0, 0)), (MURRO, O))}, "chain": {"rotation": chaves((0, O), (.5, (30, 0, 0)), (.8, (-50, 0, 0)), (1.1, (20, 0, 0)), (MURRO, O))}}

    def raios(*clarao, fim):
        """Cada raio pisca na sua hora e muda de rumo a cada clarão."""
        return {f"bolt_{k}": {"scale": _pisca(*[(t + .05 * k, t + .05 * k + dura, q) for t, dura, q in clarao], ate=fim),
                              "rotation": retas((0, O), *[p for i, (t, dura, _) in enumerate(clarao) for p in ((t + .05 * k - .02, O if not i else (0, 40 * i + 25 * k, 30 * (-1) ** i)), (t + .05 * k - .015, (0, 40 * (i + 1) + 25 * k, 30 * (-1) ** (i + 1))))], (fim - .02, (0, 40 * len(clarao) + 25 * k, 30 * (-1) ** len(clarao))), (fim, O))} for k in range(4)}
    descarga = {                                             # se encolhe juntando a carga, e abre os braços: os raios saem do peito para todo lado
        "torso": {"rotation": chaves((0, O), (.5, (22, 0, 0)), (.85, (26, 0, 0)), (1.05, (-20, 0, 0)), *[(1.2 + .12 * k, (-18, 0, 2.5 * (-1) ** k)) for k in range(7)], (2.2, (-10, 0, 0)), (2.5, (3, 0, 0)), (DESCARGA, O))}, "body": {"position": chaves((0, O), (.85, (0, -1, 0)), (1.05, O), (DESCARGA, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.5, (-48, -20 * s, 14 * s)), (.85, (-54, -24 * s, 16 * s)), (1.05, (-20, 0, -86 * s)), (1.9, (-16, 0, -78 * s)), (2.4, (0, 0, -12 * s)), (DESCARGA, O))} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": chaves((0, O), (.5, (-60, 0, 0)), (.85, (-70, 0, 0)), (1.05, (-16, 0, 0)), (1.9, (-24, 0, 0)), (DESCARGA, O))} for n, _ in LADOS},
        "head": {"rotation": chaves((0, O), (.5, (18, 0, 0)), (.85, (22, 0, 0)), (1.05, (-30, 0, 0)), *[(1.2 + .12 * k, (-28, 0, 5 * (-1) ** k)) for k in range(7)], (2.3, (10, 0, 0)), (DESCARGA, O))}, "jaw": {"rotation": chaves((0, O), (.85, O), (1.05, (34, 0, 0)), (1.95, (30, 0, 0)), (2.4, (4, 0, 0)), (DESCARGA, O))},
        "arc": {"scale": retas((0, UM), (.5, (1, 1.8, 1.8)), (1.9, (1, 2.6, 2.2)), (2.4, UM), (DESCARGA, UM))}, **raios((1.05, .16, 5.2), (1.3, .14, 4.6), (1.52, .18, 5.6), (1.78, .12, 4), fim=DESCARGA),
        "chain": {"rotation": chaves((0, O), (.85, (30, 0, 0)), (1.05, (0, 0, 70)), (1.9, (0, 0, 60)), (2.4, (0, 0, -10)), (DESCARGA, O))}}
    despertar = {                                            # apaga em pé, de cabeça caída; leva o raio, estica inteiro, e acorda berrando
        "torso": {"rotation": chaves((0, O), (.5, (20, 0, 4)), (1.1, (22, 0, 4)), (1.2, (-14, 0, 0)), *[(1.3 + .09 * k, (-14, 3 * (-1) ** k, 2 * (-1) ** k)) for k in range(7)], (2.05, (8, 0, 0)), (2.3, (-10, 0, 0)), (2.7, (-8, 0, 0)), (DESPERTAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (34, 0, 14)), (1.1, (38, 0, 16)), (1.2, (-26, 0, 0)), (1.9, (-24, 0, 0)), (2.05, (14, 0, 0)), (2.3, (-22, 0, 0)), (2.7, (-20, 0, 8)), (DESPERTAR, O))}, "jaw": {"rotation": chaves((0, O), (.6, (14, 0, 0)), (1.15, (14, 0, 0)), (1.22, (2, 0, 0)), (2.05, (4, 0, 0)), (2.3, (36, 0, 0)), (2.7, (32, 0, 0)), (3, O), (DESPERTAR, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.5, (-16, 0, 6 * s)), (1.1, (-18, 0, 6 * s)), (1.2, (-10, 0, -50 * s)), (1.9, (-12, 0, -46 * s)), (2.05, (-50, 0, 0)), (2.3, (-120, 0, -34 * s)), (2.7, (-112, 0, -30 * s)), (3, (-10, 0, 0)), (DESPERTAR, O))} for n, s in LADOS},
        **{f"forearm_{n}": {"rotation": chaves((0, O), (1.1, O), (1.2, (-10, 0, 0)), (2.05, (-60, 0, 0)), (2.3, (-24, 0, 0)), (2.7, (-24, 0, 0)), (DESPERTAR, O))} for n, _ in LADOS}, "body": {"position": chaves((0, O), (.5, (0, -.8, 0)), (1.1, (0, -.8, 0)), (1.2, (0, .4, 0)), (1.95, O), (DESPERTAR, O))},
        "arc": {"scale": retas((0, (.05, .05, .05)), (1.15, (.05, .05, .05)), (1.18, (1, 4, 4)), (1.9, (1, 3, 3)), (2.1, UM), (DESPERTAR, UM))}, **raios((1.17, .16, 5.4), (1.45, .12, 4), (1.7, .14, 4.8), fim=DESPERTAR),
        "chain": {"rotation": chaves((0, O), (1.1, (18, 0, 0)), (1.25, (0, 0, 40)), (2.3, (90, 0, 0)), (2.8, (60, 0, 0)), (DESPERTAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "murro": gesto(MURRO, murro), "bracada": gesto(BRACADA, _bracada()), "descarga": gesto(DESCARGA, descarga), "despertar": gesto(DESPERTAR, despertar), "morte": gesto(MORTE, _morte(), loop="hold_on_last_frame")}


MOB = Mob(
    nome="zumbi_costurado", titulo={"pt_BR": "Zumbi Costurado", "en_US": "Stitched Zombie"}, corpo=corpo, movimentos=movimentos, estados=("normal", "carregado"), no_estado={"descarga": "carregado", "despertar": "carregado"}, esconde={"normal": ("arc",)},
    faz="O Frankenstein dos zumbis: um grandão feito de pedaços de outros mobs, com um braço de golem de ferro. O raio acorda ele, e ele devolve a descarga. Se precisar, arranca o próprio braço para bater.",
    acoes={"murro": (MURRO, "minecraft:iron_ingot"), "bracada": (BRACADA, "minecraft:rotten_flesh"), "descarga": (DESCARGA, "minecraft:copper_ingot"), "despertar": (DESPERTAR, "minecraft:lightning_rod"), "morte": (MORTE, "minecraft:shears")},
    melhor={"murro": .47, "bracada": .47, "descarga": .57, "despertar": .74, "morte": .98}, ovo=("#50803F", "#BC6242"), caixa=(1.5, 3.4), limites=(7, 5.5, 2.2), vida=120, longe=32)
