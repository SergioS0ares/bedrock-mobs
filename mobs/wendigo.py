"""Wendigo: o chefe da Lua de Sangue. Um gigante seco que vestiu um alce, e a troca parou no meio.

A cabeça é a caveira do alce com o couro da cara puxado para trás e caído dos lados, e cada chifre é uma chapa fina com outra deitada na base: quem recorta as
pontas é a pintura. Um braço acabou em casco, o outro em mão de dedos compridos. O corpo é feito em pé e reto, e o giro de cada osso dobra ele na corcunda;
`de_quatro` é o mesmo corpo deitado pela pose `QUATRO`, com os braços de patas da frente. A pele sobra: a barbela e a barriga são ossos soltos, que balançam."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import FERRO, FERRUGEM, campo, nada, onde

PELO = [(17, 14, 14), (28, 23, 22), (40, 33, 30), (54, 45, 40), (71, 60, 52), (94, 81, 69), (124, 109, 92)]
MEIA = [(50, 44, 40), (72, 64, 58), (96, 87, 78), (122, 112, 100), (148, 138, 124)]
OSSO = [(70, 52, 38), (112, 90, 62), (150, 128, 90), (182, 162, 116), (208, 192, 142), (228, 216, 170), (242, 234, 200)]
SANGUE = [(46, 10, 12), (74, 16, 16), (104, 24, 20), (136, 38, 28)]
DENTRO = [(14, 8, 10), (28, 12, 14), (46, 18, 18)]
CASCO = [(14, 12, 12), (26, 23, 22), (42, 38, 36), (64, 58, 54)]
PELE = [(58, 44, 42), (86, 66, 60), (114, 92, 80), (142, 120, 102)]
PANO = [(44, 54, 66), (62, 76, 90), (84, 100, 114), (112, 128, 138)]
OLHO = [(120, 14, 12), (236, 44, 28), (255, 160, 96)]
LADOS = (("left", 1), ("right", -1))
OLHA = 30                                                    # quanto a caveira olha para baixo, com ele em pé
GALHADA = (-30, -22, -14)                                      # o giro do chifre esquerdo: deitado para trás, aberto e levantado
PRUMO = (5, 11, 24)                                          # o giro que desfaz o do chifre e o da cabeça: o que pendura nele cai reto
PONTAS = ((8, 3), (13, 4), (18, 5), (23, 4.5), (28, 3.5))     # as pontas de cima da pá do chifre: (a quanto da cabeça, de que tamanho)
RASGO = (-5.5, 56.5)                                         # o meio do rasgo do peito: do lado do casco, para o focinho não tapar


# ---------- a pintura ----------

def pelagem(tom=0):
    """O couro do alce: pelo quase preto em tufos curtos e manchas, com a luz na beira de cima para ele não sumir no escuro."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        tufo, mancha = campo(x * 2.2, y * 1.1, z * 2.2, 3), campo(x, y, z, 7, 4)
        i = 2 + tom + (tufo > .52) + (mancha > .62) - (mancha < .36)
        if lado == "up":
            i = i + 1 + (t.beira() == 0)
        elif lado == "down":
            i = i - 1
        else:
            i = i + 2 * (t.y == 0) - (t.y >= t.h - 2) * (t.h > 5)
        t.tons(PELO, i)
    return pinta


def ossada(t, lado, cubo, tom=0):
    """Osso amarelado: claro em cima, encardido embaixo, com a beira roída."""
    x, y, z = onde(t, lado, cubo)
    a, b = campo(x, y, z, 3), campo(x, y, z, 1.2, 6)
    i = 4 + tom - (a < .42) - (a < .26) + (b > .72) + (lado == "up") - 2 * (lado == "down")
    if lado not in ("up", "down"):
        i = i - (t.y >= t.h * .7)
    t.tons(OSSO, i)
    if min(t.w, t.h) >= 3:
        t.cor(OSSO[1], (t.beira() == 0) & (b > .38))
    return x, y, z


def seco(t, onde_, quanto=.5):
    """Sangue seco, em manchas."""
    a = t.ruido(2.2)
    t.tons(SANGUE, 1 + (a > .5) + (a > .7), onde_ & (a > 1 - quanto))


def cranio(t, lado, cubo):
    x, y, z = ossada(t, lado, cubo)
    if lado == "up":
        t.cor(OSSO[1], (np.abs(x) < .5) & (campo(x, y, z, 1.4, 2) > .3))                 # a costura do meio da testa


def orbita(t, lado, cubo):
    """O buraco do olho. O ponto aceso lá no fundo é do osso `eyes`, que apaga quando ele morre."""
    ossada(t, lado, cubo)
    if lado in ("north", "east", "west"):
        t.cor(DENTRO[0], t.beira() >= 1)
        t.cor(OLHO[0], (t.beira() >= 1) & (t.y >= t.h - 2))


def brasa(t, lado, cubo):
    t.tons(OLHO, 2 - (t.y > 0), luz=True)


def focinho(t, lado, cubo):
    """O nariz comprido da caveira: o buraco do nariz em cima, os dentes embaixo, e o sangue seco na ponta."""
    x, y, z = ossada(t, lado, cubo)
    if lado == "up":
        t.cor(DENTRO[0], (np.abs(x) < 2) & (z < -15.5) & (z > -22.5))
        t.cor(DENTRO[1], (np.abs(x) < 1) & (z < -14.5) & (z > -15.5))
        t.cor(OSSO[1], (np.abs(x) < .5) & (z > -14))
    elif lado == "down":
        t.tons(DENTRO, 1 + (t.ruido(2) > .5))
        t.tons(OSSO, 5 - (t.x % 2), (t.beira() == 0) & (z > -20))
    elif lado in ("east", "west"):
        t.cor(OSSO[1], (y < 82) & (y > 81) & (z > -20))
        t.tons(OSSO, np.where((z % 2) < 1, 6, 0), (y < 81) & (z > -20))
        seco(t, (z < -15) & (y < 84 + (z + 19) * -.5), .75)


def ponta(t, lado, cubo):
    """A ponta do nariz, caída e suja de sangue."""
    x, y, z = ossada(t, lado, cubo)
    seco(t, y < 82.2 if lado != "up" else z < -24.5, .8)
    if lado == "north":
        t.cor(DENTRO[0], (np.abs(x) < 2) & (y > 81.6) & (y < 83) & (np.abs(x) > .5))
    elif lado == "down":
        t.tons(DENTRO, 1 + (t.ruido(2) > .5))


def queixada(t, lado, cubo):
    """A queixada: dentes na beira de cima, a boca escura por dentro, e o sangue seco na frente."""
    x, y, z = ossada(t, lado, cubo, -1 * (lado == "down"))
    if lado == "up":
        t.tons(DENTRO, 1 + (t.ruido(2) > .5))
        t.tons(SANGUE, 1 + (t.ruido(2) > .5), (np.abs(x) < 1.6) & (z > -19))                 # a língua
        t.tons(OSSO, 5 - (t.y % 2), (np.abs(x) > 2) & (z > -21) | (z < -21.4))
    else:
        if lado in ("east", "west"):
            t.tons(OSSO, np.where((z % 2) < 1, 6, 1), (y > 78.5) & (z > -21))
        seco(t, (z < -14) & (y < 79 + (z + 22) * -.4), .8)


def _chifre(t, x, y, z, tem, ponta, fim, sombra, beira):
    """Pinta uma chapa de chifre já recortada: a pá, as pontas mais claras, e o sangue seco só no último ponto de cada uma."""
    a = campo(x, y, z, 3.4)
    i = 4 + (a > .5) - (a < .3) - sombra + beira
    t.tons(OSSO, i, tem)
    t.tons(OSSO, i + 1, ponta & ~tem)
    t.tons(SANGUE, 1 + (a > .5), fim)


def _dente(ao_longo, de_lado, longo):
    """Uma ponta de chifre: dois pontos de largura na base, um do meio para o fim. Devolve (ela inteira, o último ponto dela)."""
    ela = (ao_longo >= -1) & (ao_longo < longo) & (de_lado >= -1) & (de_lado < 1 - (ao_longo > longo * .45))
    return ela, ela & (ao_longo >= longo - 1.1)


