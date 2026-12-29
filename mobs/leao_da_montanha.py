"""Leão da Montanha: o puma. Corpo comprido e baixo, cabeça pequena, sem juba, e um rabo do tamanho do corpo com a ponta escura.

Caça sozinho: espreita com as escápulas mais altas que a cabeça, dá o bote e cai com as garras de fora. A orelha esquerda tem um pedaço a menos e uma
cicatriz atravessa o focinho. As patas são calculadas (`_perna`): em cada quadro de uma ação se diz onde está o corpo e onde está cada pata, e as juntas saem da conta."""
import math

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, sempre, silhueta
from .tinta import campo, onde

# uma escala só para o bicho inteiro, do marrom da ponta do rabo ao creme da barriga
PELO = [(46, 31, 26), (84, 57, 41), (128, 86, 54), (166, 115, 70), (194, 141, 88), (214, 168, 114), (222, 198, 158), (242, 228, 200)]
ESPINHA, ACO, TRIGO, CREME = 2, 3, 4, 7
NARIZ = [(98, 54, 48), (150, 90, 80), (184, 122, 106)]
OLHO = [(20, 14, 12), (196, 128, 30), (255, 206, 74)]
LADOS = (("left", 1), ("right", -1))


def _fios(x, y, z):
    """Pelo curto, penteado ao comprido do corpo em toda peça: a pelagem do puma é quase lisa."""
    return campo(x * 1.3, y * 1.3, z * .5, 2)


def pelagem(t, lado, cubo):
    """Trigo liso, a espinha mais escura, e creme na barriga e por dentro das pernas."""
    x, y, z = onde(t, lado, cubo)
    r, fundo, meio = _fios(x, y, z), cubo["origin"][1], cubo["origin"][0] + cubo["size"][0] / 2
    tom = TRIGO - (r < .2)
    if lado == "up":
        risco = abs(x) - r - .5 * (z > -13)                      # mais estreito na cabeça que nas costas
        tom = np.where(risco < .8, ESPINHA, np.where(risco < 1.7, ACO, tom))
    elif abs(meio) > 1:
        if lado == ("east" if meio > 0 else "west"):
            tom = np.where(y < 11 + r, CREME - 2, tom)
    elif lado == "down":
        tom = CREME - 2
    elif fundo < 14:
        tom = np.where(y < fundo + 1.4 + 1.4 * r, CREME - 2, tom)
        tom = np.where(y < fundo + 1, CREME - 1, tom)
    t.tons(PELO, tom)


def peito(t, lado, cubo):
    """A frente do peito é mais escura que a cara, para a cabeça se soltar dele, com a garganta clara no meio."""
    pelagem(t, lado, cubo)
    if lado == "north":
        x, y, z = onde(t, lado, cubo)
        t.tons(PELO, ACO, y > cubo["origin"][1] + 2)
        t.tons(PELO, CREME - 2, (abs(x) < 1.6 + _fios(x, y, z)) & (y > cubo["origin"][1] + 1))


