"""Rei Bigorna: o chefe dos golens de sucata. A cabeça é uma bigorna com coroa, um punho é um martelo de forja, e o outro braço é um ímã.

O ímã puxa quem usa armadura de ferro, e ele cresce juntando o ferro do chão. O estado `furia` acende as rachaduras: é a segunda metade da luta."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, retas, sempre
from .tinta import ESCURO, FERRO, FERRUGEM, FOGO, chapa, escuro, furo

PRETO = [(24, 24, 30), (38, 38, 46), (54, 55, 64), (72, 74, 84), (94, 96, 106), (124, 127, 136), (166, 170, 178)]
VERMELHO = [(78, 14, 18), (120, 22, 24), (164, 32, 30), (204, 50, 40), (232, 84, 62), (248, 130, 100), (255, 178, 150)]
OURO = [(112, 68, 16), (168, 108, 24), (214, 152, 40), (244, 196, 66), (254, 226, 118), (255, 246, 190), (255, 252, 226)]
FAISCA = [(30, 70, 150), (58, 124, 220), (130, 190, 255), (226, 244, 255)]


def _racha(t, estado, quantas=2):
    """Rachaduras por onde o metal derretido aparece: escuras na calma, acesas na fúria."""
    if min(t.w, t.h) < 9:
        return
    for _ in range(quantas):
        x, y, pontos = t.sorte.randrange(2, t.w - 2), 0 if t.sorte.random() < .5 else t.h // 3, []
        while y < t.h and len(pontos) < 6:
            pontos.append((x, y))
            x, y = int(np.clip(x + t.sorte.choice((-3, -2, 2, 3)), 1, t.w - 2)), y + t.sorte.choice((2, 3, 4))
        if len(pontos) > 1:
            linha = t.forma(pontos, True)
            perto = np.zeros_like(linha)
            perto[:, 1:] |= linha[:, :-1]; perto[:, :-1] |= linha[:, 1:]
            if estado == "furia":
                t.cor(FOGO[1], perto & ~linha)
                t.tons(FOGO, 3 + (t.ruido(2) > .5), linha, luz=True)
            else:
                t.cor(ESCURO, linha)


def placa(estado, ferrugem=.3, tabela=FERRO, rachas=0, tom=0):
    base = chapa(ferrugem, "cantos", tabela, tom=tom)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado not in ("up", "down"):
            _racha(t, estado, rachas)
    return pinta


def fornalha(estado):
    """A barriga: a boca da fornalha com a grade na frente do metal derretido."""
    def pinta(t, lado, cubo):
        chapa(.45, "cantos")(t, lado, cubo)
        boca = t.caixa(6, 3, t.w - 12, t.h - 5)
        a, v = t.ruido(3.4), (t.y - 3) / (t.h - 5)
        t.tons(FOGO, (1 if estado == "normal" else 2) + (a > .35) + (v > .45) + (v > .7) * (a > .3), boca, luz=True)
        moldura = t.caixa(5, 2, t.w - 10, t.h - 3) & ~boca
        t.cor(FERRO[1], moldura)
        t.tons(FERRO, 2 + (t.x % 4 == 2), boca & (t.x % 4 >= 2) & (t.x > 6))
        t.cor(FERRO[4], boca & (t.y == t.h // 2 + 1))
    return pinta


def rosto(estado):
    """A cintura da bigorna faz de cara: duas frestas acesas embaixo da aba, e a boca de dentes de serra."""
    def pinta(t, lado, cubo):
        chapa(.1, None, PRETO)(t, lado, cubo)
        meio = abs(t.x - (t.w - 1) / 2)
        olhos = (meio > 1.4) & (meio < 6) & (t.y >= 2) & (t.y <= 4) & (t.y - 1 >= (6 - meio) * .34)
        t.cor((14, 10, 12), (meio < 7) & (t.y >= 1) & (t.y <= 5))
        t.tons(FOGO, (3 if estado == "normal" else 4) + (meio > 2.6) * (meio < 4.6), olhos, luz=True)
        boca = (t.y >= t.h - 4) & (t.y <= t.h - 2) & (meio < 6)
        t.cor((14, 10, 12), boca)
        t.tons(FOGO, 2 + (estado == "furia"), boca & ((t.x + t.y) % 3 == 0), luz=True)
    return pinta


def ima(t, lado, cubo):
    """Esmalte vermelho lascado, com o ferro aparecendo nas quinas."""
    chapa(.08, None, VERMELHO, gasto=FERRO)(t, lado, cubo)
    t.tons(FERRO, 3, (t.beira() < 2) & (t.ruido(2) > .66))


def polo(estado):
    """As pontas brancas do ímã; na fúria, com faíscas."""
    def pinta(t, lado, cubo):
        chapa(.05, None, [tuple(min(255, v + 46) for v in k) for k in FERRO], gasto=FERRUGEM)(t, lado, cubo)
        if estado == "furia" and lado != "up":
            _raio = abs(t.ruido(3) - .5) < .06
            t.tons(FAISCA, 2 + (t.ruido(2) > .5), _raio, luz=True)
    return pinta


ouro, preto, claro = chapa(.04, None, OURO, tom=0, gasto=FERRUGEM), chapa(.08, "cantos", PRETO, tom=0), chapa(.05, None, PRETO, tom=2)


def aro(t, lado, cubo):
    """A coroa vista de cima: um aro de ouro, e no meio o ferro da bigorna."""
    ouro(t, lado, cubo)
    t.tons(PRETO, 3 + (t.ruido(5) > .5), t.beira() >= 3)
    t.cor(OURO[0], t.beira() == 3)


trave, cano = chapa(.25, "linha", FERRO, tom=1), chapa(.5, None, FERRO, tom=-1)
LADOS = (("left", 1), ("right", -1))


def corpo(estado="normal"):
    f, r = (lambda ferrugem=.3, rachas=0, tom=0: placa(estado, ferrugem, FERRO, rachas, tom)), placa(estado, .75)
    coroa = [(x, z, a) for x, a in ((-9, 8), (-3, 6), (3.2, 8.5)) for z in (-16.5,)] + [(6.4, -10.5, 6), (6.4, -3.5, 8), (6.4, 4, 6.5), (-9.2, -9.5, 6), (-9.2, -2.5, 8.5), (-9.2, 4.5, 6)]
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 28, 0), [c(f(.4), [-14, 23, -9], [28, 10, 18]), c(preto, [-7, 18.5, -9.75], [14, 9, 3])]),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "body", (12 * s, 27, 0), [par(s, r, [5, 14, -7.5], [15, 15, 15]), par(s, trave, [4.4, 17, -8.4], [16.2, 4, 16.8])]),
            osso(f"foot_{n}", f"leg_{n}", (12 * s, 14, 0), [par(s, escuro(), [7.5, 7, -5], [10, 9, 10]), par(s, f(.3, 1), [3, 0, -13], [19, 8.5, 23]), par(s, trave, [4.5, .05, -16], [16, 5, 4])]))],
        osso("torso", "body", (0, 32, 0), [
            c(f(.45), [-17, 31, -11], [34, 17, 22], north=fornalha(estado)), c(f(.25, 2), [-23, 46, -14], [46, 19, 28]), c(trave, [-24, 45, -15], [48, 4, 30]), c(trave, [-24, 62, -15], [48, 4, 30]),
            *dois(trave, [14.5, 32.5, -12.5], [4, 13, 4]), c(preto, [-6, 52, -16], [12, 9, 3]), c(ouro, [-3.5, 54, -16.75], [7, 5, 1.5]),
            c(r, [-15, 34, 10.5], [30, 11, 4])]),
        osso("gear", "torso", (0, 55, 15), [c(trave, [-9, 46, 14.25], [18, 18, 3]), *[c(preto, [-13.5, 52.25, 14.1 + .12 * k], [27, 5.5, 2.5], [0, 0, 45 * k], [0, 55, 15]) for k in range(4)], c(ouro, [-3.5, 51.5, 16.5], [7, 7, 2.5])]),
        *[osso(f"pipe_{n}", "torso", (15 * s, 64, 8), [par(s, cano, [12, 64, 5], [6, 14, 6]), par(s, trave, [11, 77, 4], [8, 5, 8], up=furo(cano))], (-10, 0, 8 * s), **({"fumaca": (15, 84, 8)} if s > 0 else {})) for n, s in LADOS],
        osso("head", "torso", (0, 66, -5), [
            c(escuro(), [-5, 64, -9], [10, 5, 10]), c(preto, [-10, 68, -14], [20, 4.5, 19]), c(preto, [-7.5, 72, -12], [15, 11, 15], north=rosto(estado)),
            c(claro, [-10.5, 82.5, -17.5], [21, 8.5, 27]), c(claro, [-7, 84, -26], [14, 6, 9]), c(claro, [-4, 85, -33], [8, 4, 7.5])]),
        osso("crown", "head", (0, 91, -5), [c(ouro, [-10, 90.5, -17], [20, 2.5, 25.5], up=aro), *[c(ouro, [x, 92.5, z], [3, a, 3]) for x, z, a in coroa]]),
        osso("arm_right", "torso", (-28, 57, 0), [par(-1, r, [23, 47, -10], [15, 19, 20]), par(-1, trave, [22.6, 60, -10.75], [16.5, 4, 21.5]), par(-1, ouro, [29, 66, -3], [5, 6, 6]), par(-1, escuro(), [26, 36, -5], [9, 13, 10])], (0, 0, 5)),
        osso("forearm_right", "arm_right", (-30.5, 38, 0), [par(-1, f(.35, 1), [22.5, 21, -8.5], [16, 17, 17]), par(-1, trave, [21.9, 33, -9.25], [17.2, 4, 18.5])], (-14, 0, -3)),
        osso("hammer", "forearm_right", (-30.5, 22, 0), [par(-1, preto, [20, 6, -17], [21, 16, 34]), *[par(-1, claro, [19, 5, z], [23, 18, 5]) for z in (-20, 15)], par(-1, ouro, [24, 21.4, -4], [13, 2, 8])]),
        osso("arm_left", "torso", (28, 57, 0), [par(1, r, [23, 47, -9], [14, 18, 18]), par(1, trave, [22.6, 59, -9.75], [15.5, 4, 19.5]), par(1, escuro(), [26, 34, -4], [8, 15, 8])], (0, 0, -5)),
        osso("forearm_left", "arm_left", (30, 37, 0), [par(1, f(.35), [23.5, 25, -6.5], [13, 12, 13]), par(1, trave, [23, 32, -7.1], [14, 3, 14.2])], (-14, 0, 3)),
        osso("magnet", "forearm_left", (30, 25, 0), [
            par(1, ima, [17, 16, -5.5], [26, 10, 11]), par(1, ima, [17.1, 8, -5.4], [8.5, 9, 10.8]), par(1, ima, [34.4, 8, -5.4], [8.5, 9, 10.8]), par(1, polo(estado), [16.8, 1.5, -5.6], [8.9, 7, 11.2]), par(1, polo(estado), [34.3, 1.5, -5.6], [8.9, 7, 11.2])], pull=(30, 0, 0))]


MARTELADA, ATRAIR, CRESCER, MORTE = 2.4, 3.2, 3.2, 5.0
O, UM = (0, 0, 0), (1, 1, 1)


def movimentos():
    parado = {                                               # respira pesado, com a engrenagem rodando nas costas
        "torso": {"rotation": [onda(1.2, 70), onda(1.5, 35), 0], "position": [0, onda(.4, 70, 40), 0]}, "head": {"rotation": OLHAR}, "gear": {"rotation": [0, 0, "q.anim_time * 45"]},
        "arm_right": {"rotation": [onda(2, 70, 50), 0, onda(1, 70)]}, "arm_left": {"rotation": [onda(-2, 70, 50), 0, onda(-1, 70)]}, "magnet": {"rotation": [0, onda(8, 50), 0]}, "forearm_right": {"rotation": [onda(2, 70, 90), 0, 0]}}
    volta = 17
    andar = {                                                # cada passo faz o corpo inteiro descer
        "body": {"position": [0, f"math.abs({passo(1, 0, volta)}) * 2 - 0.4", 0], "rotation": [0, 0, passo(3.5, 0, volta)]}, "torso": {"rotation": [5, passo(7, 0, volta), 0]}, "head": {"rotation": [-4, passo(-6, 0, volta), 0]},
        **{f"leg_{n}": {"rotation": [passo(24 * s, 0, volta), 0, passo(-3.5, 0, volta)], "position": [0, f"math.max(0, {passo(4 * s, -90, volta)})", 0]} for n, s in LADOS}, **{f"foot_{n}": {"rotation": [f"math.max(0, {passo(12 * s, -90, volta)}) + {passo(-18 * s, 0, volta)}", 0, 0]} for n, s in LADOS},
        "arm_left": {"rotation": [passo(-18, 0, volta), 0, 0]}, "arm_right": {"rotation": [passo(18, 0, volta), 0, 0]}}
    martelada = {                                            # ergue o martelo por cima da cabeça e racha o chão
        "body": {"position": chaves((0, O), (.8, (0, 1.5, 4)), (1.1, (0, -4, -6)), (1.6, (0, -4, -6)), (MARTELADA, O))}, "torso": {"rotation": chaves((0, O), (.8, (-18, -22, 0)), (1.1, (34, 16, 0)), (1.25, (30, 16, 0)), (1.6, (32, 16, 0)), (MARTELADA, O))},
        "arm_right": {"rotation": chaves((0, O), (.8, (-168, 0, 8)), (1.1, (-70, 0, -6)), (1.6, (-66, 0, -6)), (MARTELADA, O))}, "forearm_right": {"rotation": chaves((0, O), (.8, (-30, 0, 0)), (1.1, (12, 0, 0)), (1.6, (12, 0, 0)), (MARTELADA, O))},
        "hammer": {"rotation": chaves((0, O), (.8, (-10, 0, 0)), (1.1, (18, 0, 0)), (1.6, (18, 0, 0)), (MARTELADA, O))}, "arm_left": {"rotation": chaves((0, O), (.8, (22, 0, -18)), (1.1, (30, 0, -26)), (1.6, (28, 0, -24)), (MARTELADA, O))},
        "head": {"rotation": chaves((0, O), (.8, (8, 16, 0)), (1.1, (-22, -10, 0)), (1.6, (-20, -10, 0)), (MARTELADA, O))},
        "leg_left": {"rotation": chaves((0, O), (.8, (6, 0, 0)), (1.1, (-26, 0, 0)), (1.6, (-26, 0, 0)), (MARTELADA, O)), "position": chaves((0, O), (.8, O), (1.1, (0, 2, 0)), (1.6, (0, 2, 0)), (MARTELADA, O))}, "foot_left": {"rotation": chaves((0, O), (1.1, (26, 0, 0)), (1.6, (26, 0, 0)), (MARTELADA, O))},
        "leg_right": {"rotation": chaves((0, O), (1.1, (16, 0, 0)), (1.6, (16, 0, 0)), (MARTELADA, O))}, "crown": {"position": chaves((0, O), (1.05, O), (1.2, (0, 3.5, 0)), (1.4, O), (MARTELADA, O))}}
    treme = [(.9 + .14 * k, (1.06, 1.06, 1.06) if k % 2 else (1.14, 1.14, 1.14)) for k in range(12)]
    atrair = {                                               # aponta o ímã para a frente e puxa: o ímã vibra, e ele firma os pés para trás
        "body": {"position": chaves((0, O), (.7, (0, -2.5, 3)), (2.6, (0, -2.5, 5)), (ATRAIR, O))}, "torso": {"rotation": chaves((0, O), (.7, (-6, -20, 0)), (1.6, (-10, -22, 0)), (2.6, (-14, -24, 0)), (ATRAIR, O))},
        "arm_left": {"rotation": chaves((0, O), (.7, (-82, 16, 0)), (2.6, (-86, 18, 0)), (ATRAIR, O))}, "forearm_left": {"rotation": chaves((0, O), (.7, (8, 0, 0)), (2.6, (4, 0, 0)), (ATRAIR, O))}, "magnet": {"scale": chaves((0, UM), (.7, UM), *treme, (2.7, UM), (ATRAIR, UM)), "rotation": chaves((0, O), (.7, (0, 90, 0)), (2.6, (0, 90, 0)), (ATRAIR, O))},
        "head": {"rotation": chaves((0, O), (.7, (4, 18, 0)), (2.6, (6, 20, 0)), (ATRAIR, O))}, "arm_right": {"rotation": chaves((0, O), (.7, (26, 0, 16)), (2.6, (32, 0, 20)), (ATRAIR, O))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.7, (-14 * s, 0, 0)), (2.6, (-14 * s, 0, 0)), (ATRAIR, O)), "position": chaves((0, O), (.7, (0, 2.2, 0)), (2.6, (0, 2.2, 0)), (ATRAIR, O))} for n, s in LADOS}, **{f"foot_{n}": {"rotation": chaves((0, O), (.7, (14 * s, 0, 0)), (2.6, (14 * s, 0, 0)), (ATRAIR, O))} for n, s in LADOS}}
    crescer = {                                              # se encolhe, estufa em três trancos e urra com os braços abertos
        "root": {"scale": chaves((0, UM), (.6, (.96, .94, .96)), (.9, (1.06, 1.06, 1.06)), (1.1, (1.03, 1.03, 1.03)), (1.4, (1.12, 1.12, 1.12)), (1.6, (1.08, 1.08, 1.08)), (1.9, (1.2, 1.2, 1.2)), (2.6, (1.18, 1.18, 1.18)), (CRESCER, UM))},
        "torso": {"rotation": chaves((0, O), (.6, (24, 0, 0)), (1.9, (-16, 0, 0)), (2.6, (-14, 0, 0)), (CRESCER, O))}, "head": {"rotation": chaves((0, O), (.6, (20, 0, 0)), (1.9, (-20, 0, 0)), (2.1, (-18, 8, 0)), (2.35, (-18, -8, 0)), (2.6, (-16, 0, 0)), (CRESCER, O))},
        "arm_right": {"rotation": chaves((0, O), (.6, (-34, 0, -10)), (1.9, (-20, 0, 62)), (2.6, (-20, 0, 58)), (CRESCER, O))}, "arm_left": {"rotation": chaves((0, O), (.6, (-34, 0, 10)), (1.9, (-20, 0, -62)), (2.6, (-20, 0, -58)), (CRESCER, O))},
        "gear": {"rotation": chaves((0, O), (.6, O), (2.6, (0, 0, 720)), (3, (0, 0, 720)), (3.01, O), (CRESCER, O))}, "crown": {"position": chaves((0, O), (1.8, O), (2, (0, 4, 0)), (2.2, O), (CRESCER, O))}}
    morte = {                                                # cai de joelhos, os braços se soltam, e a cabeça rola com a coroa
        "body": {"position": chaves((0, O), (.5, (0, 1, 2)), (1.2, (0, -13, 0)), (1.35, (0, -12, 0)), (1.5, (0, -13, 0)), (MORTE, (0, -13, 0))), "rotation": chaves((0, O), (.5, (-8, 0, 4)), (1.2, (4, 0, 0)), (MORTE, (4, 0, 0)))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.5, O), (1.2, (-42, 0, 6 * s)), (MORTE, (-42, 0, 6 * s)))} for n, s in LADOS}, **{f"foot_{n}": {"rotation": chaves((0, O), (.5, O), (1.2, (100, 0, 0)), (MORTE, (100, 0, 0)))} for n, _ in LADOS},
        "torso": {"rotation": chaves((0, O), (.5, (-14, 10, 0)), (1.2, (10, 0, 0)), (2.2, (14, 0, 0)), (3, (30, 0, 4)), (MORTE, (30, 0, 4)))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-60, 0, 30)), (1.4, (-4, 0, 6)), (MORTE, (-20, 0, 8))), "position": chaves((0, O), (1.4, O), (1.85, (4, -8, -2)), (MORTE, (4, -8, -2)))}, "arm_left": {"rotation": chaves((0, O), (.5, (-60, 0, -30)), (1.6, (-4, 0, -6)), (MORTE, (-20, 0, -10))), "position": chaves((0, O), (1.7, O), (2.1, (-4, -9, -2)), (MORTE, (-4, -9, -2)))},
        "head": {"rotation": chaves((0, O), (.5, (-20, 0, 0)), (1.4, (12, 0, 0)), (2.6, (24, 0, 0)), (3.1, (70, 30, 10)), (3.6, (118, 70, 20)), (MORTE, (120, 74, 20))), "position": chaves((0, O), (2.6, O), (3.1, (0, -14, -24)), (3.5, (0, -36, -28)), (3.7, (0, -33, -30)), (3.9, (0, -36, -31)), (MORTE, (0, -36, -31)))},
        "crown": {"position": chaves((0, O), (3.1, O), (3.6, (0, 9, 4)), (MORTE, (0, 10, 5))), "rotation": chaves((0, O), (3.1, O), (3.6, (24, 0, 30)), (MORTE, (26, 0, 34)))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "martelada": gesto(MARTELADA, martelada), "atrair": gesto(ATRAIR, atrair), "crescer": gesto(CRESCER, crescer), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="rei_bigorna", titulo={"pt_BR": "Rei Bigorna", "en_US": "Anvil King"}, corpo=corpo, movimentos=movimentos, densidade=1, estados=("normal", "furia"),
    faz="O chefe dos golens de sucata. Junta o ferro do chão e cresce durante a luta. O ímã puxa quem usa armadura de ferro.", no_estado={"crescer": "furia", "morte": "furia"},
    acoes={"martelada": (MARTELADA, "minecraft:anvil"), "atrair": (ATRAIR, "minecraft:lodestone"), "crescer": (CRESCER, "minecraft:iron_block"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"martelada": .5, "atrair": .5, "crescer": .66, "morte": .8}, ovo=("#48484E", "#CC3228"), caixa=(3, 5.6), limites=(9, 9, 3.4), longe=40, vida=350)
