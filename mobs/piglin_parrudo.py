"""Piglin Parrudo: o valentão da tribo. Gordo e forte, um barril em cima de duas pernas curtas, que bate nos próprios piglins e marca o chão como dele.

Na mão direita vai o marco do território: um caule carmesim com uma placa de ouro pregada, e nela a cara de um piglin riscada com um X. No cinto de corrente
balançam os troféus que ele tomou dos outros, um elmo de ouro amassado e uma espada de ouro quebrada. No estado `furia` a pele fica vermelha, os olhos acendem e ele arfa curvado, bufando sem parar."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, sempre, silhueta
from .pose import aplica, espelha, rotacao
from .tinta import FERRO, OSSO, campo, onde

PELE = {"normal": [(84, 32, 40), (118, 48, 54), (150, 66, 68), (178, 86, 82), (202, 108, 98), (222, 134, 118), (238, 166, 146)],
        "furia": [(90, 16, 24), (128, 26, 32), (164, 38, 40), (194, 54, 48), (218, 76, 62), (236, 104, 82), (248, 140, 112)]}
FOCINHO = {"normal": [(128, 50, 60), (184, 92, 96), (222, 132, 126), (244, 172, 160)], "furia": [(134, 30, 38), (196, 62, 60), (232, 100, 86), (250, 146, 124)]}
HOGLIN = [(40, 22, 16), (62, 36, 24), (86, 52, 32), (110, 70, 42), (134, 90, 56), (160, 114, 76), (188, 142, 100)]
OURO = [(108, 62, 14), (164, 104, 22), (212, 150, 38), (242, 194, 64), (254, 226, 116), (255, 246, 188), (255, 252, 226)]
CARMESIM = [(40, 16, 28), (62, 26, 40), (86, 38, 56), (110, 50, 72), (136, 66, 92)]
VEIA = [(132, 22, 30), (188, 40, 40), (232, 78, 58)]
CASCO = [(50, 36, 32), (84, 64, 54), (114, 90, 74), (144, 118, 98)]               # mais claro que o couro do calção, para o pé não sumir embaixo dele
PIGLIN = [(150, 84, 62), (212, 132, 100), (240, 168, 132)]       # a cor de um piglin comum, para a cara da placa
RISCO = [(96, 10, 18), (176, 24, 30), (226, 56, 50)]
BRASA = [(150, 14, 10), (226, 40, 20), (255, 110, 44), (255, 208, 130)]
NEGRO = (22, 12, 14)
LADOS = (("left", 1), ("right", -1))
DENSIDADE = 1.5
ORELHA = (9, 35, 8, 8)                                       # o canto de baixo e o tamanho da orelha esquerda, antes de ela abrir
RASGO = (14.5, 37, 2.5, 2)                                    # o dente que falta na beira de fora dela


def _meio(t, lado, cubo):
    """(x, y) de cada ponto da face, contados do meio da peça, nas medidas do modelo."""
    x, y, _ = onde(t, lado, cubo)
    return x - cubo["origin"][0] - cubo["size"][0] / 2, y - cubo["origin"][1] - cubo["size"][1] / 2


def _ponto(v):
    """A medida do modelo em pontos de pintura inteiros: um risco fino fica igual em todas as peças por onde passa."""
    return np.floor(v * DENSIDADE + .5)


def pele(estado, tom=3, dobra=1.4, sombra=None):
    """Couro de porco, grosso e encardido: a luz no alto de cada rolo de gordura e a sombra da dobra embaixo. As manchas continuam de uma peça para a outra.
    `sombra`: a altura de onde começa a sombra do queixo, no peito."""
    tabela = PELE[estado]

    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 6), campo(x, y, z, 1.3, 7)
        i = tom + (a > .62) - (a < .34) + (lado == "up") - (lado == "down")
        if lado not in ("up", "down") and cubo["size"][1] >= 4:
            alto = cubo["origin"][1] + cubo["size"][1] - y
            i = i + (alto < 1.2) - (alto > cubo["size"][1] - dobra) - (t.y == t.h - 1)
        t.tons(tabela, i)
        t.tons(tabela, tom - 1, b > .86)                     # as cerdas e a sujeira
        if sombra and lado == "north":
            t.cor(tabela[1], y > sombra)
    return pinta


def barriga(estado, tom=4, umbigo=False):
    """A frente da barriga: a cicatriz costurada desce atravessada de um degrau para o outro, e no degrau da frente fica o umbigo."""
    base, tabela = pele(estado, tom), PELE[estado]

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado != "north":
            return
        x, y, _ = onde(t, lado, cubo)
        if umbigo:
            t.cor(tabela[1], (abs(x) < 1.4) & (abs(y - 18.4) < 1.4))
            t.cor(tabela[6], (abs(x) < 1.4) & (abs(y - 16.7) < .4))
            t.cor(tabela[0], (abs(x) < .7) & (abs(y - 18.3) < .8))
        fora, ao_longo = _ponto(x + y - 22), _ponto(x - y + 23)                  # o risco desce do lado direito dele para o esquerdo, a 45 graus
        t.cor(tabela[6], (fora == 0) & (abs(ao_longo) <= 16))
        t.cor(tabela[0], (abs(fora) <= 2) & (fora % 2 == 0) & (ao_longo % 6 < 2) & (abs(ao_longo) <= 14))       # os pontos da costura, atravessados
    return pinta


def rosto(estado):
    """Dois olhinhos juntos e maus, afundados embaixo da testa: amarelos na calma, brasa acesa na fúria."""
    base, tabela = pele(estado, 4), PELE[estado]

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado != "north":
            return
        x, y, _ = onde(t, lado, cubo)
        p = abs(x)
        t.cor(tabela[0], (p > 1.6) & (p < 6.4) & (y > 36.8) & (y < 40.2))
        olho = (p > 2.3) & (p < 5.7) & (y > 37.5) & (y < 39.6 - np.clip(4.4 - p, 0, 2) * .7)         # a pálpebra cai para dentro: bravo
        if estado == "furia":
            t.tons(BRASA, 1 + (abs(p - 4) < 1.1) + (abs(p - 4) < .5), olho, luz=True)
        else:
            t.cor((240, 220, 150), olho)
            t.cor(NEGRO, olho & (abs(p - 3.7) < .7))
    return pinta


def testa(estado):
    """A testa pesada, que faz sombra em cima dos olhos."""
    base, tabela = pele(estado, 3, 0), PELE[estado]

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado in ("north", "down"):
            t.cor(tabela[0], (t.y == t.h - 1) | (lado == "down"))
    return pinta


def focinho(estado):
    """O focinho de porco: mais claro que o resto, com as duas ventas."""
    tabela = FOCINHO[estado]

    def pinta(t, lado, cubo):
        t.tons(tabela, 1 + (t.ruido(3) > .5) + (lado == "up") - (lado == "down"))
        if lado == "north":
            x, y = _meio(t, lado, cubo)
            t.tons(tabela, 2 + (y > 1))
            t.cor(tabela[0], (t.beira() == 0) & (t.y > 0))
            t.cor(NEGRO, (abs(abs(x) - 2) < .9) & (abs(y + .2) < 1.1))
    return pinta


def queixo(estado):
    """O beiço de baixo passa na frente do de cima, com os dentes aparecendo entre as presas."""
    base, tabela = pele(estado, 3, 0), PELE[estado]

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado == "north":
            t.cor(tabela[0], t.y <= 1)
            t.tons(OSSO, 5, (t.y == 0) & (t.x % 3 == 1) & (abs(t.x - (t.w - 1) / 2) < t.w / 2 - 4))
        elif lado == "up":
            t.cor(tabela[0], t.y >= 0)
    return pinta


def presa(ponta):
    """Uma presa de marfim. `ponta`: "ouro" para a que ganhou uma capa de ouro, "quebrada" para a que ficou pela metade: a beira de cima serrilhada e uma rachadura."""
    def pinta(t, lado, cubo):
        t.tons(OSSO, 4 + (t.x < t.w / 2) + (lado == "up") - (t.y >= t.h - 2) * (lado not in ("up", "down")))
        if ponta == "ouro":
            if lado == "up":
                t.tons(OURO, 5)
            elif lado != "down":
                t.tons(OURO, 3 + (t.x < t.w / 2) - (t.y == 3), t.y <= 3)
                t.cor(OURO[0], t.y == 4)
        elif lado == "up":
            t.tons(OSSO, 3 + (t.x + t.y) % 2 * 3)
        elif lado != "down":
            t.tons(OSSO, 2, (t.y == 0) & (t.x % 2 == 0))
            t.tons(OSSO, 0, (t.x == 1) & (t.y >= 1) & (t.y <= 2))
    return pinta


def orelha(estado):
    """A orelha aberta para fora: na frente o rosado de dentro com a beira escura, que acompanha o rasgo da esquerda, e atrás a pele escura."""
    tabela = PELE[estado]

    def pinta(t, lado, cubo):
        if lado != "north":
            t.tons(tabela, 2 + (t.ruido(3) > .5) + (lado == "up"))
            return
        x, y, _ = onde(t, lado, cubo)
        (ox, oy, w, h), (rx, ry, _, rh), fio = ORELHA, RASGO, 1 / DENSIDADE
        fora = np.minimum(np.minimum(abs(x) - ox, ox + w - abs(x)), np.minimum(y - oy, oy + h - y))
        t.tons(tabela, 5 + (t.ruido(3) > .55) - (abs(x) - ox < 2.2))
        t.cor(tabela[1], (fora < fio) | (x > rx - fio) & (y > ry - fio) & (y < ry + rh + fio))
    return pinta


def cerda(t, lado, cubo):
    """A crista de pelo duro, de hoglin: os fios em pé, e as pontas serrilhadas em cima."""
    if lado in ("up", "down"):
        t.tons(HOGLIN, 2 + (t.y % 2) + (t.ruido(2) > .6))
        return
    fio = t.ruido(1.1, 5)
    t.tons(HOGLIN, 1 + (fio > .3) + (fio > .6) + (t.y < 2))
    t.tons(HOGLIN, (t.x % 2) * 5, t.y == 0)
    t.cor(HOGLIN[0], (t.y == 1) & (t.x % 2 == 0))


def couro(tachas=None, barra=False):
    """Couro de hoglin curtido: manchado, com a costura na beira. `tachas`: tachas de ouro em "linha". `barra`: a beira de baixo rasgada."""
    def pinta(t, lado, cubo):
        a, b = t.ruido(4), t.ruido(1.5)
        t.tons(HOGLIN, 3 + (a > .58) - (a < .34) + (b > .8) + (lado == "up") - (lado == "down"))
        if min(t.w, t.h) >= 5:
            t.moldura(HOGLIN)
        if barra and lado not in ("up", "down"):
            t.tons(HOGLIN, 1, (t.y >= t.h - 2) & (t.ruido(1.4) > .5) | (t.y == t.h - 1))
        if lado not in ("up", "down"):
            t.rebites(tachas, OURO, 2)
    return pinta


def ouro(t, lado, cubo):
    a = t.ruido(3)
    t.tons(OURO, 2 + (a > .35) + (a > .68) + (lado == "up") - (lado == "down"))
    t.tons(OURO, 5, ((t.x + t.y) % 11 < 2) & (a > .4))
    if min(t.w, t.h) >= 4:
        t.cor(OURO[0], t.beira() == 0)


def aneis(t, lado, cubo):
    """Os anéis de ouro nos dedos da mão que dá o cascudo."""
    ouro(t, lado, cubo)
    if lado in ("north", "down", "up"):
        t.cor(OURO[0], t.x % 3 == 0)


def argola(t, lado, cubo):
    """A argola de ouro da orelha."""
    ouro(t, lado, cubo)
    if lado in ("north", "south"):
        t.cor(NEGRO, t.beira() > 0)


def costas(estado):
    """O fim das costas: três riscos de garra, de alguma briga com os dele. O do meio é o mais comprido."""
    base, tabela = pele(estado, 2), PELE[estado]

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado == "south":
            x, y, _ = onde(t, lado, cubo)
            k = _ponto(x + (y - 20.75) * .5)                 # descem inclinados: dois pontos para baixo, um para o lado
            dentro = (abs(k) <= 5) & (abs(y - 20.75) < 5.2 - (abs(k) > 2) * 1.2)
            t.cor(tabela[5], dentro & (k % 4 == 1))
            t.cor(tabela[0], dentro & (k % 4 == 0))
    return pinta


def fivela(t, lado, cubo):
    """A fivela do cinto: uma moldura de ouro grosso com o pino atravessado."""
    ouro(t, lado, cubo)
    if lado == "north":
        t.cor(HOGLIN[0], t.beira() >= 2)
        t.tons(OURO, 4, (abs(t.y - (t.h - 1) / 2) < 1) & (t.x >= 2) & (t.x < t.w - 1))


def corrente(t, lado, cubo):
    """Elos de ouro velho, escuro para a fivela aparecer: um deitado e um em pé."""
    deitada = t.w >= t.h
    k, p, n = (t.x if deitada else t.y) % 5, (t.y if deitada else t.x), (t.h if deitada else t.w)
    t.tons(OURO, np.where(k < 3, 2 - (p == n - 1) + (p == 0) * (k == 0), 0))
    t.cor(OURO[0], (k == 1) & (p > 0) & (p < n - 1) | (k >= 3) & ((p == 0) | (p == n - 1)))
    if lado in ("up", "down"):
        t.tons(OURO, lado == "up")


def casco(t, lado, cubo):
    """O casco fendido."""
    t.tons(CASCO, 1 + (t.ruido(3) > .5) + (lado == "up") + (t.y < 2) * (lado not in ("up", "down")))
    if lado == "north":
        t.cor(CASCO[0], abs(t.x - (t.w - 1) / 2) < 1)
    if lado not in ("up", "down"):
        t.cor(CASCO[0], t.y == t.h - 1)


def punho(estado, segura=False):
    """A mão fechada: os nós dos dedos embaixo, calejados. `segura`: a mão do marco, com os quatro dedos dando a volta nele, um em cima do outro."""
    base, tabela = pele(estado, 2, 0), PELE[estado]

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if segura and lado in ("down", "north"):             # com o cotovelo dobrado, a face de baixo olha para a frente e a da frente olha para cima
            t.tons(tabela, 4, t.y % 4 == 0)
            t.cor(tabela[0], (t.y % 4 == 3) & (t.y < t.h - 1) | (t.x == 2) & (lado == "down"))
        elif lado == "north":
            t.cor(tabela[0], (t.y >= t.h - 5) & (t.y < t.h - 1) & (t.x % 3 == 0) & (t.x > 0))
            t.tons(tabela, 4, t.y == t.h - 6)
        if lado not in ("up", "down"):
            t.cor(tabela[0], t.y == 0)
    return pinta


def caule(t, lado, cubo):
    """Caule carmesim: a casca roxa em fios, e as veias vermelhas do Nether subindo por ela. Em cima, o corte da madeira."""
    if lado in ("up", "down"):
        t.tons(CARMESIM, 3 + (t.beira() % 2 == 0))
        t.cor(CARMESIM[0], t.beira() == 0)
        return
    fio, v = t.ruido(1.2, 9), t.ruido(1.6, 12)
    t.tons(CARMESIM, 1 + (fio > .34) + (fio > .62) + (t.x == 1))
    t.cor(CARMESIM[0], (t.x == 0) | (t.x == t.w - 1) | (fio < .12))
    t.tons(VEIA, (v > .8) + (t.ruido(2) > .6), (v > .7) & (t.x > 0) & (t.x < t.w - 1))


def fungo(t, lado, cubo):
    """Um fungo carmesim que nasceu no caule: o chapéu vermelho, com as pintas claras."""
    t.tons(VEIA, 1 + (lado == "up") - (lado == "down") - (t.beira() == 0) * (lado != "up"))
    t.cor((250, 196, 120), (t.x % 3 == 1) & (t.y % 2 == 0) & (lado == "up"))


def placa(t, lado, cubo):
    """A placa de ouro do marco: a cara de um piglin, riscada com um X vermelho que passa entre os olhos e o focinho. Um prego de ferro em cada canto."""
    ouro(t, lado, cubo)
    if lado != "north":
        return
    t.rebites("cantos", FERRO, 1)
    mx, my = t.x - (t.w - 1) / 2, t.y - (t.h - 1) / 2
    p = abs(mx)
    cara = (p < 7.5) & (abs(my) < 7.5) | (p < 9.5) & (my > -5.5) & (my < -.5)         # a cabeça, e as orelhas dos lados
    t.cor(OURO[0], (p < 8.5) & (abs(my) < 8.5) | (p < 10.5) & (my > -6.5) & (my < .5))
    t.tons(PIGLIN, 1 + (my < -5) - (my > 5), cara)
    t.cor(NEGRO, (p > 1.5) & (p < 4) & (my > -5.5) & (my < -2.5))                    # os olhos
    t.cor(PIGLIN[2], (p < 3.5) & (my > 2) & (my < 6))                                # o focinho
    t.cor(PIGLIN[0], (p > .6) & (p < 2.5) & (my > 3.2) & (my < 5))
    t.tons(OSSO, 6, (p > 3.5) & (p < 5.5) & (my > 3) & (my < 6.5))                   # as presas
    risco = np.abs(p - abs(my) * 1.06)
    t.tons(RISCO, 1 + (mx * my < 0) - (risco > .7), (risco < 1.5) & (abs(my) < 9.5))


def elmo(t, lado, cubo):
    """O elmo de ouro que ele tomou de alguém: a faixa da testa, a abertura do rosto em arco, oco por baixo, e um canto afundado de uma pancada."""
    ouro(t, lado, cubo)
    x, y = t.x - (t.w - 1) / 2, t.y
    if lado == "down":
        t.cor(NEGRO, t.beira() > 0)
        return
    if lado == "up":
        t.tons(OURO, 5, abs(x) < 1)                          # a quilha
    else:
        t.tons(OURO, 4 + (t.x % 4 == 1), (y >= 1) & (y <= 3) & (t.beira() > 0))      # a faixa, com os rebites
        t.cor(OURO[0], y == 4)
    if lado == "north":
        arco = (abs(x) < 4) & (y >= 5) & (abs(x) < y - 2.4)
        t.cor(OURO[0], (abs(x) < 5) & (y >= 4))
        t.cor(NEGRO, arco)
        t.cor(HOGLIN[1], arco & (y >= t.h - 2))                                    # o forro de couro, lá dentro
        t.tons(OURO, 3 - (y == 8), (x == 0) & (y >= 4) & (y <= 8))                 # o nasal, que desce da faixa
    amassado = {"north": t.w - 1 - t.x + t.y, "up": t.w - 1 - t.x + t.h - 1 - t.y, "west": t.x + t.y}.get(lado)
    if amassado is not None:                                 # o canto de cima, do lado de fora
        t.tons(OURO, 1, amassado < 5)
        t.tons(OURO, np.where(amassado == 5, 6, 0), (amassado == 5) | (amassado == 2) & (t.x % 2 == 0))


def lamina(t, lado, cubo):
    """A lâmina de ouro: o fio claro de um lado, o vinco no meio, e embaixo a quebra."""
    t.tons(OURO, 3 + (t.x < t.w / 2) + (t.ruido(2) > .7))
    t.cor(OURO[0], (t.x == 0) | (t.x == t.w - 1))
    t.tons(OURO, 1, t.x == t.w // 2)
    if lado not in ("up", "down"):
        t.tons(OURO, np.where(t.x % 2 == 0, 0, 6), t.y == t.h - 1)


def cabo(t, lado, cubo): t.tons(HOGLIN, 3 + (t.y % 2) * 2)


def corpo(estado="normal"):
    p, cara, sombrio = pele(estado), pele(estado, 4), pele(estado, 2)
    presa_dele, espada = {1: presa("ouro"), -1: presa("quebrada")}, ((0, 0, 32), (-9.6, 13, -9.7))
    return [
        osso("root", None, (0, 0, 0)),
        *[osso(f"leg_{n}", "root", (7.5 * s, 13, 0), [par(s, sombrio, [3.5, 3, -5], [7.7, 10.5, 10.5]), par(s, casco, [2.75, 0, -7], [9.5, 3.5, 12.8])]) for n, s in LADOS],
        osso("body", "root", (0, 13, 0), [                                             # o calção curto, para as pernas aparecerem, e o cinto de corrente por cima
            c(couro(barra=True), [-11.5, 10, -8.5], [23, 5.5, 17.5]), c(corrente, [-11.9, 12.2, -8.9], [23.8, 2.6, 18.3]), c(fivela, [-3, 9.6, -10.2], [6, 5.4, 1.5])]),
        osso("belly", "body", (0, 20, -2), [                                           # em degraus, para ficar redonda: ela passa por cima do cinto
            c(p, [-10.5, 13.5, -10], [21, 15.5, 19.5]), *dois(p, [10.5, 15.5, -7.5], [1.5, 11, 14]), c(barriga(estado, 3), [-9, 13, -14], [18, 15, 4]),
            c(barriga(estado), [-7, 14.5, -17], [14, 12, 3]), c(barriga(estado, umbigo=True), [-5, 16.2, -18.5], [10, 8, 1.5]), c(costas(estado), [-8.5, 14.5, 9.5], [17, 12.5, 2.5])]),
        osso("torso", "body", (0, 28, 0), [
            c(p, [-11, 27.5, -8], [22, 11, 16.5]), c(pele(estado, 4, sombra=29.8), [-9.5, 28.5, -11], [19, 6.5, 3]), c(sombrio, [-8.5, 38.5, -1], [17, 3, 9.5]),
            c(cerda, [-2.5, 41.5, -2.5], [5, 2, 11]), detalhe(c(cerda, [-2.5, 29, 8.5], [5, 14.5, 1.5]))]),          # a crina desce da nuca pelas costas
        osso("head", "torso", (0, 35, -6), [
            c(cara, [-9, 32.5, -14.5], [18, 11.5, 11.5], north=rosto(estado)), c(cara, [-10, 32.3, -13], [20, 5.2, 8]), c(testa(estado), [-9.4, 39.6, -15.2], [18.8, 2.6, 3]),
            silhueta(c(cerda, [-1.5, 44, -14], [3, 4.5, 5.5])), silhueta(c(cerda, [-1.5, 44, -8.5], [3, 3.3, 5.5]))]),           # o moicano, mais alto na testa
        osso("snout", "head", (0, 36, -14.5), [c(focinho(estado), [-4.5, 33.2, -17.5], [9, 4.3, 3.5])]),
        osso("jaw", "head", (0, 34, -6), [
            c(queixo(estado), [-8, 31, -16], [16, 3.2, 9]), *[silhueta(par(s, presa_dele[s], [6.3, 33.5, -17.2], [2, a, 2])) for s, a in ((1, 5.5), (-1, 3.5))]]),
        osso("ear_left", "head", (9, 43, -11.75), [                                     # a orelha rasgada: falta um dente na beira de fora, e da ponta pende a argola
            silhueta(c(orelha(estado), [9, 35, -12.5], [5.5, 8, 1.5])), silhueta(c(orelha(estado), [14.5, 39, -12.5], [2.5, 4, 1.5])), silhueta(c(orelha(estado), [14.5, 35, -12.5], [2.5, 2, 1.5])),
            detalhe(c(argola, [15.25, 31.9, -12.65], [3.5, 3.5, 1.3], (0, 0, ABRE), (17, 35.2, -12)))], (0, 0, -ABRE)),
        osso("ear_right", "head", (-9, 43, -11.75), [silhueta(c(orelha(estado), [-17, 35, -12.5], [8, 8, 1.5]))], (0, 0, ABRE)),
        *[osso(f"arm_{n}", "torso", (13.5 * s, 37, 0), [
            par(s, sombrio, [11, 33, -5.5], [7.5, 7.5, 11]), par(s, sombrio, [11.5, 24.5, -4.5], [6.5, 9, 9]), *([c(ouro, [11.1, 28, -4.9], [7.35, 2.4, 9.8])] if s > 0 else [])], (0, 0, -3 if s > 0 else 10)) for n, s in LADOS],
        *[osso(f"forearm_{n}", f"arm_{n}", (14.75 * s, 25.5, 0), [
            par(s, sombrio, [11.3, 15, -4.8], [7, 11, 9.6]), par(s, couro("linha"), [10.95, 16.5, -5.1], [7.7, 4.5, 10.2]), par(s, punho(estado, s < 0), [10.9, 8.5, -5.5], [8, 7.5, 10.5]),
            *([c(aneis, [10.75, 8.3, -5.75], [8.3, 2.6, 3.2])] if s > 0 else [])], (DOBRA * (s < 0), VIRA * (s < 0), 0)) for n, s in LADOS],
        osso("grip", "forearm_right", MAO, gira=EM_PE),
        osso("post", "grip", MAO, [
            c(caule, [MAO[0] - 2.75, MAO[1] - 20.8, -3], [5.5, 58.8, 5.5]), c(caule, [MAO[0] - 1.5, MAO[1] - 23.3, -1.75], [3, 2.5, 3]),
            c(placa, [MAO[0] - 8.5, MAO[1] + 22, -4.2], [15, 14, 1.2]), detalhe(c(fungo, [MAO[0] - 6.7, MAO[1] + 9, -2.2], [4, 2, 4]))], (0, 0, TOMBA)),
        osso("trophies", "body", (0, 13, -9.5), [
            c(elmo, [4, 3.7, -17.3], [8.5, 7.5, 7.5], (0, 0, 7)), detalhe(c(ouro, [5.5, 11.2, -16.05], [5.5, 1, 5], (0, 0, 7), (8.25, 7.45, -13.55))), detalhe(c(cabo, [-10.35, 10, -10.45], [1.5, 3.2, 1.5], *espada)), detalhe(c(ouro, [-13.1, 8.6, -10.7], [7, 1.4, 2], *espada)),
            detalhe(c(lamina, [-11.35, 1.6, -10.2], [3.5, 7, 1], *espada)), detalhe(c(lamina, [-11.35, -.4, -10.2], [1.75, 2, 1], *espada))])]


DOBRA = -78                                                  # o cotovelo direito dobrado para a frente: é a mão que segura o marco em pé
MAO = (-14.9, 12.25, -.25)                                     # o meio do punho direito, por onde o marco passa
VIRA = 18                                                    # e virado para fora: o marco fica ao lado dele, longe da orelha
EM_PE = (78.53, 6.12, -19.61)                                # o giro que desfaz o do braço: a mão segura o marco reto com o mundo, e ele gira nos eixos de sempre
TOMBA = -8                                                   # em pé, o marco pende para fora
ABRE = 30                                                    # quanto as orelhas abrem para os lados
CASCUDO, BARRIGADA, FINCAR, TACADA = 1.8, 2.0, 3.4, 2.0
O, UM = (0, 0, 0), (1, 1, 1)
VIRA_A_CABECA = "math.clamp(q.target_y_rotation, -35, 35) * 0.6"   # sem pescoço, a cabeça vira menos que a dos outros: a orelha não entra no ombro


def _no_cabo(giro, quanto):
    """Para a mão escorregar pelo marco: o deslocamento de `quanto` ao longo dele, quando ele está girado de `giro`."""
    return tuple(round(v, 2) for v in espelha(aplica(rotacao([a + b for a, b in zip(giro, (0, 0, TOMBA))]), (0, quanto, 0))))


def _treme(canal, *passos, fim):
    """A barriga (ou o que estiver pendurado) balança depois do tranco e vai parando. `passos`: (instante, valor)."""
    return chaves((0, O if canal != "scale" else UM), *passos, (fim, O if canal != "scale" else UM))


def movimentos():
    coca = "math.clamp(math.sin(q.anim_time * 18 - 30) * 43 - 41.67, 0, 1)"         # de vinte em vinte segundos, a mão esquerda vai coçar o lado da barriga
    abana = "math.max(0, math.sin(q.anim_time * 140) - 0.8)"

    def fica(folego, bufa, curva=0):
        """O corpo no lugar: respira pesado, `folego` graus por segundo, com a barriga indo e vindo. `bufa`: quando o focinho estufa e a cabeça dá um tranco. `curva`: o quanto ele se dobra para a frente."""
        return {
            "torso": {"rotation": [onda(1.2 + curva / 4, folego, 0, curva), 0, 0], "position": [0, onda(.3, folego, 30), 0]}, "belly": {"scale": [onda(.02, folego, 0, 1), onda(.025, folego, 0, 1), onda(.05, folego, 0, 1.01)]},
            "head": {"rotation": [f"q.target_x_rotation * 0.6 + {onda(1.2, folego, 200)} - {bufa} * 40", VIRA_A_CABECA, 0]}, "snout": {"scale": [f"1 + {bufa} * 1.6", f"1 + {bufa} * 1.6", f"1 + {bufa} * 2.4"]},
            "jaw": {"rotation": [onda(1.5, folego, 40, 1.5 + curva), 0, 0]}, "ear_left": {"rotation": [0, 0, f"{abana} * -90 + math.clamp(q.target_y_rotation, -35, 0) * 0.7"]},      # a orelha do lado para onde ele olha levanta, por cima do ombro
            "ear_right": {"rotation": [0, 0, "math.max(0, math.sin(q.anim_time * 140 + 70) - 0.8) * 90 + math.clamp(q.target_y_rotation, 0, 35) * 0.7"]},
            "trophies": {"rotation": [onda(4, 110, 0, -2), 0, onda(1.5, 75)]}, "arm_left": {"rotation": [onda(1.5, folego, 60), 0, onda(.8, folego)]}, "arm_right": {"rotation": [onda(-1, folego, 60), 0, 0]}}
    parado = {**fica(90, "math.max(0, math.sin(q.anim_time * 90) - 0.86)"),          # de quatro em quatro segundos ele bufa
              "arm_left": {"rotation": [f"{onda(1.5, 90, 60)} - {coca} * 24", 0, onda(.8, 90)]}, "forearm_left": {"rotation": [f"{coca} * (-24 + math.sin(q.anim_time * 700) * 4)", 0, f"{coca} * 12"]}}
    furioso = fica(160, "math.max(0, math.sin(q.anim_time * 180) - 0.8)", 4)         # na fúria não coça nada: arfa curvado, bufando sem parar. A mão esquerda fica livre para bater no peito
    volta = 26
    pisa = f"math.abs({passo(1, 0, volta)})"
    andar = {                                                # pisa duro e gingando: o corpo cai de um lado para o outro, e a barriga chega atrasada
        "body": {"position": [0, f"{pisa} * 1.4 - 0.5", 0], "rotation": [3, 0, passo(4.5, 0, volta)]}, "torso": {"rotation": [0, passo(9, 0, volta), passo(-2, 0, volta)]},
        "belly": {"scale": [1, f"1 + {passo(.035, 50, volta * 2)}", f"1 - {passo(.05, 50, volta * 2)}"], "rotation": [0, 0, passo(-2.5, -40, volta)]}, "head": {"rotation": [-3, passo(-7, 0, volta), passo(-2.5, 0, volta)]},
        **{f"leg_{n}": {"rotation": [passo(20 * s, 0, volta), 0, 0], "position": [0, f"math.max(0, {passo(2.6 * s, -90, volta)})", 0]} for n, s in LADOS},
        "arm_left": {"rotation": [passo(-26, 0, volta), 0, -7]}, "forearm_left": {"rotation": [f"math.min(0, {passo(-18, 0, volta)}) - 6", 0, 0]},
        "arm_right": {"rotation": [f"{passo(9, 0, volta)} - 8", 0, 3]}, "post": {"rotation": [f"{passo(-6, 0, volta)} + 4", 0, 0]},
        "trophies": {"rotation": [f"{passo(8, 70, volta * 2)} - 6", 0, passo(3, 0, volta)]},
        **{f"ear_{n}": {"rotation": [0, 0, passo(7 * s, 40, volta * 2)]} for n, s in LADOS}}
    cascudo = {                                              # o punho esquerdo sobe lá no alto e desce reto na cabeça de quem é menor
        "body": {"position": chaves((0, O), (.5, (0, 1, 1.5)), (.66, (0, -2, -2.5)), (.78, (0, -1.5, -2.5)), (1.2, (0, -1.6, -2.5)), (CASCUDO, O))},
        "torso": {"rotation": chaves((0, O), (.5, (-12, -16, 0)), (.66, (22, 14, 0)), (.76, (19, 14, 0)), (.9, (20, 14, 0)), (1.2, (20, 14, 0)), (CASCUDO, O))},
        "arm_left": {"rotation": chaves((0, O), (.5, (-168, 0, -6)), (.66, (-76, 0, 4)), (.76, (-83, 0, 4)), (.9, (-78, 0, 4)), (1.2, (-78, 0, 4)), (CASCUDO, O))},
        "forearm_left": {"rotation": chaves((0, O), (.5, (-36, 0, 0)), (.66, (-6, 0, 0)), (1.2, (-6, 0, 0)), (CASCUDO, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (12, 0, 0)), (.66, (-22, 0, 0)), (.76, (-19, 0, 0)), (.9, (-20, 0, 0)), (1.2, (-20, 0, 0)), (CASCUDO, O))},
        "head": {"rotation": chaves((0, O), (.5, (14, 12, 0)), (.66, (-23, -10, 0)), (1.2, (-21, -10, 0)), (CASCUDO, O))}, "jaw": {"rotation": chaves((0, O), (.5, (12, 0, 0)), (.66, O), (.9, (14, 0, 0)), (1.2, (12, 0, 0)), (CASCUDO, O))},
        "belly": {"scale": _treme("scale", (.6, UM), (.68, (1, .94, 1.08)), (.82, (1, 1.04, .96)), (.96, (1, .98, 1.03)), (1.1, UM), fim=CASCUDO)},
        "ear_left": {"rotation": chaves((0, O), (.22, (0, 0, -140)), (.6, (0, 0, -140)), (.72, (0, 0, -75)), (1.3, (0, 0, -75)), (CASCUDO, O))},      # fica em pé enquanto o braço sobe, e depois de lado, com o braço por baixo
        "trophies": {"rotation": _treme("rotation", (.5, (2, 0, 0)), (.68, (-24, 0, 0)), (.86, (2, 0, 0)), (1.02, (-12, 0, 0)), (1.2, O), fim=CASCUDO)}}
    barrigada = {                                            # joga o corpo para trás, dá um pulo para a frente de barriga, e ela fica balançando
        "root": {"position": chaves((0, O), (.6, (0, 0, 3)), (.76, (0, 1.5, -7)), (.86, (0, 0, -10)), (1.3, (0, 0, -10)), (BARRIGADA, O))},
        "body": {"rotation": chaves((0, O), (.6, (-12, 0, 0)), (.76, (-16, 0, 0)), (.86, (-13, 0, 0)), (1.05, (3, 0, 0)), (1.3, O), (BARRIGADA, O))},
        "belly": {"position": _treme("position", (.6, (0, 0, 1.5)), (.76, (0, 0, -4)), (.86, (0, 0, -5.5)), (1, (0, 0, 1)), (1.15, (0, 0, -1.5)), (1.3, (0, 0, .5)), (1.5, O), fim=BARRIGADA),
                  "scale": _treme("scale", (.6, (.97, 1.03, .92)), (.76, (1.03, .98, 1.12)), (.86, (1.04, .95, 1.2)), (1, (.98, 1.05, .93)), (1.15, (1.02, .98, 1.08)), (1.3, (.99, 1.01, .97)), (1.45, (1, 1, 1.02)), (1.6, UM), fim=BARRIGADA)},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.6, (-8, 0, 0)), (.76, (-26, 0, 0)), (.86, O), (1.3, O), (1.3 + k, (18, 0, 0)), (1.5 + k, O), (BARRIGADA, O)),
                        "position": chaves((0, O), (1.3, O), (1.3 + k, (0, 1.6, 0)), (1.5 + k, O), (BARRIGADA, O))} for n, k in (("left", .12), ("right", .36))},
        "arm_left": {"rotation": chaves((0, O), (.6, (-22, 0, -6)), (.76, (40, 0, -22)), (.86, (50, 0, -26)), (1.3, (10, 0, -8)), (BARRIGADA, O))}, "forearm_left": {"rotation": chaves((0, O), (.6, (-30, 0, 0)), (.86, (-12, 0, 0)), (1.3, O), (BARRIGADA, O))},
        "arm_right": {"rotation": chaves((0, O), (.6, (12, 0, 0)), (.76, (12, 0, 0)), (.86, (10, 0, 0)), (1.05, O), (BARRIGADA, O))}, "forearm_right": {"rotation": chaves((0, O), (.6, (-4, 0, 0)), (.76, (-16, 0, 0)), (.95, (-10, 0, 0)), (1.3, O), (BARRIGADA, O))},
        "head": {"rotation": chaves((0, O), (.6, (14, 0, 0)), (.76, (-4, 0, 0)), (.86, (-16, 0, 0)), (1.1, (-6, 0, 0)), (1.4, O), (BARRIGADA, O))}, "jaw": {"rotation": chaves((0, O), (.7, O), (.86, (18, 0, 0)), (1.2, (6, 0, 0)), (1.4, O), (BARRIGADA, O))},
        "trophies": {"rotation": _treme("rotation", (.6, (2, 0, 0)), (.8, (-36, 0, 0)), (1, (2, 0, 0)), (1.15, (-14, 0, 0)), (1.35, O), fim=BARRIGADA)}}
    bate = [(1.3 + .2 * k, k % 2 == 0) for k in range(7)]    # as pancadas no peito: o punho encosta e sai
    fincar_marco = {                                         # ergue o marco, crava no chão, e urra batendo no peito: daqui ninguém passa
        "body": {"position": chaves((0, O), (.5, (0, 1.2, 1)), (.68, (0, -2, -1)), (.8, (0, -1.2, -1)), (2.7, (0, -1.2, -1)), (FINCAR, O))},
        "torso": {"rotation": chaves((0, O), (.5, (-10, 0, 0)), (.68, (6, 0, 0)), (1.1, (-8, 0, 0)), (2.6, (-8, 0, 0)), (FINCAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-50, 0, 0)), (.68, (-10, 0, 0)), (1.1, (4, 0, 0)), (2.6, (4, 0, 0)), (FINCAR, O))}, "forearm_right": {"rotation": chaves((0, O), (.5, O), (.68, (26, 0, 0)), (2.7, (26, 0, 0)), (FINCAR, O))},
        "post": {"rotation": chaves((0, O), (.5, (60, 0, 0)), (.68, (-22, 0, 0)), (.74, (-22, 0, 4)), (.82, (-22, 0, -3)), (.9, (-22, 0, 2)), (1.1, (-22, 0, 0)), (2.7, (-22, 0, 0)), (FINCAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.5, (-30, 0, -10)), (.68, (30, 0, -14)), (1.05, (10, 0, -10)), *[(t, (-30, 20, -10) if perto else (-38, 8, -14)) for t, perto in bate], (2.7, (-10, 0, -6)), (FINCAR, O))},
        "forearm_left": {"rotation": chaves((0, O), (.5, (-20, 0, 0)), (.68, (-10, 0, 0)), (1.05, (-30, 0, 0)), *[(t, (-50 if perto else -34, 0, 0)) for t, perto in bate], (2.7, (-20, 0, 0)), (FINCAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (-10, 0, 0)), (.68, (16, 0, 0)), (1.1, (-28, 0, 0)), (1.5, (-28, 9, 0)), (1.9, (-28, -9, 0)), (2.3, (-28, 6, 0)), (2.6, (-24, 0, 0)), (FINCAR, O))},
        "jaw": {"rotation": chaves((0, O), (.9, O), (1.15, (24, 0, 0)), (2.5, (22, 0, 0)), (2.8, O), (FINCAR, O))},
        "belly": {"scale": _treme("scale", (.6, UM), (.7, (1, .95, 1.07)), (.85, (1, 1.03, .97)), (1.1, UM), *[(t + .04, (1, .96, 1.06) if perto else (1, 1.02, .98)) for t, perto in bate], (2.8, UM), fim=FINCAR)},
        **{f"ear_{n}": {"rotation": chaves((0, O), (1, O), (1.2, (0, -34 * s, -20 * s)), (2.5, (0, -30 * s, -18 * s)), (2.8, O), (FINCAR, O))} for n, s in LADOS},
        "trophies": {"rotation": _treme("rotation", (.6, O), (.74, (-22, 0, 0)), (.9, (2, 0, 0)), (1.1, O), *[(t + .06, (-12 if perto else 1, 0, 0)) for t, perto in bate], (2.8, O), fim=FINCAR)}}
    gira = ((0, 0), (.55, 1), (.75, -1.2), (.9, -1.36), (1.3, -1.28), (TACADA, 0))                # para a direita, e depois o corpo todo varre para a esquerda
    deita = ((0, O, 0), (.3, (50, 0, 40), 8), (.55, (94, 0, 98), 14), (.75, (90, 0, 98), 14), (1.3, (88, 0, 98), 14), (1.65, (45, 0, 40), 7), (TACADA, O, 0))
    tacada = {                                               # leva o marco deitado lá para trás, segura pela ponta, e varre a frente toda com a placa de pé, como uma pá de bater
        "root": {"rotation": chaves(*[(t, (0, 22 * k, 0)) for t, k in gira])},
        "body": {"rotation": chaves((0, O), (.55, (-4, 21, 0)), (.75, (8, -25, 0)), (.9, (8, -28, 0)), (1.3, (8, -27, 0)), (TACADA, O))},
        **{f"leg_{n}": {"rotation": chaves(*[(t, (0, 21 * k, 0)) for t, k in gira])} for n, _ in LADOS},     # os pés viram junto, embaixo do calção
        "torso": {"rotation": chaves((0, O), (.55, (0, 18, 0)), (.75, (4, -16, 0)), (1.3, (4, -14, 0)), (TACADA, O))}, "head": {"rotation": chaves((0, O), (.55, (0, -30, 0)), (.75, (0, 20, 0)), (1.3, (0, 18, 0)), (TACADA, O))},
        "arm_right": {"rotation": chaves((0, O), (.55, (-10, 50, 8)), (.75, (-25, -8, 10)), (.9, (-25, -12, 10)), (1.3, (-22, -10, 8)), (TACADA, O))},
        "forearm_right": {"rotation": chaves((0, O), (.55, (-6, 0, 0)), (.75, (20, 0, 0)), (1.3, (16, 0, 0)), (TACADA, O))},
        "post": {"rotation": chaves(*[(t, g) for t, g, _ in deita]), "position": chaves(*[(t, _no_cabo(g, q)) for t, g, q in deita])},
        "arm_left": {"rotation": chaves((0, O), (.55, (-24, 0, -30)), (.75, (30, 0, -40)), (1.3, (24, 0, -34)), (TACADA, O))}, "jaw": {"rotation": chaves((0, O), (.55, (10, 0, 0)), (.75, (6, 0, 0)), (1.3, (6, 0, 0)), (TACADA, O))},
        "belly": {"rotation": _treme("rotation", (.55, (0, -6, 0)), (.75, (0, 12, 0)), (.95, (0, -8, 0)), (1.15, (0, 4, 0)), (1.3, O), fim=TACADA)},
        **{f"ear_{n}": {"rotation": chaves((0, O), (.25, (0, 0, -75 * s)), (1.45, (0, 0, -75 * s)), (TACADA, O))} for n, s in LADOS},       # as duas levantam: os ombros sobem na varrida
        "trophies": {"rotation": _treme("rotation", (.55, (-6, 0, -10)), (.78, (-22, 0, 14)), (1, (0, 0, -8)), (1.2, (-8, 0, 4)), (1.4, O), fim=TACADA)}}
    return {"parado": sempre(parado), "furioso": sempre(furioso), "andar": sempre(andar), "cascudo": gesto(CASCUDO, cascudo), "barrigada": gesto(BARRIGADA, barrigada), "fincar_marco": gesto(FINCAR, fincar_marco), "tacada": gesto(TACADA, tacada)}


MOB = Mob(
    nome="piglin_parrudo", titulo={"pt_BR": "Piglin Parrudo", "en_US": "Burly Piglin"}, corpo=corpo, movimentos=movimentos, densidade=DENSIDADE, estados=("normal", "furia"),
    faz="O valentão dos piglins. Bate nos próprios companheiros e finca o marco no chão que diz que é dele.", no_estado={"fincar_marco": "furia"}, repouso={"furia": "furioso"}, passeio={"furia": "andar"},
    acoes={"cascudo": (CASCUDO, "minecraft:gold_ingot"), "barrigada": (BARRIGADA, "minecraft:leather"), "fincar_marco": (FINCAR, "minecraft:crimson_fungus"), "tacada": (TACADA, "minecraft:golden_axe")},
    melhor={"cascudo": .28, "barrigada": .43, "fincar_marco": .5, "tacada": .44},
    ovo=("#B2564E", "#F2C240"), caixa=(1.6, 2.6), limites=(9.8, 5.6, 2.4), vida=60)
