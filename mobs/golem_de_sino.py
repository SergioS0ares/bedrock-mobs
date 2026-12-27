"""Golem de Sino: o campanário da vila que criou pernas. A cabeça é o sino, e o braço direito é o martelo que bate nele.

Quando chega perigo ele toca: os aldeões correm para casa, quem é hostil fica marcado, e os outros golens batem mais forte por um tempo."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, sempre
from .caranguejo_bau import ALGA, OURO
from .tinta import COBRE, ESCURO, FERRO, FOGO, MADEIRA, TIJOLO, chapa, liso

TELHA = [(58, 34, 34), (88, 46, 42), (118, 60, 50), (146, 78, 60), (172, 100, 74), (198, 128, 96), (220, 156, 122)]


def sino(t, lado, cubo):
    """Ouro batido: o brilho em pé de um lado, a sombra do outro, e a beira gasta."""
    a = t.ruido(4)
    if lado in ("up", "down"):
        t.tons(OURO, (3 if lado == "up" else 1) + (a > .6))
        t.cor(OURO[0], t.beira() == 0)
        return
    k = t.x / max(1, t.w - 1)
    i = 3 + ((k > .14) & (k < .3)) - (k > .62) - (k > .86) + (a > .72) - (a < .2)
    t.tons(OURO, i)
    t.cor(OURO[5], (t.y == 1) & (t.beira() > 0) & (a > .35))
    t.cor(OURO[1], t.y == t.h - 2)
    t.cor(OURO[0], t.beira() == 0)


def rosto(t, lado, cubo):
    """O sino com olhos: duas frestas acesas embaixo de uma testa pesada."""
    sino(t, lado, cubo)
    for x in (2, 12):
        t.cor(OURO[0], t.caixa(x - 1, 3, 7, 6))
        t.cor(ESCURO, t.caixa(x, 4, 5, 4))
        t.cor(FOGO[3], t.caixa(x + (x < 9), 5, 4, 3), True)
        t.cor(FOGO[5], t.caixa(x + 1 + (x < 9), 5, 2, 2), True)


def boca_do_sino(t, lado, cubo):
    sino(t, "down", cubo)
    t.cor(ESCURO, t.beira() >= 3)


def tronco(t, lado, cubo):
    """Tora de carvalho: casca em pé, e os anéis nas pontas."""
    w, h, d = cubo["size"]
    eixo = max(range(3), key=lambda k: (w, h, d)[k])
    if lado in (("east", "west"), ("up", "down"), ("north", "south"))[eixo]:
        longe = np.maximum(abs(t.x - (t.w - 1) / 2), abs(t.y - (t.h - 1) / 2)).astype(int)
        t.tons(MADEIRA, 4 + (longe % 2))
        t.cor(MADEIRA[1], t.beira() == 0)
        return
    deitada = eixo == 0 or (eixo == 2 and lado in ("east", "west"))
    fio = t.ruido(6, 1.3) if deitada else t.ruido(1.3, 6)
    t.tons(MADEIRA, 1 + (fio > .3) + (fio > .55) + (fio > .82))
    t.cor(MADEIRA[0], (t.beira() == 0) | (fio < .1))


def pedra(t, lado, cubo):
    """Pedregulho: blocos arredondados com a junta funda."""
    a, b = t.ruido(3.4), t.ruido(3)
    t.tons(TIJOLO, 2 + (a > .3) + (a > .5) + (a > .72) + (lado == "up"))
    t.cor(TIJOLO[0], (abs(b - .5) < .045) | (t.beira() == 0))
    t.cor(TIJOLO[6], (t.y == 1) & (a > .4) & (t.beira() > 0))


def telhas(t, lado, cubo):
    x = t.x + (t.y // 4 % 2) * 3
    a = t.ruido(3)
    t.tons(TELHA, 2 + (a > .4) + (a > .7) - (t.y % 4 == 3) + (t.y % 4 == 0))
    t.cor(TELHA[0], (x % 6 == 0) | (t.y % 4 == 3) & (a < .3))


def cipo(t, lado, cubo):
    """Folhas penduradas, como as do Golem de Ferro."""
    a = t.ruido(1.8)
    t.tons(ALGA, (a > .26).astype(int) + (a > .4) + (a > .65) - (t.y == t.h - 1))


def cipos(x, topo, z, *tiras):
    """Tiras lado a lado, cada uma de um comprimento: (largura, comprimento)."""
    sai = []
    for w, longo in tiras:
        sai.append(c(cipo, [x, topo - longo, z], [w, longo, .25]))
        x += w
    return sai


ferro = chapa(.1, "linha", FERRO, tom=1)


def corpo(estado=None):
    dedo = [(9.75, 1.75), (11.75, 1.75), (13.75, 1.75)]
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 7, 0), [c(tronco, [-9.5, 7, -5], [19, 3, 4.75]), c(tronco, [-9.5, 7.1, .25], [19, 3, 4.75]), *dois(ferro, [6, 6.75, -5.4], [1.75, 3.6, 10.8])]),
        *[osso(f"leg_{n}", "root", (4.5 * s, 8, 0), [par(s, pedra, [1.75, 2.25, -3], [5.5, 6, 6]), par(s, pedra, [1.25, 0, -4.25], [6.5, 2.75, 8])]) for n, s in (("left", 1), ("right", -1))],
        osso("frame", "body", (0, 10, 0), [
            *dois(tronco, [6.75, 10, -1.75], [3, 19, 3.5]), c(tronco, [-12, 28.5, -2], [24, 3.5, 4]), *dois(tronco, [3.4, 24.6, -1], [6, 2, 2], [0, 0, 44]),                 # os postes, a viga e as mãos-francesas
            *[par(s, telhas, [-.5, 33.8, -5.5 - .05 * s], [14, 1.5, 11 + .1 * s], [0, 0, 24], [0, 35, 0]) for s in (1, -1)], c(tronco, [-1, 34.3, -6], [2, 2, 12]), c(tronco, [-1.25, 31, -1.25], [2.5, 4, 2.5]),
            *cipos(6.5, 23, -2.1, (1.25, 6), (1, 9), (1.25, 4.5)), *cipos(-10, 29, 1.85, (1, 5), (1.25, 10), (1.25, 7)), *cipos(-10.6, 30.5, -2.35, (1.5, 6), (1.5, 3.5), (1.5, 5), (1.5, 2.5))]),
        osso("head", "frame", (0, 28.5, 0), [
            c(ferro, [-1.5, 26.5, -1.5], [3, 2.5, 3]), c(sino, [-3.5, 23.5, -3.5], [7, 3.25, 7]), c(sino, [-4.75, 16.25, -4.75], [9.5, 7.5, 9.5], north=rosto),
            c(sino, [-6, 13.25, -6], [12, 3.25, 12], down=boca_do_sino), c(sino, [-1, 15.25, -6.5], [2, 5, 2])], sound=(0, 14, 0)),
        osso("clapper", "head", (0, 17, 0), [c(ferro, [-.75, 11.5, -.75], [1.5, 5.5, 1.5]), c(ferro, [-1.5, 10.25, -1.5], [3, 2.5, 3])]),
        osso("arm_right", "frame", (-12.75, 27, 0), [par(-1, liso(FERRO, 1), [9.5, 25.5, -1.25], [2, 2.5, 2.5]), par(-1, tronco, [10.75, 15.5, -2.25], [4.5, 13.5, 4.5]), par(-1, ferro, [10.4, 16, -2.6], [5.2, 1.75, 5.2])]),
        osso("hammer", "arm_right", (-13, 16, 0), [par(-1, tronco, [11.75, 8.5, -1.25], [2.5, 7.5, 2.5]), par(-1, pedra, [9.75, 5.5, -5.5], [6.5, 6, 11]), *[par(-1, ferro, [9.4, 5.15, z], [7.2, 6.7, 1.75]) for z in (-4.5, 2.75)]], (-8, 0, 0)),
        osso("arm_left", "frame", (12.75, 27, 0), [par(1, liso(FERRO, 1), [9.5, 25.5, -1.25], [2, 2.5, 2.5]), par(1, tronco, [10.75, 15.5, -2.25], [4.5, 13.5, 4.5]), par(1, ferro, [10.4, 16, -2.6], [5.2, 1.75, 5.2]), *[par(1, cipo, [15.3, 25 - a, z], [.25, a, w]) for z, w, a in ((-2, 1.5, 5), (-.5, 1.25, 8), (.75, 1.25, 6))]]),
        osso("hand_left", "arm_left", (13, 16, 0), [par(1, pedra, [10.25, 11, -2.75], [5.5, 5, 5.5]), *[par(1, pedra, [x, 8.25, -2.6], [w, 3, 2.25]) for x, w in dedo], par(1, pedra, [9.4, 9, .5], [1.75, 3.5, 2])], (-8, 0, 0))]


TOCAR, ALERTA, SAUDAR = 3.0, 2.4, 2.2
O = (0, 0, 0)


def movimentos():
    parado = {
        "body": {"rotation": [0, 0, onda(.8, 60)]}, "frame": {"rotation": [onda(.6, 80, 30), 0, 0]},
        "head": {"rotation": [f"{onda(2.4, 95)} + q.target_x_rotation * 0.25", "math.clamp(q.target_y_rotation, -40, 40) * 0.6", onda(2, 60, 40)]}, "clapper": {"rotation": [onda(-6, 95, -40), 0, onda(-5, 60, 0)]},
        "arm_right": {"rotation": [onda(2, 80), 0, 0]}, "arm_left": {"rotation": [onda(-2, 80), 0, 0]}}
    andar = {                                                # gingando, com o sino balançando atrasado
        "body": {"rotation": [2, 0, passo(5, 0, 36)], "position": [0, f"math.abs({passo(1, 0, 36)}) * 0.9", 0]},
        "leg_left": {"rotation": [passo(26, 0, 36), 0, 0]}, "leg_right": {"rotation": [passo(-26, 0, 36), 0, 0]},
        "arm_left": {"rotation": [passo(-18, 0, 36), 0, 0]}, "arm_right": {"rotation": [passo(14, 0, 36), 0, 0]},
        "head": {"rotation": [passo(5, 50, 72), 0, passo(-11, -50, 36)]}, "clapper": {"rotation": [0, 0, passo(16, -100, 36)]}}
    # o martelo passa na frente do poste e bate na beira da frente do sino, que vai para trás e volta
    batida = (.55, 1.15, 1.75)

    def marca(antes, bate): return [x for t in batida for x in ((t - .28, antes), (t, bate))]
    pendula = [(0, 0), (.5, 0)] + [x for t in batida for x in ((t + .1, 22), (t + .3, -5))] + [(2.35, -12), (2.65, 6), (TOCAR, 0)]
    tocar = {
        "arm_right": {"rotation": chaves((0, O), *marca((-98, 0, -30), (-50, 0, -39)), (2.2, (-24, 0, 4)), (TOCAR, O))},
        "hammer": {"rotation": chaves((0, O), *marca((-6, 0, 0), (38, 0, 0)), (2.2, (8, 0, 0)), (TOCAR, O))},
        "head": {"rotation": chaves(*((t, (v, 0, 0)) for t, v in pendula))}, "clapper": {"rotation": chaves(*((t, (-1.5 * v, 0, 0)) for t, v in pendula))},
        "body": {"rotation": chaves((0, O), *marca((-3, 6, 0), (3, -4, 0)), (TOCAR, O))}, "arm_left": {"rotation": chaves((0, O), (.5, (-20, 0, -18)), (2, (-20, 0, -18)), (TOCAR, O))}}
    alerta = {                                               # viu perigo: levanta os braços e sacode o sino inteiro
        "arm_right": {"rotation": chaves((0, O), (.35, (-160, 0, 12)), (1.9, (-155, 0, 12)), (ALERTA, O))}, "arm_left": {"rotation": chaves((0, O), (.35, (-160, 0, -12)), (1.9, (-155, 0, -12)), (ALERTA, O))},
        "head": {"rotation": chaves((0, O), *((.3 + .15 * k, (0, 0, 20 if k % 2 else -20)) for k in range(11)), (ALERTA, O))}, "clapper": {"rotation": chaves((0, O), *((.35 + .15 * k, (0, 0, -30 if k % 2 else 30)) for k in range(11)), (ALERTA, O))},
        "body": {"position": chaves((0, O), (.2, (0, -1, 0)), (.4, (0, 1.4, 0)), (.6, O), (ALERTA, O))}}
    saudar = {                                               # dia calmo: acena para quem passa
        "arm_left": {"rotation": chaves((0, O), (.4, (0, 0, -138)), (.75, (0, 0, -160)), (1.1, (0, 0, -132)), (1.45, (0, 0, -160)), (1.75, (0, 0, -138)), (SAUDAR, O))}, "head": {"rotation": chaves((0, O), (.5, (0, 0, 9)), (1.7, (0, 0, 9)), (SAUDAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "tocar": gesto(TOCAR, tocar), "alerta": gesto(ALERTA, alerta), "saudar": gesto(SAUDAR, saudar)}


MOB = Mob(
    nome="golem_de_sino", titulo={"pt_BR": "Golem de Sino", "en_US": "Bell Golem"}, corpo=corpo, movimentos=movimentos,
    faz="Vigia da vila: toca o sino quando vem monstro, marca os hostis e deixa os outros golens mais fortes.",
    acoes={"tocar": (TOCAR, "minecraft:bell"), "alerta": (ALERTA, "minecraft:bone"), "saudar": (SAUDAR, "minecraft:poppy")},
    melhor={"tocar": .38, "alerta": .4, "saudar": .34}, ovo=("#D69828", "#6E5640"), caixa=(1.5, 2.3), limites=(3.6, 3.6, 1.2), vida=80)
