"""Golem de Esponja: uma esponja-barril com pernas de coral, braços de prismarinho e uma tromba de náutilo. Bebe a caverna alagada inteira e espreme onde você mandar.

O corpo são quatro camadas, uma presa na outra: girando um pouco cada uma, ele se torce como um pano. No estado `encharcado` ele fica inchado, com água e um peixe
no buraco de cima, e anda de outro jeito. As seis gotas descansam escondidas no meio do corpo."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import campo, liso, onde

SECA = [(118, 96, 28), (156, 132, 38), (190, 168, 52), (214, 196, 68), (230, 216, 92), (242, 232, 128), (250, 244, 168)]
MOLHADA = [(78, 82, 34), (106, 112, 42), (132, 140, 50), (154, 162, 62), (174, 182, 80), (194, 202, 106), (212, 220, 142)]
PRISMA = [(30, 62, 60), (46, 90, 84), (66, 122, 112), (90, 152, 138), (120, 182, 164), (160, 212, 194), (200, 236, 222)]
CORAL = [(122, 26, 70), (168, 42, 96), (206, 68, 126), (232, 108, 158), (246, 156, 192), (252, 200, 220)]
NAUTILO = [(120, 46, 30), (182, 78, 44), (216, 116, 72), (232, 206, 176), (246, 232, 210), (252, 246, 232)]
AGUA = [(30, 70, 170), (42, 98, 206), (66, 132, 232), (112, 174, 246), (186, 222, 255)]
PEPINO = [(58, 82, 24), (92, 120, 34), (132, 158, 52)]
LUZ_VERDE = [(150, 200, 60), (212, 240, 120), (246, 255, 206)]
PEIXE = [(196, 78, 14), (240, 120, 26), (252, 160, 60)]
NEGRO = (20, 26, 30)
LADOS = (("left", 1), ("right", -1))


def esponja(estado):
    """Poros fundos com a beira clara, como o bloco do jogo. Molhada, escurece de baixo para cima."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        tabela = MOLHADA if estado == "encharcado" else SECA
        a, b = campo(x, y, z, 1.7, 2), campo(x, y, z, 4, 8)
        t.tons(tabela, 3 + (b > .5) + (a > .68) + (lado == "up") - (lado == "down") - (y < 12) * (estado == "encharcado"))
        t.moldura(tabela)
        dentro = t.beira() > 0
        t.tons(tabela, 5, (a < .38) & dentro)
        t.tons(tabela, 1, (a < .33) & dentro)
        t.tons(tabela, 0, (a < .25) & dentro)
        if estado == "encharcado":
            t.tons(AGUA, 2 + (t.grao() > .5), (campo(x, y * .5, z, 1.3, 20) > .8) & dentro)
    return pinta


