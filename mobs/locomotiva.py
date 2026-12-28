"""Locomotiva (Steam Locomotive): uma maria-fumaça de bitola estreita, pequena e simpática como trem de brinquedo. Puxa o Vagão de Passageiros.

O padrão do trem, igual no vagão: a frente é o -z, o corpo tem 20 de largura em cima de um chassi preto que acaba no y = 8, e as rodas são discos de 2 de
grossura com o meio no x = 5,5, para caírem em cima dos trilhos do jogo. As rodas giram no `parado`, com a distância andada: ele toca sempre inteiro, e no
`andar` o jogo multiplicaria o ângulo pela velocidade. A biela é filha da roda do meio e gira o mesmo tanto para o outro lado: fica deitada e presa no pino."""
import math

import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, prisma, retas, sempre, silhueta
from .pose import rotacao
from .tinta import CARVAO, FERRO, FOGO, nada, onde

# as tabelas do trem: as mesmas do vagão
VERDE = [(22, 48, 40), (30, 66, 54), (40, 86, 68), (54, 108, 84), (74, 130, 100)]
CREME = [(150, 132, 96), (190, 170, 124), (222, 204, 156), (240, 228, 190)]
PRETO = [(18, 18, 22), (30, 31, 37), (44, 46, 54), (62, 65, 74), (84, 88, 98)]
VERMELHO = [(96, 22, 20), (136, 32, 26), (176, 46, 34), (206, 70, 48)]
LATAO = [(112, 78, 28), (158, 116, 40), (204, 160, 60), (236, 204, 104), (250, 232, 160)]
MADEIRA = [(72, 46, 28), (102, 68, 40), (134, 94, 56), (164, 122, 78)]
FAROL = [(232, 150, 40), (252, 200, 84), (255, 232, 150), (255, 250, 220)]
VAPOR = [(188, 196, 206), (222, 228, 234), (246, 248, 250)]
VIDRO = [(26, 42, 56), (118, 166, 184)]
SETE = ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  ")

EIXO, RAIO = 17, 7.2                                         # a altura do meio da caldeira e o raio dela
Z_GUIA, Z_MEIO, Z_TRAS = -12.6, .6, 11.8                     # onde fica cada eixo
MANIVELA = 2.5                                               # do meio da roda até o pino da biela


def lugar(t, lado, cubo):
    """O `onde` com o giro do cubo: o desenho continua de uma caixa girada para a outra, nos discos das rodas e na caldeira."""
    x, y, z = onde(t, lado, cubo)
    if "rotation" not in cubo:
        return x, y, z
    r, (px, py, pz) = rotacao(cubo["rotation"]), cubo["pivot"]
    v = (px - x, y - py, z - pz)
    gx, gy, gz = (sum(r[i][j] * v[j] for j in range(3)) for i in range(3))
    return px - gx, py + gy, pz + gz


def _numero(t, x, y, cor):
    for j, linha in enumerate(SETE):
        for i, ponto in enumerate(linha):
            if ponto == "#":
                t.cor(cor, t.caixa(x + i, y + j, 1, 1))


# ---------- a pintura ----------

def ferro(tom=2, contorno=True):
    """Ferro pintado de preto: liso, com a luz na beira de cima."""
    def pinta(t, lado, cubo):
        a = t.ruido(5)
        t.tons(PRETO, tom + (a > .64) - (a < .28) + (lado == "up") - (lado == "down"))
        if contorno and min(t.w, t.h) >= 4:
            if lado not in ("up", "down") and t.h >= 6:
                t.cor(PRETO[min(4, tom + 2)], t.y == 1)
            t.cor(PRETO[0], t.beira() == 0)
    return pinta


def painel(friso=True, tom=2):
    """A chapa verde da cabine, com o friso creme das locomotivas antigas."""
    def pinta(t, lado, cubo):
        a = t.ruido(6)
        t.tons(VERDE, tom + (a > .62) - (a < .26) + (lado == "up") - (lado == "down"))
        if min(t.w, t.h) >= 4:
            t.cor(VERDE[0], t.beira() == 0)
        if friso and min(t.w, t.h) >= 12 and lado not in ("up", "down"):
            t.tons(CREME, 2 - (t.y > t.h * .6), t.beira() == 2)
    return pinta


