"""Tatu-Bigorna: um tatu de casco de ferro, com uma bigorna nas costas e um martelo na ponta do rabo.

Come minério e conserta a armadura de quem ele segue, batendo o martelo na própria bigorna. Com medo, fecha o casco e rola: a bola é o mesmo casco,
encolhido no comprimento e com o resto do corpo recolhido."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, retas, sempre
from .tinta import chapa, liso, pelo

ACO = [(28, 31, 38), (44, 49, 58), (64, 71, 82), (86, 95, 107), (110, 120, 132), (142, 152, 163), (186, 194, 202)]
COBRE = [(70, 34, 24), (112, 56, 36), (156, 82, 50), (196, 110, 68), (226, 146, 96), (246, 188, 140), (255, 220, 184)]
COURINHO = [(92, 58, 50), (128, 84, 70), (164, 112, 92), (194, 142, 116), (218, 172, 144), (238, 204, 178)]
pelezinha = pelo(COURINHO, 2, 2.5, 2.5)


def casco(t, lado, cubo):
    """Escamas de ferro batido em fiadas, cada uma com a luz em cima e a sombra na beira de baixo."""
    fila = t.y // 4
    x = t.x + (fila % 2) * 3
    a = t.ruido(4)
    t.tons(ACO, 3 + (a > .5) + (t.y % 4 == 0) - (t.y % 4 == 3) - (lado == "down") + (lado == "up"))
    t.cor(ACO[1], (x % 6 == 0) | (t.y % 4 == 3) & (x % 6 < 2))
    t.cor(ACO[0], t.beira() == 0)
    t.tons(COBRE, 2 + (a > .6), (t.ruido(3) > .8) & (t.beira() > 0))


def cinta(t, lado, cubo):
    """As faixas do meio, que deixam ele dobrar: uma de ferro, uma de cobre."""
    v = t.y if lado in ("up", "down") else t.x
    a = t.ruido(4)
    t.tons(ACO, 2 + (a > .5) + (v % 5 == 1))
    t.tons(COBRE, 2 + (a > .5) + (v % 5 == 3), v % 5 > 2)
    t.cor(ACO[0], v % 5 == 0)


bigorna = chapa(.08, None, ACO, tom=0, gasto=COBRE)
quina = chapa(.04, None, ACO, tom=2, gasto=COBRE)
unha = liso([(48, 40, 40), (84, 72, 68), (126, 112, 102), (168, 154, 140), (206, 194, 178)], 2)


def rosto(t, lado, cubo):
    """O focinho comprido, com os olhos pretos dos lados e a testa de ferro."""
    pelezinha(t, lado, cubo)
    if lado in ("east", "west"):
        frente = t.x if lado == "west" else t.w - 1 - t.x    # 0 é a ponta do focinho
        olho = (frente >= 5) & (frente < 8) & (t.y >= 3) & (t.y < 6)
        t.cor((20, 14, 16), olho)
        t.cor((240, 240, 244), olho & (frente == 5) & (t.y == 3))


def nariz(t, lado, cubo): t.tons([(60, 30, 34), (96, 50, 52), (140, 80, 78)], 1 + (t.y == 0))


def orelha(t, lado, cubo):
    t.tons(COURINHO, 1 + (t.ruido(2) > .5))
    if lado == "north":
        t.tons(COURINHO, 4, t.beira() > 0)


def corpo(estado=None):
    lados = (("left", 1), ("right", -1))
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 9.25, 0)),
        osso("belly", "body", (0, 8, 0), [c(pelezinha, [-5, 3, -6.9], [10, 5, 13.8])]),
        osso("shell", "body", (0, 9.25, 0), [                                                                    # quinas em degrau: de frente, o casco é redondo
            c(cinta, [-6, 4.5, -3.5], [12, 6.75, 7]), c(cinta, [-4.75, 11, -3.5], [9.5, 2.25, 7]),
            c(casco, [-6.75, 4.75, -8.25], [13.5, 6.5, 5]), c(casco, [-5.25, 11.25, -8], [10.5, 2.75, 4.75]), c(casco, [-5.25, 5.5, -10], [10.5, 6.75, 2]),
            c(casco, [-6.75, 4.75, 3.25], [13.5, 6.5, 5]), c(casco, [-5.25, 11.25, 3.25], [10.5, 2.75, 4.75]), c(casco, [-5.25, 5, 8], [10.5, 7, 2.25]),
            *[cb for z in (-7.5, 4) for cb in dois(quina, [6, 3.75, z], [1.25, 2.75, 3.5])]]),
        osso("anvil", "body", (0, 13.25, 0), [
            c(bigorna, [-2.5, 13, -2], [5, 3.25, 4]), c(quina, [-3.75, 16, -4.25], [7.5, 3, 8.5]), c(quina, [-2.5, 16.6, -7.25], [5, 2, 3.25]), c(quina, [-1.25, 17, -9.25], [2.5, 1.25, 2.25])]),
        osso("head", "body", (0, 8.5, -9), [
            c(rosto, [-3.25, 5, -15], [6.5, 6, 7]), c(pelezinha, [-1.75, 4.75, -19], [3.5, 3.25, 4.25]), c(nariz, [-1.1, 6.4, -19.5], [2.2, 1.75, .75]), c(quina, [-2.75, 10.5, -14.25], [5.5, 1.25, 6])]),
        *[osso(f"ear_{n}", "head", (2.25 * s, 11, -10.5), [par(s, orelha, [1.25, 10.75, -10.75], [2.25, 4.5, .75])], (-14, -16 * s, 24 * s)) for n, s in lados],
        *[osso(f"leg_{p}_{n}", "body", (4 * s, 5, z), [par(s, pelezinha, [2.75, .75, z - 1.5], [3, 4.75, 3]), par(s, unha, [2.5, 0, z - 2.75], [3.5, 1.25, 3.75])]) for p, z in (("front", -5.25), ("back", 5.5)) for n, s in lados],
        osso("tail", "body", (0, 9.5, 9.5), [c(cinta, [-1.5, 8.25, 9.5], [3, 2.75, 7])], (-26, 0, 0)),
        osso("tail_tip", "tail", (0, 9.5, 16), [c(cinta, [-1, 8.6, 15.75], [2, 2, 5.5]), c(bigorna, [-3.5, 7.5, 20.5], [7, 4.25, 4]), *dois(quina, [3, 7.25, 20.25], [1.5, 4.75, 4.5])], (14, 0, 0))]


ENROLAR, MARTELAR, FAREJAR = 3.4, 2.6, 2.4
O, UM = (0, 0, 0), (1, 1, 1)
PERNAS = [(f"{p}_{n}", 1 if (p == "front") == (n == "left") else -1) for p in ("front", "back") for n in ("left", "right")]


def movimentos():
    parado = {
        "body": {"position": [0, onda(.2, 120), 0]}, "head": {"rotation": OLHAR}, "tail": {"rotation": [onda(3, 80), onda(10, 65), 0]}, "tail_tip": {"rotation": [0, onda(8, 65, -50), 0]},
        **{f"ear_{n}": {"rotation": ["math.max(0, math.sin(q.anim_time * 130) - 0.85) * 160", 0, 0]} for n in ("left", "right")}}
    andar = {
        "body": {"rotation": [0, 0, passo(2.5, 0, 110)], "position": [0, f"math.abs({passo(1, 0, 110)}) * 0.6", 0]}, "head": {"rotation": [passo(4, 40, 110), 0, 0]}, "tail": {"rotation": [6, passo(9, 0, 110), 0]},
        **{f"leg_{n}": {"rotation": [passo(34 * k, 0, 110), 0, 0]} for n, k in PERNAS}}
    some = {"scale": retas((0, UM), (.3, (.01, .01, .01)), (2.95, (.01, .01, .01)), (3.25, UM), (ENROLAR, UM))}
    fim, bola = 2.9, (1, 1.22, .76)
    enrolar = {                                              # recolhe a cabeça e as patas, fecha o casco e rola uma volta para a frente e outra para trás
        "body": {"position": chaves((0, O), (.2, (0, 2, 0)), (.45, O), (.7, O), (1.5, (0, .5, -26)), (1.75, (0, 0, -28)), (2.6, O), (fim, O), (ENROLAR, O)),
                 "rotation": chaves((0, O), (.6, O), (.7, (-6, 0, 0)), (1.5, (350, 0, 0)), (1.75, (360, 0, 0)), (2.6, (-4, 0, 0)), (fim, O), (ENROLAR, O))},
        "shell": {"scale": retas((0, UM), (.35, bola), (fim, bola), (3.2, UM), (ENROLAR, UM))}, "anvil": {"scale": retas((0, UM), (.3, (1.1, .42, .8)), (fim, (1.1, .42, .8)), (3.2, UM), (ENROLAR, UM))},
        "belly": some, "head": some, "tail": some, **{f"leg_{n}": some for n, _ in PERNAS}}
    batidas = (.7, 1.2, 1.7)
    martelar = {                                             # o rabo passa por cima das costas e bate três vezes na bigorna
        "body": {"rotation": chaves((0, O), (.45, (5, 0, 0)), (2, (5, 0, 0)), (MARTELAR, O)), "position": chaves((0, O), *[x for b in batidas for x in ((b - .12, O), (b, (0, -.7, 0)), (b + .1, O))], (MARTELAR, O))},
        "tail": {"rotation": chaves((0, O), *[x for b in batidas for x in ((b - .22, (84, 0, 0)), (b, (118, 0, 0)))], (2, (70, 0, 0)), (MARTELAR, O))},
        "tail_tip": {"rotation": chaves((0, O), *[x for b in batidas for x in ((b - .22, (18, 0, 0)), (b, (78, 0, 0)))], (2, (20, 0, 0)), (MARTELAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (-14, 24, 0)), (1.9, (-14, 24, 0)), (MARTELAR, O))}}
    farejar = {                                              # levanta o focinho, acha o cheiro e segue ele no chão
        "body": {"rotation": chaves((0, O), (.4, (-12, 0, 0)), (.9, (-10, 0, 0)), (1.3, (7, 0, 0)), (2, (7, 0, 0)), (FAREJAR, O))},
        "head": {"rotation": chaves((0, O), (.4, (-22, 0, 0)), (.6, (-26, 14, 0)), (.9, (-22, -14, 0)), (1.3, (26, 0, 0)), (1.5, (22, 12, 0)), (1.75, (28, -12, 0)), (2, (22, 0, 0)), (FAREJAR, O))},
        **{f"leg_front_{n}": {"rotation": chaves((0, O), (.4, (12, 0, 0)), (.9, (10, 0, 0)), (1.3, (-7, 0, 0)), (2, (-7, 0, 0)), (FAREJAR, O))} for n in ("left", "right")},
        "tail": {"rotation": chaves((0, O), (.4, (14, 0, 0)), (1.3, (-16, 16, 0)), (1.6, (-16, -16, 0)), (2, (-16, 16, 0)), (FAREJAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "enrolar": gesto(ENROLAR, enrolar), "martelar": gesto(MARTELAR, martelar), "farejar": gesto(FAREJAR, farejar)}


MOB = Mob(
    nome="tatu_bigorna", titulo={"pt_BR": "Tatu-Bigorna", "en_US": "Anvil Armadillo"}, corpo=corpo, movimentos=movimentos,
    faz="Domesticado com minério, conserta sua armadura e suas ferramentas. Com medo, vira uma bola de ferro e rola em cima dos inimigos.",
    acoes={"enrolar": (ENROLAR, "minecraft:shield"), "martelar": (MARTELAR, "minecraft:iron_ingot"), "farejar": (FAREJAR, "minecraft:raw_iron")},
    melhor={"enrolar": .15, "martelar": .46, "farejar": .17}, ovo=("#565F6B", "#C2906F"), caixa=(1, 1.1), limites=(3.6, 2.6, .9), vida=30)
