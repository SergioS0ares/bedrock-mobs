"""Brutamonte Coagulado: o Coágulo que caiu no chão e criou corpo. Um gorila de carne que anda apoiado nos punhos, com quase três blocos de altura.

É a mesma carne do Coágulo: a pele esticada, as veias, o remendo, o osso quebrado e o bico franzido, que aqui é a cara inteira, afundada entre os ombros.
Os braços não fazem par. O direito é um tumor que virou marreta, cravado de ossos; o esquerdo é fino, e dele sai um osso partido que serve de lança.

Quando a Lua de Sangue acaba, ele derrete: a ação `morte` desfaz ele numa poça em pouco mais de um segundo."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .coagulo import ACESO, LABIO, batida
from .coagulo_colossal import carne, coalho, costurada, fincada, fratura, goela, gota, labio, miolo, remendo, veia
from .tinta import OSSO, nada, onde

MEIO, FINO = 27, 1.7                                         # onde o claro vira escuro, e o tamanho das manchas
pele, tumor, escura = carne(MEIO, FINO), carne(MEIO, FINO, vinco=True), carne(MEIO, FINO, -1)
marreta = carne(12, FINO, vinco=True)                        # o punho tem o claro e o escuro dele, senão embaixo viraria um bloco preto
CARA = 29                                                    # a altura do meio do bico
LADOS = (("left", 1), ("right", -1))


def lume(t, lado, cubo):
    """A garganta acesa."""
    t.tons(ACESO, 1 + (abs(t.x - (t.w - 1) / 2) < t.w * .25) - (t.beira() == 0), luz=True)


def dente(t, lado, cubo): t.tons(OSSO, 4 + (t.x < t.w / 2) + (lado == "up") - (t.y == t.h - 1))


def sola(t, lado, cubo):
    """O pé: a carne coalhada, com três dedos riscados na frente."""
    coalho(t, lado, cubo)
    if lado == "north":
        t.cor((40, 6, 14), (t.x % (t.w // 3) == 0) & (t.x > 0) & (t.y > t.h * .35))


def beira_da_boca(t, lado, cubo):
    """O lábio franzido da cara: as rugas correm para dentro do furo."""
    x, y, z = onde(t, lado, cubo)
    if lado == "north":
        t.tons(LABIO, 2 + (np.floor((np.arctan2(y - CARA, x) + np.pi) * 5) % 2 == 0) + (np.maximum(abs(x) / 1.3, abs(y - CARA)) > 4.4))
    else:
        t.tons(LABIO, 2 - (np.floor((x if lado in ("up", "down") else y) * 1.5) % 3 == 0) + (lado == "up") - (lado == "down"))


def corpo(estado="normal"):
    atras = costurada(MEIO, FINO, (30, -.5, 9))
    return [
        osso("root", None, (0, 0, 0)),
        *[osso(f"leg_{n}", "root", (7.5 * s, 14, 5), [
            par(s, escura, [2.6, 3, -.5], [9.6, 13, 11]), detalhe(par(s, fratura, [9, 8, 5], [6, 2.2, 2.2], (0, 12, 24)))]) for n, s in LADOS],
        *[osso(f"foot_{n}", f"leg_{n}", (7.3 * s, 3, 4), [par(s, sola, [1.8, 0, -4], [11, 5.5, 14])]) for n, s in LADOS],
        osso("body", "root", (0, 15, 5), [c(escura, [-10, 11.5, -2], [20, 9, 13])]),
        osso("torso", "body", (0, 18, 5), [                   # caixas cruzadas, cada uma empurrada para um lado, como na bola do pequeno
            c(pele, [-14, 17, -7], [27, 21, 17]), c(atras, [-11, 20, -3], [23, 19, 17]), c(pele, [-16.5, 25, -5], [32, 12.6, 13]), c(pele, [-10, 15.5, -10], [20, 17, 8]),
            c(tumor, [-13, 36, -4], [15, 8, 14], (6, 8, 7)), c(tumor, [1, 34.5, 2], [11, 7, 11], (-6, -10, -10)),
            detalhe(c(remendo, [-6, 14.9, -10.35], [10, 7.5, .35]))]),
        *[osso(f"spike_{i}", "torso", (x, y, z), [silhueta(c(fincada, [x - g / 2, y - 3, z - g / 2], [g, longo * .75 + 3, g], up=miolo)), silhueta(c(fratura, [x - g / 2, y + longo * .75, z - g / 2], [g * .5, longo * .25, g * .8]))], gira)
          for i, (x, y, z, g, longo, gira) in enumerate(((-7, 42, 5, 3.6, 12, (30, 0, -18)), (1, 38, 9, 4, 13, (46, 0, 4)), (8, 39, 6, 3, 9, (34, 0, 30))))],
        osso("head", "torso", (0, 30, -6), [                 # sem pescoço: a cara sai do peito, embaixo da corcova
            c(pele, [-8, 23.5, -14], [16, 12.5, 10]), c(tumor, [-7, 33.5, -15], [13, 5, 8], (5, 0, -5)),
            c(beira_da_boca, [-7, CARA + 2.6, -18], [14, 3.4, 6], down=goela), c(beira_da_boca, [-7, CARA - 6, -17.6], [14, 3.2, 6], up=goela),
            *dois(beira_da_boca, [4.2, CARA - 3, -17.8], [2.8, 5.8, 6], west=goela), c(goela, [-4.4, CARA - 3, -13.2], [8.8, 5.8, .4])]),
        osso("throat", "head", (0, CARA, -13.4), [c(lume, [-3.2, CARA - 2.2, -13.9], [6.4, 4, .4], south=nada)]),
        osso("teeth_up", "head", (0, CARA + 3, -16), [silhueta(c(dente, [x, CARA + 3 - a, -17.4 + .3 * k], [1.6, a + .6, 1.6], (0, 0, x))) for k, (x, a) in enumerate(((-4.2, 3.4), (-1.5, 2), (2.2, 3)))]),
        osso("jaw", "head", (0, CARA - 4, -10), [silhueta(c(dente, [x, CARA - 3.4, -17.2 + .3 * k], [1.8, a, 1.8], (0, 0, -x))) for k, (x, a) in enumerate(((-5.4, 6.4), (-.6, 2), (3.8, 5)))]),
        # o braço direito: o tumor que virou marreta
        osso("arm_right", "torso", (-17, 34, 0), [
            c(tumor, [-29, 26, -8], [15, 14, 15], (0, 0, 8)), c(pele, [-26, 17, -5], [10, 12, 10]),
            silhueta(c(fincada, [-25.5, 38, -2], [3.4, 8, 3.4], (0, 0, -34), (-24, 38, 0), up=miolo)), silhueta(c(fincada, [-28, 33, 2], [2.8, 7, 2.8], (30, 0, -58), (-27, 33, 3), up=miolo))]),
        osso("forearm_right", "arm_right", (-21, 18, 0), [
            c(marreta, [-28.5, 9, -7], [14, 10, 13.5]), c(marreta, [-31, 0, -10], [18.5, 11.5, 18]), c(marreta, [-32.6, 2.4, -6], [6, 7, 10], (0, 0, 6)),
            silhueta(c(fratura, [-27, 6.5, -15], [3, 3, 6], (-8, 14, 0))), silhueta(c(fratura, [-19.5, 4, -14.6], [2.6, 2.6, 5.4], (6, -10, 0))), silhueta(c(fratura, [-36, 6, -1], [5.5, 3, 3], (0, 0, 14)))]),
        # o esquerdo: fino, com o osso partido saindo do punho
        osso("arm_left", "torso", (16, 32, -1), [c(tumor, [12.5, 27.5, -5.5], [9.5, 9.5, 10], (0, 0, -10)), c(pele, [14.5, 17, -3.6], [6, 12, 6.6])]),
        osso("forearm_left", "arm_left", (17.5, 18, 0), [
            c(escura, [14, 6.5, -4], [7, 12.5, 7.6]), c(coalho, [13.4, 4.6, -4.6], [8.2, 4, 8.8]), detalhe(c(veia, [13.4, 9, -2.4], [.8, 8, 1.4]))]),
        osso("lance", "forearm_left", (17.5, 7, -1), [
            c(fincada, [15.6, -9, -2.8], [3.8, 14, 3.8], down=miolo), silhueta(c(fratura, [16, -16, -2.4], [2.6, 7.5, 3])), silhueta(c(fratura, [16.2, -20.5, -2], [1.4, 5, 1.8]))], (-82, 0, 0)),
        *[osso(f"vein_{i}", pai, (x, y, z), [detalhe(c(veia, [x - .6, y - longo, z - .6], [1.2, longo + 1, 1.2])), silhueta(c(gota, [x - 1.1, y - longo - 3, z - 1.1], [2.2, 3, 2.2]))])
          for i, (pai, x, y, z, longo) in enumerate((("torso", -9, 16, -8, 3.5), ("torso", 8.5, 17, -6, 5), ("arm_right", -26, 18.4, 4.2, 4)))]]


# ---------- como se mexe ----------

PORRADA, ESTOCADA, TROMBADA, URRO, MORTE = 2.0, 1.6, 2.2, 2.6, 1.8
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
VIRA = "math.clamp(q.target_y_rotation, -35, 35) * 0.5"


def _fim(*passos, dura):
    return chaves((0, O), *passos, (dura, O))


def movimentos():
    parado = {                                               # arfa pesado, apoiado nos punhos: os braços desfazem o sobe e desce do tronco
        "torso": {"rotation": [onda(1.6, 95), 0, 0], "scale": [batida(.02, 0, 1), onda(.012, 95, 0, 1), batida(.03, 0, 1)]}, "head": {"rotation": ["q.target_x_rotation * 0.4", VIRA, onda(1.5, 48)]},
        "jaw": {"rotation": [onda(4, 95, 40, 3), 0, 0]}, "throat": {"scale": [1, onda(.14, 95, 40, 1), 1]},
        "arm_right": {"rotation": [onda(-1.6, 95), 0, 0]}, "arm_left": {"rotation": [onda(-1.6, 95), 0, 0]}, "lance": {"rotation": [onda(2, 48), 0, 0]},
        **{f"vein_{i}": {"rotation": [onda(7, 80, 70 * i), 0, onda(5, 61, 40 * i)]} for i in range(3)}}
    andar = {                                                # de gorila: um punho e o pé do outro lado de cada vez, com o corpo bamboleando
        "body": {"position": [0, f"math.abs(math.sin(q.modified_distance_moved * 34)) * 0.9 - 0.3", 0], "rotation": [0, 0, passo(3, 0, 34)]}, "torso": {"rotation": [4, passo(7, 0, 34), 0]}, "head": {"rotation": [-3, passo(-6, 0, 34), passo(-2, 0, 34)]},
        "leg_left": {"rotation": [passo(20, 0, 34), 0, 0], "position": [0, f"math.max(0, math.cos(q.modified_distance_moved * 34)) * 1.6", 0]},
        "foot_left": {"rotation": [passo(-20, 0, 34), 0, 0]}, "foot_right": {"rotation": [passo(20, 0, 34), 0, 0]},
        "leg_right": {"rotation": [passo(-20, 0, 34), 0, 0], "position": [0, f"math.max(0, -math.cos(q.modified_distance_moved * 34)) * 1.6", 0]},
        "arm_right": {"rotation": [passo(17, 0, 34), 0, 0], "position": [0, f"math.max(0, math.cos(q.modified_distance_moved * 34)) * 2 + 0.8", 0]}, "forearm_right": {"rotation": [f"math.max(0, math.cos(q.modified_distance_moved * 34)) * -14", 0, 0]},
        "arm_left": {"rotation": [passo(-20, 0, 34), 0, 0], "position": [0, 1, 0]}, "lance": {"rotation": [f"{passo(14, 0, 34)} - 4", 0, 0]}, "forearm_left": {"rotation": [f"math.max(0, -math.cos(q.modified_distance_moved * 34)) * -16", 0, 0]}}

    porrada = {                                              # empina com a marreta no alto e desce ela no chão com o corpo inteiro
        "body": {"position": _fim((.6, (0, 1.5, 3)), (.8, (0, 2, 2)), (.95, (0, -2, -5)), (1.1, (0, -1.4, -5)), (1.4, (0, -1.6, -5)), dura=PORRADA)},
        "torso": {"rotation": _fim((.6, (-26, -14, 0)), (.8, (-30, -16, 0)), (.95, (30, 8, 0)), (1.05, (26, 7, 0)), (1.4, (27, 7, 0)), dura=PORRADA)},
        "arm_right": {"rotation": _fim((.6, (-128, 0, 8)), (.8, (-140, 0, 8)), (.95, (-76, 0, -6)), (1.4, (-73, 0, -6)), (1.7, (-40, 0, 0)), dura=PORRADA), "position": _fim((.8, O), (.95, (0, 5, 0)), (1.1, (0, 3.6, 0)), (1.4, (0, 3.8, 0)), (1.7, (0, 2.6, 0)), dura=PORRADA)}, "forearm_right": {"rotation": _fim((.6, (-44, 0, 0)), (.8, (-52, 0, 0)), (.95, (22, 0, 0)), (1.4, (20, 0, 0)), (1.7, (-4, 0, 0)), dura=PORRADA)},
        "arm_left": {"rotation": _fim((.6, (20, 0, -26)), (.95, (24, 0, -34)), (1.4, (22, 0, -30)), dura=PORRADA)}, "forearm_left": {"rotation": _fim((.6, (-30, 0, 0)), (.95, (-40, 0, 0)), (1.4, (-38, 0, 0)), dura=PORRADA)},
        "head": {"rotation": _fim((.6, (10, 10, 0)), (.95, (-20, -4, 0)), (1.4, (-16, -4, 0)), dura=PORRADA)}, "jaw": {"rotation": _fim((.6, (6, 0, 0)), (.9, (28, 0, 0)), (1.3, (20, 0, 0)), dura=PORRADA)},
        "leg_left": {"rotation": _fim((.6, (-6, 0, 0)), (.95, O), dura=PORRADA)}, **{f"spike_{i}": {"rotation": _fim((.95, (0, 0, 0)), (1.02, (7, 0, 0)), (1.1, (-5, 0, 0)), (1.2, (3, 0, 0)), (1.35, O), dura=PORRADA)} for i in range(3)},
        **{f"vein_{i}": {"rotation": _fim((.6, (30, 0, 0)), (.95, (-40, 0, 0)), (1.15, (20, 0, 0)), (1.35, (-8, 0, 0)), dura=PORRADA)} for i in range(3)}}
    estocada = {                                             # recolhe o braço fino e fura para a frente com a lança de osso
        "body": {"position": _fim((.42, (0, 0, 3)), (.58, (0, -1, -7)), (.85, (0, -1, -7)), dura=ESTOCADA)}, "torso": {"rotation": _fim((.42, (-4, -28, 0)), (.58, (10, 30, 0)), (.85, (9, 28, 0)), dura=ESTOCADA)},
        "arm_left": {"rotation": _fim((.42, (46, 0, -14)), (.58, (-74, -22, 0)), (.85, (-72, -22, 0)), (1.15, (-30, 0, -6)), dura=ESTOCADA)}, "forearm_left": {"rotation": _fim((.42, (-78, 0, 0)), (.58, (-8, 0, 0)), (.85, (-10, 0, 0)), (1.15, (-34, 0, 0)), dura=ESTOCADA)},
        "lance": {"rotation": _fim((.42, (6, 0, 0)), (.58, (76, 0, 0)), (.85, (76, 0, 0)), dura=ESTOCADA)}, "arm_right": {"rotation": _fim((.42, (-14, 0, 6)), (.58, (20, 0, 14)), (.85, (18, 0, 12)), dura=ESTOCADA)},
        "forearm_right": {"rotation": _fim((.42, (-10, 0, 0)), (.58, (-30, 0, 0)), (.85, (-28, 0, 0)), dura=ESTOCADA)}, "head": {"rotation": _fim((.42, (4, 22, 0)), (.58, (-8, -24, 0)), (.85, (-8, -22, 0)), dura=ESTOCADA)}, "jaw": {"rotation": _fim((.5, (4, 0, 0)), (.6, (22, 0, 0)), (.9, (12, 0, 0)), dura=ESTOCADA)}}
    corre = [.5 + .16 * k for k in range(6)]
    trombada = {                                             # abaixa o ombro da marreta, arranca em passos curtos e bate com o tumor
        "body": {"position": _fim((.4, (0, -1.4, 5)), *[(t, (0, -1 + 1.2 * (k % 2), 4 - 3.4 * k)) for k, t in enumerate(corre)], (1.45, (0, -1, -15)), (1.6, (0, 0, -12)), dura=TROMBADA)},
        "torso": {"rotation": _fim((.4, (18, 34, 6)), (1.2, (24, 38, 8)), (1.4, (8, 46, 4)), (1.6, (14, 30, 4)), dura=TROMBADA)}, "head": {"rotation": _fim((.4, (-14, -26, 0)), (1.3, (-16, -28, 0)), (1.6, (-8, -16, 0)), dura=TROMBADA)},
        **{f"leg_{n}": {"rotation": _fim((.4, (6 * s, 0, 0)), *[(t, (30 if (k % 2) == (s > 0) else -30, 0, 0)) for k, t in enumerate(corre)], (1.45, (8 * s, 0, 0)), (1.7, O), dura=TROMBADA),
                        "position": _fim((.4, (0, 0, 2)), *[(t, (0, .8, 4 - 3.4 * k)) for k, t in enumerate(corre)], (1.45, (0, 0, -14)), (1.6, (0, 0, -12)), dura=TROMBADA)} for n, s in LADOS},
        **{f"foot_{n}": {"rotation": _fim((.4, (-6 * s, 0, 0)), *[(t, (-18 if (k % 2) == (s > 0) else 30, 0, 0)) for k, t in enumerate(corre)], (1.45, (-8 * s, 0, 0)), (1.7, O), dura=TROMBADA)} for n, s in LADOS},      # o pé de trás empurra com a ponta
        "arm_right": {"rotation": _fim((.4, (-34, 0, -10)), (1.3, (-40, 0, -14)), (1.42, (-14, 0, 10)), (1.7, (-20, 0, 0)), dura=TROMBADA)}, "forearm_right": {"rotation": _fim((.4, (-66, 0, 0)), (1.3, (-70, 0, 0)), (1.6, (-40, 0, 0)), dura=TROMBADA)},
        "arm_left": {"rotation": _fim((.4, (30, 0, -10)), (1.3, (44, 0, -20)), (1.6, (10, 0, -8)), dura=TROMBADA)}, "forearm_left": {"rotation": _fim((.4, (-50, 0, 0)), (1.3, (-60, 0, 0)), (1.6, (-30, 0, 0)), dura=TROMBADA)}, "jaw": {"rotation": _fim((.5, (10, 0, 0)), (1.4, (26, 0, 0)), (1.7, (6, 0, 0)), dura=TROMBADA)}}
    treme = [(.8 + .14 * k, k % 2) for k in range(8)]
    urro = {                                                 # levanta o peito, abre os braços e berra com a garganta acesa, tremendo todo
        "body": {"position": _fim((.45, (0, -1.5, 1)), (.75, (0, 1, 1)), (1.9, (0, 1, 1)), dura=URRO)}, "torso": {"rotation": _fim((.45, (16, 0, 0)), (.75, (-34, 0, 0)), *[(t, (-34, 0, 2 - 4 * k)) for t, k in treme], (2.05, (-20, 0, 0)), dura=URRO)},
        "head": {"rotation": _fim((.45, (18, 0, 0)), (.75, (-2, 0, 0)), *[(t, (0, 5 - 10 * k, 0)) for t, k in treme], (2.05, O), dura=URRO)}, "jaw": {"rotation": _fim((.45, (-4, 0, 0)), (.78, (34, 0, 0)), (1.8, (32, 0, 0)), (2.1, (4, 0, 0)), dura=URRO)},
        "teeth_up": {"position": _fim((.78, (0, .9, 0)), (1.8, (0, .9, 0)), dura=URRO)}, "throat": {"scale": chaves((0, UM), (.45, UM), (.8, (1.25, 1.35, 1)), (1.8, (1.2, 1.3, 1)), (2.1, UM), (URRO, UM)), "position": _fim((.8, (0, 0, -1)), (1.8, (0, 0, -1)), dura=URRO)},
        "arm_right": {"rotation": _fim((.45, (-34, 0, 0)), (.75, (4, 0, 30)), (1.9, (6, 0, 32)), dura=URRO), "position": _fim((.2, (0, 3.6, 0)), (.45, (0, 4.4, 0)), (.75, O), (1.9, O), dura=URRO)}, "forearm_right": {"rotation": _fim((.2, (-6, 0, 0)), (.45, (0, 0, 0)), (.75, (-36, 0, 0)), (1.9, (-34, 0, 0)), dura=URRO)},
        "arm_left": {"rotation": _fim((.45, (-12, 0, 0)), (.75, (6, 0, -50)), (1.9, (8, 0, -52)), dura=URRO)}, "forearm_left": {"rotation": _fim((.45, (-14, 0, 0)), (.75, (-40, 0, 0)), (1.9, (-38, 0, 0)), dura=URRO)},
        **{f"vein_{i}": {"rotation": _fim((.75, (24, 0, 0)), *[(t, (18, 0, 10 - 20 * k)) for t, k in treme], (2.1, O), dura=URRO)} for i in range(3)}}

    def derrete(de, meio, fim):
        """O tamanho de um pedaço que perde a altura e escorre para os lados."""
        return chaves((0, UM), (de, UM), (de + .3, meio), (de + .7, fim), (MORTE, fim))
    morte = {                                                # derrete: os braços soltam, o tronco desce em cima das pernas e vira uma poça, com os ossos caídos nela
        "body": {"position": chaves((0, O), (.25, (0, 1, 0)), (.6, (0, -7, 0)), (.95, (0, -13.4, -1)), (MORTE, (0, -14, -1))), "scale": derrete(.2, (1.12, .6, 1.12), (1.5, .1, 1.5))},
        "torso": {"rotation": chaves((0, O), (.25, (-14, 0, 4)), (.6, (12, 0, -4)), (.95, O), (MORTE, O))}, "head": {"rotation": chaves((0, O), (.25, (-20, 0, 0)), (.7, (14, 0, 0)), (1, O), (MORTE, O))},
        "jaw": {"rotation": chaves((0, O), (.25, (30, 0, 0)), (.9, (10, 0, 0)), (MORTE, (10, 0, 0)))}, "throat": {"scale": retas((0, UM), (.5, UM), (.8, SOME), (MORTE, SOME))},
        **{f"leg_{n}": {"scale": derrete(.15, (1.15, .55, 1.15), (1.4, .1, 1.4)), "position": chaves((0, O), (.45, (0, -5.6, 0)), (.85, (0, -12.5, 0)), (MORTE, (0, -12.6, 0)))} for n, _ in LADOS},
        "arm_right": {"rotation": chaves((0, O), (.25, (-10, 0, 16)), (.95, (0, 0, 60)), (MORTE, (0, 0, 60)))}, "arm_left": {"rotation": chaves((0, O), (.25, (-10, 0, -16)), (.95, (0, 0, -60)), (MORTE, (0, 0, -60)))},
        **{f"vein_{i}": {"scale": retas((0, UM), (.4, UM), (.7, SOME), (MORTE, SOME))} for i in range(3)}}
    return {"parado": sempre(parado), "andar": sempre(andar), "porrada": gesto(PORRADA, porrada), "estocada": gesto(ESTOCADA, estocada), "trombada": gesto(TROMBADA, trombada), "urro": gesto(URRO, urro),
            "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="brutamonte_coagulado", titulo={"pt_BR": "Brutamonte Coagulado", "en_US": "Clotted Brute"}, corpo=corpo, movimentos=movimentos, densidade=1.5,
    faz="O brutamonte de chão da Lua de Sangue. Um braço é marreta, o outro é lança de osso. Quando a lua passa, ele derrete numa poça.",
    acoes={"porrada": (PORRADA, "minecraft:bone"), "estocada": (ESTOCADA, "minecraft:arrow"), "trombada": (TROMBADA, "minecraft:beef"), "urro": (URRO, "minecraft:goat_horn"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"porrada": .5, "estocada": .42, "trombada": .56, "urro": .5, "morte": .97}, ovo=("#7A141E", "#742F90"), caixa=(2, 2.7), limites=(9, 6, 2), vida=90)
