"""Golem de Lápide: uma cova pequena com a lápide viva. Nasce onde você morreu, fixa no lugar, com seus itens enterrados na frente dela.

A frente é um desenho só, que passa pelos quatro degraus do arco (`contorno` sabe a distância até a beira da pedra). Os olhos são um osso à parte, que segue quem chega
perto, porque a pedra não vira. O baú, os itens e o torrão estão enterrados de verdade, dentro do monte. No estado `vazio` a cova está aberta e ele dorme."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .golem_de_mausoleu import ALMA, CERA, GEMA, MUSGO, NEGRO, OURO, PEDRA, fogo, pedra
from .tinta import FERRO, FERRUGEM, MADEIRA, campo, chapa, liso, onde

TERRA = [(44, 29, 20), (66, 45, 31), (88, 62, 42), (110, 80, 55), (134, 100, 70)]
LADOS = (("left", 1), ("right", -1))
DEGRAUS = ((17.4, 8), (19.8, 7), (21.6, 5.2), (22.8, 3))     # (até que altura, meia largura): o arco da lápide
LETRAS = {"R": ("##.", "#.#", "##.", "#.#", "#.#"), "I": ("#", "#", "#", "#", "#"), "P": ("##.", "#.#", "##.", "#..", "#..")}


def contorno(x, y):
    """A distância de cada ponto até a beira da pedra."""
    x = abs(x)
    largo, topo = np.full(x.shape, 0.), np.full(x.shape, 0.)
    for alto, meio in reversed(DEGRAUS):
        largo = np.where(y < alto, meio, largo)
    for alto, meio in DEGRAUS:
        topo = np.where(x < meio, alto, topo)
    return np.minimum(largo - x, topo - y)


def lapide(estado, frente=True):
    """Pedra lisa com um friso acompanhando o arco. Na frente, RIP e o rosto; atrás, a cruz e a data gasta."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b, m = campo(x, y, z, 3.2), campo(x, y, z, 1.1, 5), campo(x, y, z, 2.6, 9)
        d = contorno(x, y)
        t.tons(PEDRA, 3 + (a > .42) + (a > .64) - (b < .25))
        t.cor(PEDRA[6], (d > .5) & (d < 1) & (y > 12) | (d > 1.9) & (d < 2.4) & (y < 9))
        t.cor(PEDRA[1], (d > 1.4) & (d < 1.9))
        t.cor(PEDRA[0], d < .5)
        t.cor(PEDRA[0], (abs(x + 6.6 - .9 * (y > 6.6) - .9 * (y > 8.4)) < .3) & (y < 10))      # a rachadura, longe das letras
        if frente:
            canto = -4.5
            for letra in "RIP":
                linhas = LETRAS[letra]
                for i, linha in enumerate(linhas):
                    for j, ponto in enumerate(linha):
                        if ponto == "#":                     # cada quadradinho da letra tem um ponto de luz embaixo: está entalhada
                            u, v = x - canto - j, 19 - i - y
                            t.cor(PEDRA[0], (u >= 0) & (u < 1) & (v >= 0) & (v < 1))
                canto += len(linhas[0]) + 1
            p = abs(x)
            if estado == "vazio":
                t.cor(PEDRA[0], (p > 1.8) & (p < 5.4) & (abs(y - 9.3 - .5 * (abs(p - 3.6) > 1.2)) < .3))
            else:
                t.cor(NEGRO, (p > 1.6) & (p < 5.6) & (y > 8) & (y < 12.6 - .5 * (p < 2.2)))
                t.cor(PEDRA[6], (p > 1.4) & (p < 5.8) & (y > 12.6) & (y < 13.1))
            t.cor(PEDRA[0], (p < 1.6) & (y > 6.4) & (y < 7) | (p > 1.4) & (p < 2) & (y > 6.9) & (y < 7.5))
        else:
            p = abs(x)
            t.cor(PEDRA[0], (p < .8) & (y > 11.5) & (y < 19) | (p < 2.6) & (y > 15.4) & (y < 17))
            t.cor(PEDRA[0], (p < 4.6) & (abs(y - 9.2) < .5) & (t.ruido(1.5) > .4) | (p < 3.4) & (abs(y - 7.2) < .5) & (t.ruido(1.5) > .4))
        verde = (d < (m - .5) * 7) & (y > 13) | (y - 4.4 < (m - .5) * 7)
        t.tons(MUSGO, 1 + (b > .4) + (b > .62) + (t.grao() > .9), verde & (d > .5 * (y > 13)))
    return pinta


