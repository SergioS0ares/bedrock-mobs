"""Golem de Obsidiana: o chefe que carrega um portal do Nether em ruínas nas costas.

O portal é o contorno dele: a moldura sobe por trás dos ombros como uma auréola, com um canto quebrado e os cacos flutuando. A luz roxa é o osso `portal_light`, que só
aparece no estado `aberto`. O bloco que ele joga, os espinhos do murro e os dois diabretes do portal descansam escondidos dentro do peito (o da mão, dentro do punho)."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import cacos, campo, liso, onde

OBSIDIANA = [(10, 8, 17), (22, 17, 34), (34, 27, 52), (48, 39, 72), (67, 55, 98), (98, 82, 138), (146, 127, 188)]
CHORO = [(74, 14, 138), (122, 34, 204), (170, 74, 246), (212, 146, 255), (244, 218, 255)]
PORTAL = [(52, 12, 112), (84, 24, 164), (118, 44, 208), (156, 82, 240), (200, 142, 255), (238, 214, 255)]
OURO = [(112, 68, 14), (172, 116, 24), (222, 164, 42), (250, 212, 84), (255, 240, 160)]
RUBRA = [(50, 16, 18), (78, 28, 28), (104, 40, 40), (130, 56, 54), (158, 80, 74)]
LAVA = [(122, 32, 8), (196, 62, 12), (238, 112, 24), (254, 176, 52), (255, 232, 130)]
FERRO = [(24, 26, 34), (46, 50, 62), (78, 84, 98), (118, 124, 138)]
LADOS = (("left", 1), ("right", -1))


def obsidiana(tom=0, chora=.5, caco=13):
    """Vidro de vulcão: lascas grandes de tons diferentes, e a luz roxa escorrendo das rachaduras. `chora`: quanto da peça está chorando."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        d, q = cacos(x, y, z, caco)
        a, b, longe = campo(x, y, z, 3.2), campo(x, y, z, 1.4, 5), campo(x, y, z, 8, 9)
        i = 1 + tom + (q > .3) + (q > .72) + (a > .62) + (b > .76) - (b < .24) + (lado == "up") - (lado == "down")
        t.tons(OBSIDIANA, i)
        t.tons(OBSIDIANA, i + 2, (d > .5) & (d < 1.3) & (b > .5))                        # a quina da lasca brilha
        t.tons(OBSIDIANA, tom, d < .5)
        aberta = longe > 1 - .62 * chora
        t.cor(CHORO[0], (d < 1) & aberta)
        t.tons(CHORO, 1 + (d < .4) + (b > .55), (d < .62) & aberta, luz=True)
        if chora and lado not in ("up", "down"):                                         # as lágrimas, que escorrem para baixo
            fio = t.ruido(1, 6)
            t.tons(CHORO, 1 + (fio > .9), (fio > .84) & (longe > 1 - .8 * chora), luz=True)
        t.moldura(OBSIDIANA)
    return pinta


def coluna(chora=.55):
    """A moldura do portal: um bloco de obsidiana em cima do outro, de 9 em 9, e uns deles são dos que choram."""
    lasca = obsidiana(1, 0, 5)

    def pinta(t, lado, cubo):
        lasca(t, lado, cubo)
        x, y, z = onde(t, lado, cubo)
        bx, by = np.floor((x + 22.5) / 9), np.floor((y - 36) / 9)
        fx, fy = (x + 22.5) % 9, (y - 36) % 9
        chorao = ((bx * 5 + by * 3) % 4 < 4 * chora - .8)
        a, fio = campo(x, y, z, 1.5, 3), t.ruido(1, 4)
        t.tons(CHORO, (a > .64) + (a > .74) + 1, chorao & (a > .56) & (fio > .3), luz=True)
        t.cor(CHORO[0], chorao & (a > .48) & (a <= .56))
        borda = (fy < .85) | (fx < .85) & (lado in ("north", "south", "up", "down"))
        t.cor(OBSIDIANA[0], borda | (t.beira() == 0))
    return pinta