def palma(t, lado, cubo):
    """A pá do chifre. A chapa é um retângulo: a haste, a pá larga e as pontas curtas saem do recorte. No chifre direito, a ponta que fica debaixo do elmo é a de verdade, do `_elmo`."""
    if lado not in ("north", "south"):
        return
    x, y, z = onde(t, lado, cubo)
    u, v = np.abs(x) - 9, y - 85                              # da cabeça para fora, e de baixo para cima
    baixo, pa = 1.5 + .012 * (u - 15) ** 2 * (u > 5) + (u < 5), np.minimum(np.minimum(18 + .1 * u, 6.5 + (u - 4) * 3), 49 - u)
    tem, elmo_ = (v >= baixo) & (v < np.where(u < 5, 6.5, pa)) & (u < 31), (x < 0) & (u > 22)
    ponta, fim = np.zeros_like(tem), np.zeros_like(tem)
    for meio, longo in PONTAS:                               # as de cima
        ela, ultimo = _dente(v - 18 - .1 * meio, u - meio, longo)
        ponta, fim = ponta | ela & ~elmo_, fim | ultimo & ~elmo_
    for meio, longo in ((5.5, 4), (11, 4.5)):                # as de fora
        ela, ultimo = _dente(u - 31, v - meio, longo)
        ponta, fim = ponta | ela, fim | ultimo
    sulco = (np.abs((u * .7 + v) % 9 - 4.5) < .5) & (campo(x, y, z, 2, 5) > .45) & (u > 7)
    _chifre(t, x, y, z, tem, ponta, fim, 1 * (v < baixo + 1.2) + sulco * (v < pa - 2), (v > pa - 1.4) * (v < pa))


def concha(t, lado, cubo):
    """A pá de baixo do chifre do alce, deitada para a frente como uma concha: é ela que dá grossura ao chifre visto de lado e de cima."""
    if lado not in ("up", "down"):
        return
    x, y, z = onde(t, lado, cubo)
    u, w = np.abs(x) - 9, -3.2 - z                            # da cabeça para fora, e do chifre para a frente
    pa = 6.2 - .07 * (u - 10) ** 2
    ponta, fim = np.zeros(u.shape, bool), np.zeros(u.shape, bool)
    for meio, longo in ((6, 3), (10, 4.3), (14, 3)):
        ela, ultimo = _dente(w - 6.2 + .07 * (meio - 10) ** 2, u - meio, longo)
        ponta, fim = ponta | ela, fim | ultimo
    _chifre(t, x, y, z, w < pa, ponta, fim, 1 * (lado == "down") + (w < 1.2), (w > pa - 1.4) * (w < pa))


def elmo(tom=0, oco=False):
    """O capacete de ferro de alguém: claro em cima e escuro embaixo, sem contorno, para ler redondo; ferrugem, e um amassado de lado. `oco`: a parte de baixo, aberta na frente."""
    def pinta(t, lado, cubo):
        a, canto = t.ruido(3), (np.minimum(t.x, t.w - 1 - t.x) == 0) & (np.minimum(t.y, t.h - 1 - t.y) == 0)
        if lado == "up":
            t.tons(FERRO, 5 + tom + (a > .5) - 2 * canto)
            t.cor(DENTRO[0], np.abs(t.x - 3.5) + np.abs(t.y - 3.5) < 2.5)              # o furo por onde a ponta do chifre saiu
        elif lado == "down" or oco and lado == "north":
            t.cor(DENTRO[0], t.x >= 0)
            t.tons(FERRO, 3 + tom, (t.x == 0) | (t.x == t.w - 1) if lado == "north" else t.beira() == 0)
        else:
            t.tons(FERRO, 5 + tom + (t.y == 0) - (t.y >= 3) - (t.y >= t.h - 1) * (2 - oco) - canto * (t.y == 0) * (not oco))
            t.tons(FERRUGEM, 2 + (a > .6), (t.ruido(2.4) > .76) & (t.y > 1))
            if lado == "north" and not oco:
                t.cor(DENTRO[0], (np.abs(t.x - 3.5) < 2) & (t.y >= t.h - 2))               # o vão do rosto começa na testa
            elif lado == "west" and not oco:
                t.cor(FERRO[1], (t.x + t.y == 6) & (t.x > 1) & (t.x < 5))                 # o amassado: um vinco escuro com a luz embaixo
                t.cor(FERRO[6], (t.x + t.y == 7) & (t.x > 2) & (t.x < 6))
    return pinta


def espeto(t, lado, cubo):
    """A ponta de chifre que atravessou o elmo: osso, com o sangue seco no fim dela."""
    x, y, z = ossada(t, lado, cubo, 1)
    t.tons(SANGUE, 1 + (t.ruido(2) > .5), y > cubo["origin"][1] + cubo["size"][1] - 2.2)


def trapo(t, lado, cubo):
    """Um pano velho de alguém pendurado no chifre: azul desbotado, esfiapado embaixo, com só a barra suja de sangue."""
    if lado == "down":
        return
    x, y, z = onde(t, lado, cubo)
    fio = campo(x * 3, y * .5, 0, 2, 3)
    longo = cubo["origin"][1] + cubo["size"][1] * (.05 + .4 * campo(x * 1.1, 0, 0, 1, 5))
    t.tons(PANO, 1 + (fio > .42) + (fio > .66) - (t.x == 0) - (y < longo + 4), y >= longo)
    t.tons(SANGUE, 1 + (fio > .5), (y >= longo) & (y < longo + 2.2 + 2 * campo(x, y, z, 2, 8)))


def casco(t, lado, cubo):
    a = t.ruido(2.5)
    t.tons(CASCO, 1 + (a > .5) + (lado == "up") + (t.y == 0) * (lado not in ("up", "down")) - (lado == "down"))


def canela(t, lado, cubo):
    """A perna fina do alce, de pelo mais claro, como uma meia."""
    x, y, z = onde(t, lado, cubo)
    mecha = campo(x * 2.6, y * .45, z * 2.6, 3)
    t.tons(MEIA, 1 + (mecha > .4) + (mecha > .64) + (lado == "up") - (lado == "down") - (t.x == t.w - 1) * (lado not in ("up", "down")))


def descarnado(t, lado, cubo):
    """O braço que não virou pata: osso e tendão, sem couro nenhum."""
    x, y, z = ossada(t, lado, cubo, -1)
    if lado not in ("up", "down"):
        t.tons(PELE, 1 + (t.ruido(1.2, 5) > .5), (t.ruido(1.4, 6) > .62))


def esfolado(t, lado, cubo):
    """O braço da mão, do ombro ao cotovelo: o couro acaba num rasgo torto no meio dele, e dali para baixo é carne seca."""
    pelagem(-1)(t, lado, cubo)
    if lado in ("up", "down"):
        return
    x, y, z = onde(t, lado, cubo)
    fim = 55.5 + (z - 3) * .7 + 3 * campo(x, 0, z, 1.6, 9)
    t.tons(PELE, (t.ruido(1.2, 4) > .45).astype(int), y < fim)
    t.tons(SANGUE, 1, (y < fim) & (t.ruido(1.5, 5) > .7))
    t.tons(PELE, 2 + (t.ruido(2) > .5), (y >= fim - 1) & (y < fim))                          # a beira do couro, virada


def dedo(t, lado, cubo):
    """Dedo de osso: um ponto escuro em cada junta, e o sangue seco só na metade de baixo da falange da ponta."""
    x, y, z = ossada(t, lado, cubo)
    if lado not in ("up", "down"):
        t.cor(OSSO[1], (t.y == 0) | (t.y == t.h - 1) & (y > 14))
        t.tons(SANGUE, 1 + (t.ruido(2) > .5), y < 14)


def mao(t, lado, cubo):
    ossada(t, lado, cubo, -1)
    if lado not in ("up", "down"):
        t.cor(OSSO[1], (t.x % 2 == 1) & (t.y > 1))               # os ossos da mão, um do lado do outro
        seco(t, t.y > t.h - 3, .45)


