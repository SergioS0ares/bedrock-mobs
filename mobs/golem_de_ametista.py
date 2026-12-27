"""Golem de Ametista: um geodo que canta. Por fora é basalto, depois vem a casca branca de calcita, e o peito aberto mostra os cristais.

Os sete cristais das costas são os tubos do órgão, que você pode colher; a mão direita é um diapasão. Cada minério tem a sua nota, e o estado diz qual delas ele
está cantando: o coração dos cristais, os olhos e o peito tomam a cor do minério."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import campo, onde

BASALTO = [(32, 31, 40), (50, 50, 61), (67, 67, 79), (84, 84, 97), (102, 102, 116), (124, 124, 138), (150, 150, 164)]
CALCITA = [(140, 138, 138), (178, 176, 174), (204, 203, 200), (222, 221, 217), (236, 236, 232), (247, 247, 244)]
AMETISTA = [(46, 26, 78), (74, 44, 116), (106, 66, 158), (138, 94, 194), (172, 130, 224), (206, 172, 244), (236, 216, 255)]
NOTAS = {"calmo": [(120, 62, 190), (164, 104, 236), (206, 160, 255), (240, 220, 255)], "ouro": [(196, 112, 16), (244, 178, 44), (255, 222, 104), (255, 248, 206)],
         "diamante": [(22, 128, 152), (54, 200, 210), (138, 240, 236), (232, 255, 255)], "esmeralda": [(10, 122, 52), (32, 194, 88), (124, 242, 150), (228, 255, 232)]}
NEGRO = (18, 12, 28)
LADOS = (("left", 1), ("right", -1))
TUBOS = ((0, 24, 4.4), (1, 21, 3.9), (-1, 22, 3.9), (2, 19, 3.5), (-2, 20.5, 3.5), (3, 14, 3.1), (-3, 15, 3.1))      # (o lugar no leque, o comprimento, a grossura)


def basalto(tom=0, casca=0):
    """Basalto liso, com uma veia ou outra de cristal. `casca`: a beira de cima já é calcita."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y * .45, z, 2.6), campo(x, y, z, 1.2, 3)
        t.tons(BASALTO, 2 + tom + (a > .42) + (a > .64) - (b < .24) + (lado == "up") - (lado == "down"))
        t.moldura(BASALTO)
        veia = campo(x, y, z, 2.2, 14)
        t.tons(AMETISTA, 2 + (b > .5) + (b > .7), (veia > .73) & (t.beira() > 0))
        if casca:
            t.tons(CALCITA, 2 + (b > .4) + (t.y == 0), (t.y < casca + (a > .5)) & (lado not in ("up", "down")))
    return pinta


def calcita(t, lado, cubo):
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.8, 2)
    t.tons(CALCITA, 2 + (a > .4) + (a > .62) + (lado == "up") - 2 * (lado == "down"))
    t.moldura(CALCITA)


def cristal(nota, vivo=1):
    """Um cristal em pé: facetas claras de um lado, escuras do outro, e o coração aceso com a cor da nota."""
    def pinta(t, lado, cubo):
        v = t.y / max(1, t.h - 1)
        meio = t.x < t.w / 2
        t.tons(AMETISTA, 2 + meio + (v < .5) + (v < .2) + (t.grao() > .9) + (lado == "up") - (lado == "down"))
        if min(t.w, t.h) >= 5:
            t.cor(AMETISTA[1], t.beira() == 0)
            t.cor(AMETISTA[6], (t.x == 1) & (t.y > 0) & (t.y < t.h * .7))
        if vivo and lado not in ("up", "down") and t.h > 8 and t.w >= 5:
            faixa = (abs(t.x - (t.w - 1) / 2 - .5) < 1) & (t.y > 2) & (t.y < t.h - 2)
            t.tons(NOTAS[nota], 1 + (v > .3) + (v > .6), faixa & (t.ruido(2, 3) > .3), luz=True)
    return pinta


