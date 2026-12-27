"""Vulto da Sombra (Shadow Watcher): um vulto de três blocos, magro e meio corcunda, que fica parado na sombra encarando você.

Ele é transparente: o corpo é um véu, pintado com uma trama de pontos escuros e furos, fechada na cabeça e nos ombros e cada vez mais rala até
virar fiapos antes do chão. Dá para ver o cenário através dele, então o corpo é uma casca só: as peças se encostam, nenhuma entra na outra, e as
faces de dentro não são pintadas. A única coisa cheia e acesa são os dois olhos brancos; no estado `visto` eles apertam e o sorriso de dentes acende.
Embaixo dele vai a poça de sombra de onde ele sai: no `sumir` o corpo escorre para dentro dela e afunda no chão, e os olhos ficam por último, rentes a ela."""
import numpy as np

from .base import Mob, chaves, cubo as c, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import campo, nada, onde

VEU = [(9, 8, 20), (15, 14, 33), (24, 22, 52), (40, 37, 80), (62, 58, 112)]
OLHO = [(196, 204, 246), (255, 255, 255)]
DENTE = [(176, 184, 232), (255, 255, 255)]
D = 3                                                        # pontos de pintura por medida: a trama é contada neles
TRAMA = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
OLHOS = (2.35, 48)                                           # o meio de cada olho: longe do nariz, e a altura
LADOS = (("left", 1), ("right", -1))
FIAPOS = (("a", 25, 9), ("b", 115, 6.5), ("c", 205, 8), ("d", 295, 5.5))                # cada fiapo: para que lado ele abre, e o comprimento


def trama(t, lado, cubo):
    """O limiar de cada ponto, de 0 a 1, contado na grade do corpo e não na da face: a trama continua de uma peça para a outra."""
    x, y, z = onde(t, lado, cubo)
    a, b = {"up": (x, z), "down": (x, z), "east": (z, y), "west": (z, y)}.get(lado, (x, y))
    return TRAMA[np.floor(b * D + .01).astype(int) % 4, np.floor(a * D + .01).astype(int) % 4]


def ralo(y):
    """Quanto do véu é pano em cada altura do tronco: fecha subindo."""
    return np.interp(y, [0, 12, 24, 30, 35], [.28, .38, .5, .62, .85])


