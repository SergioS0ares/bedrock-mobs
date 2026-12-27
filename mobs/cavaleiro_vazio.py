"""Cavaleiro Vazio: uma armadura de pé sem ninguém dentro. As peças flutuam, presas por uma alma violeta que aparece nos vãos.

Cada peça é um osso solto do corpo: na luta, dá para esconder uma por uma quando ele apanha, e entregar o item dela para quem bateu."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, retas, sempre
from .tinta import COURO, chapa, liso

ACO = [(22, 24, 34), (36, 40, 54), (54, 60, 78), (76, 84, 104), (102, 112, 134), (138, 150, 172), (190, 202, 220)]
LATAO = [(74, 46, 22), (114, 76, 34), (156, 110, 50), (196, 148, 70), (228, 186, 104), (250, 222, 154), (255, 242, 200)]
ALMA = [(44, 14, 82), (82, 28, 142), (130, 56, 206), (178, 100, 246), (220, 164, 255), (248, 232, 255)]
MANTO = [(28, 14, 40), (42, 20, 58), (60, 30, 80), (82, 44, 106), (108, 62, 134)]
GASTO = [(48, 34, 30), (72, 50, 42), (94, 68, 54), (112, 84, 66), (128, 98, 78), (146, 116, 92), (164, 134, 108)]
latao = chapa(.05, None, LATAO, tom=0, gasto=GASTO)


def aco(rebites="cantos", friso=True):
    """Chapa polida com friso de latão na beira de baixo e um risco de batalha."""
    placa = chapa(.07, rebites, ACO, gasto=GASTO)

    def pinta(t, lado, cubo):
        placa(t, lado, cubo)
        if lado in ("up", "down"):
            return
        if friso and t.h >= 8:
            t.tons(LATAO, 2 + (t.ruido(3) > .5) + (t.y == t.h - 3), t.y >= t.h - 3)
            t.cor(LATAO[0], (t.y == t.h - 1) | (t.y == t.h - 4))
        if t.w >= 8 and t.h >= 10 and t.sorte.random() < .5:
            x, y = t.sorte.randrange(1, t.w - 5), t.sorte.randrange(1, t.h - 7)
            t.risco([(x, y), (x + 4, y + 3)], ACO[0], ACO[6])
    return pinta


def oco(t, lado, cubo):
    """O lado de dentro de uma peça: escuro, com a alma no fundo."""
    t.tons(ALMA, 1 + (t.ruido(2.5) > .5), t.beira() >= 2, luz=True)
    t.cor((14, 10, 22), t.beira() < 2)
    t.cor(ACO[1], t.beira() == 0)


def alma(t, lado, cubo):
    """Fogo violeta: claro no meio e desfeito nas beiras."""
    a, longe = t.ruido(2, 3.4), abs(t.x - (t.w - 1) / 2) / t.w
    t.tons(ALMA, 1 + (a > .3) + (a > .55) + (longe < .3), luz=True)


def peito(t, lado, cubo):
    """O peitoral com a quilha no meio e o brasão partido."""
    aco(None)(t, lado, cubo)
    meio = abs(t.x - (t.w - 1) / 2)
    t.cor(ACO[5], (meio < 1) & (t.y > 0) & (t.y < t.h - 4))
    t.cor(ACO[1], (meio >= 1) & (meio < 2) & (t.y > 0) & (t.y < t.h - 4))
    brasao = (meio + abs(t.y - 7) < 4.6)
    t.tons(LATAO, 3 + (t.y < 7), brasao)
    t.tons(ALMA, 2 + (meio + abs(t.y - 7) < 1.6), meio + abs(t.y - 7) < 2.7, luz=True)
    t.risco([(14, 2), (12, 6), (13, 9), (11, 13)], (10, 8, 16))
    for x in (2, t.w - 4):
        t.rebite(x, 2, ACO)


def viseira(t, lado, cubo):
    """A fresta com as duas luzes, e os furos de respirar embaixo."""
    aco(None)(t, lado, cubo)
    meio = abs(t.x - (t.w - 1) / 2)
    t.cor((10, 8, 16), (t.y >= 6) & (t.y <= 8) & (meio < 7))
    t.tons(ALMA, 3 + (t.y == 7), (t.y >= 6) & (t.y <= 8) & (meio > 1.8) & (meio < 5.2), luz=True)
    t.cor(ALMA[5], (t.y == 7) & (meio > 2.8) & (meio < 4.2), True)
    t.tons(LATAO, 3 + (t.y % 3 == 0), meio < 1)
    t.cor((10, 8, 16), (t.y >= 11) & (t.y <= 13) & (meio > 2) & (meio < 6) & ((t.x + t.y) % 2 == 0))


def pano(t, lado, cubo):
    """O manto: dobras em pé, mais escuro embaixo."""
    dobra = np.sin((t.x + cubo["origin"][0]) * .9)
    t.tons(MANTO, 2 + (dobra > .3) - (dobra < -.5) - (t.y > t.h * .75) + (t.ruido(3) > .75))
    t.cor(MANTO[0], t.x == 0)


def lamina(t, lado, cubo):
    """Aço claro nos fios e um canal escuro no meio, com a alma escorrendo por dentro."""
    if lado in ("east", "west"):
        meio = abs(t.x - (t.w - 1) / 2)
        t.tons(ACO, 4 + (meio > t.w * .34) + (t.ruido(4) > .7))
        t.cor(ACO[1], meio < 1.1)
        t.tons(ALMA, 2 + (t.ruido(1.5, 4) > .5), (meio < 1.1) & (t.ruido(2, 6) > .42), luz=True)
    else:
        t.tons(ACO, 6)


LADOS = (("left", 1), ("right", -1))
fogo = alma


def corpo(estado=None):
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 16, 0)),
        osso("soul", "body", (0, 16.5, 0), [c(fogo, [-2.75, 13.5, -1.5], [5.5, 5.5, 3]), c(fogo, [-1.75, 25.5, -1.75], [3.5, 4, 3.5])]),
        osso("chest", "body", (0, 22, 0), [
            c(aco(None), [-5.5, 18, -3.25], [11, 8.5, 6.5], north=peito, down=oco, up=oco), c(latao, [-3.75, 26, -3], [7.5, 1.25, 1.25]), c(latao, [-3.75, 26, 1.75], [7.5, 1.25, 1.25]), *dois(latao, [2.75, 26.05, -1.8], [1, 1.15, 3.6])]),
        osso("hips", "body", (0, 14, 0), [c(liso(COURO, 3, contorno=True), [-4.25, 13.75, -2.75], [8.5, 1.75, 5.5], up=oco), c(latao, [-1.25, 13.5, -3.25], [2.5, 2.25, .75]),
                                          *[cb for z, g in ((-3.25, -9), (2.25, 9)) for cb in dois(aco("linha"), [.35, 9.5, z], [3.8, 4.5, 1], [g, 0, 0])]]),
        osso("helmet", "body", (0, 28.5, 0), [
            c(aco(None), [-4.1, 28.75, -4.25], [8.2, 8.5, 8.5], north=viseira, down=oco), c(aco(None, False), [-.75, 36.75, -4.75], [1.5, 1.75, 9.1]), c(latao, [-4.4, 35, -4.6], [8.8, 1, 9.2])]),
        osso("plume", "helmet", (0, 38, 1), [c(pano, [-.9, 37.75, -2.5], [1.8, 3.5, 6.5]), c(pano, [-.8, 32, 4], [1.6, 8, 2.5])], (-8, 0, 0)),
        osso("cape", "chest", (0, 25.75, 3.5), [c(pano, [-5.25, 15, 3.35], [10.5, 11, .6]), *dois(latao, [3.75, 24.5, 3], [2, 2, 1.25])], (7, 0, 0)),
        osso("cape_low", "cape", (0, 15, 3.6), [c(pano, [x, 15.1 - a, 3.36], [w, a, .58]) for x, w, a in ((-5.25, 2.75, 9), (-2.5, 2.5, 6.5), (0, 2.75, 10), (2.75, 2.5, 7.5))], (4, 0, 0)),
        *[osso(f"shoulder_{n}", "body", (7.5 * s, 24, 0), [par(s, aco(), [5.9, 21.75, -3.25], [4.75, 5, 6.5], down=oco), par(s, latao, [6.4, 26.5, -2.5], [3.5, 1.25, 5]), par(s, aco("linha"), [10.25, 20.5, -2.5], [1, 4, 5])], (0, 0, 6 * s)) for n, s in LADOS],
        *[osso(f"arm_{n}", "body", (8.25 * s, 22, 0), [par(s, fogo, [7.25, 17.5, -1], [2, 5, 2])]) for n, s in LADOS],
        *[osso(f"gauntlet_{n}", f"arm_{n}", (8.25 * s, 17, 0), [
            par(s, aco("linha"), [6.35, 11.75, -2], [3.8, 5.5, 4]), par(s, latao, [6, 16.5, -2.4], [4.5, 1.5, 4.8], up=oco), par(s, aco(None, False), [6.6, 9, -1.75], [3.4, 3, 3.5])], (-10, 0, 0)) for n, s in LADOS],
        osso("sword", "gauntlet_right", (-8.25, 10.5, 0), [
            c(liso(COURO, 2, .5, 2), [-8.95, 6.5, -.7], [1.4, 7, 1.4]), c(latao, [-9.25, 5.25, -1], [2, 1.75, 2]), c(latao, [-9.1, 13.25, -4], [1.7, 1.5, 8]), c(lamina, [-8.7, 14.5, -2.25], [.9, 21, 4.5]), c(lamina, [-8.6, 35.25, -1.5], [.7, 3, 3])], (112, 0, 0)),
        *[osso(f"leg_{n}", "body", (2.75 * s, 13, 0), [par(s, fogo, [1.75, 8.75, -1], [2, 4.5, 2])]) for n, s in LADOS],
        *[osso(f"greave_{n}", f"leg_{n}", (2.75 * s, 9, 0), [
            par(s, aco("linha"), [.85, 2.75, -2.1], [3.9, 6, 4.2], up=oco), par(s, latao, [1.1, 7.75, -2.9], [3.4, 2.5, 1.5]), par(s, aco(None, False), [.6, 0, -4.25], [4.4, 3, 6.6])]) for n, s in LADOS]]


GOLPE, GUARDA, DESMONTAR = 1.8, 2.2, 5.0
O, UM, ZERO = (0, 0, 0), (1, 1, 1), (.01, .01, .01)


def movimentos():
    parado = {                                               # as peças flutuam, cada uma no seu tempo
        "body": {"position": [0, onda(.5, 90), 0]}, "helmet": {"rotation": OLHAR, "position": [0, onda(.45, 110, 70), 0]}, "chest": {"rotation": [onda(1.2, 90, 40), 0, 0]},
        **{f"shoulder_{n}": {"position": [onda(.25 * s, 100, 40), onda(.4, 100, 90 * s), 0]} for n, s in LADOS}, **{f"arm_{n}": {"rotation": [onda(3, 80, 60 * s), 0, onda(-2 * s, 90)]} for n, s in LADOS},
        "soul": {"scale": [onda(.08, 330, 0, 1), onda(.05, 250, 60, 1), onda(.08, 330, 0, 1)]}, "cape": {"rotation": [onda(3, 70), 0, onda(1.5, 50)]}, "cape_low": {"rotation": [onda(5, 70, -50), 0, 0]}, "plume": {"rotation": [onda(4, 95), 0, 0]}}
    andar = {
        "body": {"rotation": [5, 0, 0], "position": [0, f"math.abs({passo(1)}) * 0.6", 0]}, **{f"leg_{n}": {"rotation": [passo(30 * s), 0, 0]} for n, s in LADOS}, **{f"greave_{n}": {"rotation": [f"math.max(0, {passo(30 * s, -90)})", 0, 0]} for n, s in LADOS},
        "arm_left": {"rotation": [passo(-26), 0, 0]}, "arm_right": {"rotation": [passo(10), 0, 0]}, "cape": {"rotation": [20, 0, 0]}, "cape_low": {"rotation": [f"math.sin(q.modified_distance_moved * 80) * 8 + 8", 0, 0]}}
    golpe = {                                                # ergue a espada com as duas mãos e desce rachando
        "body": {"rotation": chaves((0, O), (.5, (-10, -14, 0)), (.72, (18, 10, 0)), (1.1, (16, 10, 0)), (GOLPE, O)), "position": chaves((0, O), (.5, (0, 1, 2)), (.72, (0, -1.5, -5)), (1.1, (0, -1.5, -5)), (GOLPE, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-168, 0, 0)), (.72, (-52, 0, 0)), (1.1, (-46, 0, 0)), (GOLPE, O))}, "arm_left": {"rotation": chaves((0, O), (.5, (-160, 0, 26)), (.72, (-54, 0, 34)), (1.1, (-48, 0, 34)), (GOLPE, O))},
        "gauntlet_left": {"rotation": chaves((0, O), (.5, (-10, 0, 20)), (.72, (0, 0, 24)), (1.1, (0, 0, 24)), (GOLPE, O))}, "sword": {"rotation": chaves((0, O), (.5, (24, 0, 0)), (.72, (-22, 0, 0)), (1.1, (-14, 0, 0)), (GOLPE, O))},
        "helmet": {"rotation": chaves((0, O), (.5, (6, 10, 0)), (.72, (-14, -8, 0)), (1.1, (-14, -8, 0)), (GOLPE, O))}, "leg_left": {"rotation": chaves((0, O), (.5, (10, 0, 0)), (.72, (-36, 0, 0)), (1.1, (-34, 0, 0)), (GOLPE, O))}, "greave_left": {"rotation": chaves((0, O), (.72, (20, 0, 0)), (1.1, (20, 0, 0)), (GOLPE, O))},
        "leg_right": {"rotation": chaves((0, O), (.72, (20, 0, 0)), (1.1, (20, 0, 0)), (GOLPE, O))}, "cape": {"rotation": chaves((0, O), (.5, (-4, 0, 0)), (.8, (44, 0, 0)), (1.2, (10, 0, 0)), (GOLPE, O))}}
    guarda = {                                               # a espada em pé na frente do rosto, joelhos dobrados
        "body": {"position": chaves((0, O), (.35, (0, -1.5, 0)), (1.7, (0, -1.5, 0)), (GUARDA, O)), "rotation": chaves((0, O), (.35, (0, 18, 0)), (1.7, (0, 18, 0)), (GUARDA, O))},
        "arm_right": {"rotation": chaves((0, O), (.35, (-62, 36, 0)), (1.7, (-62, 36, 0)), (GUARDA, O))}, "sword": {"rotation": chaves((0, O), (.35, (-40, 0, 0)), (1, (-42, 0, 0)), (1.7, (-40, 0, 0)), (GUARDA, O))},
        "arm_left": {"rotation": chaves((0, O), (.35, (-58, -20, 0)), (1.7, (-58, -20, 0)), (GUARDA, O))}, "helmet": {"rotation": chaves((0, O), (.35, (8, -18, 0)), (1.7, (8, -18, 0)), (GUARDA, O))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.35, (-22 * s, 0, 0)), (1.7, (-22 * s, 0, 0)), (GUARDA, O)), "position": chaves((0, O), (.35, (0, 1.5, 0)), (1.7, (0, 1.5, 0)), (GUARDA, O))} for n, s in LADOS}}

    # cada peça cai num canto do monte, quica, treme quando a alma volta, e sobe de novo: (onde cai, como fica, quando cai, quando volta)
    monte = {"helmet": ((3, -28.5, -9), (8, 40, 84), .3, 3.9), "chest": ((-1, -18, 0), (-10, 14, 4), .12, 3.3), "hips": ((2, -9.4, 3), (6, -30, 0), .05, 3.1), "shoulder_left": ((7, -21.5, -4), (20, 30, 70), .25, 3.6), "shoulder_right": ((-6, -21.5, 3), (-30, 0, -80), .2, 3.7),
             "arm_left": ((5, -12, -7), (-82, 30, 0), .22, 3.4), "arm_right": ((-6, -12, -4), (-80, -36, 0), .28, 3.5), "leg_left": ((2, -8, 5), (78, 20, 0), .1, 2.9), "leg_right": ((-3, -8, 6), (80, -24, 0), .15, 3)}

    def cai(onde, gira, t0, t1):
        quica, baixo = (onde[0] * .8, onde[1] + 3.5, onde[2] * .8), t0 + .38
        return {"position": chaves((0, O), (t0, O), (baixo, onde), (baixo + .12, quica), (baixo + .26, onde), (2.4, onde), *((2.45 + .06 * k, (onde[0] + (.4 if k % 2 else -.4), onde[1], onde[2])) for k in range(6)), (t1, onde), (t1 + .5, (0, 1, 0)), (4.7, O), (DESMONTAR, O)),
                "rotation": chaves((0, O), (t0, O), (baixo, tuple(v * .8 for v in gira)), (baixo + .26, gira), (t1, gira), (t1 + .5, O), (DESMONTAR, O))}
    desmontar = {o: cai(*m) for o, m in monte.items()}
    desmontar |= {"soul": {"scale": retas((0, UM), (.12, ZERO), (2.7, ZERO), (3.3, (1.3, 1.3, 1.3)), (4.4, UM), (DESMONTAR, UM))}, "sword": {"rotation": chaves((0, O), (.3, O), (.7, (68, 0, 0)), (3.5, (68, 0, 0)), (4, O), (DESMONTAR, O))},
                  "cape": {"rotation": chaves((0, O), (.5, (66, 0, 0)), (3.3, (70, 0, 0)), (3.9, (20, 0, 0)), (DESMONTAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "golpe": gesto(GOLPE, golpe), "guarda": gesto(GUARDA, guarda), "desmontar": gesto(DESMONTAR, desmontar)}


MOB = Mob(
    nome="cavaleiro_vazio", titulo={"pt_BR": "Cavaleiro Vazio", "en_US": "Empty Knight"}, corpo=corpo, movimentos=movimentos,
    faz="Uma armadura sem ninguém dentro. Perde as peças quando apanha, e quem pega uma pode vestir.",
    acoes={"golpe": (GOLPE, "minecraft:iron_sword"), "guarda": (GUARDA, "minecraft:shield"), "desmontar": (DESMONTAR, "minecraft:bone")},
    melhor={"golpe": .28, "guarda": .4, "desmontar": .36}, ovo=("#4C5468", "#B264F6"), caixa=(.9, 2.3), limites=(5, 4, 1.3), vida=70)