def costado(t, lado, cubo):
    """O couro em cima das costelas: de tão magro, elas marcam o pelo, descendo da espinha para a frente."""
    pelagem()(t, lado, cubo)
    if lado in ("up", "down"):
        return
    x, y, z = onde(t, lado, cubo)
    longe = {"south": np.abs(x), "north": 39 - np.abs(x)}.get(lado, 22 - z)            # a quanto da espinha, dando a volta no peito
    k = (y + longe * .3) % 3.5
    t.tons(PELO, 4 + (campo(x, y, z, 3, 2) > .5), (k < 1) & (longe > 2.5))
    t.tons(PELO, 0, (k >= 1) & (k < 2) & (longe > 2.5))


def peito(t, lado, cubo):
    """O couro do peito, com o rasgo por onde as costelas de verdade aparecem."""
    costado(t, lado, cubo)
    if lado != "north":
        return
    x, y, z = onde(t, lado, cubo)
    u, v = (x - RASGO[0]) * .94 + (y - RASGO[1]) * .34, (y - RASGO[1]) * .94 - (x - RASGO[0]) * .34
    d = (u / 4.3) ** 2 + (v / 6.4) ** 2 + (campo(x, y, z, 2.2, 3) - .5) * .7
    t.tons(PELE, 1 + (d > 1.2) + (campo(x, y, z, 1.2, 7) > .6), d < 1.5)                  # a beira do couro, virada para fora
    seco(t, (d < 2.2) & (v < -2), .6)
    t.px[d < 1] = 0