def ponta(t, lado, cubo):
    t.tons(AMETISTA, 4 + (t.x < t.w / 2) + (lado == "up") - (lado == "down"))
    if t.w > 3:
        t.cor(AMETISTA[2], (t.beira() == 0) & (t.y == t.h - 1))


def geodo(nota):
    """O peito aberto: a borda de basalto, o anel de calcita, e a gruta de cristal com a luz no fundo."""
    fora = basalto()

    def pinta(t, lado, cubo):
        fora(t, lado, cubo)
        r = np.hypot((t.x - (t.w - 1) / 2) / t.w, (t.y - (t.h - 1) / 2) / t.h * .92) * 2 + (t.ruido(3) - .5) * .16
        a = t.ruido(2.2)
        t.tons(CALCITA, 1 + (a > .35) + (a > .6), r < .86)
        t.tons(AMETISTA, 1 + (a > .4) + (a > .65), r < .7)
        t.tons(AMETISTA, 0 + (a > .5), r < .54)
        t.tons(NOTAS[nota], 0 + (r < .36) + (r < .24) + (r < .12), r < .44, luz=True)
    return pinta


def rosto(nota):
    """Uma máscara de calcita com olhos compridos; a boca é o queixo, que é outro osso."""
    def pinta(t, lado, cubo):
        calcita(t, lado, cubo)
        meio = abs(t.x - (t.w - 1) / 2)
        olho = (meio > 1.6) & (meio < 6.6) & (t.y >= 7) & (t.y < 11)
        t.cor(NEGRO, olho)
        t.tons(NOTAS[nota], 2 + (meio < 4.6), (meio > 2.6) & (meio < 5.8) & (t.y >= 8) & (t.y < 10), luz=True)
        t.tons(AMETISTA, 3 + (t.y < 3), (meio < 1.6) & (t.y < 6) | (meio < 3.2) & (t.y < 2))
        t.cor(CALCITA[0], (t.y == 12) & (meio > 2) & (meio < 6))
    return pinta


def garganta(nota):
    def pinta(t, lado, cubo):
        t.tons(NOTAS[nota], 1 + (t.beira() > 0) + (t.beira() > 1), luz=True)
    return pinta


def pilar(x, y, z, alto, grosso, nota, vivo=1, gira=None, pivo=None, fica=silhueta):
    """Um cristal com a ponta: o fuste e uma cunha mais fina em cima."""
    g, p = grosso / 2, grosso * .58
    return [fica(c(cristal(nota, vivo), [x - g, y, z - g], [grosso, alto, grosso], gira, pivo)), fica(c(ponta, [x - p / 2, y + alto - .05, z - p / 2], [p, grosso * .7, p], gira, pivo))]


