"""Golenzinho de Feno: um fardo de feno que ganhou vida para cuidar da roça.

O corpo é um fardo com as duas cintas vermelhas, e a cabeça é outro, menor e fofo, de olhos de botão, nariz de cenoura e chapéu de palha. As mãos e os pés são
tufos amarrados com barbante. Leva a enxada na mão e um cesto de vime nas costas: a colheita fica no fundo dele, e no estado `cesto_cheio` ela sobe e aparece. As sementes, a gota
de água e o pé de trigo que ele colhe descansam escondidos dentro do fardo."""
from functools import lru_cache

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .marionetista import _na_hora
from .pose import Transf, espelha, osso as lugar
from .tinta import FERRO, MADEIRA, liso, onde

FENO = [(104, 74, 14), (146, 108, 20), (182, 140, 30), (210, 170, 44), (230, 194, 70), (246, 218, 112)]
CINTA = [(96, 22, 18), (142, 36, 28), (182, 56, 42), (212, 86, 66)]
PALHA = [(120, 88, 40), (160, 122, 62), (194, 156, 88), (220, 186, 116), (238, 212, 148)]
VIME = [(66, 42, 24), (98, 66, 38), (132, 92, 54), (164, 120, 74), (192, 150, 98)]
BARBANTE = [(116, 92, 62), (158, 130, 92), (196, 170, 128)]
CENOURA = [(168, 82, 18), (222, 118, 30), (246, 152, 58)]
FOLHA = [(36, 84, 28), (58, 122, 40), (92, 162, 58)]
BETERRABA = [(104, 20, 32), (150, 34, 44), (188, 62, 68)]
LENCO = [(26, 58, 104), (40, 88, 148), (64, 122, 186), (226, 232, 238)]
BOTAO, TERRA = [(24, 18, 22), (50, 38, 42), (240, 238, 232)], [(74, 52, 36), (98, 70, 48), (122, 90, 62)]
LADOS = (("left", 1), ("right", -1))


# ---------- a pintura ----------

def fios(t, deitado=True, tom=2):
    """Os fios de palha, em pé ou deitados, com um fio claro solto aqui e ali."""
    a, b = (t.ruido(5, .9), t.ruido(3, 1.1)) if deitado else (t.ruido(.9, 5), t.ruido(1.1, 3))
    t.tons(FENO, tom + (a > .4) + (a > .68) - (b < .24))
    t.tons(FENO, 5, (b > .83) & (a > .45))