def cavidade(t, lado, cubo):
    """Por dentro do peito: escuro, com a espinha lá no fundo."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 2.6)
    t.tons(DENTRO, (a > .45).astype(int) + (a > .7))
    t.tons(OSSO, (y % 3 < 1.4).astype(int), (np.abs(x + 2.5) < 1) & (y % 3 < 2.2))


def barriga(t, lado, cubo):
    """A pele que sobra: sem tiras, em dobras gordas de um lado ao outro, com a pele sem pelo aparecendo no fundo de cada uma e embaixo."""
    pelagem(1)(t, lado, cubo)
    if lado not in ("up", "down"):
        x, y, z = onde(t, lado, cubo)
        k = (y + 2.2 * campo(x, 0, z, 4, 6)) % 4
        t.tons(PELO, 1, k < 1)
        t.tons(PELE, 1 + (campo(x, y, z, 2, 3) > .5), (k >= 1) & (k < 2) & (campo(x, y, z, 3, 8) > .4) | (t.y == t.h - 1))


def barbela(t, lado, cubo):
    """A barbela do alce, pendurada na garganta. O osso dela fica deitado: o -z é o chão. Pelo em dobras que descem, e a beira de baixo sem pelo, clara, para ela não sumir na frente do peito."""
    x, y, z = onde(t, lado, cubo)
    dobra, alto = campo(x * 1.5, y * 1.5, z * .3, 2.4, 6), z + 19
    t.tons(PELO, 3 + (dobra > .56) - (dobra < .38) + (lado == "up") - (lado == "down"))
    t.tons(PELE, 2 - (dobra < .38) + (alto < 1), (alto < 2.6 + 1.8 * campo(x, y, 0, 2, 3)) | (lado == "north"))


def corcova(t, lado, cubo):
    """A corcova do alce: o pelo mais comprido e mais escuro do corpo, arrepiado, com a beira de cima bem clara."""
    x, y, z = onde(t, lado, cubo)
    mecha, mancha = campo(x * 3, y * .32, z * 3, 3, 2), campo(x, y, z, 7, 4)
    i = 1 + (mecha > .46) + (mecha > .66) - (mancha < .3)
    if lado == "up":
        i = i + 2 + (t.beira() == 0)
    elif lado != "down":
        i = np.where(t.y == 0, 5, i + (t.y == 1) * (mecha > .5) - (t.y >= t.h - 2))
    t.tons(PELO, i)


def lombo(t, lado, cubo):
    """Os tufos da corcova que ficam nas costas: de quatro são o ponto mais alto dele, e a beira clara desce pelos lados para a corcova ler redonda."""
    corcova(t, lado, cubo)
    if lado in ("east", "west"):
        x, y, z = onde(t, lado, cubo)
        t.tons(PELO, 5 - (campo(x, y * .5, z, 2, 5) > .6), z > cubo["origin"][2] + cubo["size"][2] - 1)


def escapula(t, lado, cubo):
    """A ponta da omoplata furando o couro das costas: osso embaixo, e o pelo ainda cobrindo ela em cima."""
    x, y, z = ossada(t, lado, cubo)
    fim = 66.5 + 2.5 * campo(x, 0, z, 1.8, 4)
    t.tons(PELO, 2 + (campo(x * 2.2, y, z * 2.2, 3) > .5), y > fim)
    t.tons(PELE, 2, (y > fim - 1) & (y <= fim))


def farrapo(t, lado, cubo):
    """Uma sobra de couro pendurada: a beira de baixo rasgada, com a pele sem pelo aparecendo nela."""
    if lado in ("up", "down"):
        return
    pelagem(-1)(t, lado, cubo)
    x, y, z = onde(t, lado, cubo)
    fim = cubo["origin"][1] + cubo["size"][1] * (.04 + .34 * campo(x * 1.2, 0, z * .6, 1, 9))
    t.tons(PELE, 1 + (t.ruido(2) > .5), y < fim + 1.2)
    t.px[y < fim] = 0


def cara(t, lado, cubo):
    """O couro da cara do alce, pendurado de um lado: lá embaixo ainda dá para ver o focinho dele, com as duas ventas."""
    pelagem(-1)(t, lado, cubo)
    if lado not in ("up", "down"):
        nariz = t.y >= t.h - 4
        t.tons(PELE, 1 + (t.y < t.h - 2) + (t.ruido(2) > .6), nariz)
        t.cor(DENTRO[0], (t.y == t.h - 2) & (t.x % 2 == 1) & (lado in ("east", "west")))


def rabo(t, lado, cubo):
    """O couro do rabo do alce, que sobrou pendurado atrás: a ponta redonda e sem pelo."""
    pelagem(1)(t, lado, cubo)
    if lado not in ("up", "down"):
        t.tons(PELE, 1 + (t.ruido(2) > .5), t.y >= t.h - 2)
        t.cor(PELO[0], (t.y == t.h - 1) & (np.minimum(t.x, t.w - 1 - t.x) == 0) & (t.w > 2))


def orelha(t, lado, cubo):
    """A orelha do alce, murcha, com a pele de dentro aparecendo na frente."""
    pelagem(1)(t, lado, cubo)
    if lado == "north":
        t.tons(PELE, 1 + (t.y < t.h / 2) + (t.ruido(2) > .6), t.beira() > 0)


def capuz(t, lado, cubo):
    """O couro da cara do alce, puxado para trás da caveira: escuro como o do pescoço. Na frente, só a beira de baixo dele, rasgada, mostra a pele sem pelo."""
    pelagem(-1)(t, lado, cubo)
    if lado == "north":
        t.tons(PELE, 1 + (t.ruido(2) > .5), t.y >= t.h - 1 - (t.ruido(1.5) > .5))


# ---------- o corpo ----------

def _perna(n, s):
    """A perna de trás do alce: o joelho para a frente, o jarrete para trás, a canela fina e o casco fendido."""
    return [
        osso(f"leg_{n}", "body", (7 * s, 36, 8), [par(s, pelagem(), [2.5, 26, 3], [9, 12, 10.5]), par(s, pelagem(), [3.5, 18.5, 4.5], [7, 8.5, 7.5])], (-51, 0, 0)),
        osso(f"shin_{n}", f"leg_{n}", (7 * s, 21, 8), [par(s, pelagem(-1), [4.4, 2.5, 5.4], [5.2, 20, 5.2])], (86, 0, 0)),
        osso(f"foot_{n}", f"shin_{n}", (7 * s, 4, 8), [par(s, canela, [5.2, -6.5, 6.2], [3.6, 12, 3.6])], (-58, 0, 0)),
        osso(f"hoof_{n}", f"foot_{n}", (7 * s, -5, 8), [par(s, casco, [4.6, -9, 4.2], [2.2, 4.5, 5.6]), par(s, casco, [7.2, -9, 4.2], [2.2, 4.5, 5.6]), par(s, pelagem(), [5, -6.6, 8.8], [4, 3, 2.6])], (15, 0, 0))]


def _braco(n, s):
    """O esquerdo ficou no osso e termina em mão; o direito virou pata de alce, com meia clara e casco, e ele carrega ela dobrada, como pata mole."""
    alce = s < 0
    return [
        osso(f"arm_{n}", "torso", (14 * s, 70, 3), [par(s, pelagem(), [10.5, 62, -2.5], [8.5, 11, 10.5]), par(s, pelagem(-1) if alce else esfolado, [11.5, 47, -.5], [5.5, 16, 6.5])], (-30, 0, -9 * s)),
        osso(f"forearm_{n}", f"arm_{n}", (14.3 * s, 49, 3), [par(s, canela if alce else descarnado, [12, 27, .6] if alce else [12.6, 27, 1.2], [4.6, 23, 4.6] if alce else [3.4, 23, 3.4])], (-50 if alce else -10, 0, 0)),
        osso(f"hand_{n}", f"forearm_{n}", (14.3 * s, 28, 3), [par(s, casco, [11.8, 21.5, .2], [2.3, 7, 5.6]), par(s, casco, [14.5, 21.5, .2], [2.3, 7, 5.6])] if alce else
             [par(s, mao, [11.3, 21.6, 1], [6, 7, 3.8]), par(s, dedo, [9.7, 20.5, 1.6], [1.6, 6.5, 1.6], (0, 0, -24), (11.3, 27, 2.4))], (35 if alce else 0, 0, 0))]


def _dedos():
    """Três dedos compridos de duas falanges, cada um no seu osso para poder tremer."""
    return [osso(f"finger{k}_left", "hand_left", (x + .9, 22.5, 3), [c(dedo, [x, 16.4, 2.1], [1.8, 6.6, 1.8]), c(dedo, [x + .15, 11, 2.25], [1.5, 6, 1.5], (22, 0, 0), (x + .9, 16.8, 3))], (6 - 6 * k, 0, 7 * (k - 1)))
            for k, x in enumerate((11.4, 13.4, 15.4))]


def _trapo(nome, s, u, v, largo, longo):
    """Um trapo pendurado num ponto da pá (medido como na pintura), na frente dela."""
    x, y, z = (9 + u) * s, 85 + v, -3.9
    return osso(nome, f"antler_{'left' if s > 0 else 'right'}", (x, y, z), [c(trapo, [x - largo / 2, y - longo, z - .7], [largo, longo, 1])], (PRUMO[0], PRUMO[1] * s, PRUMO[2] * s))


def _elmo():
    """O elmo espetado no chifre direito: a cúpula, a parte de baixo aberta na frente, a barra do nariz, e a ponta de chifre que sobe pela pá, atravessa tudo e sai por cima: é ela que segura o elmo quando o chifre é visto de quina."""
    gira, meio = (0, 0, -20), (-36, 102, -3.25)             # tombado para o lado da cabeça: a ponta desce pelo meio da pá, e de lado ela aparece inteira
    return [c(elmo(), [-40, 102, -7.25], [8, 5.5, 8], gira, meio), c(elmo(-1, True), [-40, 99, -4.75], [8, 3, 5.5], gira, meio), c(elmo(-1), [-36.5, 98.6, -7.45], [1, 4, 1], gira, meio),
            silhueta(c(espeto, [-36.75, 88, -4], [1.5, 23, 1.5], gira, meio))]


def corpo(estado="de_pe"):
    p = pelagem()
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 36, 8), [c(p, [-8, 31, 2.5], [16, 10, 10.5])], (8, 0, 0)),
        osso("flap", "body", (0, 33.5, 13), [c(rabo, [-2.5, 26.5, 13], [5, 7, 2.5])], (-6, 0, 0)),
        *[b for n, s in LADOS for b in _perna(n, s)],
        osso("torso", "body", (0, 40, 8), [
            c(pelagem(-1), [-6, 38, 3.5], [12, 13, 8.2]), c(costado, [-10, 49, -4], [20, 14, 16], north=cavidade), c(peito, [-10, 49, -7], [20, 14, 3], south=nada), c(p, [-11, 63, -7], [22, 11, 19]),
            *[c(ossada, [-9.7, y, -5.6], [9.5, 1.7, 1.6], east=nada, west=nada) for y in (51.2, 54.4, 57.6, 60.8)],
            c(corcova, [-10, 73, -3], [20, 6, 14.5]), c(corcova, [-7.5, 78, 2], [15, 4.5, 10.5]), c(lombo, [-6.5, 56, 12], [13, 24, 3.5]), c(lombo, [-5.5, 62, 15.5], [11, 17, 2.5]), c(lombo, [-4, 68, 18], [8, 10, 2]),
            *dois(escapula, [5.8, 61, 11.4], [5.4, 10, 2], (0, 0, 12), (8.5, 71, 12.4)), *[c(ossada, [-1.3, y, 11], [2.6, 2.2, 2]) for y in (39.5, 43, 46.5, 50, 53.5)]], (20, 0, 0)),
        osso("belly", "torso", (0, 50, -3), [c(barriga, [-4.5, 40.5, -4.5], [9, 10, 6.5]), c(barriga, [-3, 37.5, -3.8], [6, 3.5, 4.5])], (-16, 0, 0)),
        osso("neck", "torso", (0, 72, 2), [c(pelagem(-1), [-5, 70, -3.5], [10, 16, 10]), c(corcova, [-2, 72, 5.5], [4, 12, 3.5])], (30, 0, 0)),
        osso("dewlap", "neck", (0, 78, -3.5), [c(pelagem(1), [-1.5, 76.5, -8.5], [3, 3.5, 7]), c(barbela, [-2.5, 76, -16.5], [5, 6, 8.5]), c(barbela, [-1.5, 77.5, -19], [3, 3, 3])], (32, 0, 0)),
        osso("head", "neck", (0, 84, 2), [
            c(cranio, [-5.5, 80, -7], [11, 9, 9]), c(focinho, [-3.5, 80, -23], [7, 6, 16]), c(ponta, [-3, 78.5, -26], [6, 5, 3.5]), c(cranio, [-2, 85.6, -17], [4, 1.5, 10.5]),
            *dois(orbita, [3.5, 82.5, -8], [4, 4.6, 4.6]), *dois(cranio, [5, 86, -4.6], [5, 2.6, 2.6]),
            c(capuz, [-6.5, 79, -1.5], [13, 9.5, 6]), *dois(farrapo, [5.6, 75.5, -3.2], [1.2, 12.5, 5]), *dois(orelha, [4.8, 78, -.8], [4, 9, 1.6], (0, 0, -64), (6.8, 87, 0))], (OLHA - 58, 0, 0)),
        osso("face_skin", "head", (6.2, 77, -.7), [c(cara, [5.7, 67, -2.7], [1.2, 10, 4])], (-OLHA, 0, 0)),
        osso("eyes", "head", (0, 85, -4), [*dois(nada, [5, 84, -8.1], [1, 2, .5], north=brasa), *dois(nada, [7.1, 84, -6.4], [.5, 2, 1.4], west=brasa)]),
        osso("jaw", "head", (0, 80, -3.5), [c(queixada, [-3, 76.5, -22.4], [6, 3, 18.4]), *dois(cranio, [2.2, 77, -6.5], [1.8, 5.5, 4])]),
        *[osso(f"antler_{n}", "head", (9 * s, 86, -3.25), [
            par(s, palma, [9, 85, -3.55], [36, 25, .6]), par(s, concha, [12, 86.3, -13.7], [14, .6, 10.5], (-25, 0, 0), (12, 86.6, -3.2)), *([] if s > 0 else _elmo())], (GALHADA[0], GALHADA[1] * s, GALHADA[2] * s)) for n, s in LADOS],
        _trapo("rag_left", 1, 12, 2.5, 5, 14), _trapo("rag_tip", 1, 33.5, 10.5, 4, 11), _trapo("rag_right", -1, 20, 3.5, 4.5, 13),
        *[b for n, s in LADOS for b in _braco(n, s)], *_dedos()]


# ---------- como se mexe ----------

LEVANTAR, INVESTIDA, BRAMIDO, GARRADA, MORTE = 3.6, 3.4, 3.0, 2.4, 4.6
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
PENDURADOS = ("rag_left", "rag_tip", "rag_right", "face_skin")       # o que cai a prumo da cabeça: os trapos do chifre e o couro da cara
V = 20                                                       # a volta do passo
# de quatro: quanto cada osso sai da postura em pé. O quadril deita, as pernas abrem, e os braços fecham e descem até o chão, com os dedos espalmados
QUATRO = {
    "body": {"rotation": (60, 0, 0), "position": (0, 3, 11)}, "belly": {"rotation": (-22, 0, 0)}, "neck": {"rotation": (-26, 0, 0)}, "dewlap": {"rotation": (-32, 0, 0)}, "head": {"rotation": (-8, 0, 0)}, "flap": {"rotation": (-50, 0, 0)},
    **{o: {"rotation": (-26, 0, 0)} for o in PENDURADOS}, **{f"{o}_{n}": {"rotation": (g, 0, 0)} for n, _ in LADOS for o, g in (("leg", -48), ("shin", -17), ("foot", 10), ("hoof", -5))},
    "forearm_left": {"rotation": (-48, 0, 0)}, "hand_left": {"rotation": (18, 0, 0)}, "forearm_right": {"rotation": (-8, 0, 0)}, "hand_right": {"rotation": (-17, 0, 0)},
    **{f"arm_{n}": {"rotation": (-8, 0, 6 * s), "position": (0, 0, 5)} for n, s in LADOS}, **{f"finger{k}_left": {"rotation": (-112 + 6 * k, 0, 0)} for k in range(3)}}
GRUPOS = {"finger0": "dedos", "finger1": "dedos", "finger2": "dedos", "arm": "bracos", "forearm": "bracos", "hand": "bracos", "neck": "cabeca", "head": "cabeca", "dewlap": "cabeca", "rag": "cabeca", "face": "cabeca"}


def _soma(*trilhas):
    """Soma trilhas [(t, (x, y, z))] com chaves em instantes diferentes: entre as chaves dela, cada uma vale em linha reta."""
    horas = sorted({t for trilha in trilhas for t, _ in trilha})
    return chaves(*((t, tuple(round(float(sum(np.interp(t, [h for h, _ in trilha], [v[e] for _, v in trilha]) for trilha in trilhas)), 2) for e in range(3))) for t in horas))


def _postura(ritmo, extra, de=0):
    """Uma ação que troca de postura. `ritmo`: {grupo: [(t, quanto da pose QUATRO vale)]}; a ação toca por cima do parado da postura `de` (0 em pé, 1 de quatro),
    e por isso escreve só a diferença. `extra`: {osso: {canal: [(t, valor)]}}, somado por cima."""
    sai = {}
    for o in dict.fromkeys([*QUATRO, *extra]):
        grupo = ritmo.get(GRUPOS.get(o.split("_")[0]), ritmo["base"])
        for canal in dict.fromkeys([*QUATRO.get(o, {}), *extra.get(o, {})]):
            pose = [[(t, tuple(v * (k - de) for v in QUATRO[o][canal])) for t, k in grupo]] if canal in QUATRO.get(o, {}) else []
            sai.setdefault(o, {})[canal] = _soma(*pose, *([extra[o][canal]] if canal in extra.get(o, {}) else []))
    return sai


def _pernas(*passos):
    """As duas pernas iguais: (t, coxa, canela, pé, casco)."""
    return {f"{o}_{n}": {"rotation": chaves(*((p[0], (p[k + 1], 0, 0)) for p in passos))} for n, _ in LADOS for k, o in enumerate(("leg", "shin", "foot", "hoof"))}


def _treme(de, ate, base, quanto, cada=.11):
    """As chaves de um tremor em volta de `base`, que vai perdendo a força."""
    n = int((ate - de) / cada)
    return [(round(de + cada * k, 2), tuple(b + q * (1 if k % 2 else -1) * (1 - .5 * k / n) for b, q in zip(base, quanto))) for k in range(1, n)]


def movimentos():
    folego = 45
    pisca = "math.mod(q.anim_time, 7) > 6.86 ? 0.12 : 1"
    escuta = "math.clamp(math.sin(q.anim_time * 31) * 4, -1, 1) * 7"                       # a cabeça cai para um lado e fica, como bicho escutando
    treme = [f"math.max(0, math.sin(q.anim_time * 540 + {100 * k})) * (math.sin(q.anim_time * 47 + {130 * k}) > 0.55 ? -22 : -2)" for k in range(3)]     # para a frente: de quatro, o dedo levanta do chão em vez de entrar nele
    olha = ["q.target_x_rotation * 0.45", "math.clamp(q.target_y_rotation, -55, 55) * 0.6"]       # menos que o OLHAR dos outros: a cabeça já vive baixa, e a galhada é larga
    foge = "math.max(0, q.target_x_rotation) * 0.4"            # quando a cabeça baixa para olhar, a barbela sai da frente da queixada

    def vivo(pose):
        """O que não para quieto, igual nas duas posturas: o fôlego, a cabeça que escuta e segue o olhar, a pele solta e os dedos. Assim a cabeça não pula quando uma ação troca de postura."""
        def de(o): return pose.get(o, {"rotation": O})["rotation"][0]
        return {
            "torso": {"rotation": [onda(1, folego), 0, onda(.8, folego / 2)]}, "neck": {"rotation": [onda(-1.2, folego, 40, de("neck")), 0, 0]}, "head": {"rotation": [f"{onda(1, folego, 80, de('head'))} + {olha[0]}", olha[1], escuta]}, "jaw": {"rotation": [onda(1.5, folego, 0, 2), 0, 0]}, "eyes": {"scale": [1, pisca, 1]},
            "dewlap": {"rotation": [f"{onda(2.5, folego, -60, de('dewlap'))} + {foge}", 0, onda(5, 67)]}, "belly": {"rotation": [onda(2, folego, -50, de("belly")), 0, onda(2.5, 58)]}, "flap": {"rotation": [onda(3, 61, 20, de("flap")), 0, onda(2, 74)]},
            **{o: {"rotation": [f"{onda(5, 70, 50 * k, de(o))} - {olha[0]}", 0, onda(4, 53, 90 * k)]} for k, o in enumerate(PENDURADOS)},       # desfaz o olhar da cabeça, para continuar a prumo
            **{f"finger{k}_left": {"rotation": [f"{de(f'finger{k}_left')} + {treme[k]}", 0, 0]} for k in range(3)}}

    parado = {                                               # respira devagar, escuta, e os dedos da mão não param quietos
        **vivo({}), "arm_left": {"rotation": [onda(1.5, folego, 30), 0, 0]}, "arm_right": {"rotation": [onda(1.5, folego, 60), 0, 0]}, "forearm_left": {"rotation": [onda(-2, folego, 100), 0, 0]}}
    sobe = {n: f"math.max(0, {passo(s, -90, V)})" for n, s in LADOS}                       # 1 enquanto a perna desse lado está no ar, indo para a frente
    andar = {                                                # passos compridos demais: o corpo despenca em cada um, e a cabeça chega atrasada
        "body": {"position": [0, f"math.abs({passo(1, 0, V)}) * -1.7", 0], "rotation": [passo(2.5, 30, 2 * V), 0, passo(4, 20, V)]},
        "torso": {"rotation": [f"5 + math.max(0, {passo(1, 40, V)}) * 8", passo(-9, 0, V), passo(-3, 20, V)]}, "neck": {"rotation": [passo(-4, -40, 2 * V), 0, 0]}, "head": {"rotation": [passo(4, -90, 2 * V), passo(5, 0, V), passo(6, -50, V)]},
        **{f"leg_{n}": {"rotation": [passo(24 * s, 0, V), 0, 0]} for n, s in LADOS}, **{f"shin_{n}": {"rotation": [f"{sobe[n]} * 30", 0, 0]} for n, _ in LADOS},
        **{f"foot_{n}": {"rotation": [f"{sobe[n]} * -26", 0, 0]} for n, _ in LADOS}, **{f"hoof_{n}": {"rotation": [f"{sobe[n]} * 24", 0, 0]} for n, _ in LADOS},
        **{f"arm_{n}": {"rotation": [passo(-14 * s, -30, V), 0, 0]} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": [passo(-8 * s, -70, V), 0, 0]} for n, s in LADOS}, **{f"hand_{n}": {"rotation": [passo(12 * s, -110, V), 0, 0]} for n, s in LADOS},
        "dewlap": {"rotation": [passo(6, 0, 2 * V), 0, passo(8, -60, V)]}, "belly": {"rotation": [passo(5, -30, 2 * V), 0, passo(4, -60, V)]}, "flap": {"rotation": [passo(9, -60, 2 * V), 0, passo(5, -90, V)]}}

    parado_de_quatro = {**QUATRO, **vivo(QUATRO)}             # o peso nas quatro patas, que não saem do chão, a cabeça baixa, e a pele pendurada balançando
    pata = {n: f"math.max(0, {passo(-s, 0, V)})" for n, s in LADOS}                        # a pata da frente chega um quarto de volta depois da de trás, como alce andando
    andar_de_quatro = {
        "body": {"position": [0, f"0.7 - math.abs({passo(1, 45, V)})", 0], "rotation": [0, passo(2.5, 0, V), passo(2, 0, V)]}, "torso": {"rotation": [0, passo(-4, -90, V), 0]},
        "neck": {"rotation": [passo(3, 0, 2 * V), 0, 0]}, "head": {"rotation": [passo(-3, -40, 2 * V), 0, passo(3, 0, V)]},
        **{f"leg_{n}": {"rotation": [passo(17 * s, 0, V), 0, 0]} for n, s in LADOS}, **{f"shin_{n}": {"rotation": [f"{sobe[n]} * 24", 0, 0]} for n, _ in LADOS},
        **{f"foot_{n}": {"rotation": [f"{sobe[n]} * -20", 0, 0]} for n, _ in LADOS}, **{f"hoof_{n}": {"rotation": [f"{sobe[n]} * 18", 0, 0]} for n, _ in LADOS},
        **{f"arm_{n}": {"rotation": [passo(13 * s, -90, V), 0, 0], "position": [0, 0, f"1 + math.max(0, {passo(-s, -90, V)}) * 1.6"]} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": [f"{pata[n]} * 36 + {passo(-7 * s, -90, V)}", 0, 0]} for n, s in LADOS},
        **{f"hand_{n}": {"rotation": [f"{pata[n]} * 26", 0, 0]} for n, _ in LADOS}, **{f"finger{k}_left": {"rotation": [f"{pata['left']} * -62", 0, 0]} for k in range(3)},
        "dewlap": {"rotation": [0, 0, passo(9, -60, V)]}, "belly": {"rotation": [0, 0, passo(6, -60, V)]}, "flap": {"rotation": [passo(7, -60, 2 * V), 0, passo(6, -90, V)]}}

    levantar = _postura(                                     # empurra o chão, o tronco sobe primeiro, a cabeça vem por último, e ele estica até passar da altura dele
        {"base": [(0, 1), (.5, 1.04), (1.5, .45), (2.3, -.06), (3, 0), (LEVANTAR, 0)], "bracos": [(0, 1), (.5, 1.1), (1.1, .8), (1.9, .15), (2.6, 0), (LEVANTAR, 0)],
         "cabeca": [(0, 1), (1.2, 1.1), (2, .6), (2.6, -.2), (LEVANTAR, 0)], "dedos": [(0, 1), (1.3, 1), (1.8, .55), (2.3, 0), (LEVANTAR, 0)]},
        {"torso": {"rotation": [(0, O), (1.5, O), (2.3, (-14, 0, 0)), (2.9, (-10, 0, 0)), (LEVANTAR, O)]}, "neck": {"rotation": [(0, O), (2, O), (2.6, (-10, 0, 0)), (LEVANTAR, O)]},
         "jaw": {"rotation": [(0, O), (2.1, O), (2.6, (26, 0, 0)), (3, (20, 0, 0)), (LEVANTAR, O)]},
         **{f"arm_{n}": {"rotation": [(0, O), (1.8, O), (2.5, (8, 0, -16 * s)), (3, (6, 0, -12 * s)), (LEVANTAR, O)]} for n, s in LADOS}})
    galope = (1.3, 1.45, 1.6, 1.8, 1.95, 2.1, 2.3)           # agacha; estica no ar; as patas da frente batem; junta as quatro debaixo dele; e de novo
    investida = _postura(                                    # cai de quatro, raspa o casco no chão duas vezes, baixa os chifres, galopa no lugar (quem anda é o jogo) e dá a chifrada para cima
        {"base": [(0, 0), (.5, 1.015), (.7, 1), (INVESTIDA, 1)], "bracos": [(0, 0), (.3, .85), (.5, .98), (.75, 1), (INVESTIDA, 1)], "cabeca": [(0, 0), (.45, .8), (.7, 1.1), (.9, 1), (INVESTIDA, 1)], "dedos": [(0, 0), (.4, 1), (INVESTIDA, 1)]},
        {"body": {"position": [(0, O), (1.15, O), *zip(galope, ((0, -1, 3), (0, 2.5, -5), (0, 1.5, -2), (0, 0, 3), (0, 2.5, -5), (0, 1.5, -2), O)), (2.45, (0, 1, -2)), (2.8, O), (INVESTIDA, O)],
                  "rotation": [(0, O), (.4, O), (.57, (-2.2, 0, 0)), (.75, O), (1.15, O), *zip(galope, ((-1.5, 0, 0), (-7, 0, 0), (1, 0, 0), (-3, 0, 0), (-7, 0, 0), (1, 0, 0), O)), (2.45, (-4, 0, 0)), (2.8, O), (INVESTIDA, O)]},
         "torso": {"rotation": [(0, O), (2.3, O), (2.45, (-8, 0, 0)), (2.8, (-2, 0, 0)), (INVESTIDA, O)]},
         "neck": {"rotation": [(0, O), (.7, O), (1.2, (10, 0, 0)), (2.3, (12, 0, 0)), (2.45, (-14, 0, 0)), (2.8, (-4, 0, 0)), (INVESTIDA, O)]},
         "head": {"rotation": [(0, O), (.7, O), (1.2, (14, 0, 0)), (2.3, (16, 0, 0)), (2.45, (-24, 0, 0)), (2.8, (-6, 0, 0)), (INVESTIDA, O)]},
         "dewlap": {"rotation": [(0, O), (.7, O), (1.2, (32, 0, 0)), (2.3, (32, 0, 0)), (2.45, (-10, 0, 0)), (2.8, O), (INVESTIDA, O)]},
         "jaw": {"rotation": [(0, O), (2.3, O), (2.45, (30, 0, 0)), (2.8, (8, 0, 0)), (INVESTIDA, O)]},
         "arm_right": {"rotation": [(0, O), (.7, O), (.82, (-24, 0, 0)), (.93, (-12, 0, 0)), (1.02, (-2, 0, 0)), (1.12, (-24, 0, 0)), (1.22, (-12, 0, 0)), (1.3, O), *zip(galope[1:], ((-28, 0, 0), (-10, 0, 0), (18, 0, 0), (-28, 0, 0), (-10, 0, 0), O)), (INVESTIDA, O)]},
         "forearm_right": {"rotation": [(0, O), (.7, O), (.82, (-26, 0, 0)), (.93, (-8, 0, 0)), (1.02, O), (1.12, (-26, 0, 0)), (1.22, (-8, 0, 0)), (1.3, O), *zip(galope[1:], ((-26, 0, 0), (-6, 0, 0), (22, 0, 0), (-26, 0, 0), (-6, 0, 0), O)), (INVESTIDA, O)]},
         "arm_left": {"rotation": [(0, O), *zip(galope, (O, (-28, 0, 0), (-10, 0, 0), (18, 0, 0), (-28, 0, 0), (-10, 0, 0), O)), (INVESTIDA, O)]},
         "forearm_left": {"rotation": [(0, O), *zip(galope, (O, (-26, 0, 0), (-6, 0, 0), (22, 0, 0), (-26, 0, 0), (-6, 0, 0), O)), (INVESTIDA, O)]},
         **{f"leg_{n}": {"rotation": [(0, O), (1.15, O), *zip(galope, ((-6, 0, 0), (30, 0, 0), (10, 0, 0), (-24, 0, 0), (30, 0, 0), (10, 0, 0), O)), (INVESTIDA, O)]} for n, _ in LADOS},
         **{f"shin_{n}": {"rotation": [(0, O), (1.15, O), *zip(galope, ((8, 0, 0), (-18, 0, 0), (6, 0, 0), (6, 0, 0), (-18, 0, 0), (6, 0, 0), O)), (INVESTIDA, O)]} for n, _ in LADOS}}, 1)

    b0, b1 = .85, 2.1                                         # o berro dura deste instante até este
    bramido = {                                              # encolhe para tomar ar, joga a cabeça para trás, e a queixada desce mais do que devia
        "body": {"position": chaves((0, O), (.45, (0, -6, 0)), (b0, (0, -1, 1)), (b1, (0, -1, 1)), (BRAMIDO, O))}, **_pernas((0, 0, 0, 0, 0), (.45, -20.6, 29.6, 0, -9), (b0, -5.5, 5.5, 0, 0), (b1, -5.5, 5.5, 0, 0), (BRAMIDO, 0, 0, 0, 0)),
        "torso": {"rotation": chaves((0, O), (.45, (14, 0, 0)), (b0, (-20, 0, 0)), *_treme(b0, b1, (-19, 0, 0), (1.5, 0, 1.5)), (b1, (-18, 0, 0)), (2.6, (4, 0, 0)), (BRAMIDO, O))},
        "neck": {"rotation": chaves((0, O), (.45, (10, 0, 0)), (b0, (-24, 0, 0)), (b1, (-22, 0, 0)), (2.6, (3, 0, 0)), (BRAMIDO, O))},
        "head": {"rotation": chaves((0, O), (.45, (16, 0, 0)), (b0, (-26, 0, 0)), *_treme(b0, b1, (-26, 0, 0), (0, 3, 5)), (b1, (-24, 0, 0)), (2.6, (5, 0, 0)), (BRAMIDO, O))},
        "jaw": {"rotation": chaves((0, O), (.45, O), (.7, (20, 0, 0)), (b0, (76, 0, 0)), *_treme(b0, b1, (73, 0, 0), (5, 0, 0)), (b1, (70, 0, 0)), (2.45, (8, 0, 0)), (BRAMIDO, O))},
        "eyes": {"scale": chaves((0, UM), (.7, UM), (b0, (1, 1.7, 1)), (b1, (1, 1.6, 1)), (2.4, UM), (BRAMIDO, UM))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.45, (12, 0, 5 * s)), (b0, (28, 0, -34 * s)), (b1, (24, 0, -30 * s)), (BRAMIDO, O))} for n, s in LADOS},
        **{f"forearm_{n}": {"rotation": chaves((0, O), (.45, (-34, 0, 0)), (b0, (-18, 0, 0)), (b1, (-18, 0, 0)), (BRAMIDO, O))} for n, _ in LADOS},
        **{f"finger{k}_left": {"rotation": chaves((0, O), (.45, (-40, 0, 0)), (b0, (-14, 0, 16 * (k - 1))), (b1, (-10, 0, 14 * (k - 1))), (BRAMIDO, O))} for k in range(3)},
        "dewlap": {"rotation": chaves((0, O), (.45, (8, 0, 0)), (b0, (4, 0, 0)), *_treme(b0, b1, (8, 0, 0), (7, 0, 12)), (b1, (8, 0, 0)), (2.5, (-4, 0, 0)), (BRAMIDO, O))},
        "belly": {"rotation": chaves((0, O), (.45, (-10, 0, 0)), (b0, (16, 0, 0)), *_treme(b0, b1, (14, 0, 0), (7, 0, 5)), (b1, (12, 0, 0)), (2.5, (-6, 0, 0)), (BRAMIDO, O))},
        **{o: {"rotation": chaves((0, O), (.45, (-12, 0, 0)), (b0, (40, 0, 0)), *_treme(b0, b1, (60, 0, 0), (10, 0, 10 + 4 * k)), (b1, (56, 0, 0)), (2.6, (-10, 0, 0)), (BRAMIDO, O))} for k, o in enumerate(PENDURADOS)}}

    garrada = {                                              # arma o braço da mão lá atrás, abaixa, e varre o chão de um lado ao outro com os dedos abertos
        "body": {"position": chaves((0, O), (.5, (0, -3, 2)), (.85, (0, -10, -2)), (1.25, (0, -10, -2)), (1.7, (0, -4, 0)), (GARRADA, O)), "rotation": chaves((0, O), (.5, O), (.85, (10, 0, 0)), (1.25, (10, 0, 0)), (1.7, (3, 0, 0)), (GARRADA, O))},
        **_pernas((0, 0, 0, 0, 0), (.5, -14.1, 15.1, 0, -1), (.85, -34, 45.8, -10, -11.7), (1.25, -34, 45.8, -10, -11.7), (1.7, -13.9, 20.4, 0, -6.6), (GARRADA, 0, 0, 0, 0)),
        "torso": {"rotation": chaves((0, O), (.5, (-8, -46, 0)), (.85, (29, -40, 0)), (1.05, (34, 0, 0)), (1.25, (29, 46, 0)), (1.7, (10, 22, 0)), (GARRADA, O))},
        "neck": {"rotation": chaves((0, O), (.5, (-4, 16, 0)), (.85, (-10, 14, 0)), (1.05, (-16, 0, 0)), (1.25, (-16, -16, 0)), (1.7, (-4, -6, 0)), (GARRADA, O))},
        "head": {"rotation": chaves((0, O), (.5, (-4, 20, 0)), (.85, (-14, 16, 0)), (1.05, (-22, 0, 0)), (1.25, (-22, -20, 0)), (1.7, (-4, -8, 0)), (GARRADA, O))},
        "jaw": {"rotation": chaves((0, O), (.5, (6, 0, 0)), (.85, (34, 0, 0)), (1.3, (26, 0, 0)), (1.8, (4, 0, 0)), (GARRADA, O))},
        "arm_left": {"rotation": chaves((0, O), (.5, (34, 0, -72)), (.85, (-66, 0, -20)), (1.05, (-76, 0, 0)), (1.25, (-66, 0, 16)), (1.7, (-30, 0, 10)), (GARRADA, O))},
        "forearm_left": {"rotation": chaves((0, O), (.5, (-56, 0, 0)), (.85, (-12, 0, 0)), (1.05, (-17, 0, 0)), (1.25, (-16, 0, 0)), (1.7, (-20, 0, 0)), (GARRADA, O))},
        "hand_left": {"rotation": chaves((0, O), (.5, (20, 0, 0)), (.85, (-24, 0, 0)), (1.25, (-20, 0, 0)), (GARRADA, O))},
        **{f"finger{k}_left": {"rotation": chaves((0, O), (.5, (30, 0, 0)), (.85, (-14, 0, 18 * (k - 1))), (1.25, (-8, 0, 18 * (k - 1))), (1.7, (16, 0, 0)), (GARRADA, O))} for k in range(3)},
        "arm_right": {"rotation": chaves((0, O), (.5, (-26, 0, 0)), (.85, (46, 0, 20)), (1.25, (56, 0, 26)), (1.7, (10, 0, 6)), (GARRADA, O))}, "forearm_right": {"rotation": chaves((0, O), (.5, (-20, 0, 0)), (.85, (-30, 0, 0)), (1.25, (-30, 0, 0)), (GARRADA, O))},
        "dewlap": {"rotation": chaves((0, O), (.85, (0, 0, -20)), (1.25, (0, 0, 24)), (1.6, (0, 0, -10)), (GARRADA, O))}, "belly": {"rotation": chaves((0, O), (.85, (10, 0, -10)), (1.25, (10, 0, 14)), (1.6, (0, 0, -6)), (GARRADA, O))}}

    cai, tomba, fim = 1.15, 3.05, MORTE                      # os joelhos batem no chão; ele acaba de tombar
    morte = {                                                # leva o golpe, os joelhos batem no chão, ele balança com a mão apoiada, e tomba para a frente: a cabeça vira e um chifre crava as pontas na terra, o do elmo fica de pé
        "body": {"position": chaves((0, O), (.45, (0, 1, 3)), (.75, (0, -7, 1)), (.95, (0, -13, 0)), (cai, (0, -17, 0)), (1.3, (0, -16, 0)), (2.2, (0, -17, 1)), (2.7, (0, -18, 3)), (tomba, (0, -17, 6)), (3.25, (0, -19, 6)), (fim, (0, -19.3, 6))),
                 "rotation": chaves((0, O), (.45, (-10, 0, 4)), (.75, (-8, 0, 2)), (.95, (-5, 0, 0)), (cai, (-4, 0, 0)), (1.6, (-9, 0, -3)), (2.2, (-5, 0, 3)), (2.7, (20, 0, 2)), (tomba, (53, 0, 0)), (3.25, (51, 0, 0)), (fim, (52, 0, 0)))},
        **_pernas((0, 0, 0, 0, 0), (.45, 9.9, -7.8, 0, 7.8), (.75, -10, 31.9, 20, -33.8), (.95, 6.3, 38.6, 40, -60), (cai, 41, 12, 58, 0), (2.2, 41, 12, 58, 0), (2.7, 10, 22, 60, 2), (tomba, -34, 34, 63, 5), (fim, -34, 34, 63, 5)),
        "torso": {"rotation": chaves((0, O), (.45, (-16, 8, 0)), (cai, (8, 0, 0)), (1.6, (-4, 0, -5)), (2.2, (2, 0, 5)), (2.7, (10, 0, 4)), (tomba, (17, 0, 0)), (3.25, (15, 0, 0)), (fim, (16, 0, 0)))},
        "neck": {"rotation": chaves((0, O), (.45, (-20, 0, 0)), (cai, (12, 0, 0)), (1.6, (4, 0, -6)), (2.2, (8, 0, 6)), (2.7, (-20, 0, 0)), (tomba, (-50, 0, -8)), (fim, (-50, 0, -8)))},
        "head": {"rotation": chaves((0, O), (.45, (-30, 10, 0)), (cai, (16, 0, 0)), (1.6, (4, 0, -10)), (2.2, (10, 6, 9)), (2.7, (-24, 14, 12)), (tomba, (-50, 28, 20)), (3.25, (-49, 33, 20)), (fim, (-50, 35, 20)))},
        "jaw": {"rotation": chaves((0, O), (.45, (50, 0, 0)), (cai, (14, 0, 0)), (2.2, (26, 0, 0)), (tomba, (8, 0, 0)), (3.6, (24, 0, 0)), (fim, (24, 0, 0)))},
        "eyes": {"scale": retas((0, UM), (3.3, UM), (3.5, (1, .4, 1)), (3.6, UM), (3.9, (1, .3, 1)), (4.2, SOME), (fim, SOME))},
        "arm_left": {"rotation": chaves((0, O), (.45, (-30, 0, -40)), (cai, (4, 0, -8)), (2.2, (0, 0, -6)), (2.4, (16, 0, -50)), (2.7, (50, 0, -46)), (tomba, (16, 0, -16)), (fim, (16, 0, -16)))},
        "forearm_left": {"rotation": chaves((0, O), (.45, (-40, 0, 0)), (cai, (-26, 0, 0)), (1.6, (-36, 0, 0)), (2.2, (-21, 0, 0)), (2.3, (-32, 0, 0)), (2.7, (-20, 0, 0)), (tomba, (8, 0, 0)), (fim, (8, 0, 0)))},
        "hand_left": {"rotation": chaves((0, O), (cai, (-10, 0, 0)), (2.2, (-10, 0, 0)), (tomba, O), (fim, O))},
        **{f"finger{k}_left": {"rotation": chaves((0, O), (.45, (-20, 0, 16 * (k - 1))), (cai, (-60, 0, 0)), (1.6, (-24, 0, 0)), (2.2, (-60, 0, 0)), (2.32, (-100, 0, 0)), (2.52, (-100, 0, 0)), (2.72, (10, 0, 0)), (tomba, (24, 0, 14 * (k - 1))), (3.5, (12 + 5 * k, 0, 12 * (k - 1))), (fim, (14 + 5 * k, 0, 6 * (k - 1))))} for k in range(3)},
        "arm_right": {"rotation": chaves((0, O), (.45, (-30, 0, 40)), (cai, (4, 0, 8)), (2.2, (0, 0, 6)), (2.4, (40, 0, 12)), (2.7, (52, 0, 12)), (tomba, (30, 0, 8)), (fim, (30, 0, 8)))},
        "forearm_right": {"rotation": chaves((0, O), (.45, (-40, 0, 0)), (cai, (-38, 0, 0)), (2.2, (-34, 0, 0)), (2.7, (-10, 0, 0)), (tomba, (22, 0, 0)), (fim, (22, 0, 0)))},
        "hand_right": {"rotation": chaves((0, O), (2.2, O), (tomba, (-20, 0, 0)), (fim, (-20, 0, 0)))},
        "dewlap": {"rotation": chaves((0, O), (.45, (14, 0, 0)), (cai, (18, 0, 0)), (1.6, (6, 0, 8)), (2.2, (12, 0, -6)), (tomba, (72, 0, 0)), (3.3, (66, 0, 6)), (fim, (62, 0, 0)))},
        "belly": {"rotation": chaves((0, O), (cai, (12, 0, 0)), (1.5, (-8, 0, 0)), (2.2, O), (tomba, (-14, 0, 0)), (3.3, (-8, 0, 0)), (fim, (-10, 0, 0)))},
        "flap": {"rotation": chaves((0, O), (.45, (-18, 0, 0)), (cai, (24, 0, 0)), (1.6, (-8, 0, 0)), (2.2, (4, 0, 0)), (tomba, (-20, 0, 0)), (3.3, (-52, 0, 0)), (3.7, (-40, 0, 0)), (fim, (-44, 0, 0)))},
        **{o: {"rotation": chaves((0, O), (.45, (-14, 0, 0)), (cai, (16, 0, 0)), (1.6, (-8, 0, 6)), (2.2, (4, 0, -6)), (tomba, cai_), (3.4, quica), (fim, fica))}       # o que pende do chifre de baixo e da cara deita no chão; o trapo do chifre de cima fica pendurado
           for o, (cai_, quica, fica) in zip(PENDURADOS, (((-50, 0, 0), (-72, 0, 0), (-66, 0, 0)),) * 2 + (((16, 0, -26), (44, 0, -54), (34, 0, -46)), ((-62, 0, 0), (-72, 0, 0), (-66, 0, 0))))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "parado_de_quatro": sempre(parado_de_quatro), "andar_de_quatro": sempre(andar_de_quatro), "levantar": gesto(LEVANTAR, levantar), "investida": gesto(INVESTIDA, investida),
            "bramido": gesto(BRAMIDO, bramido), "garrada": gesto(GARRADA, garrada), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="wendigo", titulo={"pt_BR": "Wendigo", "en_US": "Wendigo"}, corpo=corpo, movimentos=movimentos, densidade=1, estados=("de_pe", "de_quatro"), repouso={"de_quatro": "parado_de_quatro"}, passeio={"de_quatro": "andar_de_quatro"},
    faz="O chefe da Lua de Sangue: alguma coisa magra e enorme vestida de alce. Anda em pé, e de quatro passa por um alce doente até chegar perto.", no_estado={"investida": "de_quatro"},
    acoes={"levantar": (LEVANTAR, "minecraft:bone"), "investida": (INVESTIDA, "minecraft:leather"), "bramido": (BRAMIDO, "minecraft:goat_horn"), "garrada": (GARRADA, "minecraft:flint"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"levantar": .68, "investida": .72, "bramido": .4, "garrada": .52, "morte": .9}, ovo=("#2A211E", "#C6B88A"), caixa=(2.4, 4.6), limites=(10, 9, 3.5), longe=40, vida=400)
