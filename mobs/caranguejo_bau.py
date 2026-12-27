"""Caranguejo-Baú: um eremita que achou um baú afundado e fez dele a casca.

Carrega as coisas de quem ele segue. Com medo, recolhe tudo para dentro e fica igual a um baú largado no chão: o mesmo truque serve de armadilha para quem
abre baú sem olhar."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, retas, sempre
from .tinta import ESCURO, FERRO, MADEIRA, chapa, liso

CASCA = [(74, 24, 22), (112, 36, 28), (152, 52, 34), (190, 72, 42), (218, 98, 54), (238, 136, 80), (250, 178, 122)]
VENTRE = [(120, 78, 60), (164, 112, 82), (200, 148, 108), (226, 180, 136), (242, 206, 166)]
OURO = [(112, 68, 16), (168, 108, 24), (214, 152, 40), (244, 196, 66), (254, 226, 118), (255, 246, 190)]
ALGA = [(28, 58, 34), (44, 88, 46), (66, 118, 58), (96, 148, 74)]
CRACA = [(96, 92, 86), (136, 130, 120), (176, 170, 156), (208, 202, 186)]


def casca(t, lado, cubo):
    """Laranja queimado, pintado de claro em cima e pálido embaixo."""
    a, v = t.ruido(4), t.y / max(1, t.h - 1)
    if lado == "down":
        t.tons(VENTRE, 1 + (a > .4) + (a > .7))
        return
    i = 3 + (a > .5) - (a < .25)
    if lado != "up":
        i = i + (v < .25) - (v > .6) - (v > .85)
    t.tons(CASCA, i)
    t.cor(CASCA[6], (t.ruido(1.6) > .8) & (v < .6) & (t.beira() > 0))
    if min(t.w, t.h) >= 5:
        t.cor(CASCA[0], t.beira() == 0)


def ponta(t, lado, cubo):
    """O fim de cada pata e das pinças: escurece para a ponta."""
    v = t.y / max(1, t.h - 1) if lado not in ("up", "down") else np.zeros((t.h, t.w)) + (lado == "down")
    t.tons(CASCA, 4 - (v * 4.4).astype(int) + (t.ruido(3) > .7))


def tabuas(t, lado, cubo):
    """Madeira do baú: tábuas deitadas, molhadas, com cinta de ferro nas pontas e limo embaixo."""
    fio, a = t.ruido(7, 1.2), t.ruido(4)
    t.tons(MADEIRA, 2 + (fio > .35) + (fio > .62) + (a > .7))
    t.cor(MADEIRA[0], (t.y % 6 == 5) | (t.beira() == 0))
    cinta = (t.x >= 3) & (t.x < 6) | (t.x < t.w - 3) & (t.x >= t.w - 6)
    t.tons(FERRO, 2 + (a > .5), cinta & (t.beira() > 0))
    t.cor(FERRO[0], ((t.x == 2) | (t.x == 6) | (t.x == t.w - 3) | (t.x == t.w - 7)) & (t.beira() > 0))
    for x in (4, t.w - 5):
        for y in range(2, t.h - 2, 6):
            t.rebite(x, y)
    if lado not in ("up", "down"):
        t.tons(ALGA, (a > .5) + (fio > .5).astype(int), t.y > t.h - 1 - 5 * t.ruido(2.5, 99) ** 1.5)


def tesouro(t, lado, cubo):
    """A boca do baú vista de cima: a beira de madeira e o ouro lá dentro."""
    tabuas(t, "down", cubo)
    dentro = t.beira() >= 3
    a = t.ruido(2.2)
    t.cor(ESCURO, dentro)
    t.tons(OURO, (a > .2).astype(int) + (a > .4) + (a > .6) + (a > .8), dentro & (t.beira() > 3))


def por_dentro(t, lado, cubo):
    tabuas(t, "down", cubo)
    t.tons(MADEIRA, (t.ruido(4) > .5).astype(int), t.beira() >= 3)


def fecho(t, lado, cubo):
    t.tons(OURO, 3 + (t.x + t.y < t.w) - (t.y > t.h - 3))
    t.cor(OURO[0], t.beira() == 0)
    if lado == "north":
        t.cor(ESCURO, t.caixa(t.w // 2 - 1, t.h // 2 - 1, 2, 3))


def ouro(t, lado, cubo): t.tons(OURO, 2 + (t.beira() > 0) + (t.x + t.y < 3))


def esmeralda(t, lado, cubo): t.tons([(12, 92, 46), (24, 142, 70), (64, 200, 112), (168, 246, 190)], 1 + (t.beira() > 0) + (t.x + t.y < 3))


def craca(t, lado, cubo):
    t.tons(CRACA, 1 + (t.x % 2) + (t.y < 2))
    if lado == "up":
        t.cor((40, 36, 36), t.beira() >= 1)


def alga(t, lado, cubo): t.tons(ALGA, 1 + (t.x % 2) + (t.y < 2) - (t.y > t.h - 3))


def bola_do_olho(t, lado, cubo):
    t.tons([(14, 12, 18), (30, 26, 38), (58, 52, 70)], 1 - (t.y > t.h // 2) + (t.beira() > 0))
    if lado not in ("up", "down"):
        t.cor((240, 244, 250), t.caixa(1, 1, 2, 2))


# ---------- o corpo ----------

PATAS = (-4.5, .25, 5)                                        # onde sai cada pata, da frente para trás


def _pata(s, k):
    z, n = PATAS[k], f"{'left' if s > 0 else 'right'}{k}"
    return [osso(f"leg_{n}", "body", (7 * s, 6.5, z), [par(s, casca, [6.5, 5.5, z - 1], [7, 2, 2])], (0, (14 - 14 * k) * s, -30 * s)),
            osso(f"shin_{n}", f"leg_{n}", (13 * s, 6.5, z), [par(s, ponta, [12, -3.5, z - .75], [1.75, 10.5, 1.5])], (0, 0, 42 * s))]


def _garra(s, k):
    """Uma pinça: o braço, a mão e o dedo de cima, que abre. `k` é o tamanho: a da direita dele é a grande."""
    n, x = "left" if s > 0 else "right", 8
    w, h, d = 5.5 * k, 5 * k, 6 * k
    return [
        osso(f"arm_{n}", "body", (7 * s, 6.5, -5.5), [par(s, casca, [6.5, 5.25, -11.5], [2.5, 2.5, 7])], (0, -30 * s, 0)),
        osso(f"claw_{n}", f"arm_{n}", (x * s, 6.5, -11), [
            par(s, casca, [x - w / 2, 6.5 - h / 2, -11 - d], [w, h, d]), par(s, ponta, [x - w / 2 + .4, 6.5 - h / 2 - .25, -11 - d - 4.5 * k], [w * .62, h * .42, 5 * k])], (8, 52 * s, 0)),
        osso(f"pincer_{n}", f"claw_{n}", (x * s, 6.5 + h * .1, -11 - d + .5), [par(s, casca, [x - w / 2 + .2, 6.5 + h * .02, -11 - d - 5 * k], [w * .7, h * .5, 5.6 * k])], (-20, 0, 0))]


def corpo(estado=None):
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 6, 0)),
        osso("shell", "body", (0, 6, 0), [
            c(casca, [-8, 4.5, -7.5], [16, 4.5, 14.5]), c(casca, [-6.5, 3.5, -6], [13, 1.5, 12]), c(casca, [-5.5, 5, -9], [11, 3.25, 2]),
            *dois(ponta, [.75, 3.25, -9.25], [1.5, 2.75, 1])]),                                                                              # a boquinha
        osso("chest", "body", (0, 9, 0), [
            c(tabuas, [-7, 8.75, -6.5], [14, 9, 14], up=tesouro), c(ouro, [-4, 16.75, -3], [4, 2.5, 2], [0, 28, 12]), c(esmeralda, [1.5, 16.5, 0], [2, 3, 2], [14, 40, 0]), c(ouro, [-1, 16.5, 2.5], [3.5, 2, 2], [0, -34, -10]),
            c(craca, [-7.75, 11, 1], [1, 2, 2]), c(craca, [-7.6, 13.5, 3.25], [.75, 1.5, 1.5]), c(craca, [6.6, 10, -3], [1.25, 2.5, 2.5]), c(craca, [3, 9.5, -7.25], [2, 2, 1]),
            *[c(alga, [x, 17.25 - a, 7.4], [w, a, .25]) for x, w, a in ((-5.5, 1.25, 5), (-4.25, 1.5, 7.5), (-2.75, 1.25, 4))],
            *[c(alga, [7.1, 17.5 - a, z], [.25, a, w]) for z, w, a in ((2.5, 1.25, 8), (3.75, 1, 4.5), (4.75, 1.25, 6.5))]]),
        osso("lid", "chest", (0, 17.75, 7.5), [c(tabuas, [-7, 17.75, -6.5], [14, 4.5, 14], down=por_dentro), c(tabuas, [-6.5, 21.75, -5], [13, 1.25, 11]), c(fecho, [-1.25, 15.5, -7.5], [2.5, 4, 1.25]),
                                              c(craca, [3.5, 22.75, 2], [2, 1.25, 2]), c(craca, [2, 22.75, 4.25], [1.25, .75, 1.25]), *[c(alga, [x, 22 - a, -6.75], [1.5, a, .25]) for x, a in ((-4.75, 5), (-3.25, 3.25))]]),
        *[osso(f"eye_{n}", "body", (3.25 * s, 7.5, -7.5), [par(s, casca, [2.75, 7, -9], [1, 5.5, 1]), par(s, bola_do_olho, [2, 12, -9.75], [2.5, 2.5, 2.5])], (12, 0, 8 * s)) for n, s in (("left", 1), ("right", -1))],
        *_garra(-1, 1.25), *_garra(1, .8),
        *[b for s in (1, -1) for k in range(3) for b in _pata(s, k)]]


# ---------- como se mexe ----------

ABRIR, ESCONDER, BELISCAR = 2.4, 4.0, 1.2
O = (0, 0, 0)
DOIS = (("left", 1), ("right", -1))


def movimentos():
    corre = "q.modified_distance_moved * 220"
    parado = {
        "body": {"position": [0, onda(.35, 160), 0]},
        "lid": {"rotation": [f"math.max(0, math.sin(q.anim_time * 47) - 0.9) * -90", 0, 0]},                                    # de vez em quando a tampa bate
        **{f"eye_{n}": {"rotation": [f"{onda(6, 70, 50 * s)} + q.target_x_rotation * 0.4", 0, f"{onda(5, 95, 90 * s)} + math.clamp(q.target_y_rotation, -50, 50) * 0.3"]} for n, s in DOIS},
        **{f"claw_{n}": {"rotation": [onda(4, 130, 80 * s), 0, 0]} for n, s in DOIS},
        **{f"pincer_{n}": {"rotation": ["math.max(0, math.sin(q.anim_time * 210) - 0.6) * 46", 0, 0]} for n, _ in DOIS},
        **{f"shin_{n}{k}": {"rotation": [0, 0, onda(-.8 * s, 160)]} for n, s in DOIS for k in range(3)}}
    andar = {                                                                                                                      # de lado, como todo caranguejo
        "root": {"rotation": [0, 62, 0]},
        "body": {"rotation": [f"math.sin({corre}) * 2", 0, f"math.sin({corre} + 90) * 3"], "position": [0, f"math.abs(math.sin({corre})) * 0.5", 0]},
        **{f"leg_{n}{k}": {"rotation": [0, 0, f"math.sin({corre} + {120 * k + 60 * (s < 0)}) * 15"]} for n, s in DOIS for k in range(3)},
        **{f"shin_{n}{k}": {"rotation": [0, 0, f"math.cos({corre} + {120 * k + 60 * (s < 0)}) * 13"]} for n, s in DOIS for k in range(3)}}
    abrir = {
        "lid": {"rotation": chaves((0, O), (.2, (6, 0, 0)), (.5, (-108, 0, 0)), (.65, (-96, 0, 0)), (1.8, (-100, 0, 0)), (2.1, (8, 0, 0)), (ABRIR, O))},
        "body": {"position": chaves((0, O), (.25, (0, -1.2, 0)), (.5, (0, .8, 0)), (1.8, O), (2.1, (0, -1, 0)), (ABRIR, O))},
        **{f"eye_{n}": {"rotation": chaves((0, O), (.5, (-34, 0, 12 * s)), (1.8, (-34, 0, 12 * s)), (ABRIR, O))} for n, s in DOIS}}       # olha para dentro do próprio baú
    fora, dentro = (1, 1, 1), (.02, .02, .02)

    def some(ate=.35, volta=3.3): return retas((0, fora), (ate, dentro), (volta, dentro), (volta + .3, fora), (ESCONDER, fora))
    esconder = {                                                                                                                   # recolhe tudo, vira baú, espia, e volta
        "body": {"position": chaves((0, O), (.15, (0, 1, 0)), (.5, (0, -8.75, 0)), (3.3, (0, -8.75, 0)), (3.6, (0, 1, 0)), (ESCONDER, O))},
        "shell": {"scale": some()}, **{f"arm_{n}": {"scale": some(.3)} for n, _ in DOIS},
        **{f"leg_{n}{k}": {"scale": some(.4)} for n, _ in DOIS for k in range(3)},
        **{f"eye_{n}": {"scale": some(.25, 3.2)} for n, _ in DOIS},
        "lid": {"rotation": chaves((0, O), (1.8, O), (2.1, (-16, 0, 0)), (2.7, (-16, 0, 0)), (2.85, O), (ESCONDER, O))}}
    beliscar = {
        "body": {"rotation": chaves((0, O), (.3, (0, -26, 0)), (.5, (4, 20, 0)), (BELISCAR, O)), "position": chaves((0, O), (.3, (0, 0, 1.5)), (.5, (0, 0, -4)), (BELISCAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.3, (-26, -24, 0)), (.5, (-10, 22, 0)), (BELISCAR, O))}, "claw_right": {"rotation": chaves((0, O), (.3, (-14, 0, 0)), (.5, (6, 24, 0)), (BELISCAR, O))},
        "pincer_right": {"rotation": chaves((0, O), (.3, (-34, 0, 0)), (.46, (-38, 0, 0)), (.54, (20, 0, 0)), (.8, (18, 0, 0)), (BELISCAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "abrir": gesto(ABRIR, abrir), "esconder": gesto(ESCONDER, esconder), "beliscar": gesto(BELISCAR, beliscar)}


MOB = Mob(
    nome="caranguejo_bau", titulo={"pt_BR": "Caranguejo-Baú", "en_US": "Chest Crab"}, corpo=corpo, movimentos=movimentos,
    faz="Segue você carregando seus itens. Com medo, recolhe as patas e finge que é um baú qualquer.",
    acoes={"abrir": (ABRIR, "minecraft:gold_ingot"), "esconder": (ESCONDER, "minecraft:chest"), "beliscar": (BELISCAR, "minecraft:stick")},
    melhor={"abrir": .4, "esconder": .4, "beliscar": .4}, ovo=("#BE482A", "#86684E"), caixa=(1.1, 1.4), limites=(3, 2.4, .9), vida=24)