def redemoinho(t, lado, cubo):
    """A luz do portal: duas voltas que se torcem para o meio."""
    x, y, z = onde(t, lado, cubo)
    r, ang = np.hypot(x, (y - 63) * .8), np.arctan2(y - 63, x)
    a = campo(x, y, z, 4, 2)
    s = np.sin(ang * 2 + r * .42 + a * 3.4)
    t.tons(PORTAL, 1 + (s > -.35) + (s > .35) + (s > .82) + (r < 5) + (r < 2.6) - (r > 17), luz=True)


def ouro(t, lado, cubo):
    a = t.ruido(3)
    t.tons(OURO, 1 + (a > .3) + (a > .6) + (lado == "up") - (lado == "down"))
    t.tons(OURO, 4, ((t.x + t.y) % 13 < 2) & (a > .35))
    if min(t.w, t.h) >= 4:
        t.cor(OURO[0], t.beira() == 0)


def rubra(magma=0):
    """Pedra do Nether agarrada na obsidiana, com um pouco de magma."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 1.7), campo(x, y, z, 2.8, 6)
        t.tons(RUBRA, 1 + (a > .4) + (a > .62) + (a > .8) + (lado == "up") - (lado == "down"))
        if magma:
            t.tons(LAVA, 1 + (b > .62) + (b > .72) + (b > .8), b > .62 - .1 * magma, luz=True)
        t.cor(RUBRA[0], t.beira() == 0)
    return pinta


def corrente(t, lado, cubo):
    """Elos um dentro do outro: um de frente, um de lado."""
    k = (t.y if t.h >= t.w else t.x) % 5
    p = t.x if t.h >= t.w else t.y
    t.tons(FERRO, np.where(k < 3, 2 + (p == 0), 1))
    t.cor(FERRO[0], k == 3)


def rosto(t, lado, cubo):
    """Uma fenda funda, dois olhos dentro dela, e o choro que desce deles."""
    obsidiana(1, 0, 6)(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    p = abs(x)
    t.cor((5, 3, 9), (p < 7.6) & (y > 46) & (y < 53))
    olho = (p > 1.7) & (p < 6.8) & (y > 47) & (y < 51.8 - np.clip((4.4 - p) * .8, 0, 2))
    t.tons(CHORO, 2 + (abs(p - 4.2) < 1.8) + (abs(p - 4.2) < 1), olho, luz=True)
    t.tons(CHORO, 1 + (y > 44.6), (abs(p - 4.4) < .9) & (y < 47) & (y > 42 + 1.8 * (x > 0)), luz=True)


def diabo(t, lado, cubo):
    """O diabrete: um cubo de magma com cara de poucos amigos."""
    rubra(.6)(t, lado, cubo)
    if lado == "north":
        p, h = abs(t.x - (t.w - 1) / 2) / t.w, t.y / t.h
        t.cor((20, 6, 8), (p < .36) & (h > .62) & (h < .84))
        t.cor((255, 246, 214), (p < .36) & (h > .62) & (h < .72) & (t.x % 2 == 0))
        t.tons(CHORO, 3 + (p < .28), (p > .12) & (p < .4) & (h > .26) & (h < .5 - (p < .2) * .1), luz=True)


chifre = liso(OBSIDIANA, 4, .55, 2)


def corpo(estado="fechado"):
    o, claro, escura, seca, clara, moldura = obsidiana(), obsidiana(1), obsidiana(-.4, .2), obsidiana(1, 0), obsidiana(2, 0), coluna()
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 22, 4), [c(escura, [-12, 18, -5.5], [24, 11, 17]), c(ouro, [-5, 19.5, -7], [10, 7, 2.5]), c(rubra(.5), [-13, 22, 2], [6, 6, 8])]),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "body", (9.5 * s, 22, 4), [par(s, o, [3.6, 9.5, -3], [12, 13.5, 13.5])]),
            osso(f"foot_{n}", f"leg_{n}", (9.5 * s, 11, 3), [par(s, claro, [2.4, 0, -8], [14.4, 10.6, 19]), par(s, seca, [4.6, 8, -6.5], [10, 6, 5])]))],
        osso("torso", "body", (0, 28, 4), [
            c(o, [-19, 28, -12], [38, 24, 27]), c(claro, [-15.5, 51, -8], [31, 8.5, 20]), c(rubra(1), [-19.4, 51.4, -9], [13, 9.6, 14]), c(ouro, [9.4, 30.5, -13.4], [8, 8, 5]),
            *[silhueta(c(seca, [x, 57, z], [g, a, g], gira)) for x, z, g, a, gira in ((8, -5, 5, 8, (-12, 0, -18)), (-13, -2, 4.4, 6, (-8, 0, 16)))]]),
        osso("portal", "torso", (0, 38, 17), [
            c(moldura, [-22.5, 36, 14], [45, 9, 9]), c(moldura, [13.5, 45, 14], [9, 45, 9]), c(moldura, [-22.5, 45, 14], [9, 27, 9]), c(moldura, [-4.5, 81, 14], [18, 9, 9]),
            silhueta(c(coluna(1), [-21.5, 71.5, 15], [5, 5, 6.5])), silhueta(c(coluna(1), [-8, 83, 15], [4, 6, 6.5])), silhueta(c(ouro, [12.7, 53.2, 13.2], [10.6, 9.6, 10.6])), silhueta(c(rubra(1), [-24, 34, 13], [13, 9, 11.5])),
            *dois(corrente, [16.5, 44, 1.5], [1.8, 1.8, 15], (20, 24, 0))]),
        osso("portal_light", "portal", (0, 63, 18.5), [c(redemoinho, [-13.6, 44.8, 17.4], [27.2, 26.4, 2.2]), c(redemoinho, [-9.4, 71, 17.5], [23, 5, 2]), c(redemoinho, [-4.6, 75.8, 17.4], [18.2, 5.4, 2.2])]),
        *[osso(f"shard_{i}", "portal", (x, y, 18.5), [silhueta(c(coluna(1), [x - g / 2, y - g / 2, 18.5 - g / 2], [g, g, g]))], gira) for i, (x, y, g, gira) in enumerate(((-12, 85, 7, (14, 20, 24)), (-19.5, 81, 5.4, (-20, 35, 12)), (-23, 88, 3.6, (30, 10, 40))))],
        osso("head", "torso", (0, 48, -10), [
            c(clara, [-9, 41, -25], [18, 16, 16], north=rosto), c(clara, [-10.6, 52.6, -27.4], [21.2, 6, 10]), *[silhueta(k) for k in (*dois(seca, [8, 54, -22], [5, 9, 5], (-20, 0, -34), (9.5, 55, -19.5)), *dois(ouro, [8.6, 62.4, -21.4], [3.8, 6.4, 3.8], (-20, 0, -34), (9.5, 55, -19.5)))]]),
        osso("jaw", "head", (0, 44, -13), [c(clara, [-8, 36.6, -24.2], [16, 5.4, 13]), *[silhueta(k) for k in dois(ouro, [4, 40.4, -25.6], [2.4, 4.4, 2])]]),
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "torso", (24 * s, 48, 1), [par(s, claro, [18, 40.5, -7.5], [15, 14.5, 16]), par(s, escura, [21, 26, -4], [10, 15.5, 10])], (0, 0, -5 * s)),
            osso(f"forearm_{n}", f"arm_{n}", (26 * s, 27, 1), [par(s, o, [19.8, 17, -5.8], [12.6, 11, 13.6]), par(s, obsidiana(1, .8), [17.4, 2.6, -8.6], [17.4, 15, 19]), par(s, ouro if s < 0 else seca, [18.8, 16.4, -7], [14.6, 4.4, 16])], (-12, 0, 3 * s)),
            osso(f"chain_{n}", f"forearm_{n}", (35.8 * s, 18, 1), [silhueta(par(s, corrente, [33.7, 1.4, 0], [2.4, 17, 2.4]))], (12, 0, -4 * s)))],
        osso("block", "forearm_right", (-26, 10, 1), [detalhe(c(coluna(1), [-32, 4, -5], [12, 12, 12]))]),
        osso("thrown", "root", (0, 40, 2), [detalhe(c(coluna(1), [-6, 34, -4], [12, 12, 12]))]),
        *[osso(f"spike_{i}", "root", (x, 33, 2), [detalhe(c(obsidiana(1, 1), [x - 3.5, 30, -1.5], [7, 9, 7])), detalhe(c(obsidiana(2, .8), [x - 2.1, 39, -.1], [4.2, 6, 4.2]))]) for i, x in enumerate((-9, 0, 9))],
        *[osso(f"imp_{i}", "root", (x, 36, 2), [detalhe(c(rubra(.4), [x - 4, 36, -2], [8, 8, 8], north=diabo)), *[detalhe(c(chifre, [x + a, 43.4, -1], [1.8, 3.6, 1.8], (0, 0, g))) for a, g in ((-4.2, 16), (2.4, -16))]]) for i, x in enumerate((-7, 7))]]


ARREMESSAR, ESMAGAR, INVOCAR, MORTE = 3.0, 2.8, 4.8, 5.0
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
SOLTA = (-24.5, 77, -45)                                      # onde a mão está quando solta o bloco


def _dois(osso_, *passos):
    """O mesmo giro nos dois lados; y e z são escritos para o esquerdo."""
    return {f"{osso_}_{n}": {"rotation": chaves(*[(t, (x, y * s, z * s)) for t, (x, y, z) in passos])} for n, s in LADOS}


def _salto(de, para, alto, n=7):
    """Os pontos de um pulo em arco: [(quanto do caminho, lugar)]."""
    return [(k / n, tuple(round(a + (b - a) * k / n + (alto * 4 * k / n * (1 - k / n) if e == 1 else 0), 2) for e, (a, b) in enumerate(zip(de, para)))) for k in range(n + 1)]


def movimentos():
    parado = {                                               # respira fundo e pesado, com os cacos flutuando e as correntes balançando
        "torso": {"rotation": [onda(1.3, 55), onda(1.2, 28), 0], "position": [0, onda(.5, 55, 40), 0]}, "head": {"rotation": OLHAR}, "jaw": {"rotation": [onda(3, 55, 60, 3), 0, 0]},
        "arm_left": {"rotation": [onda(-1.8, 55, 40), 0, onda(-1.2, 55)]}, "arm_right": {"rotation": [onda(-1.8, 55, 40), 0, onda(1.2, 55)]}, "chain_left": {"rotation": [onda(7, 80), 0, onda(4, 63)]}, "chain_right": {"rotation": [onda(7, 80, 90), 0, onda(4, 63, 40)]},
        **{f"shard_{i}": {"position": [onda(.8, 40, 70 * i), onda(1.6, 55, 110 * i, .6), onda(.8, 47, 50 * i)], "rotation": [onda(14, 35, 90 * i), f"q.anim_time * {(24, -31, 47)[i]}", 0]} for i in range(3)}, "portal_light": {"scale": [1, 1, onda(.25, 200, 0, 1)]}}
    volta = 17
    andar = {                                                # cada passo é um tranco, e o portal vai junto
        "body": {"position": [0, f"math.abs({passo(1, 0, volta)}) * 1.6 - 0.4", 0], "rotation": [0, 0, passo(3, 0, volta)]}, "torso": {"rotation": [4, passo(8, 0, volta), 0]}, "head": {"rotation": [-3, passo(-6, 0, volta), 0]},
        **{f"leg_{n}": {"rotation": [passo(24 * s, 0, volta), 0, passo(-3, 0, volta)], "position": [0, f"math.max(0, {passo(3.4 * s, -90, volta)})", 0]} for n, s in LADOS}, **{f"foot_{n}": {"rotation": [f"math.max(0, {passo(14 * s, -90, volta)}) + {passo(-18 * s, 0, volta)}", 0, 0]} for n, s in LADOS},
        "arm_left": {"rotation": [passo(-17, 0, volta), 0, 0]}, "arm_right": {"rotation": [passo(17, 0, volta), 0, 0]}, "portal": {"rotation": [0, 0, passo(1.6, 60, volta)]}}

    alvo = tuple(b - a for a, b in zip((0, 40, 2), SOLTA))
    cai = (-6, -34, -104)
    voo = [(1.27 + .55 * u, p) for u, p in _salto(alvo, cai, 4)]
    arremessar = {                                           # o bloco cresce da mão, ele se torce para trás, e joga por cima do ombro
        "body": {"position": chaves((0, O), (.7, (0, -1, 3)), (1.1, (0, -1, 4)), (1.36, (0, -2, -5)), (1.8, (0, -2, -5)), (ARREMESSAR, O))}, "torso": {"rotation": chaves((0, O), (.7, (-14, -20, 0)), (1.1, (-18, -26, 0)), (1.36, (24, 20, 0)), (1.8, (20, 18, 0)), (ARREMESSAR, O))},
        "head": {"rotation": chaves((0, O), (.7, (8, 16, 0)), (1.1, (10, 20, 0)), (1.36, (-16, -14, 0)), (1.8, (-14, -12, 0)), (ARREMESSAR, O))}, "jaw": {"rotation": chaves((0, O), (1.1, (4, 0, 0)), (1.36, (26, 0, 0)), (1.9, (16, 0, 0)), (ARREMESSAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.55, (-150, 0, 10)), (1.1, (-172, 0, 10)), (1.36, (-104, 0, 0)), (1.5, (-46, 0, -6)), (1.9, (-40, 0, -6)), (ARREMESSAR, O))}, "forearm_right": {"rotation": chaves((0, O), (.55, (-10, 0, 0)), (1.1, (-34, 0, 0)), (1.36, (6, 0, 0)), (1.9, (4, 0, 0)), (ARREMESSAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.7, (-46, 0, -16)), (1.1, (-54, 0, -18)), (1.4, (30, 0, -22)), (1.9, (24, 0, -18)), (ARREMESSAR, O))},
        "leg_left": {"rotation": chaves((0, O), (1.1, (-6, 0, 0)), (1.36, (-20, 0, 0)), (1.8, (-20, 0, 0)), (ARREMESSAR, O))}, "foot_left": {"rotation": chaves((0, O), (1.1, (6, 0, 0)), (1.36, (20, 0, 0)), (1.8, (20, 0, 0)), (ARREMESSAR, O))}, "leg_right": {"rotation": chaves((0, O), (1.1, (8, 0, 0)), (1.36, (16, 0, 0)), (1.8, (16, 0, 0)), (ARREMESSAR, O))}, "foot_right": {"rotation": chaves((0, O), (1.1, (-8, 0, 0)), (1.36, (-10, 0, 0)), (1.8, (-10, 0, 0)), (ARREMESSAR, O))},
        "block": {"position": retas((0, O), (.45, O), (.75, (0, -15, 0)), (1.26, (0, -15, 0)), (1.27, O), (ARREMESSAR, O)), "scale": retas((0, UM), (.45, UM), (.8, (1.35, 1.35, 1.35)), (.9, (1.2, 1.2, 1.2)), (1.26, (1.2, 1.2, 1.2)), (1.27, UM), (ARREMESSAR, UM))},
        "thrown": {"position": retas((0, O), (1.26, O), *voo, (1.94, (-5, -29, -106)), (2.06, (-4, -34, -108)), (2.5, (-4, -34, -108)), (2.72, (-4, -39, -108)), (2.73, O), (ARREMESSAR, O)), "scale": retas((0, UM), (1.26, UM), (1.27, (1.2, 1.2, 1.2)), (2.5, (1.2, 1.2, 1.2)), (2.72, SOME), (2.73, UM), (ARREMESSAR, UM)),
                   "rotation": retas((0, O), (1.27, O), (1.82, (-270, 0, 0)), (2.06, (-360, 0, 0)), (2.72, (-360, 0, 0)), (2.73, O), (ARREMESSAR, O))}}

    def espinho(i, x):
        """Sai do chão com tudo, inclinado para fora: o do meio primeiro, e depois um de cada lado."""
        sobe, vai, cresce = 1.12 + .14 * (i != 1), ((-28 - x, -48), (0, -62), (28 - x, -48))[i], (1.5, 1.9, 1.5)[i]
        chao, fora, volta = (vai[0], -62, vai[1]), (vai[0], -33, vai[1]), 2.1 + .06 * i
        return {"position": retas((0, O), (sobe - .01, O), (sobe, chao), (sobe + .1, (vai[0], -30, vai[1])), (sobe + .2, fora), (volta, fora), (volta + .25, chao), (volta + .26, O), (ESMAGAR, O)),
                "scale": retas((0, UM), (sobe - .01, UM), (sobe, (cresce,) * 3), (volta + .25, (cresce,) * 3), (volta + .26, UM), (ESMAGAR, UM)), "rotation": retas((0, O), (sobe - .01, O), (sobe, (18, 0, 20 * (1 - i))), (volta + .25, (18, 0, 20 * (1 - i))), (volta + .26, O), (ESMAGAR, O))}
    esmagar = {                                              # os dois punhos no alto, o murro no chão, e os espinhos saem em fila
        "body": {"position": chaves((0, O), (.75, (0, 1, 4)), (1.05, (0, -5, -5)), (1.2, (0, -4, -5)), (1.9, (0, -4.4, -5)), (ESMAGAR, O))}, "torso": {"rotation": chaves((0, O), (.75, (-20, 0, 0)), (1.05, (34, 0, 0)), (1.2, (30, 0, 0)), (1.9, (32, 0, 0)), (ESMAGAR, O))},
        "head": {"rotation": chaves((0, O), (.75, (14, 0, 0)), (1.05, (-26, 0, 0)), (1.9, (-24, 0, 0)), (ESMAGAR, O))}, "jaw": {"rotation": chaves((0, O), (.75, (6, 0, 0)), (1.05, (30, 0, 0)), (1.9, (20, 0, 0)), (ESMAGAR, O))},
        **_dois("arm", (0, O), (.75, (-164, 0, 10)), (.85, (-168, 0, 10)), (1.05, (-58, 0, 8)), (1.9, (-58, 0, 8)), (ESMAGAR, O)), **_dois("forearm", (0, O), (.75, (-30, 0, 0)), (1.05, (6, 0, 0)), (1.9, (6, 0, 0)), (ESMAGAR, O)),
        **{f"leg_{n}": {"rotation": chaves((0, O), (.75, (4, 0, 0)), (1.05, (-34, 0, 4 * -s)), (1.9, (-32, 0, 4 * -s)), (ESMAGAR, O)), "position": chaves((0, O), (1.05, (0, 2.6, 0)), (1.9, (0, 2, 0)), (ESMAGAR, O))} for n, s in LADOS}, **_dois("foot", (0, O), (.75, (-4, 0, 0)), (1.05, (34, 0, 0)), (1.9, (32, 0, 0)), (ESMAGAR, O)),
        "portal": {"rotation": chaves((0, O), (.75, (-4, 0, 0)), (1.05, (3, 0, 0)), (1.15, (-3, 0, 0)), (1.3, (1.5, 0, 0)), (1.5, O), (ESMAGAR, O))}, **{f"shard_{i}": {"position": chaves((0, O), (.75, (0, -1, 0)), (1.1, (0, 5 + 2 * i, 0)), (1.6, (0, 1, 0)), (ESMAGAR, O))} for i in range(3)},
        **{f"spike_{i}": espinho(i, x) for i, x in enumerate((-9, 0, 9))}}

    def diabrete(i, x):
        """Nasce no meio da luz, pula por cima do ombro, cai na frente, provoca, e some num pulo."""
        nasce, lado, s = 1.35 + .45 * i, (-26, 26)[i], (-1, 1)[i]
        meio, chao, frente = (-x, 25, 6), (lado - x, -36, -34 - 6 * i), (lado * .8 - x, -36, -50 - 6 * i)
        pulo = [(nasce + .25 + .7 * u, p) for u, p in _salto(meio, chao, 26)]
        fim = nasce + 1.25
        outro = [(fim + .35 * u, p) for u, p in _salto(chao, frente, 9, 4)][1:]
        ultimo = 3.5 + .15 * i
        sobe = [(ultimo + .4 * u, p) for u, p in _salto(frente, (frente[0], -20, frente[2]), 14, 4)][1:]
        fora = ultimo + .41
        return {"position": retas((0, O), (nasce - .01, O), (nasce, meio), *pulo, (fim, chao), *outro, (ultimo, frente), *sobe, (fora, O), (INVOCAR, O)),
                "scale": retas((0, UM), (nasce - .01, UM), (nasce, SOME), (nasce + .25, (1.1, 1.1, 1.1)), (nasce + .9, (1.05, 1.3, 1.05)), (nasce + .97, (1.5, .75, 1.5)), (fim - .1, (1.2, 1.2, 1.2)), (fim + .3, (1.1, 1.35, 1.1)), (fim + .37, (1.45, .8, 1.45)), (fim + .5, (1.2, 1.2, 1.2)), (ultimo, (1.35, .9, 1.35)), (ultimo + .1, (1.1, 1.35, 1.1)), (fora - .01, SOME), (fora, UM), (INVOCAR, UM)),
                "rotation": retas((0, O), (nasce, O), (nasce + .25, O), (nasce + .95, (360, 0, 0)), (fim + .4, (360, 0, 0)), (fim + .6, (360, 24 * s, 0)), (fim + .8, (360, -24 * s, 0)), (ultimo, (360, 0, 0)), (fora - .01, (360, 180, 0)), (fora, O), (INVOCAR, O))}
    pisca = [(.95, SOME), (1.05, (1, .25, 1)), (1.12, (.2, 1, 1)), (1.22, (1.06, 1.06, 2)), (1.32, (1, 1, 1))]
    invocar = {                                              # ajoelha, a luz estala, e os diabretes saem pulando por cima dos ombros
        "body": {"position": chaves((0, O), (.3, (0, 1, 1)), (.75, (0, -4.2, 0)), (.9, (0, -3.6, 0)), (3.7, (0, -3.8, 0)), (INVOCAR, O))}, "torso": {"rotation": chaves((0, O), (.3, (-8, 0, 0)), (.75, (26, 0, 0)), (1.2, (22, 0, 0)), (1.35, (26, 0, 0)), (3.7, (24, 0, 0)), (INVOCAR, O))},
        "head": {"rotation": chaves((0, O), (.3, (-6, 0, 0)), (.75, (20, 0, 0)), (1.6, (20, 0, 0)), (2.2, (-22, 0, 0)), (2.7, (-22, 10, 0)), (3.2, (-22, -10, 0)), (3.7, (-16, 0, 0)), (INVOCAR, O))}, "jaw": {"rotation": chaves((0, O), (2, O), (2.3, (24, 0, 0)), (3.1, (20, 0, 0)), (3.6, O), (INVOCAR, O))},
        **_dois("arm", (0, O), (.3, (-14, 0, -8)), (.75, (-52, 0, -4)), (3.7, (-50, 0, -4)), (INVOCAR, O)), **_dois("forearm", (0, O), (.75, (10, 0, 0)), (3.7, (10, 0, 0)), (INVOCAR, O)),
        "leg_left": {"rotation": chaves((0, O), (.3, O), (.75, (-50, 0, 0)), (3.7, (-49, 0, 0)), (INVOCAR, O))}, "foot_left": {"rotation": chaves((0, O), (.3, O), (.75, (50, 0, 0)), (3.7, (49, 0, 0)), (INVOCAR, O))}, "leg_right": {"rotation": chaves((0, O), (.3, O), (.75, (8, 0, 0)), (3.7, (8, 0, 0)), (INVOCAR, O))}, "foot_right": {"rotation": chaves((0, O), (.3, O), (.75, (86, 0, 0)), (3.7, (86, 0, 0)), (INVOCAR, O))},
        "portal": {"rotation": chaves((0, O), (.9, O), *[(1 + .08 * k, (0, 0, 1.6 if k % 2 else -1.6)) for k in range(5)], (1.45, O), (INVOCAR, O))}, "portal_light": {"scale": retas((0, SOME), *pisca, (INVOCAR, UM))},
        **{f"shard_{i}": {"position": chaves((0, O), (.95, O), (1.25, (-6 - 2 * i, 7 + 2 * i, 0)), (1.9, (-1, 2, 0)), (INVOCAR, O)), "rotation": chaves((0, O), (.95, O), (1.9, (180, 360, 0)), (3.7, (360, 360, 0)), (4.6, (360, 360, 0)), (4.61, O), (INVOCAR, O))} for i in range(3)}, **{f"imp_{i}": diabrete(i, x) for i, x in enumerate((-7, 7))}}

    fica = MORTE
    morte = {                                                # a luz falha, os joelhos cedem, o portal tomba para trás, e a cabeça cai no peito
        "body": {"position": chaves((0, O), (.5, (0, 1, 3)), (1.2, (0, -7, 0)), (1.35, (0, -6, 0)), (1.5, (0, -7, 0)), (fica, (0, -7, 0))), "rotation": chaves((0, O), (.5, (-6, 0, 4)), (1.2, O), (fica, O))},
        **_dois("leg", (0, O), (.5, O), (1.2, (-30, 0, -6)), (fica, (-30, 0, -6))), **_dois("foot", (0, O), (.5, O), (1.2, (104, 0, 0)), (fica, (104, 0, 0))),
        "torso": {"rotation": chaves((0, O), (.5, (-14, 12, 0)), (1.2, (12, 0, 0)), (1.35, (8, 0, 0)), (2.4, (12, 0, 0)), (3.2, (32, 0, 5)), (3.35, (29, 0, 5)), (fica, (30, 0, 5)))}, "head": {"rotation": chaves((0, O), (.5, (-22, 8, 0)), (1.3, (-10, 0, 0)), (2.4, (-4, 0, 0)), (3.2, (30, 0, 8)), (fica, (30, 0, 8)))}, "jaw": {"rotation": chaves((0, O), (.5, (34, 0, 0)), (1.6, (10, 0, 0)), (3.2, (4, 0, 0)), (fica, (4, 0, 0)))},
        "arm_left": {"rotation": chaves((0, O), (.5, (-60, 0, -40)), (1.4, (-16, 0, -10)), (2.4, (-20, 0, -10)), (3.2, (-52, 0, -12)), (fica, (-52, 0, -12)))}, "arm_right": {"rotation": chaves((0, O), (.5, (-70, 0, 34)), (1.4, (-16, 0, 10)), (2.4, (-20, 0, 10)), (3.2, (-46, 0, 14)), (fica, (-46, 0, 14)))}, **_dois("forearm", (0, O), (3.2, (6, 0, 0)), (fica, (6, 0, 0))),
        "portal": {"rotation": chaves((0, O), (.5, (0, 0, -4)), (1.25, (6, 0, 3)), (1.7, (-10, 0, 0)), (2.3, (-22, 0, 3)), (2.85, (-106, 0, 3)), (3.0, (-99, 0, 3)), (3.2, (-120, 0, 3)), (fica, (-120, 0, 3))), "position": chaves((0, O), (1.7, O), (2.3, (0, -6, 6)), (2.85, (0, -34, 22)), (3.0, (0, -32, 22)), (3.2, (0, -42, 10)), (fica, (0, -42, 10)))},
        **{f"shard_{i}": {"position": chaves((0, O), (.5, (-3, 5, 0)), (1.2 + .2 * i, (-4 - 3 * i, 2, 0)), (1.75 + .2 * i, (16 + 8 * i, 1 - 2 * i, 0)), (fica, (16 + 8 * i, 1 - 2 * i, 0))), "scale": retas((0, UM), (1.3 + .2 * i, UM), (1.75 + .2 * i, SOME), (fica, SOME))} for i in range(3)}}
    return {"parado": sempre(parado), "andar": sempre(andar), "arremessar": gesto(ARREMESSAR, arremessar), "esmagar": gesto(ESMAGAR, esmagar), "invocar": gesto(INVOCAR, invocar), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="golem_de_obsidiana", titulo={"pt_BR": "Golem de Obsidiana", "en_US": "Obsidian Golem"}, corpo=corpo, movimentos=movimentos, densidade=1.1, estados=("fechado", "aberto"), esconde={"fechado": ("portal_light",)}, no_estado={"invocar": "aberto", "morte": "fechado"},
    faz="Chefe que carrega um portal do Nether nas costas. Joga blocos, faz espinhos saírem do chão, e quando ajoelha saem monstros do portal.",
    acoes={"arremessar": (ARREMESSAR, "minecraft:obsidian"), "esmagar": (ESMAGAR, "minecraft:crying_obsidian"), "invocar": (INVOCAR, "minecraft:flint_and_steel"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"arremessar": .36, "esmagar": .6, "invocar": .5, "morte": .9}, ovo=("#1D172C", "#AA4AF6"), caixa=(3, 4.4), limites=(14, 11, 3.6), longe=40, vida=400, componentes={"minecraft:fire_immune": {}})
