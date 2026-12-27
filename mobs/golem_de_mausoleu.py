"""Golem de Mausoléu: um cofre de cemitério que anda, com seus itens trancados no peito, e só abre para o dono.

O tronco é o túmulo, e no meio dele tem uma cela de verdade: o fundo recuado, a grade de duas folhas com cadeado, e os itens flutuando dentro. No estado `vazio`
os itens já foram devolvidos e os olhos descansam."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import FERRO, FERRUGEM, MADEIRA, campo, chapa, escuro, liso, onde

PEDRA = [(42, 48, 50), (62, 69, 70), (84, 92, 91), (104, 112, 109), (124, 132, 127), (148, 155, 149), (176, 182, 174)]
MUSGO = [(36, 54, 28), (52, 76, 36), (70, 98, 44), (92, 122, 56), (120, 150, 74)]
ALMA = [(10, 46, 58), (16, 84, 98), (30, 142, 156), (76, 208, 212), (158, 244, 238), (232, 255, 252)]
CORVO = [(18, 18, 26), (28, 28, 40), (42, 42, 60), (64, 66, 92)]
OURO = [(150, 92, 20), (206, 146, 36), (244, 200, 70), (255, 236, 150)]
GEMA = [(20, 96, 110), (44, 168, 176), (112, 226, 222), (214, 255, 250)]
CERA = [(150, 136, 112), (196, 184, 156), (226, 218, 194), (244, 240, 224)]
NEGRO = (12, 16, 20)
LADOS = (("left", 1), ("right", -1))


def pedra(musgo=.35, tom=0):
    """Pedra lascada e fria. O musgo cobre o que olha para cima e escorre pelas beiras."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 3.2), campo(x, y, z, 1.1, 5)
        t.tons(PEDRA, 2 + tom + (a > .4) + (a > .62) + (b > .72) - (b < .24) + (lado == "up") - (lado == "down"))
        t.moldura(PEDRA)
        m = campo(x, y, z, 2.6, 9)
        if lado == "up":
            verde = m > .72 - musgo * .8
        else:
            topo = cubo["origin"][1] + cubo["size"][1]
            verde = (topo - y) < (m - .62 + musgo * .5) * 9
        t.tons(MUSGO, 1 + (b > .4) + (b > .62) + (t.grao() > .9), verde)
    return pinta


def rosto(estado):
    """A testa: a cruz entalhada, e os dois olhos de alma. Vazio, ele fecha os olhos."""
    def pinta(t, lado, cubo):
        pedra(.3)(t, lado, cubo)
        meio = abs(t.x - (t.w - 1) / 2)
        olho = (meio > 4) & (meio < 13) & (t.y >= 6) & (t.y < 13)
        t.cor(NEGRO, olho)
        if estado == "vazio":
            t.tons(ALMA, 3, (meio > 5) & (meio < 12) & (t.y == 10), luz=True)
        else:
            alto = 7 + np.clip((8 - meio) * .5, 0, 3)        # a pálpebra cai para dentro: triste, não bravo
            fogo = (meio > 5) & (meio < 12) & (t.y >= alto) & (t.y < 12)
            t.tons(ALMA, 3 + (abs(meio - 8.5) < 2) + (t.y > 9), fogo, luz=True)
        t.cor(PEDRA[0], (t.y == 15) & (meio < 7) & (t.x % 5 > 0))
        t.cor(PEDRA[6], (t.y == 5) & (meio > 3) & (meio < 14))
    return pinta


def cruz(t, lado, cubo):
    pedra(.1)(t, lado, cubo)
    meio, dentro = abs(t.x - (t.w - 1) / 2), t.beira() > 0
    t.cor(PEDRA[0], dentro & ((meio < 1) | (meio < 4) & (abs(t.y - 3.5) < 1)))
    t.cor(PEDRA[5], dentro & (meio < 4) & (meio > 1) & (t.y == 5))


