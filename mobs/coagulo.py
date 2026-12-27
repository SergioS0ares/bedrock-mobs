"""Coágulo: uma bola de carne torta que flutua na altura da cabeça, pingando sangue, e cospe de longe.

A bola são caixas cruzadas, cada uma empurrada para um lado, com caroços de tamanhos desiguais grudados por fora: cada caroço é um osso, para pulsar atrasado.
A pele é pintada pelo lugar no corpo: rosa e esticada em cima, vermelho-escura e molhada embaixo, com as veias roxas passando de uma peça para a outra.
Não tem olho: a cara dele é o bico franzido, um funil caído para a frente. O furo é de verdade, e a carne acesa do fundo só sobe e enche ele na hora de cuspir.

Quem incha e murcha é o osso `flesh`. O osso quebrado fica no `body`, que só sobe, desce e gira: ele é duro, e não estica junto com a carne; a ferida em
volta dele (`wound`) é da carne. O que se solta dele não pode herdar o balanço nem a batida: a gota da barriga (`drip`), as duas que caem no pingar (`fall_*`)
e a cusparada (`glob`) descansam dentro do miolo, penduradas no `plumb`, que só boia e vira para os lados com o corpo. A cusparada ainda passa pelo `aim`, que
levanta e abaixa com o olhar: ela sai reta de onde o bico aponta."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, passo, retas, sempre, silhueta
from .tinta import OSSO, cacos, campo, nada, onde

CARNE = [(40, 6, 14), (68, 10, 20), (98, 16, 26), (130, 26, 36), (162, 44, 52), (192, 72, 80), (216, 108, 112), (234, 146, 144), (248, 190, 182)]
VEIA = [(48, 16, 62), (80, 30, 102), (116, 54, 144)]
LABIO = [(46, 8, 30), (78, 16, 46), (112, 30, 62), (146, 50, 80), (178, 80, 104)]
SANGUE = [(96, 0, 10), (150, 6, 16), (196, 18, 24), (232, 52, 48), (255, 150, 140)]
ACESO = [(124, 4, 16), (200, 18, 28), (255, 66, 54)]          # a carne acesa por dentro: vermelha, sem amarelo, para não virar fornalha
REMENDO = [(112, 92, 84), (146, 122, 108), (178, 154, 134), (204, 184, 160), (226, 210, 188)]
LINHA = (30, 18, 22)
MEIO, BICO, LADO = 20, 15, 2.7                                # a altura do meio da bola, a do bico, e a que distância do meio descansam as gotas ajudantes
QUEBRA, TORTO = (7.5, MEIO + 1.5, 1.5), (-14, 0, 58)         # de onde o osso quebrado sai do flanco, e o giro dele


def pele(t, lado, cubo, vinco=0):
    """A pele da bola: o tom sobe com a altura, as veias são as divisas dos cacos, e nas costas tem uma cicatriz costurada. `vinco`: onde ela afunda."""
    x, y, z = onde(t, lado, cubo)
    fino, largo = campo(x, y, z, 2.1, 3), campo(x, y, z, 5.5, 9)
    alto = y - MEIO + (largo - .5) * 6
    i = 2 + (alto > -5.5) + (alto > -2.5) + (alto > 1) + (alto > 4.5) + (fino > .7) - (fino < .28) + (lado == "up") - (lado == "down") - 2 * vinco
    if lado not in ("up", "down"):
        i = i - (t.y == t.h - 1) - ((campo(x, y * .12, z, 1.1, 50) > .7) & (alto < -1))      # a dobra embaixo de cada gomo, e o sangue que escorre
    t.tons(CARNE, i)
    t.tons(CARNE, 8, ((largo > .66) & (alto > 3) & (fino > .42)) | ((lado == "up") & (np.hypot(x + 2.4, z - 1.2) < 1.8)))      # o brilho da pele esticada
    t.tons(CARNE, i + 3, (alto < -4) & (campo(x, y, z, 1.1, 30) > .78))      # embaixo, molhado
    d, _ = cacos(x, y, z, 7)
    t.tons(VEIA, 1 + (alto > 1), (d < .26 - .12 * (lado == "up")) & (campo(x, y, z, 6, 17) > .45))      # em cima mais finas: a face deitada pegaria a divisa inteira
    if lado == "south" and cubo["size"][2] > 12:             # só nas caixas que vão até as costas
        corte = y - (MEIO + .5 + .45 * x)
        t.cor(LINHA, (abs(corte) < 1.3) & (np.floor(x) % 2 == 0) & (abs(x + .5) < 4.6))
        t.cor(CARNE[0], (abs(corte) < .3) & (abs(x + .5) < 5))


def caroco(t, lado, cubo):
    """Um caroço: a mesma pele, dois tons mais escura dos lados e embaixo, onde ele afunda na bola, com o brilho no canto de cima. É o que faz ele ler como inchaço."""
    de_lado = lado not in ("up", "down")
    pele(t, lado, cubo, ((t.x == 0) | (t.x == t.w - 1) | (t.y == t.h - 1) & (t.h > 8)) & de_lado)      # no caroço baixo do topo o vinco não vai embaixo: no rosa, virava um olho fechado
    if lado != "down":
        t.cor(CARNE[8], t.caixa(2, 1, 3, 1) | t.caixa(2, 2, 1, 1))


def coalho(t, lado, cubo):
    """Sangue coalhado: a cusparada, e a carne rasgada em volta do osso."""
    t.tons(CARNE, 1 + (t.ruido(2) > .5) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 6:
        t.cor(CARNE[0], t.beira() == 0)
        t.cor(CARNE[5], t.caixa(1, 1, 2, 1))


def gota(t, lado, cubo):
    """Uma gota de sangue: escura embaixo e de um lado, e na barriga dela um ponto de brilho só."""
    t.tons(SANGUE, 2 - (t.y == t.h - 1) - (t.x == t.w - 1) + (lado == "up") - (lado == "down"))
    if t.w >= 4 and lado not in ("up", "down"):
        t.cor(SANGUE[4], t.caixa(1, 1, 1, 1))


def veia(t, lado, cubo):
    t.tons(VEIA, 1 + (t.x == t.w // 2) - (t.ruido(2) < .3))


def labio(t, lado, cubo):
    """O bico franzido: as rugas correm ao comprido e, de frente, fecham em X no furo. Cada degrau do funil é mais claro na boca e escuro onde encosta no de trás."""
    x, y, z = onde(t, lado, cubo)
    if lado == "north":
        dx, dy = abs(x), abs(y - BICO)
        t.tons(LABIO, 3 - 2 * (abs(dx - dy) < .5))
        t.cor(LABIO[0], np.maximum(dx, dy) < 1)              # o fundo do furo
    else:
        em_volta = x if lado in ("up", "down") else y - BICO
        t.tons(LABIO, 2 - (np.floor(em_volta * 2) % 3 == 0) + (z < z.min() + .5) - (z > z.max() - .5) + (lado == "up") - (lado == "down"))


def goela(t, lado, cubo):
    """As paredes do furo, por dentro."""
    t.cor(LABIO[0], t.y >= 0)


def lume(t, lado, cubo):
    """A carne acesa do fundo do bico. Parado, só a fileira de cima aparece no pé do furo: uma fresta vermelha."""
    t.tons(ACESO, 1 + (t.y == 1) - (t.y == 2) - ((t.x == 0) | (t.x == t.w - 1)), luz=True)


def remendo(t, lado, cubo):
    """Um remendo de pele morta, cinza-amarelada, com os pontos da costura atravessando a beira."""
    t.tons(REMENDO, 2 + (t.ruido(3) > .5) - (t.ruido(2) < .25) + (lado == "up"))
    volta = np.where(t.beira() == np.minimum(t.x, t.w - 1 - t.x), t.y, t.x)
    t.cor(REMENDO[0], t.beira() == 0)
    t.cor(LINHA, (t.beira() < 3) & (volta % 3 == 1))


def fratura(t, lado, cubo):
    """O osso quebrado: riscado ao comprido, com uma rachadura descendo da quebra."""
    t.tons(OSSO, 4 + (t.ruido(1.2, 5) > .55) - (t.ruido(4) < .3) - (t.x == 0))
    if lado in ("north", "south") and t.h > 12:
        t.cor(OSSO[1], (t.x == 3 + (t.y // 4) % 2) & (t.y < 15))


def miolo(t, lado, cubo):
    """Onde o osso partiu: o miolo poroso e escuro, com a casca clara em volta."""
    t.tons(OSSO, (t.grao() > .5) + 3 * (t.beira() == 0))


BOLA = (                                                     # a bola: caixas cruzadas, cada uma empurrada para um lado (x, y e z, de onde até onde, a partir do meio)
    (-7.4, 9.6, -5.1, 7.3, -4.9, 3.7), (-9.8, 7.2, -5.4, 2.8, -5.7, 7.2), (-7.7, 5.3, -7.4, 9, -3.5, 4.6), (-3, 5.4, -8.7, 7.9, -7.6, 5.2), (-5.7, 7.4, -2.7, 5.1, -7.2, 9.6), (-5.2, 3, -7.5, 4.8, -9, 7.8),
    (-5.4, 5.5, -5.3, 5.4, -5.5, 5.3), (-4.9, 4.3, -10.6, -7, -4.2, 5), (-3.4, 2, -12, -10.2, -2.2, 2.8))      # as três últimas: o miolo, a barriga e o caroço de baixo dela
RAIZ = MEIO - 10                                             # as veias saem todas da barriga, em volta do caroço de baixo
VEIAS = ((-.5, 4.2, 6.6, -1.3, .6), (3.4, -2.4, 3.8, 1, -.9), (-4, -1.4, 2.4, -.5, -.6), (2.6, 3.5, 1.3, .3, .4))      # x, z, o comprimento, e para onde ela dobra no meio. Nenhuma faz par com outra: duas iguais viravam pernas
CAROCOS = {                                                  # os caroços grudados na bola: canto, tamanho e giro. Um tumor no ombro da frente, um caído atrás, e dois pequenos
    "lump_shoulder": ([2, MEIO + 1, -10.4], [8.4, 7.8, 8.4], (6, 14, -9)), "lump_rump": ([-11, MEIO - 10.8, 3], [7, 6.6, 7], (-8, 0, 10)),
    "lump_crown": ([-6.5, MEIO + 7, .8], [4.4, 3, 4.2], (0, 14, 6)), "lump_hip": ([6.2, MEIO - 8.6, -3.4], [4.4, 4.2, 4.6], (-6, 0, 8))}


def _veia(i, x, z, longo, dx, dz):
    """Uma veia pendurada: o pedaço de cima sai torto da barriga, o de baixo cai a prumo, e na ponta fica a gota em lágrima, o pescoço e a barriga.
    As quatro ficam no corpo de longe: são elas que fazem ele pingar na silhueta."""
    cima, ponta = longo * .5, RAIZ - longo
    torto = float(np.hypot(cima, np.hypot(dx, dz)))
    gira = (float(np.degrees(np.arcsin(dz / torto))), 0, -float(np.degrees(np.arctan2(dx, cima))))
    return [
        osso(f"vein_{i}", "flesh", (x, RAIZ, z), [
            silhueta(c(veia, [x - .6, RAIZ - torto, z - .6], [1.2, torto + .6, 1.2], gira, (x, RAIZ, z), up=nada)), silhueta(c(veia, [x + dx - .5, ponta, z + dz - .5], [1, longo - cima + .4, 1]))]),
        osso(f"drop_{i}", f"vein_{i}", (x + dx, ponta + .3, z + dz), [detalhe(c(gota, [x + dx - .5, ponta - 1, z + dz - .5], [1, 1, 1])), silhueta(c(gota, [x + dx - 1, ponta - 3.2, z + dz - 1], [2, 2.4, 2]))])]


def _ponta(i):
    """O meio da gota da veia `i`, parada."""
    x, z, longo, dx, dz = VEIAS[i]
    return x + dx, RAIZ - longo - 2, z + dz


def corpo(estado="normal"):
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, MEIO, 0)),
        osso("flesh", "body", (0, MEIO, 0), [
            *[c(pele, [x0, MEIO + y0, z0], [x1 - x0, y1 - y0, z1 - z0]) for x0, x1, y0, y1, z0, z1 in BOLA],
            detalhe(c(remendo, [-10.1, MEIO - 4.6, -5.7], [.3, 6, 5.9])), detalhe(c(remendo, [-9.8, MEIO - 4.6, -6], [4.3, 6, .3]))]),      # o remendo dobra a quina
        *[osso(n, "flesh", [a + b / 2 for a, b in zip(de, tam)], [c(caroco, de, tam, gira)]) for n, (de, tam, gira) in CAROCOS.items()],
        osso("wound", "flesh", QUEBRA, [detalhe(c(coalho, [5.2, MEIO + 3.4, -.8], [4.6, 1.8, 4.6]))], TORTO),
        osso("horn", "body", QUEBRA, [
            silhueta(c(fratura, [5.8, MEIO - 2.5, -.2], [3.4, 12.5, 3.4], up=miolo)), silhueta(c(fratura, [5.8, MEIO + 10, -.2], [1.5, 2.6, 3.4], up=miolo, west=miolo)),
            detalhe(c(fratura, [5.8, MEIO + 12.6, .6], [.8, 1.8, 1.6]))], TORTO),
        osso("spout", "flesh", (0, BICO, -8), [                 # um funil: a base larga, o tubo, e o lábio em quatro peças em volta do furo
            c(labio, [-4, BICO - 4, -11], [8, 8, 3.8]), c(labio, [-3, BICO - 3, -14], [6, 6, 3.2]),
            c(labio, [-2.5, BICO + 1, -15.6], [5, 1.5, 1.8], down=goela), c(labio, [-2.5, BICO - 2.5, -15.6], [5, 1.5, 1.8], up=goela), *[silhueta(p) for p in dois(labio, [1, BICO - 1, -15.6], [1.5, 2, 1.8], east=goela)],
            detalhe(c(gota, [.4, BICO - 4.1, -15.2], [1, 1.6, 1]))], (15, 0, 0)),
        osso("throat", "spout", (0, BICO - 1.2, -14.6), [c(lume, [-1, BICO - 1.9, -14.75], [2, 1.4, .3], south=nada)]),      # quase toda dentro do lábio de baixo
        *[b for i, v in enumerate(VEIAS) for b in _veia(i, *v)],
        osso("plumb", "root", (0, MEIO, 0)), osso("aim", "plumb", (0, MEIO, 0)),
        osso("glob", "aim", (0, MEIO, 0), [c(coalho, [-1.6, MEIO - 1.6, -2.6], [3.2, 3.2, 3.2]), c(coalho, [-.8, MEIO - .8, .4], [1.6, 1.6, 2.2])]),
        osso("drip", "plumb", (-.7, MEIO, .3), [c(gota, [-1.7, MEIO - 14.3, -.7], [2, 2.4, 2])]),      # o pivô no miolo: encolhida, ela vai parar lá dentro
        *[osso(f"fall_{k}", "plumb", (s * LADO, MEIO, 0), [c(gota, [s * LADO - 1, MEIO - 1.2, -1], [2, 2.4, 2])]) for k, s in enumerate((1, -1))]]


PULSAR, PINGAR, CUSPIR, MORTE = 2.4, 3.0, 2.2, 2.6
SOLTA = -1.2                                                 # quanto a gota esticada e o corpo espremido descem a ponta da veia na hora de soltar
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)


def goteja(sobe, volta=4.2):
    """No parado, uma gota só dele: sai fina de baixo do caroço da barriga, engorda, cai reta e some. As das veias ficam para o pingar, para as duas quedas não somarem.
    Quem leva ela do miolo até a barriga é o tamanho em y, que cresce em volta do pivô lá em cima: com menos de 0,84 ela ainda está dentro da carne.
    `sobe`: quanto o corpo abaixa o bico. O caroço de baixo, 12 abaixo do meio, vai para trás junto, e ela nasce embaixo dele."""
    t = f"math.mod(q.anim_time, {volta})"
    cresce, cai, sumiu = f"math.clamp({t} * 0.7 - 0.4, 0, 1)", f"math.max(0, {t} - {volta - .7})", f"{t} > {volta - .04}"
    largo = f"{sumiu} ? 0.05 : 0.05 + {cresce} * 0.95"
    return {"position": [0, f"{cai} * {cai} * -45", f"math.sin({sobe}) * 12"], "scale": [largo, f"({t} < 0.5 || {sumiu}) ? 0.05 : 0.8 + {cresce} * 0.2", largo]}


def batida(quanto, atraso=0, base=0):
    """O coração: duas batidas juntas e uma pausa, a cada 1,6 s."""
    a = f"q.anim_time * 225 - {atraso}"
    return f"{base} + math.max(0, math.sin({a})) * math.max(0, math.sin(({a}) * 3)) * {quanto * 1.8}"


def movimentos():
    fora = [(float(np.sign(x + .7)), float(np.sign(z - .3))) for x, z, *_ in VEIAS]      # para que lado cada veia pula: para longe do caroço de baixo
    veias = range(len(VEIAS))
    boia, sobe, vira = onda(1.3, 75), "q.target_x_rotation * 0.35", "math.clamp(q.target_y_rotation, -50, 50) * 0.5"
    parado = {                                               # boia devagar, com o coração batendo, as veias balançando e uma gota caindo da barriga
        "body": {"position": [0, boia, 0], "rotation": [f"{onda(2.5, 48)} + {sobe}", vira, onda(3, 37, 40)]},
        "plumb": {"position": [0, boia, 0], "rotation": [0, vira, 0]}, "aim": {"rotation": [sobe, 0, 0]},      # o olhar do corpo, sem o balanço: o prumo vira, a mira levanta
        "flesh": {"scale": [batida(.08, 0, 1)] * 3}, **{n: {"scale": [batida(.14, 50 + 25 * k, 1)] * 3} for k, n in enumerate(CAROCOS)},
        "spout": {"scale": [batida(-.07, 30, 1), batida(-.07, 30, 1), batida(.1, 30, 1)]},
        **{f"vein_{i}": {"rotation": [f"{onda(7, 85, 70 * i)} + {batida(5 * sz, 40)} - {sobe}", 0, f"{onda(6, 63, 50 * i)} + {batida(-5 * sx, 40)}"]} for i, (sx, sz) in enumerate(fora)},      # penduradas: ficam a prumo quando ele olha para cima
        "drip": goteja(sobe)}
    andar = {                                                # deita para a frente e as veias ficam para trás; a gota da barriga acompanha o caroço de baixo
        "body": {"rotation": [18, 0, 0], "position": [0, passo(.7, 0, 50), 0]}, "drip": {"position": [0, .6, 3.7]}, **{f"vein_{i}": {"rotation": [f"30 + {passo(9, 70 * i, 50)}", 0, 0]} for i in veias}}

    bate = (.3, .95, 1.6)

    def pulso(aperta, incha, antes=0):
        return chaves((0, UM), *[p for t in bate for p in ((t + antes - .14, aperta), (t + antes + .06, incha), (t + antes + .3, UM))], (PULSAR, UM))
    pulsar = {                                               # três batidas fortes: aperta, incha de uma vez, e as veias encolhem com um tranco
        "body": {"rotation": chaves((0, O), *[(t + .06, (-4, 0, 3 - 6 * (k % 2))) for k, t in enumerate(bate)], (2.1, O), (PULSAR, O))}, "flesh": {"scale": pulso((.9, .92, .9), (1.2, 1.15, 1.2))},
        **{n: {"scale": pulso((1.22, 1.22, 1.22), (.86, .86, .86), .05 * k)} for k, n in enumerate(CAROCOS)}, "spout": {"scale": pulso((.8, .8, 1.15), (1.25, 1.25, .9))},
        **{f"vein_{i}": {"rotation": chaves((0, O), *[p for t in bate for p in ((t - .1 + .03 * i, (-4 * sz, 0, 4 * sx)), (t + .1 + .03 * i, (10 * sz, 0, -10 * sx)), (t + .36 + .03 * i, (-3 * sz, 0, 3 * sx)))], (2.25, O), (PULSAR, O)),
                         "scale": pulso((1, 1.12, 1), (1, .75, 1), .03 * i)} for i, (sx, sz) in enumerate(fora)},
        **{f"drop_{i}": {"scale": chaves((0, UM), *[p for t in bate for p in ((t + .12, (.8, 1.4, .8)), (t + .36, (1.1, .9, 1.1)))], (2.2, UM), (PULSAR, UM))} for i in veias}}

    solta, fino = (.4, .7, 1.1, 1.4), (.8, 1.5, .8)           # quando cada gota se solta, da veia mais comprida para a mais curta, e a gota esticada

    def cai(k):
        """Uma gota ajudante, que serve a duas veias: pula do miolo para a ponta na hora em que a gota de lá se solta, cai reta um bloco e meio, some e volta."""
        anda, cresce = [(0, O)], [(0, UM)]
        for i in (k, k + 2):
            t0, (x, y, z) = solta[i] + .08, _ponta(i)
            de = (x - (LADO, -LADO)[k], y - MEIO + SOLTA, z)
            anda += [(t0, O), (t0 + .01, de), *[(t0 + .01 + .55 * u, (de[0], de[1] - 24 * u * u, de[2])) for u in (.25, .5, .75, 1)], (t0 + .57, (de[0], de[1] - 24, de[2])), (t0 + .58, O)]
            cresce += [(t0, UM), (t0 + .01, fino), (t0 + .52, fino), (t0 + .56, SOME), (t0 + .58, SOME), (t0 + .59, UM)]
        return {"position": retas(*anda, (PINGAR, O)), "scale": retas(*cresce, (PINGAR, UM))}
    pingar = {                                               # se espreme, e as gotas esticam e se soltam uma depois da outra; no lugar de cada uma nasce outra
        "body": {"position": chaves((0, O), (.4, (0, -1, 0)), (1.4, (0, -1, 0)), (2, (0, .6, 0)), (PINGAR, O))}, "flesh": {"scale": chaves((0, UM), (.4, (1.06, .92, 1.06)), (1.4, (1.05, .93, 1.05)), (2, (.98, 1.03, .98)), (PINGAR, UM))},
        **{f"vein_{i}": {"scale": chaves((0, UM), (t0 - .3, UM), (t0, (1, 1.3, 1)), (t0 + .16, (1, .82, 1)), (t0 + .4, (1, 1.08, 1)), (t0 + .7, UM), (PINGAR, UM))} for i, t0 in enumerate(solta)},
        **{f"drop_{i}": {"scale": retas((0, UM), (t0 - .3, UM), (t0, (.7, 1.9, .7)), (t0 + .08, fino), (t0 + .16, SOME), (t0 + .5, SOME), (t0 + 1, (1.15, 1.15, 1.15)), (t0 + 1.2, UM), (PINGAR, UM))} for i, t0 in enumerate(solta)},
        **{f"fall_{k}": cai(k) for k in (0, 1)}}

    voo = [(.84, (0, -8.2, -21)), (.92, (0, -8.6, -29)), (1.02, (0, -9.1, -39)), (1.16, (0, -10, -52)), (1.3, (0, -12.2, -64))]      # a cusparada, no espaço da mira: sai da boca e vai reta para onde o bico aponta, caindo um pouco no fim
    cuspir = {                                               # incha, murcha de uma vez, o furo acende inteiro e a cusparada voa
        "body": {"rotation": chaves((0, O), (.75, (-14, 0, 0)), (.86, (10, 0, 0)), (1.2, (-5, 0, 0)), (1.6, (2, 0, 0)), (CUSPIR, O)), "position": chaves((0, O), (.75, (0, 1, 2.5)), (.86, (0, 0, -3)), (1.12, (0, 0, 3)), (1.6, (0, 0, -.5)), (CUSPIR, O))},
        "flesh": {"scale": chaves((0, UM), (.35, (1.1, 1.1, 1.1)), (.75, (1.24, 1.2, 1.2)), (.86, (.82, .86, .92)), (1.15, (1.05, 1.04, 1.03)), (1.5, (.98, .98, .98)), (CUSPIR, UM))},
        **{n: {"scale": chaves((0, UM), (.75, (1.15, 1.15, 1.15)), (.88, (.8, .8, .8)), (1.2, (1.08, 1.08, 1.08)), (CUSPIR, UM))} for n in CAROCOS},
        "spout": {"scale": chaves((0, UM), (.6, (.78, .78, .9)), (.76, (.74, .74, .9)), (.85, (1.38, 1.38, 1.5)), (1.1, (1.2, 1.2, 1.25)), (1.5, (.95, .95, 1)), (CUSPIR, UM))},
        "throat": {"position": retas((0, O), (.8, O), (.84, (0, 1.2, 0)), (1.2, (0, 1.2, 0)), (1.55, O), (CUSPIR, O)), "scale": retas((0, UM), (.8, UM), (.84, (1, 1.43, 1)), (1.2, (1, 1.43, 1)), (1.55, UM), (CUSPIR, UM))},
        **{f"vein_{i}": {"rotation": chaves((0, O), (.75, (-16, 0, 0)), (.9, (34, 0, 0)), (1.2, (-22, 0, 0)), (1.55, (10, 0, 0)), (1.9, O), (CUSPIR, O))} for i in veias},
        **{f"fall_{k}": {"scale": retas((0, UM), (.74, UM), (.78, SOME), (1.05, SOME), (1.12, UM), (CUSPIR, UM))} for k in (0, 1)},      # no aperto, o miolo fica menor que elas
        "glob": {"position": retas((0, O), (.83, O), *voo, (1.36, voo[-1][1]), (1.37, O), (CUSPIR, O)),
                 "scale": retas((0, UM), (.83, UM), (.84, (.8, .8, 1.2)), (.92, (1.5, 1.5, 1.9)), (1.3, (1.3, 1.3, 1.5)), (1.36, SOME), (1.5, SOME), (1.6, UM), (CUSPIR, UM))}}

    queda = ((0, O), (.2, (0, 1, 0)), (.5, (3, 2, 1)), (.8, (-3, 1, -1)), (1.1, (2.5, -1, 1)), (1.4, (-1, -5, 0)), (1.75, (0, -15.6, 0)), (1.95, (0, -14.8, 0)), (2.2, (0, -15.2, 0)), (MORTE, (0, -15.2, 0)))
    morte = {                                                # fura: sai soprando de um lado para o outro, murcha e cai mole, sem sangue nas veias, com o osso tombado no chão e o bico apagado
        "body": {"position": chaves(*queda), "rotation": chaves((0, O), (.5, (0, 0, 16)), (.8, (-8, 0, -18)), (1.1, (6, 0, 12)), (1.4, (0, 0, -6)), (1.75, O), (MORTE, O))},
        "flesh": {"scale": chaves((0, UM), (.2, (1.14, 1.14, 1.14)), (.5, (.9, .84, .9)), (.9, (.8, .66, .8)), (1.3, (.86, .5, .86)), (1.7, (1.05, .36, 1.05)), (1.95, (1.14, .3, 1.14)), (2.2, (1.1, .33, 1.1)), (MORTE, (1.12, .32, 1.12)))},
        **{n: {"scale": chaves((0, UM), (.2, (1.15, 1.15, 1.15)), (1.3, (.7, .6, .7)), (1.9, (.62, .2, .62)), (MORTE, (.62, .2, .62)))} for n in CAROCOS},      # os caroços esvaziam para dentro da pele
        "spout": {"scale": chaves((0, UM), (.3, (1.3, 1.3, 1.4)), (1.3, (.9, .7, .8)), (MORTE, (.85, .55, .6)))}, "throat": {"position": retas((0, O), (.9, O), (1.3, (0, -.55, 0)), (MORTE, (0, -.55, 0)))},
        "horn": {"position": chaves((0, O), (.9, (0, -1.5, 0)), (1.7, (2, -3.2, 0)), (MORTE, (2, -3.2, 0))), "rotation": chaves((0, O), (.9, (0, 0, 6)), (1.7, (0, 0, 32)), (1.95, (0, 0, 40)), (MORTE, (0, 0, 36)))},
        "wound": {"scale": retas((0, UM), (.9, UM), (1.7, (.3, .3, .3)), (MORTE, (.3, .3, .3)))},      # a ferida afunda na carne quando o osso tomba
        "plumb": {"position": chaves(*queda)}, **{o: {"scale": retas((0, UM), (.1, SOME), (MORTE, SOME))} for o in ("glob", "drip", "fall_0", "fall_1")},      # o que mora no miolo desce junto com ele
        **{f"drop_{i}": {"scale": retas((0, UM), (.9, UM), (1.3, SOME), (MORTE, SOME))} for i in veias},
        **{f"vein_{i}": {"rotation": chaves((0, O), (.5, (20 * sz, 0, -20 * sx)), (1.4, (-20 * sz, 0, 20 * sx)), (1.8, (76 * sz, 0, -76 * sx)), (2.1, (66 * sz, 0, -66 * sx)), (MORTE, (70 * sz, 0, -70 * sx)))} for i, (sx, sz) in enumerate(fora)}}
    return {"parado": sempre(parado), "andar": sempre(andar), "pulsar": gesto(PULSAR, pulsar), "pingar": gesto(PINGAR, pingar), "cuspir_longe": gesto(CUSPIR, cuspir), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="coagulo", titulo={"pt_BR": "Coágulo", "en_US": "Blood Clot"}, corpo=corpo, movimentos=movimentos,
    faz="Uma bola de carne que flutua na altura da cabeça, pingando sangue. Não chega perto: cospe um coágulo escuro de longe.",
    acoes={"pulsar": (PULSAR, "minecraft:beef"), "pingar": (PINGAR, "minecraft:redstone"), "cuspir_longe": (CUSPIR, "minecraft:rotten_flesh"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"pulsar": .44, "pingar": .335, "cuspir_longe": .44, "morte": .97}, ovo=("#A22C34", "#50246A"), caixa=(1.2, 1.8), limites=(9, 4.5, .5), vida=16, voa=True)
