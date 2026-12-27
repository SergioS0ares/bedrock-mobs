"""Toupeira Mineira: capacete com lanterna, garras de pá e o faro no nariz de estrela.

Você mostra um minério, ela sente o cheiro e cava até achar um igual. No estado `com_minerio` ele aparece na boca: a pintura é a mesma, só muda o osso."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, sempre
from .tinta import COURO, FERRO, FOGO, MADEIRA, TIJOLO, aceso, chapa, liso, pelo

PELO = [(30, 26, 34), (44, 38, 48), (60, 52, 64), (78, 68, 82), (98, 88, 102), (124, 112, 124)]
ROSA = [(120, 52, 62), (168, 84, 92), (208, 120, 122), (234, 156, 150), (248, 192, 180)]
AMARELO = [(104, 62, 14), (154, 98, 20), (204, 140, 30), (236, 178, 48), (250, 208, 88), (255, 232, 146)]
GEMA = [(20, 104, 118), (44, 164, 176), (96, 220, 222), (190, 250, 246)]
LONA = [(66, 58, 38), (92, 82, 54), (118, 106, 72), (144, 130, 92), (170, 156, 116)]
veludo, rosa, garra = pelo(PELO, 2, 1.6, 3), liso(ROSA, 2, .62, 2.5), liso([(112, 88, 74), (156, 128, 106), (198, 172, 146), (230, 210, 184), (248, 236, 216)], 2, .6, 2)
capacete, ferro = chapa(.1, None, AMARELO, tom=0, gasto=[(70, 44, 20)] * 7), chapa(.15, None, FERRO)


def rosto(t, lado, cubo):
    """Os olhinhos quase fechados, dos lados."""
    veludo(t, lado, cubo)
    if lado in ("east", "west"):
        x = 3 if lado == "west" else t.w - 5
        t.cor((10, 8, 12), t.caixa(x, 5, 2, 2))
        t.cor((230, 226, 236), t.caixa(x, 5, 1, 1))


def lona(t, lado, cubo):
    a = t.ruido(4)
    t.tons(LONA, 2 + (a > .55) - (a < .25) + (lado == "up"))
    t.cor(LONA[0], (t.beira() == 0) | (abs(t.x - t.w * .5) < 1) & (lado in ("north", "south", "up")))


def rolo(t, lado, cubo):
    """A coberta enrolada, com duas tiras de couro."""
    if lado in ("east", "west"):
        longe = np.maximum(abs(t.x - (t.w - 1) / 2), abs(t.y - (t.h - 1) / 2)).astype(int)
        t.tons([(112, 44, 40), (150, 66, 54), (190, 96, 74)], longe % 2 + 1)
    else:
        t.tons([(112, 44, 40), (150, 66, 54), (190, 96, 74)], 1 + (t.ruido(4, 2) > .5))
        t.tons(COURO, 1, (abs(t.x - t.w * .22) < 1) | (abs(t.x - t.w * .78) < 1))


def minerio(t, lado, cubo):
    """Ardósia com diamante: no seu mod, troque estas cores pelas do minério que ela achou."""
    a, b = t.ruido(3), t.ruido(2.3)
    t.tons(TIJOLO, (a > .3).astype(int) + (a > .6))
    t.tons(GEMA, (b > .62).astype(int) + (b > .72) + (b > .84), b > .54)


def corpo(estado=None):
    lados = (("left", 1), ("right", -1))
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 6, 0), [c(veludo, [-5.5, 2, -6], [11, 9, 13]), c(veludo, [-4.5, 10.75, -4.75], [9, 1.5, 10.5]), c(veludo, [-4.25, 2.75, 6.75], [8.5, 7.25, 2])]),
        osso("pack", "body", (0, 12, 1), [
            c(lona, [-3.5, 11.75, -1.75], [7, 4, 6]), c(rolo, [-4.75, 15.25, -.5], [9.5, 3, 3]), c(liso(MADEIRA, 3), [-5, 10.5, .5], [1, 9.5, 1], [0, 0, 24]), c(ferro, [-5.15, 18.6, -2.75], [1.35, 1.5, 7.5], [0, 0, 24], [-4.5, 15, 1])]),
        osso("head", "body", (0, 6.5, -5.5), [c(rosto, [-4, 3, -11.75], [8, 7, 6.5]), c(veludo, [-2, 3.75, -15.75], [4, 3.75, 4.5])]),
        osso("nose", "head", (0, 5.75, -15.5), [c(rosa, [-1.25, 4.5, -16.75], [2.5, 2.5, 1.5]), *[c(rosa, [-2.6, 5.35, -16.4 - .03 * k], [5.2, .8, .7], [0, 0, 45 * k + 22]) for k in range(4)]]),
        osso("helmet", "head", (0, 10, -8), [
            c(capacete, [-4.75, 9.25, -12.75], [9.5, 1.25, 8.25]), c(capacete, [-4, 10.4, -11.75], [8, 2.75, 7]), c(capacete, [-1, 13, -11], [2, 1, 6]),
            c(ferro, [-1.75, 10.25, -13.25], [3.5, 3.5, 1.75]), c(aceso(FOGO, 3), [-1.25, 10.75, -13.6], [2.5, 2.5, .75])], (-5, 0, 0), light=(0, 12, -14)),
        osso("ore", "head", (0, 4, -16), [c(minerio, [-2.75, .5, -18.75], [5.5, 4, 5.25])]),
        *[osso(f"arm_{n}", "body", (5 * s, 5, -4), [par(s, veludo, [4, 2.25, -6.5], [4, 4.75, 5])], (0, -14 * s, 0)) for n, s in lados],
        *[osso(f"claw_{n}", f"arm_{n}", (6 * s, 2.75, -5.5), [par(s, rosa, [4.25, 1, -10.25], [5.25, 2, 5]), *[par(s, garra, [4.3 + 1.3 * k, .25 + .2 * (k in (1, 2)), -14 + .8 * (k in (0, 3))], [1, 1.5, 4.5]) for k in range(4)]]) for n, s in lados],
        *[osso(f"leg_{n}", "body", (3.5 * s, 3, 4), [par(s, veludo, [2.5, .75, 2.5], [3.25, 3.5, 4]), par(s, rosa, [2.2, 0, .5], [3.6, 1.1, 5])]) for n, s in lados],
        osso("tail", "body", (0, 5.5, 8.5), [c(rosa, [-.6, 5, 8.5], [1.2, 1.2, 4.5])], (16, 0, 0))]


CAVAR, FAREJAR, ENTREGAR = 3.4, 2.2, 2.4
O = (0, 0, 0)
LADOS = (("left", 1), ("right", -1))


def movimentos():
    parado = {
        "body": {"position": [0, onda(.25, 110), 0]}, "head": {"rotation": OLHAR}, "nose": {"rotation": [onda(6, 420), onda(6, 310, 40), 0]}, "tail": {"rotation": [0, onda(14, 90), 0]},
        **{f"claw_{n}": {"rotation": [onda(3, 110, 80 * s), 0, 0]} for n, s in LADOS}}
    andar = {                                                # rema com as garras
        "body": {"rotation": [0, passo(5, 0, 100), passo(3, 0, 100)]}, "head": {"rotation": [0, passo(-5, 0, 100), 0]},
        **{f"arm_{n}": {"rotation": [f"math.max(0, {passo(26 * s, 90, 100)}) * -1", passo(24, 0, 100), 0]} for n, s in LADOS}, **{f"leg_{n}": {"rotation": [passo(-30 * s, 0, 100), 0, 0]} for n, s in LADOS}}

    def cava(n, s):
        return chaves((0, O), *((.3 + .15 * k, ((-52 if (k % 2) == (s > 0) else 22), 0, 0)) for k in range(16)), (2.8, O), (CAVAR, O))
    cavar = {                                                # empina de cabeça no chão, some cavando, e volta de cara para cima
        "root": {"position": chaves((0, O), (.4, (0, 1, 0)), (.9, (0, -4, -5)), (1.4, (0, -26, -8)), (2, (0, -30, -4)), (2.05, (0, -30, 4)), (2.5, (0, 3, 1)), (2.75, O), (CAVAR, O))},
        "body": {"rotation": chaves((0, O), (.4, (-10, 0, 0)), (.9, (46, 0, 0)), (1.4, (64, 0, 0)), (2, (0, 0, 0)), (2.1, (-60, 0, 0)), (2.5, (-44, 0, 0)), (2.8, (4, 0, 0)), (CAVAR, O))},
        **{f"arm_{n}": {"rotation": cava(n, s)} for n, s in LADOS}, "head": {"rotation": chaves((0, O), (.9, (-14, 0, 0)), (2.5, (-12, 0, 0)), (2.9, (0, 0, 10)), (3.05, (0, 0, -10)), (3.2, (0, 0, 6)), (CAVAR, O))}}
    farejar = {                                              # levanta a cabeça e o nariz trabalha, até apontar para um lado
        "head": {"rotation": chaves((0, O), (.35, (-24, 0, 0)), (.7, (-26, 24, 0)), (1.05, (-22, -24, 0)), (1.35, (8, -34, 0)), (1.8, (8, -34, 0)), (FAREJAR, O))},
        "nose": {"scale": chaves((0, (1, 1, 1)), *((.3 + .12 * k, (1.25, 1.25, 1.2) if k % 2 else (.9, .9, 1)) for k in range(12)), (FAREJAR, (1, 1, 1)))},
        "body": {"rotation": chaves((0, O), (.35, (-8, 0, 0)), (1.05, (-8, 0, 0)), (1.35, (0, -10, 0)), (1.8, (0, -10, 0)), (FAREJAR, O))},
        "arm_right": {"rotation": chaves((0, O), (1.2, O), (1.4, (-40, -20, 0)), (1.8, (-40, -20, 0)), (FAREJAR, O))}}
    entregar = {                                             # senta, mostra o minério para um lado e para o outro, e abaixa para você pegar
        "body": {"rotation": chaves((0, O), (.45, (-34, 0, 0)), (1.3, (-32, 0, 0)), (1.7, (10, 0, 0)), (2.05, (10, 0, 0)), (ENTREGAR, O)), "position": chaves((0, O), (.45, (0, 2.5, 2)), (1.3, (0, 2.5, 2)), (1.7, O), (ENTREGAR, O))},
        "head": {"rotation": chaves((0, O), (.45, (14, 0, 0)), (.7, (10, 22, 6)), (1, (10, -22, -6)), (1.3, (14, 0, 0)), (1.7, (10, 0, 0)), (ENTREGAR, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.45, (-20, 20 * s, 0)), (.75, (-34, 26 * s, 0)), (1.05, (-20, 20 * s, 0)), (1.3, (-34, 26 * s, 0)), (1.7, (0, 14 * s, 0)), (ENTREGAR, O))} for n, s in LADOS},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.45, (30, 0, 0)), (1.3, (30, 0, 0)), (1.7, (-8, 0, 0)), (ENTREGAR, O))} for n, _ in LADOS}}
    return {"parado": sempre(parado), "andar": sempre(andar), "cavar": gesto(CAVAR, cavar), "farejar": gesto(FAREJAR, farejar), "entregar": gesto(ENTREGAR, entregar)}


MOB = Mob(
    nome="toupeira_mineira", titulo={"pt_BR": "Toupeira Mineira", "en_US": "Miner Mole"}, corpo=corpo, movimentos=movimentos, estados=("normal", "com_minerio"),
    faz="Você mostra um minério e ela cava até achar um igual. Volta com ele na boca e deixa o túnel aberto.", esconde={"normal": ("ore",)}, no_estado={"entregar": "com_minerio"},
    acoes={"cavar": (CAVAR, "minecraft:iron_pickaxe"), "farejar": (FAREJAR, "minecraft:raw_gold"), "entregar": (ENTREGAR, "minecraft:raw_iron")},
    melhor={"cavar": .27, "farejar": .3, "entregar": .3}, ovo=("#4E4452", "#ECB230"), caixa=(1, 1), limites=(3, 3.4, .8), vida=24)