def fundo(estado):
    """O fundo da cela: o brilho das almas sobe do chão."""
    def pinta(t, lado, cubo):
        a, v = t.ruido(3.5), t.y / t.h
        if estado == "vazio":
            t.tons(PEDRA, (a > .55) * 1 + (v > .8))
        else:
            t.tons(ALMA, (v + a * .5 > .55) * 1 + (v + a * .6 > .95) + (v + a * .5 > 1.22), luz=True)
    return pinta


def costas(t, lado, cubo):
    """Atrás, a inscrição que o tempo apagou."""
    pedra(.5)(t, lado, cubo)
    for fila, (a, b) in enumerate(((8, 32), (11, 29), (8, 26))):
        t.cor(PEDRA[0], (t.y // 2 == 3 + fila * 3) & (t.x >= a) & (t.x < b) & (t.ruido(1.6) > .35))


def lanterna(t, lado, cubo):
    """Vidro com o fogo das almas dentro, e as quinas de ferro."""
    if lado in ("up", "down"):
        return escuro()(t, lado, cubo)
    longe = np.hypot(t.x - (t.w - 1) / 2, (t.y - t.h * .6) * .8)
    t.tons(ALMA, 1 + (longe < t.w * .5) + (longe < t.w * .38) + (longe < t.w * .24) + (longe < t.w * .12), luz=True)
    t.cor(FERRO[0], (t.x == 0) | (t.x == t.w - 1))


def cabeca_do_corvo(t, lado, cubo):
    pena(t, lado, cubo)
    if lado in ("east", "west"):
        t.cor((236, 240, 244), t.caixa(1, 1, 2, 2))
        t.cor((150, 20, 34), t.caixa(1 if lado == "west" else 2, 1, 1, 2))


def cadeado(t, lado, cubo):
    chapa(.05, None, [OURO[0], OURO[0], OURO[1], OURO[1], OURO[2], OURO[3], OURO[3]], gasto=FERRUGEM)(t, lado, cubo)
    if lado == "north":
        t.cor((40, 22, 8), abs(t.x - (t.w - 1) / 2) < 1)


pena, grade = liso(CORVO, 1), chapa(.35, None, FERRO)
lamina, macã, folha, cabo = liso(GEMA, 2, .5, 1.5), liso(OURO, 2, .55, 2), liso(MUSGO, 3), liso(MADEIRA, 2)
petala, cera, chama = liso([(120, 18, 22), (176, 30, 32), (222, 54, 46)], 1), liso(CERA, 2), None


def fogo(t, lado, cubo):
    t.tons(ALMA, 3 + (t.y > t.h * .4), luz=True)


def _flor(x, z, alto):
    return [detalhe(c(folha, [x, 13.9, z], [.7, alto, .7])), detalhe(c(petala, [x - .8, 13.9 + alto, z - .8], [2.3, 1.4, 2.3]))]


def _folha(n, s):
    """Uma folha da grade: duas barras e duas travessas, com a dobradiça na coluna."""
    return osso(f"gate_{n}", "torso", (6.2 * s, 19, -4.6), [*[par(s, grade, [x, 14.1, -5.1], [.9, 10.6, .9]) for x in (1.1, 4.1)], *[par(s, grade, [.1, y, -5.3], [6.1, 1, .7]) for y in (16, 21.4)]])


def corpo(estado="guardando"):
    p, claro, limpa = pedra(), pedra(.25, 1), pedra(.1)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 11, 0), [c(claro, [-11, 10, -6.5], [22, 4, 13]), *_flor(8.6, -6.2, 2.6), *_flor(-9.6, -5.9, 1.8), *_flor(10, -3.4, 1.4)]),
        osso("torso", "body", (0, 14, 0), [
            c(p, [-10, 13.9, 1.5], [20, 11, 3.5], north=fundo(estado), south=costas), *dois(p, [6.2, 13.9, -4.5], [3.8, 11, 6.1]), c(p, [-10.3, 24.8, -4.8], [20.6, 10.5, 9.9], north=rosto(estado)),
            c(limpa, [-8, 35.2, -4.4], [16, 5, 9.2], north=cruz, south=cruz), c(p, [-5.2, 40.1, -4], [10.4, 2.8, 8.4])]),
        *[_folha(*k) for k in LADOS],
        osso("lock", "torso", (0, 21, -5.6), [c(cadeado, [-1.6, 17, -6.3], [3.2, 3, 1.4]), detalhe(c(grade, [-1.1, 19.9, -5.9], [2.2, 1.4, .7]))]),
        osso("item_sword", "torso", (-2.7, 19.4, -1.6), [silhueta(c(lamina, [-3.3, 18.4, -2], [1.2, 5, .8])), silhueta(c(cabo, [-4.4, 17.4, -2.2], [3.4, 1.1, 1.2])), detalhe(c(cabo, [-3.2, 15.4, -2.1], [1, 2.1, 1]))], (0, 0, -14)),
        osso("item_apple", "torso", (2.6, 17.6, -1.6), [silhueta(c(macã, [1.1, 16, -3.1], [3, 3, 3])), detalhe(c(folha, [2.4, 18.9, -1.9], [.6, 1, .6]))]),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "body", (5.6 * s, 11.5, 0), [par(s, p, [2, 3.3, -3.8], [7.2, 8, 7.6])]),
            osso(f"foot_{n}", f"leg_{n}", (5.6 * s, 3.5, 0), [par(s, claro, [1.3, 0, -6.8], [8.6, 3.6, 11.2])]))],
        osso("arm_right", "torso", (-13, 30.5, 0), [par(-1, p, [10.4, 25.4, -4.4], [7.6, 8.8, 9]), par(-1, escuro(PEDRA, 2), [11.6, 18.6, -2.6], [5.2, 7.2, 5.2]),
                                                     *[k for x, z, a in ((12, -2.6, 3), (15, .6, 1.8)) for k in (silhueta(par(-1, cera, [x, 34, z], [1.8, a, 1.8])), par(-1, fogo, [x + .5, 34 + a, z + .5], [.8, 1.5, .8]))]], (-22, 0, 3)),
        osso("forearm_right", "arm_right", (-14.2, 20, 0), [par(-1, claro, [10.4, 10.4, -4], [7.6, 9.4, 8]), par(-1, p, [11.2, 7.4, -3.2], [6, 3.2, 6.4])], (-52, 0, 0)),
        osso("lantern", "forearm_right", (-14.2, 8, -1.4), [par(-1, grade, [13.8, 5.4, -1.8], [.8, 3, .8]), par(-1, escuro(), [12, 4.4, -3.6], [4.4, 1.4, 4.4]), par(-1, lanterna, [11.6, -1.2, -4], [5.2, 5.7, 5.2]), par(-1, escuro(), [11.3, -2.2, -4.3], [5.8, 1.2, 5.8])], (74, 0, -3)),
        osso("arm_left", "torso", (13, 30.5, 0), [par(1, p, [10.4, 25.4, -4.8], [8.6, 8.8, 9.8]), par(1, escuro(PEDRA, 2), [12, 18.6, -2.7], [5.6, 7.2, 5.6])], (0, 0, -3)),
        osso("forearm_left", "arm_left", (14.8, 20, 0), [par(1, claro, [10.4, 9.6, -4.7], [9, 10.2, 9.4]), par(1, grade, [10.1, 14.6, -5.1], [9.6, 1.6, 10.2]), par(1, p, [11, 5.2, -4.1], [7.8, 4.6, 8.2])], (-10, 0, 0)),
        osso("crow", "arm_left", (14.6, 34.2, .4), [c(pena, [13.1, 35.6, -1.8], [3, 3, 4.8], [-24, 0, 0]), detalhe(c(pena, [13.6, 34.8, 2.2], [2, .8, 3.4], [-34, 0, 0])), *[detalhe(c(cabo, [x, 34.1, -.2], [.5, 1.8, .5])) for x in (13.7, 15)]]),
        osso("crow_head", "crow", (14.6, 38.4, -1.4), [silhueta(c(cabeca_do_corvo, [13.2, 37.8, -3.2], [2.8, 2.7, 2.8])), detalhe(c(liso(FERRO, 1), [14.1, 38.2, -5], [1, 1, 1.9]))])]