def veu(quanto=ralo, topo=False, miolo=None, corte=None, cheio=False, espinha=False):
    """O véu: pontos escuros e furos, com a beira mais clara e mais fechada para o contorno aparecer no escuro.
    `miolo`: (x de, x até, z de, z até) que a peça de cima ou de baixo cobre, e por isso fica sem pintura, menos um fio na beira para não abrir fresta. `corte`: onde o pano acaba. `espinha`: as vértebras, na beira clara, descendo pelo meio das costas."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        deitada = lado in ("up", "down")
        existe = corte(z if lado in ("east", "west") else x, y) if corte else t.x >= 0
        ao_lado = np.pad(existe, ((0, 0), (1, 1)), constant_values=True)
        beira = ~deitada & ((t.x == 0) | (t.x == t.w - 1) | (topo & (t.y == 0)) | ~(ao_lado[:, :-2] & ao_lado[:, 2:]))
        pano = existe & ((quanto(y) if callable(quanto) else quanto) + .2 * (campo(x, y * .3, z, 1.5) - .5) * (not cheio) + .08 * beira > trama(t, lado, cubo))
        if miolo and deitada:
            pano &= (x < miolo[0] + .2) | (x > miolo[1] - .2) | (z < miolo[2] + .2) | (z > miolo[3] - .2)
        t.tons(VEU, 1 + (campo(x, y, z, 2.6, 7) > .56) + (2 - cheio) * beira + (lado == "up") - (lado == "down"), pano)
        if espinha and lado == "south":
            t.tons(VEU, 4 - t.y % 4, (abs(x) < .5) & (t.y % 4 < 2))
    return pinta


def franja(de, ate, largo, desvio):
    """O pano rasgado em tiras de ponta, cada uma de um comprimento, entre as alturas `de` e `ate`."""
    def existe(a, y):
        tira = (a + .07 * (ate - y) * np.sin(y * .8 + desvio * 5)) / largo + desvio
        k = np.floor(tira)
        longo = (np.sin(k * 12.9898 + desvio * 7) * 43758.5453) % 1
        return y > ate - (ate - de) * (.45 + .55 * longo) * (1 - (np.abs(tira - k - .5) * 2) ** 1.8)
    return existe


def fiapo(longo, desvio):
    """Um fiapo solto numa chapa: sai do meio do corpo, abre para fora ondulando e acaba em ponta."""
    def existe(a, y):
        v = (9.5 - y) / longo
        return np.abs(a - 1.2 - 1.3 * v - .4 * np.sin(v * 6 + desvio)) < .14 + 1.25 * np.clip(1 - v, 0, 1) ** .8
    return veu(.5, corte=existe)


def cara(t, lado, cubo):
    """A frente da cabeça: fechada, para o branco dos olhos saltar."""
    x, y, z = onde(t, lado, cubo)
    t.tons(VEU, 1 + ((t.x == 0) | (t.x == t.w - 1)) - (np.hypot(abs(x) - OLHOS[0], y - OLHOS[1]) < 2.1))


def olhos(t, lado, cubo):
    """Dois discos brancos, sem pupila."""
    x, y, _ = onde(t, lado, cubo)
    r = np.hypot(abs(x) - OLHOS[0], y - OLHOS[1])
    t.tons(OLHO, r < 1.12, r < 1.5, luz=True)


def palpebra(t, lado, cubo):
    """Da cor do fundo do olho: em cima da testa ela não aparece, só quando desce por cima do branco."""
    t.cor(VEU[0], t.x >= 0)


def sorriso(t, lado, cubo):
    """De orelha a orelha: uma fileira de dentes que sobe nas pontas."""
    x, y, _ = onde(t, lado, cubo)
    meio = 44.1 + .14 * x * x
    boca = (abs(y - meio) < .68 - .05 * abs(x)) & (abs(x) < 3.9)
    dente = np.floor((x + 4) * D + .01).astype(int) % 3 != 1
    t.cor(VEU[0], boca)
    t.tons(DENTE, abs(y - meio) < .36, boca & dente, luz=True)


def poca(t, lado, cubo):
    """A sombra no chão: mais fechada no meio, de beira torta."""
    x, y, z = onde(t, lado, cubo)
    r, a = np.hypot(x, z), np.arctan2(z, x)
    beira = 6.6 + .9 * np.sin(a * 3 + 1) + .5 * np.sin(a * 7)
    t.tons(VEU, campo(x, 0, z, 2.4, 3) > .5, (r < beira) & (np.interp(r / beira, [0, .55, 1], [.8, .6, .22]) > trama(t, lado, cubo)))


def garra(t, lado, cubo):
    """Um dedo: um risco cheio, com a ponta mais clara."""
    t.tons(VEU, 1 + 2 * (t.x == 0) + (t.y >= t.h - 2))


def braco(y): return np.interp(y, [10, 28, 35], [.44, .54, .82])


def cranio(y): return np.interp(y, [42, 48], [.75, 1])


def corpo(estado="vulto"):
    v, manga, cheia = veu(espinha=True), veu(braco), veu(1, cheio=True)
    cabeca = veu(cranio, cheio=True)
    return [
        osso("root", None, (0, 0, 0)),
        osso("shadow", "root", (0, 0, 0), [c(poca, [-8, 0, -8], [16, .2, 16], down=nada)]),
        osso("body", "root", (0, 9, 0)),
        # o pano de cada trecho fica num osso só dele (waist, ribs, throat): no `sumir` ele achata no lugar e o trecho de cima desce inteiro, sem entortar
        osso("waist", "body", (0, 0, 0), [c(veu(corte=franja(9, 14, 1.35, 2.3)), [-2, 9, -1.5], [4, 7, 3], up=nada, down=nada), c(v, [-2.5, 16, -2], [5, 8, 4], up=nada, down=nada)]),
        *[osso(f"wisp_{n}", "waist", (0, 9.5, 0), [c(fiapo(longo, k * 2.2), [0, 9.5 - longo, -.1], [4, longo, .2], (0, giro, 0), (0, 9.5, 0))]) for k, (n, giro, longo) in enumerate(FIAPOS)],
        osso("chest", "body", (0, 24, 1.5), gira=(10, 0, 0)),     # a dobra é na linha das costas: curvado para a frente, o pano não abre fresta atrás
        osso("ribs", "chest", (0, 24, 0), [
            c(v, [-3.5, 24, -2.5], [7, 6, 4], up=nada, down=nada),
            c(veu(topo=True, espinha=True), [-4.5, 30, -3], [9, 5, 5], up=veu(.9, miolo=(-1.5, 1.5, -2.5, .5)), down=nada)]),
        osso("neck", "chest", (0, 35, -1), gira=(22, 0, 0)),
        osso("throat", "neck", (0, 35, -1), [c(veu(.8), [-1.5, 35, -2.5], [3, 7, 3], up=nada, down=nada)]),
        osso("head", "neck", (0, 42, -1), [
            c(cabeca, [-3, 42, -3.5], [6, 3, 5], north=cara, up=nada, down=veu(.75, miolo=(-1.5, 1.5, -2.5, .5))),
            c(cabeca, [-4, 45, -3.5], [8, 6, 6], north=cara, down=veu(.9, miolo=(-3, 3, -3.5, 1.5)))], (-20, 0, 20)),
        osso("eyes", "head", (0, OLHOS[1], -3.65), [c(olhos, [-4, OLHOS[1] - 1.5, -3.75], [8, 3, .2], south=nada)]),
        osso("brow", "head", (0, 49.7, -3.9), [par(s, palpebra, [.75, 48, -3.98], [3.1, 1.7, .15], [0, 0, 12], south=nada) for s in (1, -1)]),
        osso("grin", "head", (0, 44, -3.7), [c(sorriso, [-4, 42.5, -3.8], [8, 4, .2], south=nada)]),
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "chest", (5.5 * s, 34, -1), [par(s, veu(braco, topo=True), [4.5, 22, -2], [2, 13, 2], down=nada)], (-11, 0, 3 * s)),
            osso(f"forearm_{n}", f"arm_{n}", (5.5 * s, 22, -1), [par(s, manga, [4.5, 10, -2], [2, 12, 2], up=nada, down=nada)], (-6, 0, 0)),
            # a palma fecha a ponta da manga e os três dedos abrem em leque, cada um de um comprimento; o de dentro é o que aponta
            osso(f"hand_{n}", f"forearm_{n}", (5.5 * s, 10, -1), [
                par(s, cheia, [4.5, 8.5, -1.6], [2, 1.5, 1.2], up=nada), silhueta(par(s, garra, [4.6, 1.6, -1.5], [.5, 7, .5], [0, 0, 12], [4.85, 8.6, -1.25], up=nada))]),
            osso(f"fingers_{n}", f"hand_{n}", (5.5 * s, 8.5, -1), [
                silhueta(par(s, garra, [5.25, .6, -1.25], [.5, 8, .5], up=nada)), silhueta(par(s, garra, [5.9, 3.1, -1], [.5, 5.5, .5], [0, 0, -12], [6.15, 8.6, -.75], up=nada))]))]]


ENCARAR, ESPIAR, APONTAR, SORRIR, SUMIR = 4.2, 3.4, 3.0, 2.8, 6.6
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
GIRO = "math.clamp(q.target_y_rotation, -90, 90)"
# o `sumir`: (hora, quanto sobra da cintura e das costelas, quanto o braço abre e o antebraço). Os braços dobram como pernas de aranha na medida em que o ombro
# desce, para as mãos ficarem no chão. A volta é a mesma tabela de trás para a frente, no dobro da pressa: as mãos espalmadas empurram o corpo para fora da poça
DESCE = ((.2, 1, 1, 0, 0), (.5, .85, 1, 30, 19), (.7, .625, 1, 60, 32), (.9, .4, 1, 85, 37), (1.1, .22, 1, 105, 39), (1.3, .04, 1, 120, 47), (1.65, .04, .5, 112, 74), (2, .04, .05, 100, 96))
ESCORRE = ((0, *DESCE[0][1:]), *DESCE, *((6.3 - (t - .2) / 2, *resto) for t, *resto in reversed(DESCE)), (SUMIR, *DESCE[0][1:]))
RENTE, FUNDO = 5.5, 13                                       # quanto o corpo afunda no chão para sobrarem só o topo da cabeça e os olhos, e para não sobrar nada


def movimentos():
    parado = {                                               # quase não se mexe: balança devagar, os fiapos flutuam, e pisca de vez em quando
        "body": {"rotation": [onda(.8, 28), 0, onda(1.2, 21, 40)]}, "chest": {"rotation": [onda(.7, 34, 90), 0, 0]},
        # o pescoço e a cabeça dividem o olhar: juntos viram até de lado, mais do que qualquer outro mob
        "neck": {"rotation": ["q.target_x_rotation * 0.3", f"{GIRO} * 0.4", onda(1, 17)]}, "head": {"rotation": ["q.target_x_rotation * 0.6", f"{GIRO} * 0.6", onda(2.5, 17, -50)]},
        "eyes": {"scale": [1, "math.sin(q.anim_time * 67) > 0.992 ? 0.12 : 1", 1]}, "shadow": {"scale": [onda(.04, 38, 0, 1), 1, onda(.04, 38, 90, 1)]},
        **{f"arm_{n}": {"rotation": [onda(1.5, 26, 60 * s), 0, onda(s, 21, 40)]} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": [onda(2, 26, 120 * s), 0, 0]} for n, s in LADOS},
        **{f"fingers_{n}": {"rotation": [onda(4, 40, 30 * s), 0, 0]} for n, s in LADOS},
        **{f"wisp_{n}": {"rotation": [onda(7, 55, 80 * k), onda(10, 33, 50 * k), onda(9, 41, 60 * k)], "scale": [1, onda(.08, 47, 70 * k, 1), 1]} for k, (n, *_) in enumerate(FIAPOS)}}
    andar = {                                                # desliza sem passo, inclinado, com os braços e os fiapos ficando para trás
        "body": {"rotation": [6, 0, 0], "position": [0, passo(.4, 0, 30), 0]}, "chest": {"rotation": [3, 0, 0]}, "head": {"rotation": [-8, 0, 0]},
        **{f"arm_{n}": {"rotation": [18, 0, 0]} for n, _ in LADOS}, **{f"forearm_{n}": {"rotation": [12, 0, 0]} for n, _ in LADOS}, **{f"fingers_{n}": {"rotation": [14, 0, 0]} for n, _ in LADOS},
        **{f"wisp_{n}": {"rotation": [f"{26 + 4 * k} + {passo(8, 70 * k, 70)}", 0, 0]} for k, (n, *_) in enumerate(FIAPOS)}}
    encarar = {                                              # a cabeça vai caindo para o lado e o pescoço esticando, cada vez mais, bem devagar, e tudo volta num estalo
        "head": {"rotation": chaves((0, O), (1, (0, 0, 12)), (2, (2, 0, 26)), (3, (4, 0, 42)), (3.3, (4, 0, 46)), (3.42, (0, 0, -8)), (3.6, (0, 0, 3)), (3.9, O), (ENCARAR, O)), "position": retas((0, O), (3.3, (0, 2.1, 0)), (3.42, O), (ENCARAR, O))},
        "throat": {"scale": retas((0, UM), (3.3, (1, 1.3, 1)), (3.42, UM), (ENCARAR, UM))},
        "neck": {"rotation": chaves((0, O), (3.3, (0, 0, 12)), (3.42, (0, 0, -3)), (3.7, O), (ENCARAR, O))}, "chest": {"rotation": chaves((0, O), (3.3, (5, 0, 0)), (3.45, (-2, 0, 0)), (3.8, O), (ENCARAR, O))},
        "eyes": {"scale": chaves((0, UM), (3.3, (1.14, 1.14, 1)), (3.45, UM), (ENCARAR, UM))},
        **{f"fingers_{n}": {"rotation": chaves((0, O), (3.3, (26, 0, 0)), (3.42, (-14, 0, 0)), (3.8, O), (ENCARAR, O))} for n, _ in LADOS}}
    # como quem espia de trás de uma árvore. Primeiro a mão do lado dela sobe até a quina, na altura do queixo, com os dedos deitados um em cima do outro (`pega`, com
    # as chaves dobradas para a mão não sair do lugar); depois ele sai de lado (`sai`): o corpo desliza, a espinha dobra um pouco em cada junta, e a cabeça aparece colada na mão

    def pega(v): return chaves((0, O), (.6, v), (.7, v), (2.7, v), (2.8, v), (ESPIAR, O))

    def sai(v): return chaves((0, O), (.4, O), (1.05, v), (2.4, v), (3, O), (ESPIAR, O))

    espiar = {                                               # o ombro sobe junto com o braço, e a poça vai atrás do corpo, pela metade
        "arm_right": {"rotation": pega((-34, 0, 0)), "position": pega((0, 4, 0))}, "forearm_right": {"rotation": pega((-169, 0, 13.5))}, "hand_right": {"rotation": pega((135, 22, -56))},
        "body": {"position": sai((6, 0, 0)), "rotation": sai((0, 0, 6))}, "chest": {"rotation": sai((0, 0, 8))}, "neck": {"rotation": sai((0, 0, 12))}, "head": {"rotation": sai((0, 0, -6))},
        "arm_left": {"rotation": sai((0, 0, -12))}, "forearm_left": {"rotation": sai((-28, 0, 0))}, "shadow": {"position": sai((3, 0, 0))},
        **{f"wisp_{n}": {"rotation": chaves((0, O), (.4, O), (1.05, (0, 0, -24)), (1.4, (0, 0, -10)), (2.4, (0, 0, -12)), (3, (0, 0, 8)), (ESPIAR, O))} for n, *_ in FIAPOS}}
    treme = [(1 + .15 * k, (8 + (1.5 if k % 2 else -1.5), 0, 0)) for k in range(8)]
    apontar = {                                              # ergue o braço comprido, devagar, e aponta para você: os outros dedos dobram para baixo da mão e o indicador fica
        "arm_right": {"rotation": chaves((0, O), (.9, (-82, 0, 0)), (2.2, (-80, 0, 0)), (APONTAR, O))}, "forearm_right": {"rotation": chaves((0, O), (.9, (8, 0, 0)), *treme, (2.2, (8, 0, 0)), (APONTAR, O))},
        "fingers_right": {"rotation": chaves((0, O), (.5, O), (.9, (125, 0, 0)), (2.2, (125, 0, 0)), (2.6, O), (APONTAR, O))},
        "body": {"rotation": chaves((0, O), (.9, (0, -12, 0)), (2.2, (0, -12, 0)), (APONTAR, O))}, "chest": {"rotation": chaves((0, O), (.9, (4, 0, 0)), (2.2, (4, 0, 0)), (APONTAR, O))},
        "head": {"rotation": chaves((0, O), (.9, (6, 0, 8)), (2.2, (6, 0, 10)), (APONTAR, O))}}
    ri = [(1.3 + .12 * k, (1.6 if k % 2 else -1.6, 0, 0)) for k in range(7)]
    sorrir = {                                               # abaixa a cabeça, e quando levanta o sorriso abre do meio para as pontas; os ombros sacodem sem som
        "grin": {"scale": retas((0, SOME), (.6, SOME), (.61, (.05, .4, 1)), (1, (1.12, 1, 1)), (1.15, UM), (SORRIR, UM)), "position": retas((0, (0, 0, 1.5)), (.6, (0, 0, 1.5)), (.61, O), (SORRIR, O))},
        "brow": {"scale": retas((0, (1, .05, 1)), (.5, (1, .05, 1)), (1.1, UM), (SORRIR, UM))},
        "head": {"rotation": chaves((0, O), (.5, (14, 0, -10)), (1.1, (-6, 0, 8)), (2.2, (-8, 0, 12)), (SORRIR, O))}, "chest": {"rotation": chaves((0, O), (.5, (4, 0, 0)), (1.1, O), *ri, (2.3, O), (SORRIR, O))}}
    arregalado, fechado, nivela = (1.12, 1.12, 1), (1, .06, 1), (-12, 0, -20)
    sumir = {                                                # escorre para dentro da poça de baixo para cima, com as mãos espalmadas no chão, e os braços são puxados para dentro dela; a cabeça endireita e
        # afunda até sobrarem os olhos, rentes ao chão, que piscam, fecham e vão por último. Na volta os olhos acendem primeiro. O que afundou fica embaixo do chão: só a poça (filha de root) continua em cima
        "waist": {"scale": retas(*((t, (1, a, 1)) for t, a, *_ in ESCORRE))}, "chest": {"position": retas(*((t, (0, -24 * (1 - a), 0)) for t, a, *_ in ESCORRE))},
        "ribs": {"scale": retas(*((t, (1, b, 1)) for t, _, b, *_ in ESCORRE))}, "neck": {"position": retas(*((t, (0, -11 * (1 - b), 0)) for t, _, b, *_ in ESCORRE))},
        "throat": {"scale": retas((0, UM), (2, UM), (2.5, (1, .05, 1)), (5.25, (1, .05, 1)), (5.4, UM), (SUMIR, UM))},
        "head": {"position": retas((0, O), (2, O), (2.5, (0, -6.65, 0)), (5.25, (0, -6.65, 0)), (5.4, O), (SUMIR, O)),
                 "rotation": chaves((0, O), (1.3, O), (2.4, nivela), (2.5, nivela), (5.3, nivela), (5.4, nivela), (6.2, O), (SUMIR, O))},
        "body": {"position": retas((0, O), (2.5, O), (3, (0, -RENTE, 0)), (3.8, (0, -RENTE, 0)), (4.1, (0, -FUNDO, 0)), (4.85, (0, -FUNDO, 0)), (5, (0, -RENTE, 0)), (5.15, (0, -RENTE, 0)), (5.3, O), (SUMIR, O))},
        "eyes": {"scale": retas((0, UM), (1.3, arregalado), (3.17, arregalado), (3.22, (1.12, .1, 1)), (3.3, arregalado), (3.6, arregalado), (3.8, fechado), (5, fechado), (5.12, arregalado), (5.4, arregalado), (6.3, UM), (SUMIR, UM))},
        **{f"forearm_{n}": {"rotation": retas(*((t, (0, 0, (g - h) * s)) for t, *_, g, h in ESCORRE))} for n, s in LADOS},
        **{f"arm_{n}": {"rotation": retas(*((t, (0, 0, -g * s)) for t, *_, g, _ in ESCORRE)), "position": retas(*((t, (0, -10 * (1 - b), 0)) for t, _, b, *_ in ESCORRE)),
                        "scale": retas((0, UM), (2, UM), (2.5, SOME), (5.15, SOME), (5.4, UM), (SUMIR, UM))} for n, s in LADOS},
        "shadow": {"scale": retas((0, UM), (1.3, (1.25, 1, 1.25)), (2.5, (1.5, 1, 1.5)), (4.1, (1.5, 1, 1.5)), (4.45, (.35, 1, .35)), (4.6, (.35, 1, .35)), (4.85, (1.4, 1, 1.4)), (6.3, UM), (SUMIR, UM))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "encarar": gesto(ENCARAR, encarar), "espiar": gesto(ESPIAR, espiar), "apontar": gesto(APONTAR, apontar), "sorrir": gesto(SORRIR, sorrir), "sumir": gesto(SUMIR, sumir)}


MOB = Mob(
    nome="vulto_da_sombra", titulo={"pt_BR": "Vulto da Sombra", "en_US": "Shadow Watcher"}, corpo=corpo, movimentos=movimentos, densidade=D, estados=("vulto", "visto"),
    faz="Um vulto transparente que fica parado na sombra, encarando você. Quando ele sorri e aponta, a lua de sangue vai começar.", no_estado={"sorrir": "visto"}, esconde={"vulto": ("grin", "brow")},
    acoes={"encarar": (ENCARAR, "minecraft:ender_eye"), "espiar": (ESPIAR, "minecraft:spyglass"), "apontar": (APONTAR, "minecraft:arrow"), "sorrir": (SORRIR, "minecraft:carved_pumpkin"), "sumir": (SUMIR, "minecraft:ink_sac")},
    melhor={"encarar": .76, "espiar": .5, "apontar": .5, "sorrir": .6, "sumir": .51}, ovo=("#14122A", "#F2F4FF"), caixa=(.8, 2.9), limites=(5, 4, 1.6), vida=30)
