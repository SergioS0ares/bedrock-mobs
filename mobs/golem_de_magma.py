"""Golem de Magma: um gorila de lava com a casca rachada e um vulcão nas costas. Anda por cima da lava apoiado nos punhos e deixa um caminho de pedra atrás.

A casca é quebrada em cacos pelo lugar no corpo (tinta.cacos), então as rachaduras acesas passam de uma peça para a outra. No estado `frio` ele tomou água: virou
obsidiana e ficou travado na pose em que estava. `POSE` é essa pose, e esfriar e esquentar saem dela.

As três lajes do caminho e as pedras da erupção descansam escondidas dentro do peito."""
import math

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import cacos, campo, onde

CROSTA = [(26, 19, 21), (42, 32, 34), (60, 47, 47), (79, 63, 61), (101, 82, 77), (128, 106, 97), (156, 134, 122)]
LAVA = [(110, 26, 8), (178, 48, 10), (228, 92, 18), (250, 148, 36), (255, 206, 84), (255, 246, 182)]
OBSIDIANA = [(14, 11, 23), (25, 20, 38), (38, 31, 56), (55, 45, 78), (78, 66, 106), (112, 98, 146), (160, 146, 194)]
LADOS = (("left", 1), ("right", -1))


def crosta(estado, tom=0, abre=.34, caco=8.5):
    """Placas de pedra em cima do derretido. Só um pedaço das rachaduras está aberto, até a largura `abre`; o resto é um risco escuro. Frio, todas fecham."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        d, q = cacos(x, y, z, caco)
        a, longe = campo(x, y, z, 1.5, 4), campo(x, y, z, 6.5, 12)
        i = 2 + tom + (q > .35) + (q > .78) + (a > .62) - (a < .32) + (lado == "up") - (lado == "down")
        if estado == "frio":
            t.tons(OBSIDIANA, i - 1 + (a > .7))
            t.tons(OBSIDIANA, 5 + (t.grao() > .5), (d > .5) & (d < 1) & (a > .58))
            t.cor(OBSIDIANA[0], d < .3)
        else:
            aberta = abre * np.clip((longe - .4) * 6, 0, 1.6)
            t.tons(CROSTA, i)
            t.tons(CROSTA, i + 1, (d > .7) & (d < 1.2) & (a > .4))     # a quina do caco pega luz
            t.cor(CROSTA[0], d < .34)
            t.cor(LAVA[0], (d < aberta + .4) & (aberta > .1))
            t.tons(LAVA, 1 + (d < aberta * .8) + (d < aberta * .5) + (a > .5), (d < aberta) & (aberta > .1), luz=True)
        t.cor(OBSIDIANA[0] if estado == "frio" else CROSTA[0], t.beira() == 0)
    return pinta


def derretido(estado, tom=2):
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 2.2, 7), campo(x, y, z, 1, 1)
        if estado == "frio":
            t.tons(OBSIDIANA, 1 + (a > .5) + (b > .65))
        else:
            t.tons(LAVA, tom + (a > .42) + (a > .62) - (b < .3), luz=True)
            t.cor(CROSTA[1], (b > .74) & (a < .5))
    return pinta


def cara(estado):
    """Dois olhos fundos, acesos por dentro da pedra."""
    base = crosta("frio" if estado == "frio" else estado, 1, 0)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        x, y, _ = onde(t, lado, cubo)
        x = abs(x)
        t.cor((16, 8, 8) if estado == "quente" else OBSIDIANA[0], (x > 1) & (x < 5) & (y > 28.4) & (y < 31.8) | (x < 1) & (x > .3) & (y > 26.6) & (y < 27.6))
        olho = (x > 1.6) & (x < 4.5) & (y > 29) & (y < 31.4 - np.clip((3.6 - x) * .6, 0, 1.2))
        if estado == "quente":
            t.tons(LAVA, 4 + (abs(x - 3) < .8), olho, luz=True)
        else:
            t.cor(OBSIDIANA[4], olho & (y < 29.7))
    return pinta


def basalto(t, lado, cubo):
    """Colunas de basalto: riscas em pé, e o topo claro."""
    a = t.ruido(1.4, 6)
    t.tons(CROSTA, 2 + (a > .4) + (a > .65) + 2 * (lado == "up"))
    t.cor(CROSTA[1], t.beira() == 0)


def laje(t, lado, cubo):
    """A pedra que esfriou no caminho, ainda quente por baixo."""
    x, y, z = onde(t, lado, cubo)
    d, q = cacos(x, y, z, 3.4, 5)
    t.tons(CROSTA, 3 + (q > .4) + (q > .75))
    t.cor(CROSTA[1], (d < .3) | (t.beira() == 0))
    if lado not in ("up", "down"):
        t.tons(LAVA, 2 + (t.ruido(2) > .5), t.y >= t.h - 1, luz=True)


def corpo(estado="quente"):
    k, claro, fino, lava = crosta(estado), crosta(estado, 1), crosta(estado, 0, .3, 6.6), derretido(estado)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 15, 4), [c(k, [-8, 11.5, -1.5], [16, 10, 11])]),
        osso("torso", "body", (0, 20, 4), [
            c(k, [-13, 19.5, -10.5], [26, 15, 17.5]), c(claro, [-10.4, 34.3, -7], [20.8, 6, 14.4]), c(k, [-7.8, 40.2, -4.6], [15.6, 4.4, 11.6]),
            *[c(claro, [-6, 44.5, z], [12, 3.2, 2.6]) for z in (-3.8, 3.8)], *dois(claro, [3.4, 44.5, -1.3], [2.6, 2.9, 5.2]), c(lava, [-3.6, 44.2, -1.4], [7.2, 1.8, 5.4]),
            *[silhueta(c(basalto, [x, y, z], [g, a, g], gira)) for x, y, z, g, a, gira in ((-9.6, 38, 3.6, 3.4, 7, (-16, 0, 14)), (6.4, 38, 3.4, 3.4, 8.6, (-14, 0, -12)), (-1.8, 32, 7, 3.6, 6.4, (-62, 0, 0)))]], fumaca=(0, 48, 1.3)),
        osso("head", "torso", (0, 29, -9), [c(claro, [-6, 25.4, -18.6], [12, 9, 9.4], north=cara(estado)), c(k, [-6.8, 31.6, -20], [13.6, 3.2, 4]), c(lava, [-4.6, 24.2, -17.8], [9.2, 1.4, 7])]),
        osso("jaw", "head", (0, 25.6, -11), [c(claro, [-5.5, 20.8, -19.4], [11, 3.6, 9]), *[silhueta(k2) for k2 in dois(basalto, [3, 24, -19.2], [1.9, 3.4, 1.9])]]),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "body", (6.4 * s, 14, 4), [par(s, k, [2, 5.6, -.8], [8.8, 9, 9.6])]),
            osso(f"foot_{n}", f"leg_{n}", (6.4 * s, 5.8, 4), [par(s, claro, [1.6, 0, -4.6], [9.8, 6, 13.6])]),
            osso(f"arm_{n}", "torso", (16.6 * s, 31.5, -4), [par(s, claro, [12, 24, -10.6], [12, 12.4, 13]), par(s, lava, [14.8, 16.4, -7.6], [6.6, 8, 7]),
                                                            *[silhueta(par(s, basalto, [x, 34, z], [g, a, g], (0, 0, gira))) for x, z, g, a, gira in ((18.4, -6.6, 3.6, 7.6, -20), (14.4, -3, 3, 5, -8))]]),
            osso(f"forearm_{n}", f"arm_{n}", (18 * s, 17.2, -4), [par(s, fino, [11.8, 5.2, -10.4], [12.6, 12, 13]), par(s, k, [11.2, 0, -12], [13.6, 5.4, 13.6])]))],
        *[osso(f"slab_{i}", "root", (0, 24 + 3 * i, -2), [detalhe(c(laje, [-7, 23 + 3 * i, -8], [14, 2, 11]))]) for i in range(3)],
        *[osso(f"bomb_{i}", "root", (x, 33, -2), [detalhe(c(derretido(estado, 1), [x - 1.7, 31.3, -3.7], [3.4, 3.4, 3.4]))]) for i, x in enumerate((-7, -2.4, 2.4, 7))]]


TRILHA, ERUPCAO, ESFRIAR, ESQUENTAR = 3.6, 3.4, 2.0, 2.4
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
# travado no meio de um passo, com um braço erguido para se defender da água
POSE = {"body": {"position": (0, -1.6, 0)}, "torso": {"rotation": (6, 12, -3)}, "head": {"rotation": (-14, -18, 6)}, "jaw": {"rotation": (22, 0, 0)}, "arm_right": {"rotation": (-78, 14, 10)}, "forearm_right": {"rotation": (-52, 0, 0)},
        "arm_left": {"rotation": (12, 0, -8), "position": (0, 1.2, 0)}, "forearm_left": {"rotation": (-20, 0, 6)}, "leg_left": {"rotation": (-16, 0, 0), "position": (0, 1.8, 0)}, "leg_right": {"rotation": (12, 0, 0), "position": (0, 1.4, 0)}, "foot_left": {"rotation": (16, 0, 0)}, "foot_right": {"rotation": (-12, 0, 0)}}


def _teleporta(alvo, some, volta, dura, *meio):
    """Sai do esconderijo no peito para `alvo` num instante, faz o `meio`, e volta do mesmo jeito."""
    return retas((0, O), (some, O), (some + .01, alvo), *meio, (volta, meio[-1][1]), (volta + .01, O), (dura, O))


def movimentos():
    parado = {                                               # o peito estufa, a lava pulsa, e o queixo mastiga
        "torso": {"rotation": [onda(1.4, 60), "math.clamp(q.target_y_rotation, -40, 40) * 0.2", 0], "position": [0, onda(.5, 60, 40), 0]}, "head": {"rotation": OLHAR}, "jaw": {"rotation": [onda(5, 60, 60, 5), 0, 0]},
        "arm_left": {"rotation": [onda(-1.4, 60), 0, onda(-1.4, 60, 30)]}, "arm_right": {"rotation": [onda(-1.4, 60), 0, onda(1.4, 60, 30)]}}
    volta = 25
    andar = {                                                # anda apoiado nos punhos: um braço vai com a perna do outro lado
        "body": {"position": [0, f"math.abs({passo(1.2, 0, volta)}) - 0.4", 0], "rotation": [passo(2.5, 45, volta * 2), passo(6, 0, volta), 0]}, "torso": {"rotation": [0, passo(-10, 0, volta), passo(4, 0, volta)]}, "head": {"rotation": [0, passo(6, 0, volta), passo(-3, 0, volta)]},
        **{f"leg_{n}": {"rotation": [passo(26 * s, 0, volta), 0, 0], "position": [0, f"math.max(0, {passo(2.2 * s, -90, volta)})", 0]} for n, s in LADOS}, **{f"foot_{n}": {"rotation": [passo(-20 * s, 0, volta), 0, 0]} for n, s in LADOS},
        **{f"arm_{n}": {"rotation": [passo(-28 * s, 0, volta), 0, 0], "position": [0, f"math.max(0, {passo(-2.6 * s, -90, volta)})", 0]} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": [f"math.min(0, {passo(26 * s, -90, volta)}) + {passo(14 * s, 0, volta)}", 0, 0]} for n, s in LADOS}}
    congelado = POSE

    # onde cada laje para: uma na frente da outra, com o topo um dedo acima do chão
    lajes = {f"slab_{i}": {"position": _teleporta((0, -30 - 3 * i, -26 - 12.5 * i), .7 + .28 * i, 3.3, TRILHA, (.95 + .28 * i, (0, -22.6 - 3 * i, -26 - 12.5 * i)), (1.05 + .28 * i, (0, -23.2 - 3 * i, -26 - 12.5 * i)), (2.8, (0, -23.2 - 3 * i, -26 - 12.5 * i)), (3.29, (0, -29 - 3 * i, -26 - 12.5 * i)))} for i in range(3)}
    trilha = {                                               # ergue os dois punhos, bate, e a lava na frente vira pedra laje por laje
        "body": {"position": chaves((0, O), (.45, (0, 2, 3)), (.7, (0, -3, -2)), (2.6, (0, -2.4, -2)), (TRILHA, O))}, "torso": {"rotation": chaves((0, O), (.45, (-34, 0, 0)), (.7, (14, 0, 0)), (1, (10, 0, 0)), (2.6, (10, 0, 0)), (TRILHA, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.45, (-120, 0, -10 * s)), (.7, (-34, 0, 0)), (2.6, (-32, 0, 0)), (TRILHA, O)), "position": chaves((0, O), (.7, (0, 2, 0)), (2.6, (0, 2, 0)), (TRILHA, O))} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": chaves((0, O), (.45, (-40, 0, 0)), (.7, (12, 0, 0)), (2.6, (12, 0, 0)), (TRILHA, O))} for n, _ in LADOS},
        "head": {"rotation": chaves((0, O), (.45, (10, 0, 0)), (.7, (-14, 0, 0)), (1.8, (-6, 0, 0)), (2.6, (-4, 0, 0)), (TRILHA, O))}, "jaw": {"rotation": chaves((0, O), (.4, (24, 0, 0)), (.7, (0, 0, 0)), (1, (18, 0, 0)), (2.4, (8, 0, 0)), (TRILHA, O))},
        **{f"leg_{n}": {"position": chaves((0, O), (.45, (0, -2, 0)), (.7, (0, 3, 0)), (2.6, (0, 2.4, 0)), (TRILHA, O)), "rotation": chaves((0, O), (.45, (-6, 0, 0)), (.7, (-8, 0, 0)), (2.6, (-8, 0, 0)), (TRILHA, O))} for n, _ in LADOS}, **{f"foot_{n}": {"rotation": chaves((0, O), (.45, (6, 0, 0)), (.7, (8, 0, 0)), (2.6, (8, 0, 0)), (TRILHA, O))} for n, _ in LADOS}, **lajes}

    def bomba(i, x):
        """Sai da cratera, sobe, cai fora do corpo e fica no chão soltando calor."""
        a, longe, sai = math.radians((-140, -60, 40, 125)[i]), (30, 34, 32, 29)[i], 1.15 + .13 * i
        fx, fz, voo = longe * math.sin(a) - x, longe * -math.cos(a) + 2, 1.0
        arco = [(sai + .02 + voo * u, (-x + (fx + x) * u, 14 + (62 + 6 * i) * u * (1 - u) * 1.3 - 45.4 * u, 3 + (fz - 3) * u)) for u in (0, .15, .3, .45, .6, .75, .9, 1)]
        return {"position": retas((0, O), (sai, O), *arco, (3.0, arco[-1][1]), (3.12, O), (ERUPCAO, O)), "scale": retas((0, UM), (sai + .3, (1.5, 1.5, 1.5)), (2.5, (1.5, 1.5, 1.5)), (2.98, SOME), (3.15, SOME), (3.25, UM), (ERUPCAO, UM)),
                "rotation": retas((0, O), (sai, O), (sai + voo, (400, 200, 0)), (3.0, (400, 200, 0)), (3.12, O), (ERUPCAO, O))}
    treme = [(.55 + .07 * k, (20, 2.5 if k % 2 else -2.5, 2 if k % 4 < 2 else -2)) for k in range(8)]
    erupcao = {                                              # se encolhe, treme, e o vulcão das costas cospe quatro pedras
        "body": {"position": chaves((0, O), (.5, (0, -3, 0)), (1.1, (0, -3.4, 0)), (1.25, (0, .8, 0)), (1.5, (0, -.6, 0)), (2.2, (0, -.4, 0)), (ERUPCAO, O))}, "torso": {"rotation": chaves((0, O), (.45, (18, 0, 0)), *treme, (1.15, (22, 0, 0)), (1.3, (2, 0, 0)), (1.6, (8, 0, 0)), (2.4, (4, 0, 0)), (ERUPCAO, O))},
        "head": {"rotation": chaves((0, O), (.5, (22, 0, 0)), (1.1, (24, 0, 0)), (1.3, (-24, 0, 0)), (1.6, (-22, 8, 0)), (1.9, (-22, -8, 0)), (2.3, (-10, 0, 0)), (ERUPCAO, O))}, "jaw": {"rotation": chaves((0, O), (1.1, O), (1.3, (40, 0, 0)), (2.1, (36, 0, 0)), (2.5, (6, 0, 0)), (ERUPCAO, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.5, (-16, 0, -8 * s)), (1.1, (-18, 0, -10 * s)), (1.3, (0, 0, -14 * s)), (2.2, (0, 0, -10 * s)), (ERUPCAO, O)), "position": chaves((0, O), (.5, (0, 3, 0)), (1.1, (0, 3.4, 0)), (1.3, O), (ERUPCAO, O))} for n, s in LADOS},
        **{f"leg_{n}": {"position": chaves((0, O), (.5, (0, 3, 0)), (1.1, (0, 3.4, 0)), (1.25, (0, -.8, 0)), (1.5, (0, .6, 0)), (2.2, (0, .4, 0)), (ERUPCAO, O))} for n, _ in LADOS}, **{f"bomb_{i}": bomba(i, x) for i, x in enumerate((-7, -2.4, 2.4, 7))}}

    def vezes(v, k): return tuple(a * k for a in v)
    esfriar = {o: {canal: chaves((0, vezes(v, -1)), (.25, vezes(v, -1.1)), (.7, vezes(v, -.3)), (1.1, O), (ESFRIAR, O)) for canal, v in canais.items()} for o, canais in POSE.items()}       # a água bate, ele ergue o braço e endurece
    racha = [(.2 + .12 * k, 1 + (.05 + .02 * k) * (1 if k % 2 else -1)) for k in range(8)]
    esquentar = {o: {canal: chaves((0, v), *[(t, vezes(v, f)) for t, f in racha], (1.35, vezes(v, -.45)), (1.7, vezes(v, -.35)), (2.1, vezes(v, .05)), (ESQUENTAR, O)) for canal, v in canais.items()} for o, canais in POSE.items()}     # treme, a casca quebra, e ele abre os braços
    esquentar["root"] = {"scale": chaves((0, UM), (1.15, (.97, .97, .97)), (1.35, (1.07, 1.07, 1.07)), (1.7, (1.03, 1.03, 1.03)), (ESQUENTAR, UM))}
    return {"parado": sempre(parado), "andar": sempre(andar), "congelado": sempre(congelado), "trilha": gesto(TRILHA, trilha), "erupcao": gesto(ERUPCAO, erupcao), "esfriar": gesto(ESFRIAR, esfriar), "esquentar": gesto(ESQUENTAR, esquentar)}


MOB = Mob(
    nome="golem_de_magma", titulo={"pt_BR": "Golem de Magma", "en_US": "Magma Golem"}, corpo=corpo, movimentos=movimentos, densidade=1.5, estados=("quente", "frio"), repouso={"frio": "congelado"},
    faz="Anda por cima da lava e deixa um caminho de pedra atrás. Na água vira obsidiana e trava, até alguém quebrar a casca.", no_estado={"esfriar": "frio"},
    acoes={"trilha": (TRILHA, "minecraft:cobblestone"), "erupcao": (ERUPCAO, "minecraft:magma_cream"), "esfriar": (ESFRIAR, "minecraft:water_bucket"), "esquentar": (ESQUENTAR, "minecraft:lava_bucket")},
    melhor={"trilha": .62, "erupcao": .52, "esfriar": .9, "esquentar": .6}, ovo=("#3C2F2F", "#FA9424"), caixa=(2.6, 2.8), limites=(6, 6.5, 2.4), vida=100,
    componentes={"minecraft:fire_immune": {}})