def fardo(cintas=(), largo=.75):
    """Um fardo: os fios deitados em volta, a rodela cortada nas duas pontas, e as cintas vermelhas nos lugares `cintas` do x."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        if lado in ("east", "west"):                         # a ponta: as hastes cortadas, em voltas
            (_, y0, z0), (_, h, d) = cubo["origin"], cubo["size"]
            volta = np.maximum(abs(y - y0 - h / 2) / h, abs(z - z0 - d / 2) / d) * 9
            t.tons(FENO, 2 + (volta % 2 < 1) + (t.grao() > .7))
            t.cor(FENO[1], t.grao() > .9)
        else:
            fios(t, True, 2 + (lado == "up") - (lado == "down"))
        t.cor(FENO[0], t.beira() == 0)
        for meio in cintas:
            if lado not in ("east", "west"):
                aqui = abs(x - meio) < largo
                t.tons(CINTA, 2 + (t.ruido(3) > .6) + (lado == "up") - (lado == "down"), aqui)
                t.cor(CINTA[0], aqui & (abs(x - meio) > largo - .5) & (x > meio))
    return pinta


def rosto(t, lado, cubo):
    """Os olhos de botão com o brilho, as bochechas coradas e o sorriso costurado."""
    fardo()(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    for s in (1, -1):
        d = np.hypot(x - 2.75 * s, y - 16.6)
        t.cor(BOTAO[0], d < 1.35)
        t.cor(BOTAO[1], (d < .9) & (y < 16.6))
        t.cor(BOTAO[2], (abs(x - 2.75 * s - .5) < .5) & (abs(y - 17) < .5))
        t.cor((226, 128, 74), (abs(x - 4.1 * s) < .8) & (abs(y - 14.6) < .5))
    boca = abs(y - (13.4 + .09 * x * x)) < .3
    t.cor(BOTAO[0], boca & (abs(x) < 2.8))
    t.cor(BOTAO[0], (abs(abs(x) - 1.25) < .3) & (abs(y - 13.6) < .8))


def tufo(t, lado, cubo):
    """A palha solta: fios em pé, com a ponta desigual, e o barbante que amarra ela em cima."""
    fios(t, False, 3)
    if lado not in ("up", "down"):
        t.cor(FENO[1], (t.y > t.h - 2) & (t.x % 2 == 0))
        t.tons(BARBANTE, 1 + (t.x % 2), t.y == 0)


def braco(t, lado, cubo):
    """Palha trançada."""
    t.tons(FENO, 2 + ((t.x + t.y) % 4 < 2) + (lado == "up"))
    t.cor(FENO[1], ((t.x + t.y) % 4 == 3) | ((t.x - t.y) % 6 == 0))


def aba(t, lado, cubo):
    """A aba do chapéu, trançada em quadradinhos, com a beira gasta."""
    x, _, z = onde(t, lado, cubo)
    xadrez = (np.floor(x).astype(int) + np.floor(z).astype(int)) % 2
    t.tons(PALHA, 2 + xadrez + (lado == "up") * (np.maximum(abs(x), abs(z)) < 7) - (lado == "down") * 2)
    if lado in ("up", "down"):
        t.cor(PALHA[0], (t.beira() == 0) & (t.ruido(1.5) > .4))


def copa(t, lado, cubo):
    """A copa, com a fita vermelha embaixo."""
    t.tons(PALHA, 2 + ((t.x // 2 + t.y // 2) % 2) + (lado == "up"))
    if lado not in ("up", "down"):
        t.tons(CINTA, 2 - (t.y == t.h - 1) + (t.y == t.h - 4), t.y >= t.h - 4)
    elif lado == "up":
        t.cor(PALHA[1], t.beira() == 0)


def lenco(t, lado, cubo):
    """O lenço azul do pescoço, de bolinhas."""
    t.tons(LENCO, 1 + (t.ruido(4) > .5) + (lado == "up") - (lado == "down"))
    t.cor(LENCO[3], (t.x % 4 == 1) & (t.y % 4 == 1))
    t.cor(LENCO[0], (t.beira() == 0) & (lado != "up"))


def cesto(t, lado, cubo):
    """Vime trançado, com a borda grossa. Por dentro é escuro, com a terra no fundo."""
    trama = ((t.x // 2) + t.y) % 2
    t.tons(VIME, 1 + trama * 2 + (t.ruido(4) > .6))
    if lado == "up":
        t.cor((38, 26, 18), t.beira() >= 2)
        t.tons(TERRA, 0 + (t.grao() > .6), t.beira() >= 3)
    elif lado != "down":
        t.tons(VIME, 3 + (t.x % 3 == 0), t.y < 2)
        t.cor(VIME[0], t.y == 2)
        t.cor(VIME[0], t.beira() == 0)


def alca(t, lado, cubo): t.tons(VIME, 1 + (t.y % 3 == 0))


def espiga(t, lado, cubo):
    """A espiga madura: os grãos em duas fileiras."""
    t.tons(FENO, 3 + ((t.x + t.y) % 2) * 2)
    t.cor(FENO[1], (t.y % 3 == 2) & ((t.x + t.y) % 2 == 0))


def beterraba(t, lado, cubo):
    t.tons(BETERRABA, 1 + (t.ruido(3) > .55) + (lado == "up") - (lado == "down"))


def lamina(t, lado, cubo):
    t.tons(FERRO, 4 + (t.y < 1) - (t.beira() == 0) * 2 + (t.ruido(3) > .6))


cenoura, folha, cabo = liso(CENOURA, 1), liso(FOLHA, 1), liso(MADEIRA, 4, .6, 3)
haste, semente, agua = liso(FENO, 2), liso([(120, 150, 50), (162, 190, 74), (200, 220, 112)], 1), liso([(46, 104, 190), (82, 150, 226), (150, 204, 250)], 1)


# ---------- o corpo ----------

def _pe_de_trigo(x, y, z):
    """Um pé de trigo: a haste, a espiga e uma folha."""
    return [detalhe(c(haste, [x - .3, y, z - .3], [.6, 4, .6])), detalhe(c(espiga, [x - .8, y + 3.4, z - .8], [1.6, 3, 1.6])), detalhe(c(folha, [x, y + 1.2, z - .25], [1.8, .5, .5], [0, 0, 32]))]


def corpo(estado="normal"):
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 4, 0), [
            c(fardo((-2.75, 2.75)), [-5, 3.5, -3.75], [10, 7.5, 7.5]), c(lenco, [-3.9, 10.6, -4.1], [7.8, 1.4, 7.7]), detalhe(c(lenco, [-1.4, 8.6, -4.5], [2.8, 2.8, .8], [0, 0, 45])),
            # as alças do cesto
            *[detalhe(par(s, alca, [3.4, 4.4, -4.05], [.8, 6.4, .5])) for s in (1, -1)]]),
        osso("head", "body", (0, 11.8, 0), [
            c(fardo(), [-5, 11.8, -4.75], [10, 7.5, 9], north=rosto), silhueta(c(cenoura, [-.8, 14.3, -6.75], [1.6, 1.6, 2.25])), silhueta(c(cenoura, [-.45, 14.55, -8.25], [.9, .9, 1.75])),
            *[detalhe(par(s, tufo, [4.4, 13, -2], [2, 2.6, 3], [0, 0, -38])) for s in (1, -1)]], (0, 0, 0)),
        osso("hat", "head", (0, 19.6, 0), [
            c(aba, [-7.75, 19.6, -7.5], [15.5, .9, 15]), c(copa, [-4, 20.4, -3.75], [8, 3.7, 7.5]), silhueta(c(haste, [3.6, 21, -4.3], [.5, 4, .5], [0, 0, 24])), silhueta(c(espiga, [4.3, 23.7, -4.75], [1.4, 2.8, 1.4], [0, 0, 24]))], (4, 0, -5)),
        osso("arm_left", "body", (5.2, 10, 0), [c(braco, [4.9, 5.4, -1.25], [2.4, 5, 2.5]), c(tufo, [4.4, 3, -1.75], [3.4, 2.8, 3.5])], (0, 0, -8)),
        osso("arm_right", "body", (-5.2, 10, 0), [c(braco, [-7.3, 5.4, -1.25], [2.4, 5, 2.5]), c(tufo, [-7.8, 3, -1.75], [3.4, 2.8, 3.5])], (-24, 0, 8)),
        # a enxada fica a prumo com o braço no lugar; o pivô é o meio da mão
        osso("hoe", "arm_right", (-6.1, 4.4, 0), [silhueta(c(cabo, [-6.6, -.6, -.5], [1, 15.4, 1])), silhueta(c(lamina, [-6.8, 13.2, -4.4], [1.4, 1.5, 4.6])), silhueta(c(lamina, [-7.3, 11.2, -5.1], [2.4, 3.4, .8]))], (24, 0, 0)),
        osso("basket", "body", (0, 9, 3.75), [c(cesto, [-4, 3.6, 3.75], [8, 7, 5.25])]),
        osso("crops", "basket", (0, 5, 6.4), [
            silhueta(c(beterraba, [-3.4, 4.4, 4.5], [2.8, 2.8, 2.8], [0, 18, 0])), detalhe(c(folha, [-2.6, 6.8, 5.2], [.8, 2.2, .8], [0, 0, -14])), silhueta(c(cenoura, [.5, 4.2, 4.6], [1.6, 3.4, 1.6], [12, 0, -14])), silhueta(c(folha, [.9, 7.2, 4.6], [1.6, 2, 1.6], [12, 0, -14])),
            silhueta(c(espiga, [1.2, 6.6, 6.8], [1.7, 3.2, 1.6], [0, 0, -16])), silhueta(c(espiga, [-1.2, 7.2, 7], [1.6, 3.2, 1.6], [0, 0, 8])), detalhe(c(haste, [1.6, 4.4, 7.2], [.7, 3, .7])), detalhe(c(haste, [-.7, 4.4, 7.4], [.7, 3.2, .7]))]),
        # o que ele tira do fardo na hora
        *[osso(f"seed_{k}", "body", (x, 7, z), [detalhe(c(semente, [x - .5, 6.5, z - .5], [1, 1, 1]))]) for k, (x, z) in enumerate(((1.6, -1.2), (0, .6), (-1.6, -.4), (.4, -2)))],
        *[osso(f"drop_{k}", "body", (x, 8, z), [detalhe(c(agua, [x - .4, 7.2, z - .4], [.8, 1.6, .8]))]) for k, (x, z) in enumerate(((2.2, 1.4), (.8, 1.8), (-.8, 1.4), (-2.2, 1.8)))],
        osso("wheat", "body", (0, 4.4, 0), [*_pe_de_trigo(-1.1, 4, 0), *_pe_de_trigo(1.3, 3.7, .5)]),
        *[osso(f"leg_{n}", "root", (2.4 * s, 4, 0), [par(s, braco, [1.3, 1.8, -1.2], [2.3, 2.4, 2.4]), par(s, tufo, [.7, 0, -2.1], [3.5, 2.4, 4])]) for n, s in LADOS]]


# ---------- como se mexe ----------

ARAR, SEMEAR, REGAR, COLHER, ENTREGAR = 2.4, 2.4, 2.6, 2.6, 2.6
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
PASSO = 100
CHEIO = 6                                                    # quanto a colheita sobe no cesto cheio
OSSOS = {b["name"]: b for b in corpo()}


def _no_chao(nome, pais, *passos):
    """As chaves de lugar de um osso que está solto no mundo: cada passo é (tempo, ponto do mundo em que o pivô dele fica), com os `pais` se mexendo por baixo."""
    sai = []
    for t, ponto in passos:
        pai = Transf()
        for n in ("body", "basket"):
            if n in pais:
                m = {canal: _na_hora([(float(h), v["post"]) for h, v in passos_.items()], t, False) for canal, passos_ in pais[n].items()}
                pai = pai @ lugar(espelha(OSSOS[n]["pivot"]), m.get("rotation", O), m.get("position", O))
        volta = Transf(tuple(zip(*pai.r)))                   # a inversa de um giro é a transposta
        aqui = volta(tuple(a - b for a, b in zip(espelha(ponto), pai.t)))
        sai.append((t, tuple(round(v, 2) + 0 for v in espelha(tuple(a - b for a, b in zip(aqui, espelha(OSSOS[nome]["pivot"])))))))
    return sai


@lru_cache(maxsize=None)                                     # a prévia e os testes pedem os movimentos a cada pose: faz as contas uma vez só
def movimentos():
    parado = {                                               # pula de leve no lugar, olha em volta e a espiga do chapéu balança
        "body": {"position": [0, "math.abs(math.sin(q.anim_time * 100)) * 0.35", 0], "rotation": [0, 0, onda(1.5, 100)]},
        "head": {"rotation": [OLHAR[0], OLHAR[1], f"{onda(3, 50, 30)} + (math.mod(q.anim_time, 5.3) > 4.7 ? 10 : 0)"]}, "hat": {"rotation": [onda(1, 100, 40), 0, 0]},
        "arm_left": {"rotation": [onda(4, 100, 60), 0, onda(-3, 100, 0, -3)]}, "arm_right": {"rotation": [onda(1.5, 50), 0, 0]}, "hoe": {"rotation": [onda(-1.5, 50), 0, 0]}, "basket": {"rotation": [onda(1.2, 100, 90), 0, 0]}}
    andar = {                                                # passinhos de trabalhador apressado, com o cesto batendo nas costas
        "body": {"position": [0, f"math.abs({passo(.7, 0, PASSO)})", 0], "rotation": [6, passo(6, 0, PASSO), passo(4, 0, PASSO)]}, "head": {"rotation": [-4, passo(-4, 0, PASSO), passo(-3, 0, PASSO)]}, "hat": {"position": [0, f"math.abs({passo(.4, 40, PASSO)})", 0]},
        **{f"leg_{n}": {"rotation": [passo(34 * s, 0, PASSO), 0, 0], "position": [0, f"math.max(0, {passo(1.1 * s, -90, PASSO)})", 0]} for n, s in LADOS},
        "arm_left": {"rotation": [passo(-34, 0, PASSO), 0, 0]}, "arm_right": {"rotation": [passo(10, 0, PASSO), 0, 0]}, "hoe": {"rotation": [f"{passo(-10, 0, PASSO)} + 8", 0, 0]},
        "basket": {"rotation": [f"math.max(0, {passo(7, 60, PASSO * 2)})", 0, 0]}, "crops": {"position": [0, f"math.abs({passo(.4, 80, PASSO)})", 0]}}
    parado_cheio = {**parado, "crops": {"position": [0, CHEIO, 0]}}

    def cavada(t):
        """Uma enxadada: levanta em `t`, bate em t + .28 e puxa a terra."""
        return t, t + .28, t + .46
    vezes = [cavada(t) for t in (.3, .9, 1.5)]
    arar = {                                                 # três enxadadas, e limpa a testa no fim
        "body": {"rotation": chaves((0, O), *[p for a, b, d in vezes for p in ((a, (-10, 0, 0)), (b, (26, 0, 0)), (d, (18, 0, 0)))], (2.05, (0, 0, 0)), (ARAR, O)), "position": chaves((0, O), *[p for a, b, d in vezes for p in ((a, (0, .4, .4)), (b, (0, -.2, -1)), (d, (0, 0, .2)))], (2.05, O), (ARAR, O))},
        "arm_right": {"rotation": chaves((0, O), *[p for a, b, d in vezes for p in ((a, (-128, 0, 0)), (b, (-34, -10, 0)), (d, (-14, -10, 0)))], (2.05, O), (ARAR, O))}, "hoe": {"rotation": chaves((0, O), *[p for a, b, d in vezes for p in ((a, (10, 0, 0)), (b, (74, 0, 0)), (d, (66, 0, 0)))], (2.05, O), (ARAR, O))},
        "arm_left": {"rotation": chaves((0, O), *[p for a, b, d in vezes for p in ((a, (-110, 0, 0)), (b, (-52, 14, 0)), (d, (-30, 14, 0)))], (2, (-128, 26, 0)), (2.12, (-128, 6, 0)), (2.22, (-128, 26, 0)), (ARAR, O))},
        "head": {"rotation": chaves((0, O), *[p for a, b, _ in vezes for p in ((a, (4, 0, 0)), (b, (-10, 0, 0)))], (2.05, (-8, 0, -8)), (ARAR, O))}, "hat": {"rotation": chaves((0, O), *[p for a, b, d in vezes for p in ((a, O), (b, (3, 0, 0)), (d, (-2, 0, 0)))], (2.05, O), (ARAR, O))}}

    joga = (.5, 1.0, 1.5)
    vira = {"rotation": chaves((0, O), *[(t - .2, (4, 18 - 18 * k, 0)) for k, t in enumerate(joga)], (2, (4, -12, 0)), (SEMEAR, O)), "position": chaves((0, O), *[p for t in joga for p in ((t - .2, O), (t, (0, .7, 0)), (t + .15, O))], (SEMEAR, O))}

    def semente_(k):
        """Sai da mão num arco e cai espalhada na frente dele. Cada semente sai numa das três jogadas; a quarta vai junto com a do meio."""
        t, x, z = (.5, 1.0, 1.5, 1.0)[k], (7, 0, -7, 4)[k], (-13, -16, -13, -19)[k]
        arco = [(t + .4 * i / 6, (4 + (x - 4) * i / 6, 10 + 9 * (i / 6) - 18.4 * (i / 6) ** 2, -6 + (z + 6) * i / 6)) for i in range(7)]
        return {"position": retas((0, O), (t - .01, O), *_no_chao(f"seed_{k}", {"body": vira}, *arco, *[(h, arco[-1][1]) for h in (1.3, 1.6, 1.8, 2.05) if h > t + .4]), (2.06, O), (SEMEAR, O)), "scale": retas((0, UM), (1.95, UM), (2.05, SOME), (2.06, UM), (SEMEAR, UM))}
    semear = {                                               # anda no lugar espalhando semente com a mão livre, de um lado para o outro
        "body": vira,
        "arm_left": {"rotation": chaves((0, O), *[p for t in joga for p in ((t - .22, (-10, 60, -10)), (t, (-84, 20, 0)), (t + .14, (-70, -34, 0)))], (2.05, (-20, 0, 0)), (SEMEAR, O))}, "head": {"rotation": chaves((0, O), (.4, (12, 8, 0)), (1, (14, 0, 0)), (1.6, (12, -8, 0)), (SEMEAR, O))},
        **{f"seed_{k}": semente_(k) for k in range(4)}}

    despeja = {"rotation": chaves((0, O), (.45, (-6, 0, 0)), (.8, (9, 9, 0)), (1.2, (9, 9, 0)), (1.5, (9, -9, 0)), (2, (9, -9, 0)), (2.3, (-2, 0, 0)), (REGAR, O))}

    def gota(k):
        """Cai da aba do chapéu na frente dele, três vezes."""
        x, z = (6, 2.2, -2.2, -6)[k], (-10, -12, -11, -10)[k]
        passos, some = [(0, O)], [(0, UM)]
        for i in (0, 1, 2):
            t, lado = .78 + .42 * i + .07 * k, (3, 0, -3)[i]
            queda = [(t, (x * .8 + lado, 20, z + 1)), (t + .12, (x * .9 + lado, 16, z)), (t + .27, (x + lado, 1.2, z - 1)), (t + .33, (x + lado, 1, z - 1))]
            passos += [(t - .01, O), *_no_chao(f"drop_{k}", {"body": despeja}, *queda), (t + .34, O)]
            some += [(t + .26, UM), (t + .33, (1.7, .2, 1.7)), (t + .34, UM)]
        return {"position": retas(*passos, (REGAR, O)), "scale": retas(*some, (REGAR, UM))}
    regar = {                                                # tira o chapéu cheio de água da chuva e vira ele na plantação, de um lado para o outro
        "body": despeja, "head": {"rotation": chaves((0, O), (.45, (-6, 0, 0)), (.8, (4, 0, 0)), (2, (4, 0, 0)), (2.3, (-4, 0, 0)), (REGAR, O))},
        "hat": {"rotation": chaves((0, O), (.45, (-8, 0, 0)), (.8, (26, 0, 8)), (1, (22, 0, -8)), (1.25, (26, 0, 8)), (1.5, (26, 0, -8)), (1.75, (22, 0, 8)), (2, (24, 0, 0)), (2.3, (-4, 0, 0)), (REGAR, O)), "position": chaves((0, O), (.45, (0, 1.5, 0)), (.8, (0, 3, -2)), (2, (0, 3, -2)), (2.3, (0, .6, 0)), (REGAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.45, (-150, 0, -20)), (.8, (-146, 0, -16)), (2, (-146, 0, -16)), (2.35, (-20, 0, 0)), (REGAR, O))}, **{f"drop_{k}": gota(k) for k in range(4)}}
    puxa = {"rotation": chaves((0, O), (.4, (24, 0, 0)), (.62, (27, 0, 0)), (.82, (-12, 0, 0)), (1.3, (-6, 0, 0)), (1.7, (-10, 14, 0)), (2.1, O), (COLHER, O)), "position": chaves((0, O), (.4, (0, 0, -.6)), (.62, (0, 0, -.6)), (.82, (0, 1.4, .4)), (1, O), (1.9, O), (2.05, (0, .9, 0)), (2.2, O), (COLHER, O))}
    colher = {                                               # se abaixa, arranca o trigo com um puxão, mostra contente e joga por cima do ombro no cesto
        "body": puxa,
        "arm_left": {"rotation": chaves((0, O), (.4, (-52, 12, 0)), (.62, (-56, 12, 0)), (.85, (-124, 10, 0)), (1.35, (-128, 10, 0)), (1.62, (-196, 0, -14)), (1.8, (-190, 0, -14)), (2.2, O), (COLHER, O))}, "head": {"rotation": chaves((0, O), (.4, (10, 0, 0)), (.85, (-14, -12, 8)), (1.35, (-14, -12, -6)), (1.7, (0, -26, 0)), (2.1, O), (COLHER, O))},
        "wheat": {"position": retas((0, O), (.14, O), *_no_chao("wheat", {"body": puxa}, *[(t, (6, .4, -12)) for t in (.15, .25, .4, .52, .62)], (.72, (7, 8, -12)), (.82, (7.5, 14, -11)), (.95, (7.5, 16, -10.5)), (1.35, (7.5, 16, -10.5)), (1.55, (6, 25, -2)), (1.72, (3, 24, 6)), (1.92, (0, 10, 7))), (1.93, O), (COLHER, O)), "rotation": retas((0, O), (.15, O), (.4, (-24, 0, 0)), (.62, (-27, 0, 0)), (.8, (4, 0, 0)), (1.35, O), (1.55, (60, 0, 0)), (1.72, (110, 0, 0)), (1.92, (170, 0, 0)), (1.93, O), (COLHER, O)),
                  "scale": retas((0, UM), (.14, UM), (.15, SOME), (.4, UM), (1.7, UM), (1.92, (.5, .5, .5)), (1.93, UM), (COLHER, UM))},
        "crops": {"position": retas((0, (0, -CHEIO, 0)), (1.9, (0, -CHEIO, 0)), (2.05, (0, 1, 0)), (2.2, O), (COLHER, O))}, "basket": {"rotation": chaves((0, O), (1.88, O), (2, (-7, 0, 0)), (2.2, (3, 0, 0)), (2.4, O), (COLHER, O))}, "hat": {"rotation": chaves((0, O), (.62, (6, 0, 0)), (.85, (-9, 0, 0)), (1.1, O), (COLHER, O))}}
    curva = {"rotation": chaves((0, O), (.35, (-10, 0, 0)), (.75, (36, 0, 0)), (1.3, (34, 0, 0)), (1.7, (-6, 0, 0)), (2, O), (ENTREGAR, O)), "position": chaves((0, O), (.35, (0, .6, 0)), (.75, O), (1.7, O), (1.85, (0, 1.6, 0)), (2, O), (2.15, (0, 1.2, 0)), (2.3, O), (ENTREGAR, O))}
    sacode = {"rotation": chaves((0, O), (.35, (6, 0, 0)), (.75, (-14, 0, 0)), (1.3, (-8, 0, 0)), (1.7, O), (ENTREGAR, O))}
    PILHA = (0, .9, -20)
    vai = _no_chao("crops", {"body": curva, "basket": sacode}, (.72, (0, 21, 6)), (.84, (0, 31, 0)), (.96, (0, 31, -9)), (1.1, (0, 20, -17)), (1.25, PILHA), *[(t, PILHA) for t in (1.4, 1.55, 1.7, 1.78, 1.85, 1.92, 2, 2.08, 2.15, 2.22, 2.3, 2.45)])
    entregar = {                                             # faz uma reverência de costas curvadas, e a colheita desce por cima da cabeça até o chão, na sua frente
        "body": curva,
        "head": {"rotation": chaves((0, O), (.75, (-6, 0, 0)), (1.3, (-24, 0, 0)), (1.8, (-8, 0, 8)), (2.2, (-8, 0, -8)), (ENTREGAR, O))}, "arm_left": {"rotation": chaves((0, O), (.75, (-50, 0, -30)), (1.3, (-56, 0, -34)), (1.75, (-150, 0, -20)), (2.2, (-150, 0, -20)), (ENTREGAR, O))},
        "basket": sacode,
        "crops": {"position": retas((0, (0, CHEIO, 0)), (.6, (0, CHEIO, 0)), *vai, (2.46, O), (ENTREGAR, O)), "rotation": retas((0, O), (.6, O), (1.25, (-26, 0, 0)), (1.7, (6, 0, 0)), (2.46, O), (ENTREGAR, O)), "scale": retas((0, UM), (2.2, UM), (2.45, SOME), (2.46, UM), (ENTREGAR, UM))}}
    return {"parado": sempre(parado), "parado_cheio": sempre(parado_cheio), "andar": sempre(andar), "arar": gesto(ARAR, arar), "semear": gesto(SEMEAR, semear), "regar": gesto(REGAR, regar), "colher": gesto(COLHER, colher), "entregar_colheita": gesto(ENTREGAR, entregar)}


MOB = Mob(
    nome="golenzinho_de_feno", titulo={"pt_BR": "Golenzinho de Feno", "en_US": "Little Hay Golem"}, corpo=corpo, movimentos=movimentos, estados=("normal", "cesto_cheio"), repouso={"cesto_cheio": "parado_cheio"}, passeio={"cesto_cheio": "andar"}, no_estado={"colher": "cesto_cheio"},
    faz="Um fardo de feno que cuida da fazenda: ara, semeia, rega e colhe. O que ele colhe vai no cesto das costas, e aparece lá dentro.",
    acoes={"arar": (ARAR, "minecraft:iron_hoe"), "semear": (SEMEAR, "minecraft:wheat_seeds"), "regar": (REGAR, "minecraft:water_bucket"), "colher": (COLHER, "minecraft:wheat"), "entregar_colheita": (ENTREGAR, "minecraft:chest")},
    melhor={"arar": .5, "semear": .5, "regar": .42, "colher": .4, "entregar_colheita": .6}, ovo=("#D2AA2C", "#B6382A"), caixa=(.8, 1.4), limites=(4.5, 3.4, 1.2), vida=20)