def corpo(estado="calmo"):
    b, claro, casca = basalto(), basalto(1), basalto(0, 3)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 17, 0), [c(b, [-6, 14.5, -4], [12, 5, 8]), c(calcita, [-4.6, 18.8, -3.4], [9.2, 2.6, 6.8])]),
        osso("torso", "body", (0, 20, 0), [
            c(b, [-8.5, 20.8, -6], [17, 14, 12], north=geodo(estado)), c(claro, [-6.5, 34.6, -5], [13, 2.6, 10]), c(claro, [-7, 22.4, 5.8], [14, 10, 2.4]),
            *[k for x, y, alto, g, rx, ry in ((-2.6, 25.4, 3.6, 2.4, 78, 16), (2.4, 24.8, 3, 2, 82, -20), (.6, 29.8, 4.2, 2.6, 96, -4), (-3.6, 30.4, 2.4, 1.8, 104, 22), (4, 29.6, 2.4, 1.8, 98, -24)) for k in pilar(x, y, -5.4, alto, g, estado, 0, (rx, ry, 0), (x, y, -5.4), detalhe)]]),
        *[osso(f"pipe_{k}", "torso", (2.2 * lugar, 28 - .8 * abs(lugar), 7.4), pilar(2.2 * lugar, 28 - .8 * abs(lugar), 7.4 + .3 * abs(lugar), alto, g, estado), (9, 0, -25 * lugar)) for k, (lugar, alto, g) in enumerate(TUBOS)],
        osso("head", "torso", (0, 37, -1), [
            c(basalto(0), [-4.6, 38.6, -4.6], [9.2, 7.8, 8.8]), c(calcita, [-3.9, 39, -5.4], [7.8, 7, 1.6], north=rosto(estado)), c(garganta(estado), [-2.6, 37.2, -4.2], [5.2, 1.6, 4]),
            *[k for x, z, alto, g, rz in ((0, -.4, 6, 2.6, 0), (-2.8, .4, 4, 2, 24), (2.8, .4, 4.6, 2, -24)) for k in pilar(x, 45.8, z, alto, g, estado, 0, (-14, 0, rz), (x, 45.8, z))]]),
        osso("jaw", "head", (0, 38.4, -.6), [c(calcita, [-3.7, 36.6, -5.2], [7.4, 1.8, 5.2])]),
        *[b2 for n, s in LADOS for b2 in (
            osso(f"leg_{n}", "body", (4.2 * s, 16, 0), [par(s, claro, [2, 9, -2.4], [4.6, 7.4, 4.8])]),
            osso(f"shin_{n}", f"leg_{n}", (4.3 * s, 9.6, 0), [par(s, casca, [1.2, 2.4, -3.4], [6.2, 7.6, 6.8]), par(s, b, [.8, 0, -5], [7, 2.6, 8.8]), detalhe(par(s, cristal(estado, 0), [5.6, 7.4, -1], [2, 4.4, 2], (0, 0, -20)))]))],
        *[osso(f"arm_{n}", "torso", (10.4 * s, 33.4, 0), [par(s, casca, [8.4, 29.4, -3.6], [6.6, 6.4, 7.2]), par(s, claro, [9.8, 21.6, -1.8], [3.8, 8, 3.6]), *[silhueta(par(s, cristal(estado, 0), [x, 35, z], [2.2, a, 2.2], (0, 0, g))) for x, z, a, g in ((12.4, -1.8, 5, -24), (9.6, .4, 3.4, -8))]], (0, 0, -5 * s)) for n, s in LADOS],
        # a mão direita é um diapasão; a esquerda, três garras de cristal
        osso("forearm_right", "arm_right", (-11.7, 22.4, 0), [par(-1, casca, [8.6, 13.4, -3.2], [6.2, 8.6, 6.4]), par(-1, calcita, [9.8, 11.4, -1.8], [3.8, 2.2, 3.6])], (-14, 0, 0)),
        osso("fork", "forearm_right", (-11.7, 11.6, 0), [par(-1, cristal(estado, 0), [8, 9.2, -1.3], [7.4, 2.4, 2.6]), silhueta(par(-1, cristal(estado), [8, .4, -1.25], [2.4, 9, 2.5])), silhueta(par(-1, cristal(estado), [13, .4, -1.25], [2.4, 9, 2.5]))]),
        osso("forearm_left", "arm_left", (11.7, 22.4, 0), [par(1, casca, [8.4, 12, -3.4], [6.6, 10, 6.8]), *[silhueta(par(1, cristal(estado, 0), [x, 7.6, z], [1.9, 5, 1.9], (g, 0, 0))) for x, z, g in ((8.8, -2.6, 8), (12.4, -2.6, 8), (10.6, .8, -10))]], (-14, 0, 0))]


CANTOS = {"ouro": (4.0, 3, 1.0), "diamante": (3.2, 7, .34), "esmeralda": (3.6, 4, .66)}      # nota: (segundos, quantas batidas, o tempo de cada uma)
AFINAR = 2.6
O, UM = (0, 0, 0), (1, 1, 1)