def musculo(t, lado, cubo):
    """O ombro e a coxa: em cima, a cor do tronco; só na metade de baixo a beira de trás escurece."""
    pelagem(t, lado, cubo)
    if lado == ("west" if cubo["origin"][0] > 0 else "east"):
        t.tons(PELO, ACO, ((t.x if lado == "east" else t.w - 1 - t.x) == 0) & (t.y >= t.h // 2))


def pata(t, lado, cubo):
    """Dedos separados por riscos escuros."""
    t.tons(PELO, TRIGO)
    if lado == "north":
        t.tons(PELO, TRIGO + 1 + (t.y > 0))
        t.tons(PELO, 1, (t.x % 3 == 1 + (t.w == 7)) & (t.y > 0) & (t.x > 0) & (t.x < t.w - 1))
    elif lado == "down":
        t.tons(PELO, 1)


def cara(t, lado, cubo):
    """Olhos âmbar puxados, com o lacrimal escuro, e as bochechas claras. As medidas contam do meio do rosto para fora."""
    pelagem(t, lado, cubo)
    if lado in ("east", "west"):                             # de lado se vê o canto do olho e a bochecha
        frente = t.x if lado == "west" else t.w - 1 - t.x
        t.tons(PELO, CREME - 2, (t.y > 4) & (frente < t.y - 2))
        t.tons(PELO, 0, (t.y == 1) & (frente < 3) | (t.y == 2) & (frente < 2) | (t.y == 3) & (frente == 0))
    if lado != "north":
        return
    m = abs(t.x - (t.w - 1) / 2)
    t.tons(PELO, TRIGO + (m < 2) + (t.y > 4) + (t.y > 6))
    t.tons(PELO, CREME - 1, (t.y == 4) & (m > 3) & (m < 6) | (t.y > 7) | (t.y > 5) & (m < 6))
    t.tons(PELO, 0, (t.y == 1) & (m > 2) | (t.y == 2) & ((m == 3) | (m == 6)) | (t.y == 3) & (m == 2) | (t.y == 4) & (m > 1) & (m < 4))
    t.cor(OLHO[0], (m == 4) & (t.y > 1) & (t.y < 4))
    t.cor(OLHO[1], (m == 5) & (t.y == 3))
    t.cor(OLHO[2], (m == 5) & (t.y == 2) | (m == 3) & (t.y == 3), True)


def testa(t, lado, cubo):
    pelagem(t, lado, cubo)
    if lado != "up":
        t.tons(PELO, TRIGO + (lado == "north") * (t.y > 0))


def focinho(t, lado, cubo):
    """Branco, com o bigode escuro dos lados do nariz: é a marca do puma."""
    m = abs(t.x - (t.w - 1) / 2)
    if lado == "north":
        t.tons(PELO, CREME - (t.y == t.h - 1))
        t.tons(PELO, 1, (m == 0) & (t.y > 1) | (m == 5) & (t.y < 3) | (m == 4) & (t.y < 2))
        t.tons(NARIZ, 1, (m < 2) & (t.y < 2))                # de longe, a peça do nariz sai e fica esta
    elif lado == "up":
        t.tons(PELO, TRIGO + 1)
        t.tons(PELO, 1, (m >= 4) & (t.y > 2))
    elif lado == "down":
        t.cor(NARIZ[0], t.y >= 0)
    else:
        frente = t.x if lado == "west" else t.w - 1 - t.x
        t.tons(PELO, CREME - (t.y > 3))
        t.tons(PELO, 1, (frente + t.y < 4) & (t.y < 3))


def cana(t, lado, cubo): t.tons(PELO, TRIGO + (abs(t.x - (t.w - 1) / 2) < 1))


def cicatriz(t, lado, cubo): t.tons(PELO, np.where(t.x < t.w - 1, CREME, ESPINHA))


def queixo(t, lado, cubo):
    t.tons(PELO, CREME - (lado == "down"))
    if lado == "up":
        t.tons(NARIZ, 2 * ((t.beira() > 0) & (t.y < t.h - 2)))


def nariz(t, lado, cubo): t.tons(NARIZ, 1 + (t.y == 0))


def orelha(t, lado, cubo):
    """Escura por trás e clara por dentro."""
    t.tons(PELO, 0 if lado == "south" else ESPINHA)
    if lado == "north" and t.w > 3:
        t.tons(PELO, CREME - 1, (t.x > 0) & (t.x < t.w - 1) & ((t.y > 0) | (t.h < 5)))


def rabo(ponta):
    """`ponta`: que parte do gomo já é escura, contando do fim."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        r, s = _fios(x, y, z), (z - cubo["origin"][2]) / cubo["size"][2]
        t.tons(PELO, TRIGO - (r < .2) - (lado == "up"))
        t.tons(PELO, (r > .62).astype(int), s + .2 * r > 1.1 - ponta)
    return pinta


def garra(t, lado, cubo): t.tons(PELO, CREME - (lado == "down"))


def palpebra(t, lado, cubo): t.tons(PELO, ACO)


# ---------- as pernas: onde está a pata -> quanto dobra cada junta ----------

CORPO, PEITO, QUADRIL = (14, 0), (14, -1), (14, 4)           # os pivôs: (altura, z)
# de cada perna: o pivô de cima, os três ossos dela (a da frente só tem dois), onde a pata apoia, a altura da junta dela, e para que lado dobra
PERNAS = {"front": ((13.5, -8), (6.25, 6.5, 0), -8.25, 1.25, 1), "back": ((13.75, 8.5), (6.5, 6.25, 4.25), 10, 1, -1)}


def _gira(p, pivo, graus):
    y, z, s, k = p[0] - pivo[0], p[1] - pivo[1], math.sin(math.radians(graus)), math.cos(math.radians(graus))
    return pivo[0] + y * k + z * s, pivo[1] + z * k - y * s


def _perna(qual, sobe=0, vai=0, corpo=0, parte=0, z=0, y=0, ponta=0):
    """O giro de cada junta. O corpo subiu `sobe`, andou `vai` e girou `corpo`; o peito (ou o quadril) girou `parte`; a pata saiu do lugar (z, y) e girou `ponta`."""
    alto, (a, b, pe), apoio, junta, lado = PERNAS[qual]
    oy, oz = _gira(_gira(alto, PEITO if qual == "front" else QUADRIL, parte), CORPO, corpo)
    cai = oy + sobe - junta - y
    canela = (.7 * ponta if ponta > 30 else -12 - 1.6 * max(0, 13 - cai)) if pe else 0       # agachado, o calcanhar chega mais perto do chão; no ar, a canela acompanha o pé esticado
    dy, dz = cai - pe * math.cos(math.radians(canela)), apoio + z - oz - vai - pe * math.sin(math.radians(canela))
    d = min(max(math.hypot(dy, dz), 1.5), a + b - .02)
    rumo = math.degrees(math.atan2(dz, dy))
    cima = rumo + lado * math.degrees(math.acos((a * a + d * d - b * b) / (2 * a * d)))
    baixo = rumo - lado * math.degrees(math.acos((b * b + d * d - a * a) / (2 * b * d)))
    return [cima - corpo - parte, baixo - cima, *([canela - baixo] if pe else []), ponta - (canela if pe else baixo)]


JUNTAS = {"front": ("arm", "forearm", "paw"), "back": ("thigh", "shank", "hock", "foot")}
DE_PE = {q: _perna(q) for q in PERNAS}


def corpo(estado=None):
    (oy, oz), (a, b, _), *_ = PERNAS["front"]
    (hy, hz), (d, e, f), *_ = PERNAS["back"]
    frente = [(a_, 0, 0) for a_ in DE_PE["front"]]
    tras = [(a_, 0, 0) for a_ in DE_PE["back"]]
    cotovelo, pulso, joelho, jarrete, dedo = oy - a, oy - a - b, hy - d, hy - d - e, hy - d - e - f
    gomos = [(3.5, 7, -46), (3.25, 7, 14), (3, 7, 26), (3.25, 6, 28), (3.5, 5.5, 22)]
    cauda, z = [], 11.5
    for k, (g, longo, dobra) in enumerate(gomos):
        cauda.append(osso(f"tail_{k}", f"tail_{k - 1}" if k else "hips", (0, 15, z), [silhueta(c(rabo((-1, -1, -1, .5, 2)[k]), [-g / 2, 15 - g / 2, z - 1], [g, g, longo + 1.5]))], (dobra, 0, 0)))
        z += longo
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, *CORPO), [c(pelagem, [-4, 9.25, -3], [8, 6.75, 10])]),
        osso("chest", "body", (0, *PEITO), [c(peito, [-4.75, 7.25, -12], [9.5, 9.25, 11.5])]),
        osso("hips", "body", (0, *QUADRIL), [c(pelagem, [-4.7, 9, 4.5], [9.4, 8, 8])]),
        *[osso(f"blade_{n}", "chest", (3 * s, 14, -8), [par(s, pelagem, [1.2, 12.25, -11.5], [3, 3.5, 8], (-25, 0, 0))]) for n, s in LADOS],
        osso("neck", "chest", (0, 13.5, -10), [c(pelagem, [-3.25, 11, -16.5], [6.5, 6.5, 8], (-20, 0, 0))], (-14, 0, 0)),
        osso("head", "neck", (0, 16.5, -14.5), [
            c(cara, [-3.75, 14.25, -20.5], [7.5, 5, 6.5]), c(testa, [-2.75, 19.1, -19.75], [5.5, 1.25, 5])], (14, 0, 0)),
        osso("bridge", "head", (0, 18.1, -20), [c(cana, [-1.25, 16.6, -22.6], [2.5, 1.5, 3]), c(cicatriz, [-.45, 18, -22.7], [.9, .16, 3.2], (0, 38, 0))], (30, 0, 0)),
        osso("lids", "head", (0, 17, -19), dois(palpebra, [.7, 16.75, -20.3], [2.25, 1.5, 1])),
        osso("muzzle", "head", (0, 16, -20), [c(focinho, [-2.75, 14.5, -22.75], [5.5, 2.5, 3]), c(nariz, [-1, 16, -23.05], [2, 1.1, 1])]),
        osso("fangs", "muzzle", (0, 15, -22), dois(garra, [1.3, 14.75, -22.5], [.6, 1.6, .6])),
        osso("jaw", "head", (0, 14.75, -18), [c(queixo, [-2, 13.25, -22.25], [4, 1.2, 5]), *dois(garra, [.8, 13.6, -22], [.5, 1.25, .5])]),
        # a direita é inteira; a esquerda tem uma mordida no meio, e sobram duas pontas
        osso("ear_left", "head", (2.7, 19, -16.5), [silhueta(c(orelha, [1.4, 18.5, -17.25], [3.2, 1.9, 1.5])), silhueta(c(orelha, [1.4, 20.4, -17.2], [1.1, 1, 1.4])), silhueta(c(orelha, [3.6, 20.4, -17.2], [1, .7, 1.4]))], (-8, -32, 12)),
        osso("ear_right", "head", (-2.7, 19, -16.5), [silhueta(c(orelha, [-4.6, 18.5, -17.25], [3.2, 2.9, 1.5]))], (-8, 32, -12)),
        *[b_ for n, s in LADOS for b_ in (
            osso(f"arm_{n}", "chest", (4.15 * s, oy, oz), [par(s, musculo, [2.4, cotovelo + 1.75, oz - 2.75], [3.5, 6.75, 5.5]), par(s, musculo, [2.5, cotovelo - 1, oz - 1.9], [3.3, 4, 4])], frente[0]),
            osso(f"forearm_{n}", f"arm_{n}", (4.15 * s, cotovelo, oz), [par(s, pelagem, [2.75, pulso - .5, oz - 1.5], [2.75, 8, 3])], frente[1]),
            osso(f"paw_{n}", f"forearm_{n}", (4.15 * s, pulso, oz), [par(s, pata, [2.3, pulso - 1.25, oz - 3.5], [3.75, 2, 5])], frente[2]),
            osso(f"claws_{n}", f"paw_{n}", (4.15 * s, pulso, oz - 2), [par(s, garra, [2.6 + 1.25 * k, pulso - 1.1, oz - 3.3], [.6, .8, 1.75]) for k in range(3)]),
            osso(f"thigh_{n}", "hips", (3.95 * s, hy, hz), [par(s, musculo, [2.2, joelho + 1.75, hz - 3.75], [3.75, 6, 7.5]), par(s, musculo, [2.3, joelho - 1.25, hz - 2.25], [3.55, 4, 5])], tras[0]),
            osso(f"shank_{n}", f"thigh_{n}", (3.95 * s, joelho, hz), [par(s, pelagem, [2.5, jarrete - .4, hz - 1.5], [2.75, 7.65, 3.25])], tras[1]),
            osso(f"hock_{n}", f"shank_{n}", (3.95 * s, jarrete, hz), [par(s, pelagem, [2.75, dedo - .5, hz - 1.1], [2.25, f + .5, 2.5])], tras[2]),
            osso(f"foot_{n}", f"hock_{n}", (3.95 * s, dedo, hz), [par(s, pata, [2.1, dedo - 1, hz - 3.5], [3.5, 2, 4.75])], tras[3]))],
        *cauda]


ESPREITAR, SALTO, ROSNAR, PATADA = 3.6, 2.3, 2.6, 1.5
O = (0, 0, 0)
QUATRO = [(f"{b}_{n}", q, s) for q, b in (("front", "arm"), ("back", "thigh")) for n, s in LADOS]


def _cena(*passos):
    """O tronco e as quatro pernas de uma ação, com as patas presas onde cada passo manda: (tempo, (sobe, anda, corpo, peito, quadril, rebola), {perna: (z, y, ponta, abre)}).

    A conta também é feita no meio de cada passo, porque o joelho não dobra na mesma medida em que o corpo desce."""
    linhas = [(t, np.array([*tronco, *[0] * (6 - len(tronco)), *[v for p, *_ in QUATRO for v in (*patas.get(p, ()), 0, 0, 0, 0)[:4]]], float)) for t, tronco, patas in passos]
    linhas += [((t + u) / 2, (a + b) / 2) for (t, a), (u, b) in zip(linhas, linhas[1:])]
    linhas.sort(key=lambda linha: linha[0])

    def canal(conta): return chaves(*((t, tuple(round(float(x), 2) for x in conta(v))) for t, v in linhas))
    sai = {"body": {"position": canal(lambda v: (0, v[0], v[1])), "rotation": canal(lambda v: (v[2], 0, 0))}, "chest": {"rotation": canal(lambda v: (v[3], 0, 0))},
           "hips": {"rotation": canal(lambda v: (v[4], 0, 0)), "position": canal(lambda v: (v[5], 0, 0))}}
    for i, (perna, qual, s) in enumerate(QUATRO):
        def junta(v, k):
            z, y, ponta, abre = v[6 + 4 * i:10 + 4 * i]
            giro = _perna(qual, v[0], v[1], v[2], v[3 if qual == "front" else 4], z, y, ponta)[k] - DE_PE[qual][k]
            # a coxa abre para o lado contrário do rebolado: o quadril balança e a pata fica
            return giro, -abre * s * (k == 0), math.degrees(math.atan2(v[5], 12 + v[0])) * (k == 0 and qual == "back")
        for k, nome in enumerate(JUNTAS[qual]):
            sai[f"{nome}_{perna.split('_')[1]}"] = {"rotation": canal(lambda v: junta(v, k))}
    return sai


def _gira_em(*passos): return {"rotation": chaves(*passos)}


def _anda_em(*passos): return {"position": chaves(*passos)}


def _garras(dura, abre, fecha, lados=("left", "right")):
    return {f"claws_{n}": _anda_em((0, O), (abre - .1, O), (abre, (0, 0, -1.3)), (fecha, (0, 0, -1.3)), (fecha + .15, O), (dura, O)) for n in lados}


def _orelhas(*passos):
    """Os dois lados juntos: x negativo deita para trás, z abre para fora."""
    return {f"ear_{n}": _gira_em(*((t, (x, y * s, z * s)) for t, (x, y, z) in passos)) for n, s in LADOS}


def movimentos():
    parado = {                                               # respira, o rabo balança do começo para a ponta, uma orelha vira de cada vez
        "body": {"position": [0, onda(.12, 100), 0]}, "chest": {"rotation": [onda(.7, 100), 0, 0]}, "neck": {"rotation": [onda(1.2, 100, -40), 0, 0]}, "head": {"rotation": OLHAR},
        "ear_left": {"rotation": [0, "math.max(0, math.sin(q.anim_time * 61) - 0.86) * -260", 0]}, "ear_right": {"rotation": [0, "math.max(0, math.sin(q.anim_time * 47 + 200) - 0.86) * 260", 0]},
        "lids": {"position": [0, 0, "math.mod(q.anim_time, 4.3) > 4.14 ? -0.45 : 0"]},
        **{f"tail_{k}": {"rotation": [onda(1.5, 70, -50 * k), onda(5 + 2 * k, 52, -48 * k), 0]} for k in range(5)}}
    volta = 70
    andar = {                                                # à espreita até quando passeia: cabeça baixa e firme, e as escápulas sobem uma de cada vez
        "body": {"position": [0, f"math.abs({passo(.5, 0, volta)}) - 0.5", 0]}, "chest": {"rotation": [0, passo(3, 0, volta), passo(2, 0, volta)]}, "hips": {"rotation": [0, passo(-4, 0, volta), passo(-2.5, 0, volta)]},
        "neck": {"rotation": [30, passo(-1.5, 0, volta), passo(-2, 0, volta)]}, "head": {"rotation": [-29, passo(-1.5, 0, volta), 0]},
        "tail_0": {"rotation": [16, passo(7, 0, volta), 0]}, "tail_1": {"rotation": [4, passo(6, -40, volta), 0]}, "tail_2": {"rotation": [-6, passo(6, -80, volta), 0]}, "tail_3": {"rotation": [0, passo(7, -120, volta), 0]}}
    for perna, qual, s in QUATRO:
        k, n = s * (1 if qual == "front" else -1), perna.split("_")[1]
        def ergue(quanto): return f"math.max(0, {passo(k, -50 if qual == 'front' else -80, volta)}) * {quanto}"      # só enquanto a pata vem para a frente
        cima, *outras, pe = JUNTAS[qual]
        dobra = {"forearm": -46, "shank": 26, "hock": -30}
        andar |= {f"{cima}_{n}": {"rotation": [passo(20 * k, 0, volta), 0, 0]}, **{f"{o}_{n}": {"rotation": [ergue(dobra[o]), 0, 0]} for o in outras},
                  f"{pe}_{n}": {"rotation": [f"{passo(-20 * k, 0, volta)} + {ergue(50 if qual == 'front' else 24)}", 0, 0]}}
        if qual == "front":
            andar[f"blade_{n}"] = {"position": [0, passo(1, 40 if k > 0 else 220, volta), 0]}

    baixo, perto, longe = (-4.4, -.5, 1, 3, -2), {"arm_right": (-3, 0)}, {"thigh_left": (2, 0), "thigh_right": (2, 0)}   # os pés de trás recuam, para o joelho abrir
    mexe = [(1.75 + .12 * k, (*baixo, 0 if k in (0, 8) else 1.1 if k % 2 else -1.1), perto | longe) for k in range(9)]
    espreitar = {                                            # afunda, adianta uma pata sem barulho, e rebola antes do bote que não vem
        **_cena((0, O, {}), (.35, (-1.8, 0, 0), {"thigh_left": (1, 1.2)}), (.7, baixo, longe), (.95, baixo, longe), (1.2, baixo, longe | {"arm_right": (-1.5, 2.4, 24)}), (1.45, baixo, perto | longe), *mexe, (2.95, baixo, perto | longe),
                (3.25, (-2.2, 0, 0), {"arm_right": (-1.5, 1.6, 14), "thigh_left": (1, 1.2), "thigh_right": (1, 0)}), (ESPREITAR, O, {})),
        "neck": {**_gira_em((0, O), (.7, (47, 0, 0)), (1.6, (51, 0, 0)), (2.95, (51, 0, 0)), (ESPREITAR, O)), **_anda_em((0, O), (.7, (0, 0, -1)), (1.6, (0, 0, -2)), (2.95, (0, 0, -2)), (ESPREITAR, O))},
        "head": _gira_em((0, O), (.7, (-45, 0, 0)), (1.6, (-51, 0, 0)), (2.95, (-51, 0, 0)), (ESPREITAR, O)), **_orelhas((0, O), (.6, (6, 14, 4)), (1.7, (6, 14, 4)), (1.9, (-26, 0, 16)), (2.95, (-26, 0, 16)), (ESPREITAR, O)),
        "blade_left": _anda_em((0, O), (.7, (0, 1.2, 0)), (1.2, (0, 1.5, 0)), (1.6, (0, 1, 0)), (2.95, (0, 1.2, 0)), (ESPREITAR, O)), "blade_right": _anda_em((0, O), (.7, (0, 1.2, 0)), (1.2, (0, .5, 0)), (1.6, (0, 1.5, 0)), (2.95, (0, 1.2, 0)), (ESPREITAR, O)),
        "tail_0": _gira_em((0, O), (.7, (30, 0, 0)), (2.95, (30, 0, 0)), (ESPREITAR, O)), "tail_1": _gira_em((0, O), (.7, (2, 0, 0)), (2.95, (2, 0, 0)), (ESPREITAR, O)), "tail_2": _gira_em((0, O), (.7, (-14, 0, 0)), (2.95, (-14, 0, 0)), (ESPREITAR, O)),
        **{f"tail_{i}": _gira_em((0, O), (.7, O), *((1 + .22 * k, (0, (g if k % 2 else -g), 0)) for k in range(9)), (3.05, O), (ESPREITAR, O)) for i, g in ((3, 14), (4, 30))}}

    def todas(z, y=0, **outras): return {p: (z, y) for p, *_ in QUATRO} | outras
    salto = {                                                # encolhe para trás, estica no ar de patas abertas, cai meio bloco à frente e volta em dois passos: a distância de verdade é da entidade
        **_cena((0, O, {}), (.4, (-3.9, 2, -4, 0, 3), {}), (.55, (-4, 2.2, -5, 0, 3), {}), (.63, (-1.2, .5, -15, -2, -1), {"arm_left": (-3, 5, 4, 5), "arm_right": (-3, 4, 4, 5), "thigh_left": (0, .4, 12), "thigh_right": (0, .4, 12)}),
                (.72, (4.5, -2, -26, -4, -6), {"arm_left": (-10, 17, -10, 12), "arm_right": (-10, 15, -10, 12), "thigh_left": (2, 2.5, 34), "thigh_right": (2, 2.5, 34)}),
                (.92, (12, -5, -10, -6, 6), {"arm_left": (-16, 19, -34, 28), "arm_right": (-16, 17, -34, 28), "thigh_left": (8, 16, 80), "thigh_right": (8, 17, 80)}),
                (1.12, (8, -7, 14, 2, 2), {"arm_left": (-17, 7, -14, 18), "arm_right": (-17, 6, -14, 18), "thigh_left": (1, 14, 50), "thigh_right": (1, 14, 50)}),
                (1.26, (-1.2, -7, 12, 2, -2), {"arm_left": (-9, .3, 0, 3), "arm_right": (-9, .3, 0, 3), "thigh_left": (-6, 5, 10), "thigh_right": (-6, 5, 10)}),
                (1.42, (-4.2, -7, 1), todas(-7)), (1.6, (-1.4, -6.6), todas(-7)), (1.75, (-.9, -4.6), todas(-7, arm_left=(-3.5, 2, 12), thigh_right=(-3.5, 2, 12))), (1.88, (-.9, -2.8), todas(-7, arm_left=O, thigh_right=O)),
                (2.02, (-.5, -1), {"arm_right": (-3.5, 2, 12), "thigh_left": (-3.5, 2, 12)}), (2.15, (-.2, 0), {}), (SALTO, O, {})),
        "neck": _gira_em((0, O), (.45, (22, 0, 0)), (.75, (8, 0, 0)), (.95, (6, 0, 0)), (1.2, (-14, 0, 0)), (1.45, (12, 0, 0)), (1.8, (6, 0, 0)), (SALTO, O)), "head": _gira_em((0, O), (.45, (-20, 0, 0)), (.75, (4, 0, 0)), (.95, (-2, 0, 0)), (1.2, (-6, 0, 0)), (1.45, (-12, 0, 0)), (1.8, (-4, 0, 0)), (SALTO, O)),
        "jaw": _gira_em((0, O), (.6, O), (.8, (30, 0, 0)), (1.2, (32, 0, 0)), (1.4, (4, 0, 0)), (1.55, O), (SALTO, O)), "fangs": _anda_em((0, O), (.6, O), (.75, (0, -1.1, 0)), (1.3, (0, -1.1, 0)), (1.45, O), (SALTO, O)), **_garras(SALTO, .7, 1.6),
        **_orelhas((0, O), (.45, (-20, 0, 10)), (.8, (-52, 0, 20)), (1.25, (-52, 0, 20)), (1.7, O), (SALTO, O)),
        **{f"blade_{n}": _anda_em((0, O), (.45, (0, 1.3, 0)), (.75, O), (1.2, O), (1.42, (0, 1.4, 0)), (1.75, O), (SALTO, O)) for n, _ in LADOS},
        "tail_0": _gira_em((0, O), (.45, (24, 0, 0)), (.6, (44, 0, 0)), (.75, (76, 0, 0)), (.95, (60, 0, 0)), (1.2, (46, 0, 0)), (1.45, (28, 0, 0)), (1.8, (12, 0, 0)), (SALTO, O)), "tail_1": _gira_em((0, O), (.75, (-6, 0, 0)), (.95, (6, 0, 0)), (1.25, (22, 0, 0)), (1.5, (6, 0, 0)), (SALTO, O)),
        "tail_2": _gira_em((0, O), (.75, (-12, 0, 0)), (.95, (-14, 0, 0)), (1.25, (10, 0, 0)), (1.5, (-6, 0, 0)), (SALTO, O)), "tail_3": _gira_em((0, O), (.75, (-14, 0, 0)), (.95, (-20, 0, 0)), (1.25, (8, 0, 0)), (1.5, O), (SALTO, O))}

    ergue = {"arm_left": (-8, 7.5, 34, 8)}
    rosnar = {                                               # recua, deita as orelhas, mostra os dentes, e uma pata fica no ar
        **_cena((0, O, {}), (.4, (-1.4, 2, 0, 2), {}), (.7, (-2, 2.4, -1, 3), ergue), (1.2, (-2.2, 2.6, -1, 3), {"arm_left": (-9, 9, 24, 10)}), (1.75, (-2, 2.4, -1, 3), ergue), (2.1, (-1, 1, 0, 1), {}), (ROSNAR, O, {})),
        "neck": _gira_em((0, O), (.45, (28, 0, 0)), (1.8, (30, 0, 0)), (ROSNAR, O)), "head": _gira_em((0, O), (.45, (-32, 0, 0)), (.6, (-38, 0, 0)), *((.75 + .1 * k, (-36.4 if k % 2 else -39.6, 6, 5)) for k in range(11)), (1.95, (-32, 0, 0)), (ROSNAR, O)),
        "jaw": _gira_em((0, O), (.45, O), (.7, (30, 0, 0)), (1.2, (24, 0, 0)), (1.6, (32, 0, 0)), (1.95, (6, 0, 0)), (2.15, O), (ROSNAR, O)), "muzzle": _gira_em((0, O), (.45, O), (.7, (-9, 0, 0)), (1.8, (-9, 0, 0)), (2.1, O), (ROSNAR, O)),
        "fangs": _anda_em((0, O), (.45, O), (.65, (0, -1.1, 0)), (1.85, (0, -1.1, 0)), (2.05, O), (ROSNAR, O)), **_garras(ROSNAR, .75, 1.75, ("left",)),
        **_orelhas((0, O), (.45, (-62, 0, 26)), (1.9, (-62, 0, 26)), (2.25, O), (ROSNAR, O)), **{f"blade_{n}": _anda_em((0, O), (.5, (0, 1.2, 0)), (1.85, (0, 1.2, 0)), (ROSNAR, O)) for n, _ in LADOS},
        **{f"tail_{k}": _gira_em((0, O), *((.35 + .04 * k + .3 * i, (6 if k < 2 else 0, (-1) ** i * (12 + 4 * k), 0)) for i in range(6)), (2.3, O), (ROSNAR, O)) for k in range(5)}}

    patada = {                                               # a pata sobe ao lado da cabeça, corta de fora para dentro, e volta para o chão
        **_cena((0, O, {}), (.3, (-1.6, 1, -5, -4), {"arm_left": (-11, 15, -10, 30)}), (.4, (-1.8, 1, -6, -4), {"arm_left": (-12.5, 18.5, -20, 40)}), (.52, (-1.4, -2, 0, 0), {"arm_left": (-15, 12, -30, 16)}), (.62, (-1.8, -2.6, 4, 2), {"arm_left": (-14, 3.5, -10, -26)}),
                (.76, (-1.6, -2, 3, 2), {"arm_left": (-7, 2.2, 10, -24)}), (1.05, (-.8, -.8, 1), {"arm_left": (-2, 2, 14, -4)}), (1.25, O, {}), (PATADA, O, {})),
        "neck": _gira_em((0, O), (.34, (-4, -10, 6)), (.52, (-2, 10, -6)), (.75, (0, 8, -4)), (PATADA, O)), "head": _gira_em((0, O), (.34, (4, -4, 6)), (.52, (-6, 8, -8)), (.75, (-4, 6, -6)), (PATADA, O)), "jaw": _gira_em((0, O), (.36, O), (.5, (24, 0, 0)), (.72, (18, 0, 0)), (.95, O), (PATADA, O)),
        "fangs": _anda_em((0, O), (.36, O), (.48, (0, -1.1, 0)), (.75, (0, -1.1, 0)), (.9, O), (PATADA, O)), **_garras(PATADA, .3, .95, ("left",)), **_orelhas((0, O), (.3, (-46, 0, 20)), (.85, (-46, 0, 20)), (1.25, O), (PATADA, O)),
        "blade_left": _anda_em((0, O), (.34, (0, 1.3, 0)), (.55, (0, -.4, 0)), (1.1, O), (PATADA, O)), **{f"tail_{k}": _gira_em((0, O), (.34 + .04 * k, (5, 10 + 3 * k, 0)), (.6 + .05 * k, (5, -16 - 4 * k, 0)), (1.05 + .04 * k, (0, 4, 0)), (PATADA, O)) for k in range(5)}}
    return {"parado": sempre(parado), "andar": sempre(andar), "espreitar": gesto(ESPREITAR, espreitar), "salto": gesto(SALTO, salto), "rosnar": gesto(ROSNAR, rosnar), "patada": gesto(PATADA, patada)}


MOB = Mob(
    nome="leao_da_montanha", titulo={"pt_BR": "Leão da Montanha", "en_US": "Mountain Lion"}, corpo=corpo, movimentos=movimentos,
    faz="Puma que caça sozinho: se abaixa, espreita a presa e dá o bote com as garras de fora.",
    acoes={"espreitar": (ESPREITAR, "minecraft:rabbit"), "salto": (SALTO, "minecraft:leather"), "rosnar": (ROSNAR, "minecraft:bone"), "patada": (PATADA, "minecraft:flint")},
    melhor={"espreitar": .5, "salto": .37, "rosnar": .46, "patada": .37}, ovo=("#B88654", "#2E1F1A"), caixa=(1.0, 1.1), limites=(8, 4.5, 1.5), vida=30)
