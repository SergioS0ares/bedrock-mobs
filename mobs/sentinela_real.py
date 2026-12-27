"""Sentinela Real: uma armadura de placas completa, de guarda com a espada no ombro. A alma violeta só aparece na fresta do elmo, na gola e dentro das peças.

Tem as peças de uma armadura de verdade: elmo de viseira em bico, gorjal, ombreiras em lâminas, peitoral com quilha, cota de malha nas juntas, saiote,
escarcelas, cotoveleiras, manoplas, joelheiras e sapatos de bico. Cada uma é um osso solto do corpo: na luta, dá para esconder uma por uma quando ele
apanha, e entregar o item dela para quem bateu."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre
from .tinta import COURO, liso, onde

ACO = [(28, 31, 42), (50, 56, 72), (78, 87, 106), (110, 121, 142), (146, 158, 178), (188, 199, 214), (232, 238, 246)]
MALHA = [(20, 22, 30), (40, 44, 56), (66, 72, 88), (104, 112, 130)]
LATAO = [(74, 46, 22), (114, 76, 34), (156, 110, 50), (196, 148, 70), (228, 186, 104), (250, 222, 154), (255, 242, 200)]
ALMA = [(44, 14, 82), (82, 28, 142), (130, 56, 206), (178, 100, 246), (220, 164, 255), (248, 232, 255)]
MANTO = [(34, 14, 46), (52, 22, 70), (74, 34, 98), (100, 50, 128), (132, 74, 160)]
NEGRO = (12, 10, 18)


def placa(friso=False, tom=0, sombra=False):
    """Aço polido e curvo: um brilho em pé, a quina escura, e a borda virada embaixo. `friso`: um fio de latão na borda. `sombra`: a peça de cima faz sombra nela."""
    def pinta(t, lado, cubo):
        a = t.ruido(4)
        if lado in ("up", "down"):
            t.tons(ACO, (4 if lado == "up" else 1) + tom + (a > .6) - (t.beira() < 1))
            return
        u = (t.x + .5) / t.w
        luz = abs(u - (.36 if lado in ("north", "south") else .5))
        t.tons(ACO, 2 + tom + (luz < .32) + (luz < .2) + (luz < .09) - (u > .84) - (u < .08) + (a > .7) - (a < .2))
        if t.h >= 4:
            t.tons(ACO, 4 + tom + (luz < .3), t.y == t.h - 2)          # a borda virada pega luz, e embaixo dela fica o escuro do vão
            t.tons(LATAO if friso else ACO, (2 + (luz < .34) + (luz < .16)) if friso else 0, t.y == t.h - 1)
        if sombra:
            t.tons(ACO, 1, t.y == 0)
    return pinta


def malha(t, lado, cubo):
    """Cota de malha: anéis em xadrez, com um ponto de luz em cada um."""
    t.tons(MALHA, 1 + (t.x + t.y) % 2 + ((t.x % 4 == 0) & (t.y % 2 == 0)) * 1)
    t.tons(MALHA, 0, (t.y % 2 == 1) & (t.x % 2 == 0))


def oco(t, lado, cubo):
    """O lado de dentro de uma peça: a borda de aço, o escuro, e a alma no fundo."""
    t.tons(ALMA, 1 + (t.ruido(2.5) > .5), t.beira() >= 2, luz=True)
    t.cor(NEGRO, t.beira() < 2)
    t.cor(ACO[3], t.beira() == 0)


def alma(t, lado, cubo):
    """Fogo violeta: claro no meio e desfeito nas beiras."""
    a, longe = t.ruido(2, 3.4), abs(t.x - (t.w - 1) / 2) / t.w
    t.tons(ALMA, 1 + (a > .3) + (a > .55) + (longe < .3), luz=True)


def peito(t, lado, cubo):
    """Metade do peitoral: a quilha clara no meio, escurecendo para o lado, e as caneluras que abrem da cintura para os ombros."""
    if lado != "north":
        return placa(True)(t, lado, cubo)
    x = abs(onde(t, lado, cubo)[0])
    t.tons(ACO, 4 - (x > 1.6) - (x > 3.4) - (x > 4.8) + (t.y < 3) - (t.y > t.h - 5))
    vira = (lambda k: k) if x[0, 0] < x[0, -1] else (lambda k: t.w - 1 - k)
    for desvio, tom in ((0, 1), (1, 5)):                    # em pontos, a partir da quilha
        t.tons(ACO, tom, t.forma([(vira(3 + desvio), t.h - 4), (vira(5 + desvio), 6), (vira(8 + desvio), 3)], True))
    t.tons(ACO, 6 - (t.y > t.h * .5), x < .6)
    t.tons(LATAO, 3 + (x < 3), t.y <= 0)
    t.tons(ACO, 1, t.y == 1)
    t.tons(ACO, 5, t.y == t.h - 2)
    t.tons(LATAO, 2 + (x < 3), t.y == t.h - 1)


def viseira(t, lado, cubo):
    """Metade da viseira: a fresta com a luz da alma, e embaixo os furos de respirar."""
    placa(True, 1)(t, lado, cubo)
    if lado != "north":
        return
    x = abs(onde(t, lado, cubo)[0])
    t.tons(ACO, 5 - (x > 1.4) - (x > 2.8), t.y < t.h - 1)
    t.tons(ACO, 6, t.y == 1)
    t.cor(NEGRO, (t.y >= 2) & (t.y <= 4) & (x < 3.7))
    t.tons(ALMA, 4 + (x > 1.4) * (x < 2.4), (t.y == 3) & (x > .7) & (x < 3.1), luz=True)
    t.tons(ALMA, 2, (t.y == 2) & (x > 1.4) & (x < 3.1), luz=True)
    t.cor(NEGRO, (t.y >= 6) & (t.y <= 8) & (((x > .9) & (x < 1.5)) | ((x > 1.9) & (x < 2.5))))
    t.tons(ACO, 6, (x < .5) & (t.y > 4) & (t.y < t.h - 1))


def manopla(t, lado, cubo):
    """A mão de aço: as lâminas dos nós dos dedos, e os dedos riscados embaixo."""
    placa()(t, lado, cubo)
    if lado == "down":
        t.tons(ACO, 2 + (t.y % 2))
    elif lado != "up":
        t.tons(ACO, 1, (t.y == 2) | ((t.y > 2) & (t.x % 2 == 1)))
        t.tons(ACO, 5, (t.y == 1) & (t.x > 0) & (t.x < t.w - 1))


def pano(t, lado, cubo):
    """O manto: dobras em pé, mais escuro embaixo."""
    dobra = np.sin((t.x + cubo["origin"][0] * 2) * .9)
    t.tons(MANTO, 2 + (dobra > .3) - (dobra < -.5) - (t.y > t.h * .75) + (t.ruido(3) > .75))
    t.cor(MANTO[0], t.x == 0)


def tabardo(t, lado, cubo):
    """O pano da frente, com a chama do brasão em latão."""
    pano(t, lado, cubo)
    if lado == "north" and t.h > 8:
        meio = abs(t.x - (t.w - 1) / 2)
        t.tons(LATAO, 3 + (t.y < 6), (meio + abs(t.y - 6) * .7 < 2.4) & ~((meio < 1) & (t.y > 5)))
        t.tons(LATAO, 2, t.y == t.h - 1)


def lamina(t, lado, cubo):
    """Aço claro nos fios e um canal no meio, com um resto da alma escorrendo por dentro."""
    if lado in ("east", "west"):
        meio = abs(t.x - (t.w - 1) / 2)
        t.tons(ACO, 4 + (meio > t.w * .3) + (meio > t.w * .42) - (t.ruido(4) > .7))
        t.cor(ACO[2], meio < 1.1)
        t.tons(ALMA, 2 + (t.ruido(1.5, 4) > .5), (meio < 1.1) & (t.ruido(2, 6) > .45), luz=True)
    else:
        t.tons(ACO, 6)


LADOS = (("left", 1), ("right", -1))
latao = liso(LATAO, 3)
BRACO, PUNHO = -82, 78                                       # o braço direito dobrado, com a espada em pé encostada no ombro, como um sentinela


def corpo(estado=None):
    p, f, s_ = placa(), placa(True), placa(sombra=True)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 17, 0)),
        osso("soul", "body", (0, 28, 0), [c(alma, [-1.6, 28.1, -1.6], [3.2, 3.2, 3.2])]),
        osso("chest", "body", (0, 19, 0), [
            c(p, [-5, 20.6, -2.6], [10, 7.5, 5.8], up=malha, down=oco), *[par(s, peito, [-.1, 20.2 - .03 * (s < 0), -4.7], [5.5, 7.4 + .06 * (s < 0), 2.4], [0, -15, 0], [0, 24, -4.7]) for _, s in LADOS],
            c(s_, [-3.9, 17.3, -2.4], [7.8, 3.7, 4.9], down=oco), c(f, [-3.3, 27.6, -3], [6.6, 1.8, 6], up=oco)]),
        osso("hips", "body", (0, 17, 0), [
            c(p, [-4.3, 16.1, -2.8], [8.6, 1.9, 5.7], up=oco), c(p, [-4.8, 14.6, -3.2], [9.6, 1.9, 6.5]), c(f, [-5.3, 13.1, -3.6], [10.6, 1.9, 7.3], down=malha), c(malha, [-4.7, 11.7, -2.95], [9.4, 1.8, 6])]),
        osso("tabard", "hips", (0, 16.5, -3.7), [c(tabardo, [-1.6, 7.6, -4.3], [3.2, 8.6, .5])]),
        *[osso(f"tasset_{n}", "hips", (3.4 * s, 13.8, -3.6), [par(s, f, [1.75, 11, -3.95], [3.35, 3.3, 1])], (-3, 0, 0)) for n, s in LADOS],
        osso("helmet", "body", (0, 29.6, 0), [
            c(p, [-3.4, 30.5, -3.1], [6.8, 6.5, 7], down=oco), c(placa(tom=1), [-2.6, 36.8, -2.5], [5.2, 1.1, 5.6]),
            *[par(s, viseira, [-.05, 31.1 - .03 * (s < 0), -5.3], [3.9, 5 + .06 * (s < 0), 2.4], [0, -24, 0], [0, 33, -5.3]) for _, s in LADOS], c(f, [-2.7, 29.5, -3.9], [5.4, 1.9, 5], down=oco), detalhe(c(f, [-3.1, 29.3, .9], [6.2, 1.7, 3.6])),
            *dois(latao, [3.2, 33.6, -1.6], [.7, 1.6, 1.6])]),
        osso("plume", "helmet", (0, 38, 2), [c(pano, [-.85, 38.2, -1.6], [1.7, 2.6, 4.4], [-14, 0, 0]), c(pano, [-.75, 37.3, 2], [1.5, 3.2, 3.6], [24, 0, 0]), c(pano, [-.65, 30.3, 4.6], [1.3, 8.2, 2.1], [-7, 0, 0])]),
        osso("cape", "chest", (0, 27.4, 3.4), [c(pano, [-4.7, 15.6, 3.5], [9.4, 12, .5]), *dois(latao, [3.3, 26.2, 3], [1.5, 1.5, 1.2])], (8, 0, 0)),
        osso("cape_low", "cape", (0, 15.6, 3.7), [c(pano, [x, 15.7 - a, 3.51], [w, a, .48]) for x, w, a in ((-4.7, 2.4, 9.5), (-2.3, 2.3, 7.5), (0, 2.4, 10.5), (2.4, 2.3, 8))], (-3, 0, 0)),
        *[osso(f"shoulder_{n}", "body", (6.4 * s, 27, 0), [
            par(s, placa(tom=1), [4.7, 27.3, -2.3], [3.6, 1.3, 4.6]), par(s, f, [4.3, 25.5, -3], [5, 2.4, 6], down=oco), par(s, f, [5.6, 23.9, -3.3], [4.6, 2.1, 6.6], down=oco), par(s, f, [6.6, 22.4, -2.8], [3.9, 2, 5.6], down=oco),
            detalhe(par(s, f, [4, 27.9, -2.6], [.6, 2, 5.2], [0, 0, 8]))], (0, 0, 7 * s)) for n, s in LADOS],
        *[osso(f"arm_{n}", "body", (7.4 * s, 25.5, 0), [par(s, malha, [6, 20.2, -1.45], [2.9, 6, 2.9]), par(s, p, [5.75, 20.9, -1.75], [3.4, 3.2, 3.5])], (0, 0, -3 * s)) for n, s in LADOS],
        *[osso(f"gauntlet_{n}", f"arm_{n}", (7.45 * s, 20.2, 0), [
            par(s, placa(tom=1), [5.5, 19, -2], [3.9, 2.5, 4]), detalhe(par(s, f, [9.2, 18.7, -1.7], [.6, 3.1, 3.4])), par(s, p, [5.95, 15.3, -1.5], [3, 4, 3]), par(s, f, [5.35, 14, -2.1], [4.2, 2, 4.2], up=oco), par(s, manopla, [5.95, 11.3, -1.6], [3.1, 3, 3.3])],
            (BRACO if s < 0 else -14, 0, 0)) for n, s in LADOS],
        osso("sword", "gauntlet_right", (-7.5, 12.8, 0), [
            c(liso(COURO, 2, .5, 2), [-8.05, 9.4, -.55], [1.1, 5.6, 1.1]), c(latao, [-8.3, 8.2, -.8], [1.6, 1.5, 1.6]), c(latao, [-8.2, 14.6, -3.7], [1.4, 1.1, 7.4]),
            c(lamina, [-7.9, 15.6, -1.75], [.8, 15, 3.5]), c(lamina, [-7.85, 30.4, -1.45], [.7, 6.6, 2.9]), c(lamina, [-7.8, 36.8, -.95], [.6, 2, 1.9])], (PUNHO, 0, 0)),
        *[osso(f"leg_{n}", "body", (2.8 * s, 16, 0), [par(s, p, [.72, 10.3, -2], [3.92, 5.4, 4.1], south=malha)]) for n, s in LADOS],
        *[osso(f"greave_{n}", f"leg_{n}", (2.8 * s, 10.4, 0), [
            par(s, placa(True, 1), [.85, 8.7, -3], [3.9, 3, 2]), detalhe(par(s, f, [4.6, 8.85, -1.7], [.6, 2.75, 2.9])), par(s, s_, [.9, 4.4, -1.8], [3.8, 5.2, 4], up=oco), par(s, p, [1.2, 1.6, -1.45], [3.2, 3.1, 3.2]),
            par(s, f, [.95, 0, -3], [3.7, 2.1, 5.3]), par(s, p, [1.4, .02, -5.2], [2.8, 1.4, 2.5])]) for n, s in LADOS]]


def segura(giro, de=.35, ate=1.7):
    """As chaves de um giro que fica parado de `de` a `ate`. São quatro: só com as duas pontas, a curva macia estufa no meio."""
    return [(t, giro) for t in (de, de + .1, ate - .1, ate)]


# as contas de ferramentas/maos.py: onde pôr o outro braço para a mão pegar a espada, e que giro a espada precisa ter
ESQUERDA = {"golpe": ([(.5, (-161, -42, -53)), (.72, (-55, 51, -2)), (1.1, (-48, 49, 14))], [(.5, (-10, 0, 0)), (.72, (-21, 0, 0)), (1.1, (-3, 0, 0))]), "guarda": ([(.35, (-51, 1, 11)), (.44999999999999996, (-51, 1, 11)), (1.5999999999999999, (-51, 1, 11)), (1.7, (-51, 1, 11))], [(.35, (-75, 0, 0)), (.44999999999999996, (-75, 0, 0)), (1.5999999999999999, (-75, 0, 0)), (1.7, (-75, 0, 0))])}
ESPADA = {"golpe": [(.5, (96, -24, 18)), (.72, (93, 3, 24)), (1.1, (95, 7, 23))], "guarda": (-45, -12, 101), "desmontar": (59, -97, 101)}
# cada peça cai num canto do monte, quica, treme quando a alma volta, e sobe de novo: (onde cai, como fica, quando cai, quando volta)
MONTE = {"helmet": ((3, -24.1, -9), (8, 40, 84), .3, 3.9), "chest": ((-1, -16.4, 0), (-10, 14, 4), .12, 3.3), "hips": ((5, -7.0, 5), (6, -30, 0), .05, 3.1), "shoulder_left": ((7, -20.6, -4), (20, 30, 70), .25, 3.6), "shoulder_right": ((-6, -22.7, 3), (-30, 0, -80), .2, 3.7),
         "arm_left": ((5, -22.7, -7), (-82, 30, 0), .22, 3.4), "arm_right": ((-6, -22.5, -4), (-80, -36, 0), .28, 3.5), "leg_left": ((2, -9.1, 5), (78, 20, 0), .1, 2.9), "leg_right": ((-3, -9.6, 6), (80, -24, 0), .15, 3)}
GOLPE, GUARDA, DESMONTAR = 1.8, 2.2, 5.0
O, UM, ZERO = (0, 0, 0), (1, 1, 1), (.01, .01, .01)


def movimentos():
    parado = {                                               # respira devagar, e as peças balançam cada uma no seu tempo, porque não tem corpo segurando
        "body": {"position": [0, onda(.2, 90, 0, .2), 0]}, "helmet": {"rotation": OLHAR, "position": [0, onda(.3, 110, 70, .15), 0]}, "chest": {"rotation": [onda(1.2, 90, 40), 0, 0]},
        **{f"shoulder_{n}": {"position": [0, onda(.18, 100, 90 * s), 0]} for n, s in LADOS}, "arm_left": {"rotation": [onda(2.5, 80, 60), 0, onda(-1.5, 90)]}, "arm_right": {"rotation": [onda(1.2, 80, 20), 0, 0]},
        "soul": {"scale": [onda(.08, 330, 0, 1), onda(.05, 250, 60, 1), onda(.08, 330, 0, 1)]}, "cape": {"rotation": [onda(2, 70), 0, onda(1, 50)]}, "cape_low": {"rotation": [onda(4, 70, -50), 0, 0]}, "plume": {"rotation": [onda(4, 95), 0, 0]}, "tabard": {"rotation": [onda(1.5, 80, 30, -1.5), 0, 0]}}
    andar = {                                                # marcha de sentinela: a espada quase não mexe, a capa abre para trás
        "body": {"rotation": [4, 0, 0], "position": [0, f"math.abs({passo(1)}) * 0.6", 0]}, **{f"leg_{n}": {"rotation": [passo(30 * s), 0, 0]} for n, s in LADOS}, **{f"greave_{n}": {"rotation": [f"math.max(0, {passo(34 * s, -90)})", 0, 0]} for n, s in LADOS},
        **{f"tasset_{n}": {"rotation": [f"math.min(0, {passo(24 * s)})", 0, 0]} for n, s in LADOS}, "tabard": {"rotation": [f"-math.abs({passo(22)})", 0, 0]}, "hips": {"rotation": [0, passo(4), 0]},
        "arm_left": {"rotation": [passo(-28), 0, 0]}, "shoulder_left": {"rotation": [passo(-9), 0, 0]}, "arm_right": {"rotation": [passo(6), 0, 0]}, "cape": {"rotation": [18, 0, 0]}, "cape_low": {"rotation": ["math.sin(q.modified_distance_moved * 80) * 8 + 8", 0, 0]}, "plume": {"rotation": [6, 0, 0]}}
    golpe = {                                                # ergue a espada com as duas mãos e desce rachando
        "body": {"rotation": chaves((0, O), (.5, (-10, -14, 0)), (.72, (18, 10, 0)), (1.1, (16, 10, 0)), (GOLPE, O)), "position": chaves((0, O), (.5, (0, 1, 2)), (.72, (0, -1.5, -5)), (1.1, (0, -1.5, -5)), (GOLPE, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-148, 0, 26)), (.72, (-62, -34, 0)), (1.1, (-54, -34, 0)), (GOLPE, O))}, "gauntlet_right": {"rotation": chaves((0, O), (.5, (24, 0, 0)), (.72, (62, 0, 0)), (1.1, (62, 0, 0)), (GOLPE, O))},
        "sword": {"rotation": chaves((0, O), *ESPADA["golpe"], (GOLPE, O))},
        "arm_left": {"rotation": chaves((0, O), *ESQUERDA["golpe"][0], (GOLPE, O))}, "gauntlet_left": {"rotation": chaves((0, O), *ESQUERDA["golpe"][1], (GOLPE, O))},
        **{f"shoulder_{n}": {"rotation": chaves((0, O), (.5, (-58, 0, -16 * s)), (.72, (-24, 0, 0)), (1.1, (-20, 0, 0)), (GOLPE, O))} for n, s in LADOS},
        "helmet": {"rotation": chaves((0, O), (.5, (6, 10, 0)), (.72, (-14, -8, 0)), (1.1, (-14, -8, 0)), (GOLPE, O))}, "leg_left": {"rotation": chaves((0, O), (.5, (10, 0, 0)), (.72, (-36, 0, 0)), (1.1, (-34, 0, 0)), (GOLPE, O))}, "greave_left": {"rotation": chaves((0, O), (.72, (20, 0, 0)), (1.1, (20, 0, 0)), (GOLPE, O))},
        "tasset_left": {"rotation": chaves((0, O), (.5, O), (.72, (-34, 0, 0)), (1.1, (-32, 0, 0)), (GOLPE, O))}, "tabard": {"rotation": chaves((0, O), (.5, (8, 0, 0)), (.76, (-40, 0, 0)), (1.1, (-28, 0, 0)), (GOLPE, O))},
        "leg_right": {"rotation": chaves((0, O), (.72, (20, 0, 0)), (1.1, (20, 0, 0)), (GOLPE, O))}, "cape": {"rotation": chaves((0, O), (.5, (-4, 0, 0)), (.8, (46, 0, 0)), (1.2, (8, 0, 0)), (GOLPE, O))}, "cape_low": {"rotation": chaves((0, O), (.5, (-2, 0, 0)), (.85, (24, 0, 0)), (1.25, (4, 0, 0)), (GOLPE, O))}}
    guarda = {                                               # a espada atravessada na frente do peito, com a outra mão apoiando a lâmina
        "body": {"position": chaves((0, O), *segura((0, -1.5, 0)), (GUARDA, O)), "rotation": chaves((0, O), (.35, (4, 14, 0)), (.9, (0, 14, 0)), (1.1, (4, 14, 0)), (1.7, (4, 14, 0)), (GUARDA, O))},
        "arm_right": {"rotation": chaves((0, O), *segura((-14, -12, 0)), (GUARDA, O))}, "sword": {"rotation": chaves((0, O), *segura(ESPADA["guarda"]), (GUARDA, O))},
        "arm_left": {"rotation": chaves((0, O), *ESQUERDA["guarda"][0], (GUARDA, O))}, "gauntlet_left": {"rotation": chaves((0, O), *ESQUERDA["guarda"][1], (GUARDA, O))}, "helmet": {"rotation": chaves((0, O), *segura((6, -14, 0)), (GUARDA, O))},
        **{f"shoulder_{n}": {"rotation": chaves((0, O), *segura((-22, 0, 0)), (GUARDA, O))} for n, _ in LADOS}, "tasset_left": {"rotation": chaves((0, O), *segura((-20, 0, 0)), (GUARDA, O))}, "tabard": {"rotation": chaves((0, O), *segura((-16, 0, 0)), (GUARDA, O))},
        **{f"leg_{n}": {"rotation": chaves((0, O), *segura((-22 * s, 0, 0)), (GUARDA, O)), "position": chaves((0, O), *segura((0, 1.5, 0)), (GUARDA, O))} for n, s in LADOS}}

    def cai(onde, gira, t0, t1):
        quica, baixo = (onde[0] * .8, onde[1] + 3.5, onde[2] * .8), t0 + .38
        return {"position": chaves((0, O), (t0, O), (baixo, onde), (baixo + .12, quica), (baixo + .26, onde), (2.4, onde), *((2.45 + .06 * k, (onde[0] + (.4 if k % 2 else -.4), onde[1], onde[2])) for k in range(6)), (t1, onde), (t1 + .5, (0, 1, 0)), (4.7, O), (DESMONTAR, O)),
                "rotation": chaves((0, O), (t0, O), (baixo, tuple(v * .8 for v in gira)), (baixo + .26, gira), (t1, gira), (t1 + .5, O), (DESMONTAR, O))}

    def solta(gira):
        return {"rotation": chaves((0, O), (.3, O), (.7, gira), (3.4, gira), (4, O), (DESMONTAR, O))}
    desmontar = {o: cai(*m) for o, m in MONTE.items()}
    desmontar |= {"soul": {"scale": retas((0, UM), (.12, ZERO), (2.7, ZERO), (3.3, (1.3, 1.3, 1.3)), (4.4, UM), (DESMONTAR, UM))}, "gauntlet_right": solta((60, 0, 0)), "sword": solta(ESPADA["desmontar"]), "cape": solta((66, 0, 0)), "cape_low": solta((10, 0, 0)), "plume": solta((0, 0, 0)), "tabard": solta((-8, 0, 0))}
    return {"parado": sempre(parado), "andar": sempre(andar), "golpe": gesto(GOLPE, golpe), "guarda": gesto(GUARDA, guarda), "desmontar": gesto(DESMONTAR, desmontar)}


MOB = Mob(
    nome="sentinela_real", titulo={"pt_BR": "Sentinela Real", "en_US": "Royal Sentinel"}, corpo=corpo, movimentos=movimentos,
    faz="Guarda o lugar que você marcar. Fica imóvel como uma armadura de enfeite, até um inimigo chegar perto. Se cai em pedaços, se monta de novo.",
    acoes={"golpe": (GOLPE, "minecraft:iron_sword"), "guarda": (GUARDA, "minecraft:shield"), "desmontar": (DESMONTAR, "minecraft:bone")},
    melhor={"golpe": .28, "guarda": .4, "desmontar": .36}, ovo=("#BCC7D6", "#64327F"), caixa=(.9, 2.35), limites=(6, 5, 1.6), vida=70)