def prismarinho(t, lado, cubo):
    """Tijolo de prismarinho: fiadas com a junta escura."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.6, 3)
    t.tons(PRISMA, 2 + (a > .38) + (a > .58) + (a > .74) + (lado == "up") - (lado == "down"))
    t.moldura(PRISMA)
    if lado not in ("up", "down") and t.h > 8:
        fila = t.y // 5
        t.cor(PRISMA[0], (t.y % 5 == 4) | ((t.x + fila % 2 * 4) % 9 == 8))


def coral(t, lado, cubo):
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.1, 6)
    t.tons(CORAL, 1 + (a > .32) + (a > .5) + (a > .68) + (lado == "up"))
    if min(t.w, t.h) >= 5:
        t.cor(CORAL[0], t.beira() == 0)


def mascara(t, lado, cubo):
    """Os olhos redondos no visor de prismarinho."""
    prismarinho(t, lado, cubo)
    if lado != "north":
        return
    x, y, _ = onde(t, lado, cubo)
    longe = np.hypot(abs(x) - 4, y - 24)
    t.cor(PRISMA[0], longe < 2.7)
    t.cor((236, 248, 244), longe < 2.2)
    t.tons([(24, 120, 130), (60, 200, 200), (190, 255, 246)], 1 + (longe < .5), longe < 1.6, luz=True)
    t.cor(NEGRO, (np.hypot(abs(x) - 3.7, y - 23.9) < .8))
    t.cor((255, 255, 255), (abs(abs(x) - 4.6) < .3) & (abs(y - 24.9) < .3))
    t.cor(PRISMA[5], (abs(x) > 1.6) & (abs(x) < 6.4) & (y > 26.4) & (y < 26.9))


def nautilo(t, lado, cubo):
    """Listras de concha, atravessadas."""
    x, y, z = onde(t, lado, cubo)
    faixa = ((y * .8 + z * .6 + abs(x) * .25) % 2.6) < 1.2
    t.tons(NAUTILO, np.where(faixa, 1 + (t.y < t.h / 2), 3 + (t.y < t.h / 2)) + (lado == "up"))
    t.cor(NAUTILO[0], (t.beira() == 0) & ((lado != "up") | (t.y == 0)))


def bocal(t, lado, cubo):
    t.cor(NAUTILO[4], t.x >= 0)
    t.cor(NAUTILO[0], t.beira() == 0)
    t.cor(NEGRO, t.beira() >= 2)


def poco(t, lado, cubo):
    t.cor(NEGRO, t.x >= 0)
    t.cor((52, 48, 26), t.ruido(2) > .6)


def agua(t, lado, cubo):
    a = t.ruido(2.6, 1.6)
    t.tons(AGUA, 1 + (a > .4) + (a > .62) + (a > .78) + (lado == "up"))


def luz(t, lado, cubo): t.tons(LUZ_VERDE, 1 + (lado == "up"), luz=True)


def peixe(t, lado, cubo):
    t.tons(PEIXE, 1 + (t.ruido(2) > .5) + (lado == "up"))
    if t.w >= 5 and lado in ("east", "west"):
        t.cor((250, 250, 246), (t.x == 3) | (t.x == 7))
        t.cor(NEGRO, (t.x == (t.w - 2 if lado == "east" else 1)) & (t.y == 1))


def tubo(estado):
    """Um tubo de esponja, com o furo na ponta."""
    fora = esponja(estado)

    def pinta(t, lado, cubo):
        fora(t, lado, cubo)
        t.cor(NEGRO, t.beira() >= 2)
    return pinta


def _pepino(x, y, z, alto, gira=None):
    return [detalhe(c(liso(PEPINO, 1), [x, y, z], [2, alto, 2], gira, [x + 1, y, z + 1])), detalhe(c(luz, [x + .4, y + alto, z + .4], [1.2, .9, 1.2], gira, [x + 1, y, z + 1]))]


GOTAS = tuple((x, y, z) for y in (12, 16) for x, z in ((-3.5, -1.5), (0, 2), (3.5, -1.5)))


def corpo(estado="seco"):
    e, furo = esponja(estado), tubo(estado)
    return [
        osso("root", None, (0, 0, 0)),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "root", (4.4 * s, 8, 0), [par(s, coral, [1.8, 2.4, -2.7], [5.2, 6.4, 5.4])]), osso(f"foot_{n}", f"leg_{n}", (4.4 * s, 2.6, 0), [par(s, prismarinho, [1.1, 0, -5.4], [6.6, 2.8, 8.8])]))],
        osso("body", "root", (0, 8, 0)),
        osso("layer_1", "body", (0, 8, 0), [c(e, [-7.5, 7.4, -6.2], [15, 6.4, 12.4])]),
        osso("layer_2", "layer_1", (0, 13.5, 0), [c(e, [-9.2, 13.4, -7.5], [18.4, 7, 15]), *[silhueta(c(e, [x, y, 7.3], [4.6, 4.6, 3], south=furo)) for x, y in ((-6.6, 14.6),)]]),
        osso("layer_3", "layer_2", (0, 20.2, 0), [c(e, [-8.7, 20.1, -7.1], [17.4, 7, 14.2]), c(mascara, [-7.2, 20.9, -8.6], [14.4, 6.4, 2]), silhueta(c(e, [1.4, 21, 7], [5, 5, 3.4], south=furo))]),
        osso("layer_4", "layer_3", (0, 27, 0), [
            *[c(e, [-7.6, 26.9, z], [15.2, 5.2, 2.7]) for z in (-6, 3.3)], *dois(e, [4.9, 26.9, -3.4], [2.7, 5, 6.8]), c(poco, [-5, 26.6, -3.5], [10, 1.2, 7]),
            *_pepino(4.6, 31.8, -5.4, 2.6), *_pepino(6, 31.7, -2.6, 1.6), *_pepino(-7, 31.8, 3.4, 3.2),
            *[silhueta(c(coral, [x, y, z], [1.3, a, 1.3], (0, 0, g))) for x, y, z, a, g in ((-6.6, 31.4, -4.7, 6.4, 8), (-8, 31.4, -3.4, 4.2, 30), (-4.8, 31.4, -4.8, 4, -18))]]),
        osso("water", "layer_4", (0, 30.4, 0), [c(agua, [-4.95, 28.4, -3.45], [9.9, 2.2, 6.9])]),
        osso("fish", "water", (0, 31.6, 0), [detalhe(c(peixe, [2, 30.2, -2.6], [1.6, 2.6, 4.4])), detalhe(c(liso(PEIXE, 1), [2.5, 30.5, 1.7], [.6, 2.2, 1.7]))]),
        osso("trunk", "layer_3", (0, 21.4, -8), [c(nautilo, [-2.2, 18.8, -12.2], [4.4, 4.4, 4.4])]),
        osso("trunk_2", "trunk", (0, 19.8, -11), [c(nautilo, [-1.8, 14.2, -12.8], [3.6, 5.8, 3.6])]),
        osso("trunk_3", "trunk_2", (0, 14.6, -11), [c(nautilo, [-2.6, 12.2, -13.6], [5.2, 2.4, 5.2], down=bocal)]),
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "layer_2", (10.4 * s, 18.6, 0), [par(s, prismarinho, [8.6, 15.4, -3.1], [5.6, 5.8, 6.2]), par(s, coral, [10, 10.8, -1.6], [3.4, 5, 3.2])], (0, 0, -7 * s)),
            osso(f"forearm_{n}", f"arm_{n}", (11.7 * s, 11.6, 0), [par(s, e, [8, 4.2, -3.8], [7.4, 8, 7.6]), par(s, prismarinho, [8.7, 1.4, -3.1], [6, 3.2, 6.2])], (-12, 0, 0)))],
        *[osso(f"drop_{i}", "root", p, [detalhe(c(agua, [p[0] - .8, p[1] - 1.1, p[2] - .8], [1.6, 2.2, 1.6]))]) for i, p in enumerate(GOTAS)]]


BEBER, ESGUICHAR, ESPREMER = 3.6, 2.8, 4.0
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
CHEIO, ALTO = 1.34, 1.2                                     # quanto ele incha para os lados e para cima
CAMADAS = ("layer_2", "layer_3", "layer_4")


def movimentos():
    parado = {                                               # leve e molenga: a tromba balança e as camadas respiram uma depois da outra
        "layer_1": {"rotation": [onda(1.2, 70), 0, onda(1.4, 45)]}, **{o: {"rotation": [onda(1.2, 70, -40 * k), "math.clamp(q.target_y_rotation, -45, 45) * 0.16", onda(1.4, 45, -40 * k)], "scale": [onda(.012, 90, -60 * k, 1), 1, onda(.012, 90, -60 * k, 1)]} for k, o in enumerate(CAMADAS, 1)},
        "trunk": {"rotation": [onda(5, 80), onda(8, 50), 0]}, "trunk_2": {"rotation": [onda(8, 80, -50), 0, onda(6, 50, -40)]}, "trunk_3": {"rotation": [onda(8, 80, -90), 0, 0]}, **{f"arm_{n}": {"rotation": [onda(3, 70, 60), 0, onda(-2 * s, 70)]} for n, s in LADOS}}
    cheio = {                                                # pesado: tudo balança com a água dentro, e o peixe dá voltas no buraco
        "body": {"scale": [onda(.02, 110, 0, CHEIO), onda(.02, 110, 180, ALTO), onda(.02, 110, 0, CHEIO)]}, "layer_1": {"rotation": [onda(1.6, 55), 0, onda(2, 38)]}, **{o: {"rotation": [onda(1.6, 55, -50 * k), 0, onda(2, 38, -50 * k)]} for k, o in enumerate(CAMADAS, 1)},
        "trunk": {"rotation": [onda(4, 60), onda(5, 40), 0]}, "trunk_2": {"rotation": [onda(6, 60, -50), 0, 0]}, "water": {"rotation": [onda(3, 110), 0, onda(3, 76)]}, "fish": {"rotation": [0, "q.anim_time * -80", 0], "position": [0, onda(.7, 160), 0]},
        **{f"arm_{n}": {"rotation": [onda(3, 55, 60), 0, onda(-3 * s, 55, 0, -20 * s)]} for n, s in LADOS}}

    def pernas(quanto, sobe, volta):
        return {**{f"leg_{n}": {"rotation": [passo(quanto * s, 0, volta), 0, 0], "position": [0, f"math.max(0, {passo(sobe * s, -90, volta)})", 0]} for n, s in LADOS}, **{f"foot_{n}": {"rotation": [passo(-quanto * .6 * s, 0, volta), 0, 0]} for n, s in LADOS}}
    andar = {                                                # saltitante, quicando em cada passo
        **pernas(34, 1.6, 60), "body": {"position": [0, f"math.abs({passo(1.8, 0, 60)})", 0], "scale": [1, f"math.abs({passo(.06, 0, 60)}) + 0.97", 1]}, "layer_1": {"rotation": [3, passo(7, 0, 60), passo(3, 0, 60)]}, "layer_3": {"rotation": [0, passo(-7, 0, 60), passo(-3, 0, 60)]},
        "trunk_2": {"rotation": [passo(16, 40, 60), 0, passo(12, 0, 60)]}, **{f"arm_{n}": {"rotation": [passo(-34 * s, 0, 60), 0, 0]} for n, s in LADOS}}
    arrastar = {                                             # gingado de quem está pesado demais: o corpo vai todo para um lado, depois para o outro
        **pernas(17, 1.2, 40), "body": {"rotation": [0, 0, passo(8, 0, 40)], "position": [passo(1.6, 0, 40), 0, 0]}, **{o: {"rotation": [0, 0, passo(-3 * k, -50, 40)]} for k, o in enumerate(CAMADAS, 1)}, "water": {"rotation": [0, 0, passo(-8, 30, 40)]},
        "trunk_2": {"rotation": [0, 0, passo(16, -60, 40)]}, **{f"arm_{n}": {"rotation": [passo(-14 * s, 0, 40), 0, f"{passo(6, 0, 40)} + {-7 * s}"]} for n, s in LADOS}}

    murcho = (1 / CHEIO, 1 / ALTO, 1 / CHEIO)
    goles = [.9 + .42 * k for k in range(5)]

    def incha(k): return tuple(m + (1 - m) * k / 5 for m in murcho)
    def gole(atraso, quanto): return {"scale": chaves((0, UM), *[p for t in goles for p in ((t + atraso, UM), (t + atraso + .12, quanto), (t + atraso + .24, UM))], (BEBER, UM))}
    beber = {                                                # põe a tromba no chão e engole: cada gole sobe pela tromba, e o corpo incha junto
        "body": {"scale": chaves((0, murcho), (.9, murcho), *[p for k, t in enumerate(goles) for p in ((t + .22, tuple(v * 1.05 for v in incha(k + 1))), (t + .4, incha(k + 1)))], (3.3, UM), (BEBER, UM))},
        "layer_1": {"rotation": chaves((0, O), (.6, (14, 0, 0)), (2.9, (12, 0, 0)), (3.2, (-6, 0, 0)), (BEBER, O))}, "layer_3": {"rotation": chaves((0, O), (.6, (14, 0, 0)), (2.9, (12, 0, 0)), (3.2, (-5, 0, 0)), (BEBER, O))}, "trunk": {"rotation": chaves((0, O), (.6, (-6, 0, 0)), (2.9, (-6, 0, 0)), (3.2, (-20, 0, 0)), (BEBER, O))},
        "trunk_2": {"rotation": chaves((0, O), (.6, (-18, 0, 0)), (2.9, (-16, 0, 0)), (BEBER, O)), "scale": chaves((0, UM), (.6, (1, 1.36, 1)), *[p for t in goles for p in ((t + .1, (1.24, 1.36, 1.24)), (t + .24, (1, 1.36, 1)))], (3, (1, 1.3, 1)), (3.3, UM), (BEBER, UM))},
        "trunk_3": gole(0, (1.25, .86, 1.25)), "layer_3 ": None, **{f"arm_{n}": {"rotation": chaves((0, (0, 0, 20 * s)), (.6, (-24, 0, 14 * s)), (2.9, (-14, 0, 0)), (BEBER, O))} for n, s in LADOS}}
    del beber["layer_3 "]

    tiros = [.75 + .22 * k for k in range(6)]

    def jato(i, p):
        """Sai da ponta da tromba erguida e cai lá na frente."""
        t0, de, ate = tiros[i], (-p[0], 29.5 - p[1], -21 - p[2]), ((i % 3 - 1) * 5 - p[0], 1 - p[1], -42 - (i % 2) * 4 - p[2])
        voo = [(t0 + .01 + .6 * u, tuple(a + (b - a) * u for a, b in zip(de, ate))) for u in (0, .25, .5, .75, 1)]
        voo = [(t, (x, y + 16 * u * (1 - u), z)) for (t, (x, y, z)), u in zip(voo, (0, .25, .5, .75, 1))]
        return {"position": retas((0, O), (t0, O), *voo, (t0 + .72, voo[-1][1]), (t0 + .73, O), (ESGUICHAR, O)), "scale": retas((0, UM), (t0, UM), (t0 + .1, (1.7, 1.7, 1.7)), (t0 + .6, (1.5, 1.5, 1.5)), (t0 + .7, (2.4, .3, 2.4)), (t0 + .73, SOME), (t0 + .8, UM), (ESGUICHAR, UM))}
    coice = [p for t in tiros for p in ((t, (-10, 0, 0)), (t + .08, (-15, 0, 0)))]
    esguichar = {                                            # ergue a tromba e esguicha, com um coice em cada jato
        "layer_1": {"rotation": chaves((0, O), (.5, (6, 0, 0)), *coice, (2.3, (-6, 0, 0)), (ESGUICHAR, O))}, "body": {"scale": chaves((0, UM), (.5, (1.06, 1.04, 1.06)), *[(t, (1.03 - .015 * i, 1.03, 1.03 - .015 * i)) for i, t in enumerate(tiros)], (2.2, (.95, .97, .95)), (ESGUICHAR, UM))},
        "trunk": {"rotation": chaves((0, O), (.5, (-10, 0, 0)), (.75, (-26, 0, 0)), (2.1, (-26, 0, 0)), (ESGUICHAR, O))}, "trunk_2": {"rotation": chaves((0, O), (.5, (20, 0, 0)), (.75, (-74, 0, 0)), (2.1, (-74, 0, 0)), (ESGUICHAR, O))}, "trunk_3": {"scale": chaves((0, UM), *[p for t in tiros for p in ((t, (1.3, .9, 1.3)), (t + .12, UM))], (ESGUICHAR, UM))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.5, (10, 0, 0)), (.75, (24, 0, -16 * s)), (2.1, (22, 0, -14 * s)), (ESGUICHAR, O))} for n, s in LADOS}, **{f"drop_{i}": jato(i, p) for i, p in enumerate(GOTAS)}}

    def pinga(i, p):
        """Espirra do lado do corpo torcido e escorre para o chão."""
        a, t0 = np.radians(60 * i + 20), 1.15 + .17 * i
        fora, chao = (13 * np.cos(a) - p[0], 1, 13 * np.sin(a) - p[2]), (20 * np.cos(a) - p[0], .8 - p[1], 20 * np.sin(a) - p[2])
        fora, chao = (tuple(float(v) for v in q) for q in (fora, chao))
        return {"position": retas((0, O), (t0, O), (t0 + .12, fora), (t0 + .5, chao), (t0 + 1, chao), (t0 + 1.01, O), (ESPREMER, O)), "scale": retas((0, UM), (t0, UM), (t0 + .12, (2, 2, 2)), (t0 + .48, (2, 2, 2)), (t0 + .56, (4.4, .25, 4.4)), (t0 + .98, (5, .1, 5)), (t0 + 1.01, SOME), (t0 + 1.1, UM), (ESPREMER, UM))}
    torce = {o: {"rotation": chaves((0, O), (.5, O), (1.1, (0, 30, 0)), (1.6, (0, 34, 0)), (2.3, (0, 38, 0)), (2.65, (0, -16, 0)), (2.9, (0, 9, 0)), (3.15, (0, -5, 0)), (3.4, O), (ESPREMER, O))} for o in CAMADAS}
    espremer = {                                             # se abraça e torce uma camada de cada vez; a água sai toda, e ele destorce de uma vez só
        "body": {"scale": chaves((0, (CHEIO, ALTO, CHEIO)), (.5, (CHEIO, 1.06, CHEIO)), (1.1, (1.06, 1.16, 1.06)), (1.6, (.92, 1.2, .92)), (2.3, (.8, 1.24, .8)), (2.65, (1.12, .92, 1.12)), (2.9, (.95, 1.05, .95)), (3.2, UM), (ESPREMER, UM))}, **torce,
        **{f"arm_{n}": {"rotation": chaves((0, (0, 0, -20 * s)), (.5, (-60, 0, -30 * s)), (1, (-70, 0, 26 * s)), (2.3, (-74, 0, 34 * s)), (2.65, (-20, 0, -50 * s)), (3.1, (0, 0, -14 * s)), (ESPREMER, O))} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": chaves((0, O), (.5, O), (1, (-20, 0, 30 * s)), (2.3, (-20, 0, 34 * s)), (2.65, O), (ESPREMER, O))} for n, s in LADOS},
        "trunk": {"rotation": chaves((0, O), (1.1, (-14, 0, 0)), (2.3, (-34, 0, 0)), (2.7, (20, 0, 0)), (3, (-8, 0, 0)), (ESPREMER, O))}, "trunk_2": {"rotation": chaves((0, O), (1.1, (-20, 0, 0)), (2.3, (-60, 0, 0)), (2.7, (30, 0, 0)), (3, (-12, 0, 0)), (ESPREMER, O))}, **{f"drop_{i}": pinga(i, p) for i, p in enumerate(GOTAS)}}
    return {"parado": sempre(parado), "andar": sempre(andar), "cheio": sempre(cheio), "arrastar": sempre(arrastar), "beber": gesto(BEBER, beber), "esguichar": gesto(ESGUICHAR, esguichar), "espremer": gesto(ESPREMER, espremer)}


MOB = Mob(
    nome="golem_de_esponja", titulo={"pt_BR": "Golem de Esponja", "en_US": "Sponge Golem"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("seco", "encharcado"), repouso={"encharcado": "cheio"}, passeio={"encharcado": "arrastar"},
    faz="Entra na caverna alagada e bebe a água toda. Fica enorme e pesado, e depois se torce e espreme tudo onde você mandar.", no_estado={"beber": "encharcado", "esguichar": "encharcado"}, esconde={"seco": ("water", "fish")},
    acoes={"beber": (BEBER, "minecraft:water_bucket"), "esguichar": (ESGUICHAR, "minecraft:prismarine_shard"), "espremer": (ESPREMER, "minecraft:bucket")},
    melhor={"beber": .55, "esguichar": .56, "espremer": .52}, ovo=("#CCB844", "#3F8A7E"), caixa=(1.5, 2), limites=(7, 4.5, 1.6), vida=40)