def terra(cova=False, grama=.3):
    """Terra remexida, com pedrinha e capim nas beiras. `cova`: o buraco aberto, que só aparece quando o monte de cima some."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b, m = campo(x, y, z, 2.2), campo(x, y, z, .9, 5), campo(x, y, z, 2.4, 8)
        t.tons(TERRA, 1 + (a > .36) + (a > .6) + (b > .72) + (lado == "up") - (b < .2))
        t.cor(PEDRA[3], b > .86)
        if lado == "up":
            t.tons(MUSGO, 2 + (b > .5) + (b > .7), m > 1 - grama)
            if cova:
                fora = np.maximum(abs(x) / 5.4, abs(z + 9.3) / 5)
                t.tons(TERRA, 1 - (fora < .86), fora < 1)
                t.cor((20, 13, 10), fora < .7)
        else:
            t.tons(MUSGO, 1 + (b > .5), t.y < (m - .5) * 5)
    return pinta


def olho(t, lado, cubo):
    t.tons(ALMA, 3 + (t.beira() > 0) + (t.y > t.h * .5), luz=True)


def bau(t, lado, cubo):
    a = t.ruido(5, 1.4)
    t.tons(MADEIRA, 2 + (a > .42) + (a > .66) + (lado == "up"))
    t.cor(FERRO[1], t.beira() == 0)


pa, cabo, folha, cera = chapa(.3, None, FERRO, tom=1), liso(MADEIRA, 3, .5, 2), liso(MUSGO, 3), liso(CERA, 2)
lamina, maca, petala, petala2 = liso(GEMA, 2, .5, 1.5), liso(OURO, 2, .55, 2), liso([(120, 18, 22), (176, 30, 32), (222, 54, 46)], 1), liso([(150, 154, 160), (206, 208, 210), (244, 244, 240)], 1)


def _flor(cor, x, y, z, alto):
    return [detalhe(c(folha, [x, y, z], [.7, alto, .7])), detalhe(c(cor, [x - .8, y + alto, z - .8], [2.3, 1.4, 2.3]))]


def corpo(estado="guardando"):
    p, limpa, frente, tras = pedra(.3), pedra(.12, 1), lapide(estado), lapide(estado, False)
    arco = [c(p, [-meio, baixo, -2.8], [2 * meio, alto - baixo, 5.6], north=frente, south=tras) for (alto, meio), baixo in zip(DEGRAUS, (4.4, *(a for a, _ in DEGRAUS)))]
    return [
        osso("root", None, (0, 0, 0)),
        osso("grave", "root", (0, 0, 0), [c(terra(True), [-7.6, 0, -17], [15.2, 2.2, 21]), *dois(limpa, [7.3, 0, -17], [2.2, 3, 21.4]), c(limpa, [-9.6, 0, -19.4], [19.2, 3.4, 2.4]), *_flor(petala2, 5.6, 2, -2.6, 2.2), *_flor(petala2, 4, 2, -4, 1.4)]),
        osso("mound", "root", (0, 2, -9), [c(terra(), [-6.6, 2, -15.4], [13.2, 2, 12]), silhueta(c(terra(False, .42), [-4.8, 3.9, -13.8], [9.6, 1.4, 8.8])), *_flor(petala, -3.4, 5.2, -9, 2.2), *_flor(petala, -1.6, 5.2, -11, 1.4)]),
        osso("candles", "root", (8.4, 3, -18), [silhueta(c(cera, [6.8, 3.3, -19], [1.9, 3.4, 1.9])), silhueta(c(cera, [4.4, 3.3, -18.8], [1.7, 1.9, 1.7]))]),
        osso("flames", "candles", (7.7, 6.7, -18), [silhueta(c(fogo, [7.3, 6.8, -18.5], [.9, 1.8, .9])), detalhe(c(fogo, [4.8, 5.3, -18.4], [.9, 1.5, .9]))]),
        osso("stone", "root", (0, 2, .4), [c(p, [-9.2, 1.6, -3.9], [18.4, 2.9, 7.8]), *arco], (-3, 0, 4)),
        osso("eyes", "stone", (0, 10, -2.8), [c(olho, [s * 3.6 - 1.2, 8.7, -3.1], [2.4, 3, .6]) for s in (1, -1)]),
        *[osso(f"lid_{n}", "stone", (3.6 * s, 12.4, -3), [silhueta(par(s, limpa, [1.5, 12.2, -3.5], [4.2, 1.3, 1]))], (0, 0, -8 * s)) for n, s in LADOS],
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "stone", (9 * s, 12.6, 0), [par(s, limpa, [7.7, 6.6, -1.8], [3.3, 7.2, 3.6])], (-26, 0, -14) if s > 0 else (-58, 0, 24)),
            osso(f"hand_{n}", f"arm_{n}", (9.4 * s, 7, 0), [par(s, p, [7.2, 3.2, -2.4], [4.4, 3.8, 4.8])], (-34, 0, 14) if s > 0 else None))],
        osso("shovel", "hand_right", (-9.4, 5, 0), [c(cabo, [-10, 0, -.6], [1.2, 14, 1.2]), c(cabo, [-11.6, 13.8, -.7], [4.4, 1.4, 1.4]), c(pa, [-11.8, -5.4, -.5], [4.8, 6, 1])], (61, 0, -24)),
        osso("chest", "root", (0, .4, -9.4), [detalhe(c(bau, [-3.6, .4, -11.7], [7.2, 2.8, 4.6]))]),
        osso("lid", "chest", (0, 3.2, -7.1), [detalhe(c(bau, [-3.6, 3.2, -11.7], [7.2, 1.5, 4.6])), detalhe(c(liso(OURO, 1), [-.7, 2.5, -12], [1.4, 1.6, .5]))]),
        osso("item_sword", "root", (0, 2, -9.4), [detalhe(c(lamina, [-.6, 2, -9.8], [1.2, 6, .8])), detalhe(c(cabo, [-1.7, 1, -10], [3.4, 1.1, 1.2])), detalhe(c(cabo, [-.5, -1, -9.9], [1, 2.1, 1]))], (0, 0, 90)),
        osso("item_apple", "root", (0, 2, -9.4), [detalhe(c(maca, [-1.4, .6, -10.8], [2.8, 2.8, 2.8]))]),
        osso("clod", "root", (0, 2, -9.4), [detalhe(c(terra(False, .1), [-1.3, 1.1, -10.7], [2.6, 2.4, 2.6]))])]


EMERGIR, DEVOLVER, PROTEGER, DESCANSAR = 3.0, 4.6, 2.4, 3.4
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)


def movimentos():
    pisca = "math.sin(q.anim_time * 61) > 0.985 ? 0.12 : 1"
    parado = {                                               # só os olhos andam: a pedra respira e estala um pouquinho
        "stone": {"scale": [1, onda(.008, 60, 0, 1), onda(.015, 60, 0, 1)], "rotation": [0, 0, onda(.5, 23)]}, "eyes": {"position": ["math.clamp(q.target_y_rotation, -45, 45) * -0.018", "math.clamp(q.target_x_rotation, -30, 30) * -0.02", 0], "scale": [1, pisca, 1]},
        "arm_left": {"rotation": [onda(2.5, 60, 40), 0, 0]}, "flames": {"scale": [onda(.1, 410, 0, 1), onda(.22, 530, 0, 1.05), onda(.1, 410, 0, 1)]}}
    andar = {"stone": {"rotation": [0, 0, passo(2, 0, 40)]}}     # presa no chão: quem empurra só faz ela balançar
    fora = {"eyes": {"scale": retas((0, (1, .1, 1)), (1.7, (1, .1, 1)), (1.85, (1, 1.15, 1)), (2.1, UM), (EMERGIR, UM))}}
    emergir = fora | {                                       # a terra estufa, a pá aparece, e a lápide brota torta e se endireita
        "grave": {"position": retas((0, (0, -5, 0)), (.5, (0, 0, 0)), (EMERGIR, O))}, "mound": {"scale": retas((0, (.3, .05, .3)), (.2, (.3, .05, .3)), (.6, (1.08, 1.5, 1.08)), (.8, UM), (1, (1.04, 1.25, 1.04)), (1.2, UM), (EMERGIR, UM)), "position": retas((0, (0, -5, 0)), (.3, (0, -1, 0)), (.5, O), (EMERGIR, O))},
        "candles": {"position": chaves((0, (0, -14, 0)), (1.3, (0, -14, 0)), (1.55, (0, 1, 0)), (1.7, O), (EMERGIR, O))}, "flames": {"scale": retas((0, SOME), (2.5, SOME), (2.62, (1.4, 1.8, 1.4)), (2.75, UM), (EMERGIR, UM))},
        "stone": {"position": chaves((0, (0, -32, 0)), (.8, (0, -32, 0)), (1.05, (0, -22, 0)), (1.2, (0, -23, 0)), (1.5, (0, 1.4, 0)), (1.68, (0, -.6, 0)), (1.85, O), (EMERGIR, O)), "rotation": chaves((0, (0, 0, 10)), (.8, (0, 0, 10)), (1.05, (0, 0, -8)), (1.5, (0, 0, 8)), (1.75, (0, 0, -7)), (2, (0, 0, 4)), (2.25, (0, 0, -2)), (2.5, O), (EMERGIR, O)),
                  "scale": chaves((0, UM), (1.2, (1.05, .92, 1.05)), (1.5, (.94, 1.1, .94)), (1.7, (1.06, .92, 1.06)), (1.9, UM), (EMERGIR, UM))},
        "arm_right": {"rotation": chaves((0, (-60, 0, 0)), (1.2, (-110, 0, 0)), (1.7, (-60, 0, 0)), (2.1, (-34, 0, 0)), (2.3, (4, 0, 0)), (2.45, O), (EMERGIR, O))}, "shovel": {"rotation": chaves((0, (20, 0, 0)), (1.2, (50, 0, 0)), (2.1, (30, 0, 0)), (2.3, (-4, 0, 0)), (2.45, O), (EMERGIR, O))}, "arm_left": {"rotation": chaves((0, (20, 0, 20)), (1.2, (20, 0, 20)), (1.6, (-60, 0, -40)), (2, (10, 0, 6)), (2.3, O), (EMERGIR, O))},
        **{o: {"scale": retas((0, SOME), (.9, SOME), (1, UM), (EMERGIR, UM))} for o in ("chest", "item_sword", "item_apple", "clod")}}

    cava = [(t0 + dt, v) for t0 in (.2, 1) for dt, v in ((.1, (-40, -10, 0)), (.3, (14, -22, 0)), (.42, (10, -22, 0)), (.62, (-44, 26, 0)), (.76, (-20, 0, 0)))]
    joga = [(t0 + dt, v) for t0 in (.2, 1) for dt, v in ((.1, (30, 0, 0)), (.3, (-30, 0, 0)), (.42, (-50, 0, 0)), (.62, (10, 0, 30)), (.76, (10, 0, 0)))]
    torrao = [k for t0 in (.62, 1.42) for k in ((t0 - .01, O), (t0, (-4, 5, 0)), (t0 + .12, (-11, 17, 1)), (t0 + .24, (-18, 18, 3)), (t0 + .36, (-24, 10, 5)), (t0 + .46, (-27, -1, 6)), (t0 + .6, (-27, -4, 6)), (t0 + .61, O))]
    somem = [k for t0 in (.62, 1.42) for k in ((t0 - .01, SOME), (t0, UM), (t0 + .6, UM), (t0 + .61, SOME))]
    sobe = (0, 1, 0)
    devolver = {                                             # cava duas vezes, o baú sobe da cova, abre, e os itens voam para o dono
        "arm_right": {"rotation": chaves((0, O), *cava, (2, O), (DEVOLVER, O))}, "shovel": {"rotation": chaves((0, O), *joga, (2, O), (DEVOLVER, O))}, "clod": {"position": retas((0, O), *torrao, (DEVOLVER, O)), "scale": retas((0, UM), (.2, SOME), *somem, (4.4, SOME), (DEVOLVER, UM))},
        "stone": {"rotation": chaves((0, O), (.3, (4, 0, 2)), (.5, (12, 0, -2)), (.82, (-4, 0, 3)), (1.1, (4, 0, 2)), (1.3, (12, 0, -2)), (1.62, (-4, 0, 3)), (2, (6, 0, 0)), (2.6, (-6, 0, 0)), (3.2, (-5, 0, 3)), (3.5, (-5, 0, -3)), (DEVOLVER, O))},
        "mound": {"scale": retas((0, UM), (.5, UM), (.62, (.95, .55, .95)), (1.3, (.95, .55, .95)), (1.42, (.8, .05, .8)), (3.95, (.8, .05, .8)), (4.2, (1.05, 1.25, 1.05)), (4.35, UM), (DEVOLVER, UM)), "position": retas((0, O), (1.42, (0, -.4, 0)), (1.5, (0, -1.6, 0)), (3.95, (0, -1.6, 0)), (4.05, O), (DEVOLVER, O))},
        "chest": {"position": retas((0, O), (.4, (0, -3, 0)), (1.6, (0, -3, 0)), (1.8, (0, 2, 0)), (1.9, sobe), (3.6, sobe), (3.85, (0, -3, 0)), (4.35, (0, -3, 0)), (4.45, O), (DEVOLVER, O)), "scale": retas((0, UM), (.4, UM), (1.6, UM), (1.8, (1.25, 1.35, 1.25)), (1.9, (1.25, 1.25, 1.25)), (3.6, (1.25, 1.25, 1.25)), (3.85, UM), (DEVOLVER, UM))}, "lid": {"rotation": retas((0, O), (2, O), (2.15, (-112, 0, 0)), (2.25, (-100, 0, 0)), (3.4, (-100, 0, 0)), (3.55, O), (DEVOLVER, O))},
        "item_sword": {"position": retas((0, O), (2.06, (-1.5, 1, 0)), (2.5, (-3, 14, -3)), (2.9, (-3, 15, -6)), (3.3, (-3, 12, -17)), (3.4, O), (DEVOLVER, O)), "rotation": retas((0, O), (2.06, (0, 0, -90)), (2.9, (0, 360, -90)), (3.3, (-60, 360, -90)), (3.31, O), (DEVOLVER, O)), "scale": retas((0, UM), (.2, SOME), (2.06, SOME), (2.4, (1.2, 1.2, 1.2)), (2.95, (1.2, 1.2, 1.2)), (3.3, SOME), (4.4, SOME), (DEVOLVER, UM))},
        "item_apple": {"position": retas((0, O), (2.16, (1.5, 1, 0)), (2.6, (4, 11, -3)), (3, (4, 12, -6)), (3.4, (4, 9, -17)), (3.5, O), (DEVOLVER, O)), "rotation": retas((0, O), (2.16, O), (3.4, (0, 540, 0)), (3.41, O), (DEVOLVER, O)), "scale": retas((0, UM), (.2, SOME), (2.16, SOME), (2.5, (1.2, 1.2, 1.2)), (3.05, (1.2, 1.2, 1.2)), (3.4, SOME), (4.4, SOME), (DEVOLVER, UM))},
        "arm_left": {"rotation": chaves((0, O), (2, O), (2.5, (-70, 0, -30)), (2.8, (-80, 0, -10)), (3.1, (-70, 0, -34)), (3.4, (-80, 0, -10)), (DEVOLVER, O))}, **{f"lid_{n}": {"position": chaves((0, O), (2, O), (2.4, (0, .9, 0)), (3.4, (0, .9, 0)), (DEVOLVER, O))} for n, _ in LADOS}}
    batidas = (.55, 1.05, 1.5)
    proteger = {                                             # franze a testa, ergue a pá, e dá três pazadas em quem mexe na cova
        "arm_right": {"rotation": chaves((0, O), *[k for t in batidas for k in ((t - .2, (-104, 0, 0)), (t, (-4, -16, 0)), (t + .08, (-10, -16, 0)))], (2, (-4, 0, 0)), (PROTEGER, O))}, "shovel": {"rotation": chaves((0, O), *[k for t in batidas for k in ((t - .2, (-30, 0, 0)), (t, (-70, 0, 24)), (t + .08, (-66, 0, 24)))], (2, (-10, 0, 0)), (PROTEGER, O))},
        "stone": {"rotation": chaves((0, O), *[k for t in batidas for k in ((t - .2, (-9, 0, 3)), (t, (15, 0, -3)), (t + .08, (12, 0, -3)))], (2, (3, 0, 0)), (PROTEGER, O))}, "mound": {"scale": chaves((0, UM), *[k for t in batidas for k in ((t - .02, UM), (t + .05, (1.05, .88, 1.05)), (t + .18, (.99, 1.1, .99)))], (2, UM), (PROTEGER, UM))},
        **{f"lid_{n}": {"rotation": chaves((0, O), (.25, (0, 0, 30 * s)), (1.9, (0, 0, 30 * s)), (PROTEGER, O)), "position": chaves((0, O), (.25, (0, -.7, 0)), (1.9, (0, -.7, 0)), (PROTEGER, O))} for n, s in LADOS}, "arm_left": {"rotation": chaves((0, O), (.3, (30, 0, -30)), (1.9, (30, 0, -26)), (PROTEGER, O))}}
    descansar = {                                            # boceja, encosta a pá no peito, e a terra engole ele
        "stone": {"rotation": chaves((0, O), (.4, (-7, 0, 0)), (.9, (4, 0, 0)), (1.5, (3, 0, 4)), (2, (3, 0, -4)), (2.6, (2, 0, 2)), (DESCANSAR, O)), "position": chaves((0, O), (1.1, O), (1.4, (0, -4, 0)), (1.7, (0, -5, 0)), (2.2, (0, -15, 0)), (2.5, (0, -16, 0)), (3.1, (0, -32, 0)), (DESCANSAR, (0, -32, 0))), "scale": chaves((0, UM), (.4, (.97, 1.07, .97)), (.9, UM), (DESCANSAR, UM))},
        "eyes": {"scale": retas((0, UM), (.3, (1, .5, 1)), (.8, (1, .1, 1)), (DESCANSAR, (1, .1, 1)))}, **{f"lid_{n}": {"position": chaves((0, O), (.8, (0, -1.8, 0)), (DESCANSAR, (0, -1.8, 0))), "rotation": chaves((0, O), (.8, (0, 0, 8 * s)), (DESCANSAR, (0, 0, 8 * s)))} for n, s in LADOS},
        "arm_right": {"rotation": chaves((0, O), (.4, (-30, 0, 0)), (1, (-20, -40, 0)), (DESCANSAR, (-20, -40, 0)))}, "arm_left": {"rotation": chaves((0, O), (.35, (-110, 0, 20)), (.7, (-112, 0, 24)), (1.1, (-20, 0, 10)), (DESCANSAR, (-20, 0, 10)))},
        "candles": {"position": chaves((0, O), (2.2, O), (2.7, (0, -14, 0)), (DESCANSAR, (0, -14, 0)))}, "flames": {"scale": retas((0, UM), (1.7, UM), (1.85, (.6, 1.6, .6)), (2, SOME), (DESCANSAR, SOME))}, "mound": {"scale": chaves((0, UM), (1.4, UM), (1.9, (1.06, 1.3, 1.06)), (2.4, (1.02, 1.1, 1.02)), (DESCANSAR, UM))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "emergir": gesto(EMERGIR, emergir), "devolver": gesto(DEVOLVER, devolver), "proteger": gesto(PROTEGER, proteger), "descansar": gesto(DESCANSAR, descansar, loop="hold_on_last_frame")}


MOB = Mob(
    nome="golem_de_lapide", titulo={"pt_BR": "Golem de Lápide", "en_US": "Gravestone Golem"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("guardando", "vazio"), esconde={"vazio": ("mound", "eyes", "flames", "chest", "lid", "item_sword", "item_apple", "clod")}, fixo=True,
    faz="Pequeno e fixo no lugar: nasce onde você morreu, com seus itens enterrados na frente. Desenterra para o dono, e dá pazada em quem mexer.", no_estado={"descansar": "guardando"},
    acoes={"emergir": (EMERGIR, "minecraft:bone"), "devolver": (DEVOLVER, "minecraft:chest"), "proteger": (PROTEGER, "minecraft:shield"), "descansar": (DESCANSAR, "minecraft:soul_sand")},
    melhor={"emergir": .59, "devolver": .6, "proteger": .56, "descansar": .3}, ovo=("#848C88", "#58402C"), caixa=(1.2, 1.5), limites=(4, 4, 1.2), vida=30,
    componentes={"minecraft:knockback_resistance": {"value": 1.0}})