def cantar(nota):
    """Cada nota tem o seu jeito: a do ouro é grave e lenta, com o corpo inteiro; a do diamante, aguda e rápida, com a cabeça erguida; a da esmeralda balança para os lados."""
    dura, vezes, cada = CANTOS[nota]
    quando = [.6 + cada * k for k in range(vezes)]
    fundo, ergue, balanca = {"ouro": (3, -10, 0), "diamante": (.6, -30, 0), "esmeralda": (1.2, -16, 14)}[nota]

    def batida(alto):
        """Sobe em cada batida e desce entre elas."""
        return chaves((0, O), *[p for t in quando for p in ((t, O), (t + cada * .4, alto))], (quando[-1] + cada, O), (dura, O))

    def tubo(k, lugar):
        """Quais tubos tocam: os longos no ouro, os curtos no diamante, um lado de cada vez na esmeralda."""
        toca = {"ouro": abs(lugar) < 2, "diamante": abs(lugar) > 0, "esmeralda": True}[nota]
        if not toca:
            return {"scale": retas((0, UM), (dura, UM))}
        passos = [(0, UM)]
        for i, t in enumerate(quando):
            forte = nota != "esmeralda" or (lugar > 0) == (i % 2 == 0) or lugar == 0
            atraso = .04 * abs(lugar)
            passos += [(t + atraso, UM), (t + atraso + cada * .3, (1.1, 1.34, 1.1) if forte else (1, 1.05, 1)), (t + atraso + cada * .6, (.97, .98, .97))]
        return {"scale": chaves(*passos, (dura - .1, UM), (dura, UM))}
    lados = [((t + cada * .4), balanca * (1 if i % 2 == 0 else -1)) for i, t in enumerate(quando)]
    return {
        "body": {"position": batida((0, -fundo, 0))}, **{f"leg_{n}": {"position": batida((0, fundo, 0))} for n, _ in LADOS}, "torso": {"rotation": chaves((0, O), (.45, (6, 0, 0)), *[(t, (-6, 0, b)) for t, b in lados], (dura - .3, (-2, 0, 0)), (dura, O))},
        "head": {"rotation": chaves((0, O), (.45, (12, 0, 0)), *[(t, (ergue, 0, b * .8)) for t, b in lados], (dura - .3, (ergue * .3, 0, 0)), (dura, O))}, "jaw": {"rotation": batida((26 if nota == "diamante" else 36, 0, 0))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-58, 0, 24)), (dura - .5, (-62, 0, 26)), (dura, O))}, "arm_left": {"rotation": chaves((0, O), (.5, (-40, 0, -34)), *[(t, (-50 - fundo * 4, 0, -46 + b)) for t, b in lados], (dura - .3, (-20, 0, -16)), (dura, O))},
        "forearm_right": {"rotation": chaves((0, O), (.5, (-50, 0, 0)), (dura - .5, (-50, 0, 0)), (dura, O))}, "fork": {"rotation": chaves((0, O), *[p for t in quando for p in ((t, O), (t + cada * .2, (0, 9, 0)), (t + cada * .4, (0, -7, 0)), (t + cada * .6, (0, 4, 0)))], (dura, O))},
        **{f"pipe_{k}": tubo(k, lugar) for k, (lugar, _, _) in enumerate(TUBOS)}}