def lateral(t, lado, cubo):
    """O lado da cabine, com o número dela."""
    painel()(t, lado, cubo)
    _numero(t, t.w // 2 - 2, t.h // 2 - 3, CREME[3])


def latao(t, lado, cubo):
    """Latão polido: o brilho em pé de um lado e a sombra do outro."""
    a = t.ruido(3)
    if lado in ("up", "down"):
        t.tons(LATAO, (3 if lado == "up" else 1) + (a > .6))
    else:
        k = (t.x + .5) / t.w
        t.tons(LATAO, 2 + ((k > .14) & (k < .4)) - (k > .7) + (a > .74))
        if t.h >= 5:
            t.cor(LATAO[4], (t.y == 1) & (a > .3))
    if min(t.w, t.h) >= 4:
        t.cor(LATAO[0], t.beira() == 0)


def vermelho(t, lado, cubo):
    """A travessa do para-choque."""
    a = t.ruido(5)
    t.tons(VERMELHO, 2 + (a > .66) - (a < .25) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 4:
        t.cor(VERMELHO[3], (t.y == 1) & (lado not in ("up", "down")))
        t.cor(VERMELHO[0], t.beira() == 0)


def caldeira(t, lado, cubo):
    """O tubo preto: cada lado do octógono com o tom da altura dele, as cintas de latão, e a caixa de fumaça fosca na frente."""
    _, y, z = lugar(t, lado, cubo)
    alto, a = y - EIXO, t.ruido(5)
    i = 2 + (alto > 2.5) + (alto > 6.5) - (alto < -2.5) + (a > .7) * (alto > -2.5)
    fumaca = z < -8.9
    t.tons(PRETO, i - fumaca)
    t.cor(PRETO[4], (abs(alto - 4.6) < .3) & ~fumaca)       # o reflexo comprido no ombro
    t.cor(PRETO[3], fumaca & (abs(z + 15) < .3) & (t.x % 3 == 1))
    for cinta in (-8.6, -3.1, 3.3):
        t.tons(LATAO, 1 + (alto > -2.5) + (alto > 2.5) + (alto > 6.5), abs(z - cinta) < .3)


def porta_da_fumaca(t, lado, cubo):
    """A frente redonda: o aro rebitado e a porta abaulada, com as dobradiças."""
    x, y, _ = lugar(t, lado, cubo)
    y = y - EIXO
    r, a = np.hypot(x, y), t.ruido(4)
    t.tons(PRETO, 1 + (a > .6))
    t.cor(PRETO[3], (r > 6.3) & (r < 6.9) & (((np.degrees(np.arctan2(y, x)) + 11) % 30) < 8))
    t.tons(PRETO, 2 + (y > 1.5) + (a > .7) - (y < -3), r < 5.6)
    t.cor(PRETO[4], (r >= 4.9) & (r < 5.6) & (y > -1))
    t.cor(PRETO[0], (r >= 5.6) & (r < 6.1) | (r >= 4.9) & (r < 5.6) & (y <= -1))
    t.cor(PRETO[4], (abs(abs(y + .4) - 3.2) < .3) & (x > -5) & (x < -1) & (r < 4.9))


def placa(t, lado, cubo):
    """O número da locomotiva, em creme no fundo vermelho, com a moldura de latão."""
    t.tons(VERMELHO, 1 + (t.y < t.h / 2))
    _numero(t, t.w // 2 - 2, t.h // 2 - 3, CREME[3])
    t.tons(LATAO, 3 - (t.y > t.h / 2), t.beira() == 0)


def lente(t, lado, cubo):
    """O farol: a caixa de latão e o vidro aceso."""
    latao(t, lado, cubo)
    r = np.hypot(t.x - (t.w - 1) / 2, t.y - (t.h - 1) / 2)
    t.cor(LATAO[0], r < 3.9)
    t.tons(FAROL, 1 + (r < 2.4) + (r < 1.2), r < 3.2, luz=True)


def roda(raio, raios):
    """A face de fora da roda: o aro preto, e os raios vermelhos com o escuro do chassi entre eles. Sem raios, o disco cheio da rodinha da frente."""
    def pinta(t, lado, cubo):
        (_, oy, oz), (_, h, d) = cubo["origin"], cubo["size"]
        _, y, z = lugar(t, lado, cubo)
        y, z = y - oy - h / 2, z - oz - d / 2
        r = np.hypot(y, z)
        t.cor(PRETO[0], r >= 0)
        if raios:
            fatia = 2 * np.pi / raios
            fora = np.abs(np.sin((np.arctan2(y, z) + fatia / 2) % fatia - fatia / 2)) * r
            t.tons(VERMELHO, 2 - (fora > .32), fora < .68)
        else:
            t.tons(VERMELHO, 1 + (r < raio - 1.7), r >= 0)
        t.tons(VERMELHO, 1, (r >= raio - 1.9) & (r < raio - 1.2))
        t.tons(PRETO, 4 - 2 * (r > raio - .6), r >= raio - 1.2)
        t.tons(VERMELHO, 3 - (r > .9), r < 1.5)
        t.cor(LATAO[3], r < .55)
    return pinta


def banda(t, lado, cubo):
    """Onde a roda pisa no trilho: o aço gasto no meio."""
    t.tons(PRETO, 2 + 2 * (t.beira() > 0))


def biela(t, lado, cubo):
    """A barra de aço que junta as duas rodas, com um pino de latão em cada ponta."""
    t.tons(FERRO, 5 - (t.y >= t.h / 2) + (t.y == 1))
    t.cor(FERRO[1], t.beira() == 0)
    if lado in ("east", "west"):
        for x in (2, t.w - 4):
            t.tons(LATAO, 3 - (t.y > 1), t.caixa(x, 1, 2, t.h - 2))


def guia(t, lado, cubo):
    """A régua de aço por onde o pistão corre, clara em cima."""
    t.tons(FERRO, 4 - (t.y > 0) + (lado == "up"))


def cilindro(t, lado, cubo):
    """O cilindro do vapor: a tampa redonda de latão na frente e atrás, e de lado a luz deitada de um tubo, como na caldeira."""
    ferro(2)(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    if lado in ("north", "south"):
        r = np.hypot(abs(x) - 7.6, y - 5.2)
        t.tons(LATAO, 2 + (y > 5.2), (r < 2.3) & (r >= 1.3))
        t.cor(LATAO[4], r < .6)
    elif lado in ("east", "west"):
        t.tons(PRETO, 2 + (y > 5.8) + (abs(y - 6.5) < .3) - (y < 4.2), t.beira() > 0)


def grade(t, lado, cubo):
    """O limpa-trilhos: barras em pé entre duas travessas vermelhas."""
    t.tons(PRETO, 3 * (t.x % 4 == 1) + 2 * (t.x % 4 == 2))
    t.tons(VERMELHO, 2 - (t.y == 1) + (t.y == 0), t.y < 2)
    t.tons(VERMELHO, 1 - (t.y == t.h - 1), t.y >= t.h - 2)


def saia(t, lado, cubo):
    """A beira do estribo: verde, com o friso creme correndo o trem inteiro."""
    if lado in ("up", "down"):
        ferro(1, False)(t, lado, cubo)
        return
    t.tons(VERDE, 2 + (t.y == 1))
    t.cor(CREME[2], t.y == t.h - 2)
    t.cor(VERDE[0], (t.y == 0) | (t.y == t.h - 1))


def frente_da_cabine(t, lado, cubo):
    """A parede da frente: duas janelas estreitas, uma de cada lado da caldeira."""
    painel(False)(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    dx, dy = abs(abs(x) - 7.75), abs(y - 21.25)
    t.tons(CREME, 2 - (y < 20), (dx < 1.75) & (dy < 2.75))
    t.tons(VIDRO, (abs(abs(x) + y - 30.5) < .2) & (y > 22) & (y < 23), (dx < 1.25) & (dy < 2.25))       # vidro escuro, com um reflexo curto no canto


def costado(t, lado, cubo):
    """O fundo da caldeira, dentro da cabine: a boca da fornalha, os relógios de pressão e o cano de latão."""
    x, y, _ = onde(t, lado, cubo)
    a, r = t.ruido(5), np.hypot(x, y - EIXO)
    t.tons(VERDE, 1 + (a > .6))
    t.tons(PRETO, 2 + (a > .6) - (y < 12), r < 8.6)
    t.cor(PRETO[0], (r >= 8.6) & (r < 9.1))
    t.cor((12, 8, 8), (abs(x) < 2.75) & (y > 12.9) & (y < 18.1))
    t.tons(LATAO, 2 + (y > 21.9), (abs(y - 21.9) < .3) & (abs(x) < 6))
    for cx in (-4.5, 4.5):
        d = np.hypot(x - cx, y - 21.9)
        t.cor(LATAO[1], d < 1.7)
        t.cor(CREME[3], d < 1.15)
        t.cor(PRETO[0], (d < 1.15) & (abs(x - cx + (y - 21.9) * (1 if cx > 0 else -1)) < .3) & (y > 21.7))


def porta_da_fornalha(t, lado, cubo):
    """A portinha de ferro, com o fogo aparecendo pelas frestas."""
    ferro(3)(t, lado, cubo)
    if lado == "south":
        t.tons(FOGO, 3 + (t.x % 4 < 2), (t.y % 3 == 0) & (t.y > 1) & (t.y < t.h - 2) & (t.x > 1) & (t.x < t.w - 4), luz=True)
        t.tons(LATAO, 3 - (t.y > t.h / 2), t.caixa(t.w - 3, t.h // 2 - 2, 2, 4))


def chama(t, lado, cubo):
    """O fogo da fornalha: branco embaixo e vermelho na ponta das línguas."""
    t.cor((12, 8, 8), t.beira() >= 0)
    alto = t.ruido(2.4, 99)[0] * .5 + .5 + .14 * np.sin(np.arange(t.w) * 1.7)
    v = (t.h - 1 - t.y) / (t.h * alto[None, :])
    t.tons(FOGO, 5 - (v * 5.4 + .5 * t.grao()).astype(int), v < 1, luz=True)


def telhado(t, lado, cubo):
    """Tábuas ao comprido, com a beira escura."""
    a = t.ruido(2, 9) if lado in ("up", "down") else t.ruido(6, 2)
    t.tons(MADEIRA, 1 + (a > .35) + (a > .7) - (lado == "down"))
    if lado in ("up", "down"):
        t.cor(MADEIRA[0], t.x % 4 == 0)
    t.cor(MADEIRA[0], t.beira() == 0)


def assoalho(t, lado, cubo):
    """O chão da cabine, de tábuas, em cima do chassi."""
    a = t.ruido(2, 9)
    t.tons(MADEIRA, 1 + (a > .5))
    t.cor(MADEIRA[0], t.x % 4 == 0)


def banco(t, lado, cubo):
    """A caixa que cobre a roda de trás dentro da cabine: serve de banco."""
    a = t.ruido(6, 2)
    t.tons(MADEIRA, 1 + (a > .4) + (lado == "up"))
    t.cor(MADEIRA[0], (t.beira() == 0) | (lado == "up") & (t.y % 7 == 0))


def carvao(t, lado, cubo):
    """Pedras de carvão, com um brilho numa ou noutra."""
    a, b = t.ruido(2.2), t.ruido(1.6)
    t.tons(CARVAO, 1 + (a > .4) + (a > .68) - (abs(b - .5) < .07) + (lado == "up") * (a > .55))
    t.cor(CARVAO[4], (b > .84) & (a > .45))


def caixa_do_carvao(t, lado, cubo):
    """A caçamba atrás da cabine: verde com friso por fora, e o carvão por cima."""
    if lado != "up":
        painel()(t, lado, cubo)
        return
    carvao(t, lado, cubo)
    t.tons(VERDE, 3 - (t.beira() == 0), t.beira() < 2)


def boca(t, lado, cubo):
    """A boca da chaminé, preta de fuligem."""
    ferro(2)(t, lado, cubo)
    t.cor((8, 8, 10), t.beira() >= 3)
    t.cor(PRETO[1], t.beira() == 2)


def coroa(t, lado, cubo):
    """Um degrau da boca da chaminé, que abre para cima: preto, com a beira de cima mais clara."""
    ferro(2, False)(t, lado, cubo)
    if lado not in ("up", "down"):
        t.cor(PRETO[4], t.y == 0)
        t.cor(PRETO[0], (t.y == t.h - 1) | (t.x == 0) | (t.x == t.w - 1))


def vapor(t, lado, cubo):
    """Um tufo branco, de borda dura."""
    a = t.ruido(2.4)
    t.tons(VAPOR, 1 + (a > .5) - (a < .26) + (lado == "up") - (lado == "down"))


def faisca(t, lado, cubo):
    t.tons(FOGO, 4 + (t.x + t.y) % 2, luz=True)


def cabo(t, lado, cubo):
    t.tons(MADEIRA, 2 + (t.ruido(2) > .5) + (lado == "up"))


def lamina(t, lado, cubo):
    t.tons(FERRO, 3 + (t.y < 2) + (t.ruido(2) > .6))
    t.cor(FERRO[0], t.beira() == 0)


# ---------- o corpo ----------

def _disco(s, z, raio, raios):
    """Uma roda no trilho do lado `s`: oito lados em volta do x, pisando no y = 0."""
    largo = 2 * raio * math.tan(math.pi / 8)
    return [par(s, banda, [4.5 + .06 * k, 0, z - largo / 2], [2 - .12 * k, 2 * raio, largo], [45 * k, 0, 0] if k else None, [5.5, raio, z], west=roda(raio, raios), east=ferro(1, False) if not k else nada, north=nada, south=nada) for k in range(4)]


def _eixo(nome, z, raio, raios):
    return osso(nome, "root", (0, raio, z), [cb for s in (1, -1) for cb in _disco(s, z, raio, raios)])


def _jato(nome, s):
    """O jato do cilindro do lado `s`: fino na saída e largo na ponta. Fica guardado dentro do cilindro."""
    return osso(nome, "body", (6.4 * s, 5.2, -7.1), [par(s, vapor, [6.4, 4.4, -7.9], [3.2, 1.6, 1.6], east=nada), par(s, vapor, [8, 3.9, -8.4], [1.8, 2.6, 2.6], east=nada)])


def _biela(nome, s, y, z):
    """A biela do lado `s`, com o pino da roda do meio em (y, z). O pino do outro lado fica um quarto de volta na frente, como nas de verdade."""
    return osso(nome, "axle_mid", (6.9 * s, y, z), [detalhe(par(s, biela, [6.56, y - .8, z - 1.3], [.75, 1.6, Z_TRAS - Z_MEIO + 2.6], east=nada))])


PINOS = {"rod_left": (1, 5 - MANIVELA, Z_MEIO), "rod_right": (-1, 5, Z_MEIO - MANIVELA)}
FAISCAS = ((.9, 3.5, 1.5), (2.9, 4.6, 1.2), (4.6, 3.6, 1))      # atrás de onde a roda pisa: (z, y guardado dentro do chassi, tamanho)


def corpo(estado=None):
    preto, verde = ferro(), painel()
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 8, 0), [
            c(ferro(1), [-4.4, 1.6, -16], [8.8, 6.4, 35.5], up=assoalho), c(saia, [-9, 8, -17.5], [18, 2.5, 21.45]),                       # o chassi entre as rodas e o estribo
            c(vermelho, [-10, 4.4, -17.5], [20, 3.6, 2]), c(vermelho, [-10, 4.4, 18.5], [20, 3.6, 1.5]),
            silhueta(c(preto, [-1, 5.2, 20], [2, 1.6, 1.5])), c(ferro(3), [-2.5, 4.8, 21.4], [5, 2.4, .6]), detalhe(c(ferro(3), [-.5, 6.8, 20.3], [1, 1.2, .8])),   # o engate de trás
            *dois(cilindro, [4.4, 2.6, -9], [5.6, 5.2, 3.8]), *[detalhe(g) for g in dois(guia, [7.6, 4.6, -5.2], [.7, .8, 4.6])],       # os cilindros, com folga das rodas para o corpo balançar, e a guia do pistão até a primeira roda
            *dois(grade, [0, .8, -22.2], [10.4, 6.2, .8], [-30, -15, 0], [0, .8, -22], east=nada), c(grade, [-1.2, .8, -22.6], [2.4, 6.2, 1.2], [-30, 0, 0], [0, .8, -22]),      # o limpa-trilhos: duas asas e o montante da proa
            *prisma(caldeira, (0, EIXO, -5.75), RAIO, 20.5, eixo="z", lados=8, tampa=porta_da_fumaca),
            detalhe(c(placa, [-2.5, 14.6, -16.25], [5, 5, .3])),
            c(latao, [-2.3, 23.8, -17.2], [4.6, 4.4, 3.2], north=lente),                                                         # o farol, na beira da caixa de fumaça
            c(latao, [-3.2, 23.2, -2.6], [6.4, 4.2, 4.8]), c(latao, [-2.2, 27.4, -1.9], [4.4, 1.3, 3.4]), detalhe(c(latao, [-.8, 28.7, -1], [1.6, .8, 1.6])),                                   # o domo
            silhueta(c(latao, [3.6, 22.4, 2.5], [1.2, 6.2, 1.2])), silhueta(c(latao, [3.3, 28.6, 2.2], [1.8, 1.4, 1.8])),          # o apito, atrás do domo e mais alto que o teto
            *[silhueta(c(ferro(3, False), [-.4, 24, z], [.8, 4.9, .8])) for z in (-9.3, -3.5)], silhueta(c(ferro(3, False), [-.4, 28.9, -9.3], [.8, .8, 6.6]))]),   # o berço do sino: um poste na frente, outro atrás e a travessa
        osso("cab", "body", (0, 8, 10), [
            c(verde, [-10, 8, 3.95], [20, 18, 1.05], north=frente_da_cabine, south=costado),                                       # mais de 1 de grossura: de longe, chapa fina perde as beiras
            *dois(painel(False, 1), [9, 8, 5], [1, 9.5, 10.5], west=lateral), *[silhueta(p) for p in dois(painel(False), [9, 17.5, 14.5], [1, 6.5, 1])], *dois(painel(False), [9, 24, 5], [1, 2, 10.5]),
            c(telhado, [-11, 26, 3.8], [22, 1.4, 13]), c(telhado, [-7.5, 27.4, 4.6], [15, 1.1, 11.4]),
            *dois(banco, [4.4, 8, 5], [4.6, 3.3, 10.5], down=ferro(1, False)),                                                   # altos o bastante para a roda não furar o tampo quando o corpo senta
            c(caixa_do_carvao, [-10, 8, 15.5], [20, 7.5, 4.5]), c(carvao, [-8, 15.5, 16.2], [16, 1.6, 3.2]), c(carvao, [-6.5, 17.1, 16.6], [10, 1.4, 2.4]),
            detalhe(c(cabo, [5, 19, 17.4], [.8, 5.2, .8], [-16, 0, 12], [5.4, 16, 17.8])), detalhe(c(cabo, [4.4, 24.2, 17.2], [2, .9, 1.2], [-16, 0, 12], [5.4, 16, 17.8])),
            detalhe(c(lamina, [3.8, 16.6, 17.5], [3.2, 2.6, .5], [-16, 0, 12], [5.4, 16, 17.8]))],
            seat=(0, 8.2, 13)),
        osso("fire", "cab", (0, 13.2, 5), [c(chama, [-2.4, 13.2, 5.02], [4.8, 4.1, .06], north=nada)]),
        osso("fire_door", "cab", (-2.7, 15.5, 5.1), [c(porta_da_fornalha, [-2.7, 13, 5.1], [5.4, 5, .5])]),
        osso("chimney", "body", (0, 24, -12.5), [
            c(preto, [-1.6, 23.8, -14.1], [3.2, 5.2, 3.2], down=nada), detalhe(c(latao, [-2.2, 23.9, -14.7], [4.4, 1, 4.4], down=nada)),
            *[c(coroa, [-lado / 2, y, -12.5 - lado / 2], [lado, alto, lado], **({"up": boca} if lado > 6 else {})) for lado, y, alto in ((4.4, 28.7, 1.05), (5.6, 29.75, 1.05), (6.8, 30.8, 1.2))]],
            fumaca=(0, 32.5, -12.5)),
        # os tufos ficam guardados dentro da chaminé, da caldeira e do chassi, e só saem na hora
        osso("puff", "chimney", (0, 27.9, -12.5), [c(vapor, [-1.4, 26.5, -13.9], [2.8, 2.8, 2.8])]),
        osso("chuff", "chimney", (0, 26.2, -12.5), [c(vapor, [-1.3, 24.5, -13.8], [2.2, 2.2, 2.2]), c(vapor, [-.6, 26.2, -13.1], [1.9, 1.9, 1.9])]),
        osso("bell", "body", (0, 29.3, -6), [                # pendurado na travessa, em três degraus e com o badalo: balança de um lado para o outro
            c(latao, [-.8, 27.9, -6.8], [1.6, 1, 1.6]), c(latao, [-1.6, 26.1, -7.6], [3.2, 1.8, 3.2]), c(latao, [-2.4, 25, -8.4], [4.8, 1.1, 4.8], down=boca), c(ferro(1, False), [-.5, 24.4, -6.5], [1, .6, 1])]),
        osso("steam", "body", (4.2, 17, 3.1), [c(vapor, [3.4, 15.5, 2.3], [1.6, 3, 1.6])]),
        _jato("jet_left", 1), _jato("jet_right", -1),
        # só as da roda de trás têm a face das costas: elas tapam as outras para quem vem atrás do trem
        osso("sparks", "root", (0, 3.5, 6), [par(s, faisca, [3.7, y, z0 + z], [.6, lado, lado], east=nada, north=nada, up=nada, down=nada, **atras) for s in (1, -1) for z0, atras in ((Z_MEIO, {"south": nada}), (Z_TRAS, {})) for z, y, lado in FAISCAS]),
        _eixo("axle_front", Z_GUIA, 3, 0), _eixo("axle_mid", Z_MEIO, 5, 6),
        *[_biela(nome, *pino) for nome, pino in PINOS.items()],
        _eixo("axle_rear", Z_TRAS, 5, 6)]


# ---------- como se mexe ----------

APITAR, ALIMENTAR, ARRANCAR, FREAR = 2.4, 2.8, 2.6, 2.0
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
SAI = 1.9                                                    # quanto as faíscas abrem para os lados: do chassi até a frente da roda


def _rola(diametro, vezes=1):
    """Os graus que a roda gira com a distância andada: uma volta a cada 3,14159 x diâmetro."""
    return f"q.modified_distance_moved * {vezes * 16 / (3.14159 * diametro) * 360:.2f}"


def tosse(dura, *tufos):
    """A chaminé tosse: cada tufo (hora, tamanho, quanto dura) sobe pequeno por dentro do cano, abre em cima da boca e some no ar. Volta para dentro já sumido."""
    passos = [(0, 0, 1)]
    for t, tam, alto in tufos:
        passos += [(t, 0, 1), (t + .1, 6.5, 1.1), (t + .25, 5.8 + 1.7 * tam, tam), (t + .25 + alto, 9 + 7 * alto, .05), (t + .26 + alto, 0, .05), (t + .4 + alto, 0, 1)]
    passos.append((dura, 0, 1))
    return {"position": retas(*((t, (0, y, 0)) for t, y, _ in passos)), "scale": retas(*((t, (k, k, k)) for t, _, k in passos))}


def movimentos():
    lento = "math.min(math.mod(q.anim_time + 2.2, 3.6) / 1.5, 1)"       # um tufo preguiçoso de tempos em tempos; fora dele, fica guardado
    bate = f"math.mod(q.modified_distance_moved * {16 / (3.14159 * 10) * 2:.4f}, 1)"       # e um a cada meia volta de roda, andando
    parado = {                                               # ferve baixinho; as rodas e as bielas vão com a distância andada
        "axle_front": {"rotation": [_rola(6), 0, 0]}, "axle_mid": {"rotation": [_rola(10), 0, 0]}, "axle_rear": {"rotation": [_rola(10), 0, 0]},
        **{o: {"rotation": [_rola(10, -1), 0, 0]} for o in PINOS},
        "body": {"position": [0, onda(.06, 1500), 0], "rotation": [0, 0, onda(.18, 430)]},
        "puff": {"position": [0, f"{lento} < 1 ? {lento} * 7 : 0", 0], "scale": [f"math.max(0.05, math.sin({lento} * 180) * 1.2)"] * 3},
        "fire": {"scale": [1, "1 + math.sin(q.anim_time * 900) * 0.07 + math.sin(q.anim_time * 610) * 0.08", 1]}}
    andar = {                                                # balança nos trilhos, e a chaminé bufa no compasso
        "body": {"rotation": [passo(.5, 0, 180), 0, passo(.8, 40, 90)], "position": [0, f"math.abs({passo(.25, 0, 180)})", 0]},
        "chuff": {"position": [0, f"{bate} * 9", 0], "scale": [f"math.max(0.05, math.sin({bate} * 180) * 1.1)"] * 3},
        "chimney": {"scale": [1, f"1 + math.sin({bate} * 180) * 0.05", 1]}}

    def sopro(t, alto, largo):
        """O vapor do apito: sobe fino por dentro do cano, abre em cima e some. [(tempo, altura, tamanho)]"""
        return [(t, 0, .6), (t + .06, 13.5, .6), (t + .2, 17.5, largo), (t + .2 + alto, 22, .05), (t + .21 + alto, 0, .05), (t + .3 + alto, 0, 1)]
    sopros = [(0, 0, 1), (.2, 0, 1), *sopro(.3, .3, 1.9), *sopro(1.05, .5, 2.4), (APITAR, 0, 1)]
    apitar = {                                               # dois apitos, o segundo mais comprido, e o sino balançando
        "steam": {"position": retas(*((t, (0, y, 0)) for t, y, _ in sopros)), "scale": retas(*((t, (k, k * 1.2 if k > 1 else k, k)) for t, _, k in sopros))},
        "bell": {"rotation": chaves((0, O), (.25, (0, 0, 28)), (.55, (0, 0, -28)), (.85, (0, 0, 24)), (1.15, (0, 0, -24)), (1.45, (0, 0, 18)), (1.75, (0, 0, -12)), (2.05, (0, 0, 6)), (APITAR, O))},
        "body": {"position": chaves((0, O), (.3, O), (.4, (0, -.35, 0)), (.7, O), (1.05, O), (1.15, (0, -.45, 0)), (1.6, O), (APITAR, O))}}
    alimentar = {                                            # a portinha abre, o fogo cresce com o carvão, e a chaminé tosse um tufo grande
        "fire_door": {"rotation": chaves((0, O), (.35, (0, -112, 0)), (1.75, (0, -116, 0)), (2.05, O), (ALIMENTAR, O))},
        "fire": {"scale": chaves((0, UM), (.5, UM), (.8, (1.08, 1.3, 1)), (1.05, (1, 1.12, 1)), (1.4, (1.1, 1.38, 1)), (1.9, (1, 1.1, 1)), (2.2, UM), (ALIMENTAR, UM))},
        "chimney": {"scale": chaves((0, UM), (.95, UM), (1.1, (1.1, .9, 1.1)), (1.25, (.95, 1.1, .95)), (1.5, UM), (ALIMENTAR, UM))},
        "chuff": tosse(ALIMENTAR, (1.1, 2.4, .9)),
        "body": {"rotation": chaves((0, O), (1.1, O), (1.2, (-.8, 0, 0)), (1.4, (.5, 0, 0)), (1.6, O), (ALIMENTAR, O))}}
    volta = [(0, 0), (.25, 0), (.4, 25), (.6, 120), (.8, 240), (1, 325), (1.15, 360), (1.16, 0), (ARRANCAR, 0)]
    jato = [(0, 0, 1), (.2, 0, 1), (.3, 3.8, 1), (.55, 4.2, 1.4), (.95, 5, 1.7), (1.25, 7.5, .05), (1.26, 0, .05), (1.4, 0, 1), (ARRANCAR, 0, 1)]     # (tempo, quanto sai do cilindro, tamanho)
    arrancar = {                                             # as rodas patinam uma volta, o vapor sai dos cilindros, e ele senta para trás antes de assentar
        **{o: {"rotation": retas(*((t, (g, 0, 0)) for t, g in volta))} for o in ("axle_mid", "axle_rear")}, **{o: {"rotation": retas(*((t, (-g, 0, 0)) for t, g in volta))} for o in PINOS},
        **{f"jet_{lado}": {"position": retas(*((t, (x * s, 0, 0)) for t, x, _ in jato)), "scale": retas(*((t, (k, k, k)) for t, _, k in jato))} for lado, s in (("left", 1), ("right", -1))},
        "body": {"rotation": chaves((0, O), (.3, (-1.8, 0, 0)), (.7, (-3, 0, 0)), (1.25, (1.2, 0, 0)), (1.65, (-.5, 0, 0)), (2.1, O), (ARRANCAR, O)),
                 "position": chaves((0, O), (.3, (0, 0, .4)), (.7, (0, 0, .6)), (1.25, (0, 0, -.4)), (1.65, (0, 0, .2)), (2.1, O), (ARRANCAR, O))},
        "chuff": tosse(ARRANCAR, (.2, 1.4, .15), (.75, 1.8, .4))}
    jorro = [(0, O, UM), (.12, O, UM), (.13, (0, -3, 0), (SAI, .6, 1)), (.45, (0, -2.6, 2.6), (SAI, 1.7, 1)), (.5, (0, -3, 0), (SAI, .6, 1)), (.85, (0, -2.5, 3.2), (SAI, 1.9, 1)), (.9, (0, -3, 0), (SAI, .6, 1)),
             (1.2, (0, -2.7, 2), (SAI, 1.3, 1)), (1.21, O, UM), (FREAR, O, UM)]
    trava = [(0, 0), (.12, 0), (.2, -9), (.32, -6), (.45, -9), (1.2, -8), (1.5, 0), (FREAR, 0)]
    frear = {                                                # as rodas travam, as faíscas voam dos aros, e o corpo mergulha para a frente e volta
        "sparks": {"position": retas(*((t, p) for t, p, _ in jorro)), "scale": retas(*((t, s) for t, _, s in jorro))},
        **{o: {"rotation": retas(*((t, (g, 0, 0)) for t, g in trava))} for o in ("axle_mid", "axle_rear")}, **{o: {"rotation": retas(*((t, (-g, 0, 0)) for t, g in trava))} for o in PINOS},
        "body": {"rotation": chaves((0, O), (.15, (.6, 0, 0)), (.4, (2.3, 0, 0)), (.9, (1.9, 0, 0)), (1.3, (-.8, 0, 0)), (1.6, (.3, 0, 0)), (FREAR, O)),
                 "position": chaves((0, O), (.4, (0, 0, -.5)), (.9, (0, 0, -.5)), (1.3, (0, 0, .3)), (1.6, O), (FREAR, O))},
        "bell": {"rotation": chaves((0, O), (.4, (0, 0, -20)), (.75, (0, 0, 14)), (1.1, (0, 0, -8)), (1.45, (0, 0, 4)), (FREAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "apitar": gesto(APITAR, apitar), "alimentar": gesto(ALIMENTAR, alimentar), "arrancar_trem": gesto(ARRANCAR, arrancar), "frear": gesto(FREAR, frear)}


MOB = Mob(
    nome="locomotiva", titulo={"pt_BR": "Locomotiva", "en_US": "Steam Locomotive"}, corpo=corpo, movimentos=movimentos, densidade=2,
    faz="Maria-fumaça de bitola estreita que puxa o Vagão de Passageiros. Leva o maquinista na cabine, apita, e bufa fumaça quando anda.",
    acoes={"apitar": (APITAR, "minecraft:goat_horn"), "alimentar": (ALIMENTAR, "minecraft:coal"), "arrancar_trem": (ARRANCAR, "minecraft:rail"), "frear": (FREAR, "minecraft:lever")},
    melhor={"apitar": .2, "alimentar": .5, "arrancar_trem": .385, "frear": .22}, ovo=("#28564A", "#CCA03C"), caixa=(1.3, 1.8), limites=(3.6, 3, 1.3), vida=40,
    # o maquinista senta dentro da cabine, para conferir o lugar (o ponto `seat` do modelo). Trilho, engate e condução são com o seu mod
    componentes={"minecraft:rideable": {"seat_count": 1, "family_types": ["player"], "interact_text": "action.interact.ride.horse", "seats": [{"position": [0, .3, -.81]}]}})