EMERGIR, DEVOLVER, PROTEGER, DESCANSAR = 3.4, 3.6, 2.4, 3.6
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)


def movimentos():
    pio = "math.sin(q.anim_time * 73) > 0.2 ? 38 : (math.sin(q.anim_time * 131) > 0.4 ? -44 : 4)"        # o corvo vira a cabeça de repente, como ave
    parado = {
        "torso": {"rotation": [onda(.8, 50), "math.clamp(q.target_y_rotation, -40, 40) * 0.35", 0], "position": [0, onda(.25, 50, 40), 0]}, "arm_left": {"rotation": [onda(1.6, 50, 60), 0, 0]}, "arm_right": {"rotation": [onda(1.4, 50, 30), 0, 0]},
        "lantern": {"rotation": [onda(5, 70), 0, onda(4, 52)]}, "crow_head": {"rotation": [onda(4, 160), pio, 0]}, "item_sword": {"position": [0, onda(.45, 80), 0], "rotation": [0, onda(26, 45), 0]}, "item_apple": {"position": [0, onda(.45, 80, 120), 0], "rotation": [0, "q.anim_time * 50", 0]}}
    volta = 38
    andar = {                                                # arrasta a pedra: um lado de cada vez
        "body": {"rotation": [0, 0, passo(5, 0, volta)], "position": [0, f"math.abs({passo(.8, 0, volta)})", 0]}, "torso": {"rotation": [4, passo(5, 0, volta), 0]}, **{f"leg_{n}": {"rotation": [passo(26 * s, 0, volta), 0, passo(-5, 0, volta)], "position": [0, f"math.max(0, {passo(1.6 * s, -90, volta)})", 0]} for n, s in LADOS},
        **{f"foot_{n}": {"rotation": [passo(-20 * s, 0, volta), 0, 0]} for n, s in LADOS}, "arm_left": {"rotation": [passo(-24, 0, volta), 0, 0]}, "arm_right": {"rotation": [passo(8, 0, volta), 0, 0]}, "lantern": {"rotation": [passo(16, 60, volta), 0, passo(8, 0, volta)]}, "crow": {"rotation": [0, 0, passo(-5, 0, volta)]}}
    emergir = {                                              # a mão sai da terra primeiro, apoia, e puxa o corpo inteiro para fora
        "root": {"position": chaves((0, (0, -46, 0)), (.5, (0, -40, 0)), (1, (0, -39, 0)), (1.2, (0, -37, 0)), (1.9, (0, -20, 0)), (2.1, (0, -20, 0)), (2.7, (0, .6, 0)), (2.9, O), (EMERGIR, O)), "rotation": chaves((0, O), (1, O), (1.4, (0, 0, 5)), (1.8, (0, 0, -5)), (2.3, (0, 0, 4)), (2.8, O), (EMERGIR, O))},
        "arm_left": {"rotation": chaves((0, (-176, 0, 0)), (.9, (-172, 0, -8)), (1.2, (-150, 0, -14)), (1.9, (-92, 0, -14)), (2.6, (-20, 0, -10)), (EMERGIR, O))}, "forearm_left": {"rotation": chaves((0, O), (.5, (0, 0, 0)), (.8, (-30, 0, 0)), (1.2, (-46, 0, 0)), (1.9, (-10, 0, 0)), (EMERGIR, O))},
        "arm_right": {"rotation": chaves((0, (-60, 0, 0)), (1.9, (-70, 0, 0)), (2.6, (-20, 0, 0)), (EMERGIR, O))}, "torso": {"rotation": chaves((0, O), (1.9, (16, 0, 0)), (2.7, (10, 0, 0)), (3, (-5, 0, 0)), (EMERGIR, O))},
        "crow": {"position": chaves((0, O), (2.6, O), (2.75, (0, 3, 0)), (2.95, O), (EMERGIR, O))}, "lantern": {"rotation": chaves((0, O), (2, (30, 0, 0)), (2.5, (-24, 0, 0)), (2.9, (14, 0, 0)), (EMERGIR, O))}}
    abre = {f"gate_{n}": {"rotation": chaves((0, O), (.7, O), (1.15, (0, 112 * s, 0)), (1.3, (0, 104 * s, 0)), (2.9, (0, 106 * s, 0)), (3.3, O), (DEVOLVER, O))} for n, s in LADOS}
    devolver = {                                             # o cadeado cai, a grade abre, e os itens flutuam até o dono
        "lock": {"rotation": chaves((0, O), (.2, (0, 0, 24)), (.35, (0, 0, -24)), (.5, (0, 0, 20)), (.65, O), (DEVOLVER, O)), "position": retas((0, O), (.6, O), (.95, (0, -16, -3)), (1.1, (0, -16, -3)), (3.3, (0, -16, -3)), (3.31, O), (DEVOLVER, O)), "scale": retas((0, UM), (1.1, UM), (1.2, SOME), (3.35, SOME), (3.5, UM), (DEVOLVER, UM))}, **abre,
        "torso": {"rotation": chaves((0, O), (.6, (-3, 0, 0)), (1.4, (12, 0, 0)), (2.6, (14, 0, 0)), (3.2, O), (DEVOLVER, O))}, "body": {"position": chaves((0, O), (1.4, (0, -1, 0)), (2.6, (0, -1, 0)), (3.2, O), (DEVOLVER, O))}, **{f"leg_{n}": {"position": chaves((0, O), (1.4, (0, 1, 0)), (2.6, (0, 1, 0)), (3.2, O), (DEVOLVER, O))} for n, _ in LADOS},
        "item_sword": {"position": chaves((0, O), (1.1, O), (1.7, (-1, 4, -13)), (2.3, (-1, 5, -17)), (2.7, (-1, 4, -22)), (2.95, O), (DEVOLVER, O)), "rotation": chaves((0, O), (1.1, O), (1.7, (0, 180, 0)), (2.7, (0, 360, 14)), (2.95, O), (DEVOLVER, O)), "scale": retas((0, UM), (1.2, UM), (1.7, (1.5, 1.5, 1.5)), (2.4, (1.5, 1.5, 1.5)), (2.7, SOME), (3.4, SOME), (DEVOLVER, UM))},
        "item_apple": {"position": chaves((0, O), (1.2, O), (1.8, (2, 3, -13)), (2.4, (2, 4, -17)), (2.8, (2, 3, -22)), (2.98, O), (DEVOLVER, O)), "scale": retas((0, UM), (1.3, UM), (1.8, (1.4, 1.4, 1.4)), (2.5, (1.4, 1.4, 1.4)), (2.8, SOME), (3.4, SOME), (DEVOLVER, UM))},
        "arm_right": {"rotation": chaves((0, O), (1, (4, 30, 30)), (2.8, (4, 30, 30)), (DEVOLVER, O))}, "arm_left": {"rotation": chaves((0, O), (1, (-40, -20, -26)), (2.8, (-44, -20, -26)), (DEVOLVER, O))}, "crow": {"position": chaves((0, O), (1.2, O), (1.35, (0, 2, 0)), (1.5, O), (1.65, (0, 2, 0)), (1.8, O), (DEVOLVER, O))}}
    proteger = {                                             # se fecha em cima da cela: os dois braços na frente da grade
        "body": {"position": chaves((0, O), (.3, (0, -2.4, 1)), (1.9, (0, -2.4, 1)), (PROTEGER, O))}, **{f"leg_{n}": {"position": chaves((0, O), (.3, (0, 2.4, 0)), (1.9, (0, 2.4, 0)), (PROTEGER, O)), "rotation": chaves((0, O), (.3, (0, 0, -8 * s)), (1.9, (0, 0, -8 * s)), (PROTEGER, O))} for n, s in LADOS},
        "torso": {"rotation": chaves((0, O), (.3, (18, 0, 0)), (.7, (14, 0, 0)), *((1 + .1 * k, (14, 2.5 if k % 2 else -2.5, 0)) for k in range(6)), (1.9, (14, 0, 0)), (PROTEGER, O))}, "arm_left": {"rotation": chaves((0, O), (.3, (-50, 34, 10)), (1.9, (-50, 34, 10)), (PROTEGER, O))}, "forearm_left": {"rotation": chaves((0, O), (.3, (-34, 26, 40)), (1.9, (-34, 26, 40)), (PROTEGER, O))},
        "arm_right": {"rotation": chaves((0, O), (.3, (-14, -34, -8)), (1.9, (-14, -34, -8)), (PROTEGER, O))}, "crow": {"position": chaves((0, O), (.25, (0, 5, 1)), (1.8, (0, 7, 2)), (2.1, (0, 4, 1)), (PROTEGER, O)), "rotation": chaves((0, O), (.25, (-20, 0, 12)), (.6, (-10, 0, -12)), (1, (-20, 0, 12)), (1.4, (-10, 0, -12)), (1.8, (-10, 0, 8)), (PROTEGER, O))}}
    descansar = {                                            # abaixa a cabeça, encolhe os braços e a terra leva ele de volta
        "torso": {"rotation": chaves((0, O), (.7, (12, 0, 0)), (DESCANSAR, (6, 0, 0)))}, "arm_left": {"rotation": chaves((0, O), (.7, (-46, 24, 10)), (DESCANSAR, (-46, 24, 10)))}, "forearm_left": {"rotation": chaves((0, O), (.7, (-30, 20, 34)), (DESCANSAR, (-30, 20, 34)))},
        "arm_right": {"rotation": chaves((0, O), (.7, (16, -10, 0)), (DESCANSAR, (16, -10, 0)))}, "root": {"position": chaves((0, O), (1.1, O), (1.4, (0, -3, 0)), (1.7, (0, -4, 0)), (2.6, (0, -23, 0)), (2.8, (0, -23.5, 0)), (DESCANSAR, (0, -46, 0))), "rotation": chaves((0, O), (1.1, O), (1.5, (0, 0, 3)), (2.1, (0, 0, -4)), (2.7, (0, 0, 2)), (DESCANSAR, O))},
        "crow": {"position": chaves((0, O), (1.4, O), (1.8, (0, 6, 0)), (2.4, (6, 26, 4)), (3, (18, 58, 10)), (DESCANSAR, (34, 98, 18))), "rotation": chaves((0, O), (1.4, O), (2, (-20, -40, 0)), (2.6, (-20, -60, 12)), (DESCANSAR, (-20, -70, 0)))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "emergir": gesto(EMERGIR, emergir), "devolver": gesto(DEVOLVER, devolver), "proteger": gesto(PROTEGER, proteger), "descansar": gesto(DESCANSAR, descansar, loop="hold_on_last_frame")}


MOB = Mob(
    nome="golem_de_mausoleu", titulo={"pt_BR": "Golem de Mausoléu", "en_US": "Mausoleum Golem"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("guardando", "vazio"), esconde={"vazio": ("item_sword", "item_apple")},
    faz="Um cofre que anda: tranca seus itens na cela do peito, vai atrás de você e só abre para o dono. Vigia o cemitério com a lanterna das almas.", no_estado={"descansar": "vazio"},
    acoes={"emergir": (EMERGIR, "minecraft:bone"), "devolver": (DEVOLVER, "minecraft:chest"), "proteger": (PROTEGER, "minecraft:shield"), "descansar": (DESCANSAR, "minecraft:soul_sand")},
    melhor={"emergir": .5, "devolver": .56, "proteger": .5, "descansar": .62}, ovo=("#68706D", "#4CD0D4"), caixa=(1.8, 2.6), limites=(4.5, 5.4, 1.8), vida=60)