def movimentos():
    parado = {                                               # respira devagar, e o som passa pelos tubos como vento
        "torso": {"rotation": [onda(1.2, 60), "math.clamp(q.target_y_rotation, -40, 40) * 0.2", 0], "position": [0, onda(.4, 60, 30), 0]}, "head": {"rotation": OLHAR}, "jaw": {"rotation": [onda(3, 60, 0, 3), 0, 0]},
        "arm_right": {"rotation": [onda(2.4, 60, 40), 0, onda(1.2, 60)]}, "arm_left": {"rotation": [onda(-2.4, 60, 40), 0, onda(-1.2, 60)]}, "fork": {"rotation": [0, onda(3, 90), 0]},
        **{f"pipe_{k}": {"scale": [1, onda(.035, 90, 50 * lugar, 1), 1]} for k, (lugar, _, _) in enumerate(TUBOS)}}
    volta = 34
    andar = {                                                # passo leve, de quem não quer se quebrar
        "body": {"position": [0, f"math.abs({passo(1, 0, volta)}) - 0.3", 0], "rotation": [0, passo(5, 0, volta), 0]}, "torso": {"rotation": [3, passo(-8, 0, volta), 0]}, "head": {"rotation": [0, passo(4, 0, volta), 0]},
        **{f"leg_{n}": {"rotation": [passo(30 * s, 0, volta), 0, 0]} for n, s in LADOS}, **{f"shin_{n}": {"rotation": [f"math.max(0, {passo(34 * s, -90, volta)})", 0, 0]} for n, s in LADOS},
        "arm_right": {"rotation": [passo(24, 0, volta), 0, 0]}, "arm_left": {"rotation": [passo(-24, 0, volta), 0, 0]}}
    zumbe = [(1.1 + .07 * k, (0, (7 - .55 * k) * (1 if k % 2 else -1), 0)) for k in range(12)]
    afinar = {                                               # bate o diapasão na garra esquerda, leva ao ouvido e escuta
        "torso": {"rotation": chaves((0, O), (.45, (4, 14, 0)), (.8, (4, -8, 0)), (1.3, (0, -6, 0)), (2.2, (0, -6, 0)), (AFINAR, O))}, "head": {"rotation": chaves((0, O), (.45, (14, 0, 0)), (.8, (14, 0, 0)), (1.3, (4, 8, 16)), (2.2, (4, 8, 18)), (AFINAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.45, (-34, 0, 26)), (.8, (-44, 0, -16)), (.95, (-46, 0, 0)), (1.3, (-104, 0, -4)), (2.2, (-104, 0, -4)), (AFINAR, O))}, "forearm_right": {"rotation": chaves((0, O), (.45, (-20, 0, 0)), (.8, (-36, 0, 0)), (1.3, (-60, 0, 0)), (2.2, (-60, 0, 0)), (AFINAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.45, (-40, 0, 6)), (.8, (-46, 0, 22)), (1.3, (-20, 0, 0)), (AFINAR, O))}, "forearm_left": {"rotation": chaves((0, O), (.45, (-30, 0, 0)), (.8, (-40, 0, 0)), (1.3, (-10, 0, 0)), (AFINAR, O))}, "fork": {"rotation": chaves((0, O), (.8, O), *zumbe, (2.1, O), (AFINAR, O))},
        **{f"pipe_{k}": {"scale": chaves((0, UM), (.8, UM), (1 + .06 * abs(lugar), (1.05, 1.16, 1.05)), (1.4 + .06 * abs(lugar), UM), (AFINAR, UM))} for k, (lugar, _, _) in enumerate(TUBOS)}}
    return {"parado": sempre(parado), "andar": sempre(andar), **{f"cantar_{n}": gesto(CANTOS[n][0], cantar(n)) for n in CANTOS}, "afinar": gesto(AFINAR, afinar)}


MOB = Mob(
    nome="golem_de_ametista", titulo={"pt_BR": "Golem de Ametista", "en_US": "Amethyst Golem"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("calmo", "ouro", "diamante", "esmeralda"),
    faz="Canta uma nota diferente para cada minério escondido por perto, e os cristais ficam da cor dele. Os das costas crescem de novo e dá para colher.", no_estado={f"cantar_{n}": n for n in CANTOS},
    acoes={**{f"cantar_{n}": (CANTOS[n][0], f"minecraft:{i}") for n, i in (("ouro", "gold_ingot"), ("diamante", "diamond"), ("esmeralda", "emerald"))}, "afinar": (AFINAR, "minecraft:amethyst_shard")},
    melhor={"cantar_ouro": .25, "cantar_diamante": .43, "cantar_esmeralda": .42, "afinar": .55}, ovo=("#47424F", "#B07CE8"), caixa=(1.3, 3), limites=(4.5, 6.4, 2.2), vida=50)
