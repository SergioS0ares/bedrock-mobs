"""Rainha Esmeril: a rainha do Rei Bigorna. A saia são três rebolos deitados num eixo de ferro preto, cada um girando para um lado, e por cima deles uma gaiola de saia de ouro: é no de baixo que ela desliza, e no do meio que amola o leque de lâminas da mão esquerda.

Na luta ela arranca o encantamento da arma de quem chega perto: os glifos voam para o orbe do cetro, e depois ela lança os três de volta. O estado `encantada` acende as runas das lâminas e a pedra da coroa, e mostra o osso `orb_light`, a luz do orbe.
As faíscas e os glifos descansam escondidos no miolo do rebolo de baixo. O manto dobra na cintura: `cape` sai dos ombros e `cape_low` é a barra.
O estado `tombada` é ela morta, dobrada por cima dos rebolos parados, com a coroa caída no chão: a pose é a animação `caida`, e a morte começa do avesso dela e traz o giro dos rebolos até parar."""
import numpy as np

from .base import LADOS as FACES, OLHAR, Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, prisma, retas, sempre, silhueta
from .rei_bigorna import OURO, PRETO, VERMELHO
from .tinta import ESCURO, FERRO, FERRUGEM, FOGO, aceso, campo, chapa, escuro, nada, onde, pelo, viga

PEDRA = [(64, 66, 72), (90, 92, 98), (114, 116, 121), (136, 138, 142), (158, 160, 163), (182, 184, 186), (208, 210, 210)]
ACO = [(50, 54, 64), (82, 88, 100), (118, 125, 138), (154, 161, 172), (188, 194, 202), (218, 222, 228), (244, 246, 248)]
ENCANTO = [(60, 22, 112), (102, 42, 176), (150, 82, 232), (200, 142, 255), (238, 212, 255)]
LADOS = (("left", 1), ("right", -1))
FUNDO = (14, 10, 12)
GLIFOS = (("#.#.#", "#.#.#", "#####", "..#..", "..#.."), ("####.", "...#.", ".###.", ".#...", ".####"), (".###.", "#...#", "..#..", "#...#", ".###."))
RODAS = (("low", 0, 8, 27), ("mid", 11.5, 7, 22), ("top", 22, 6, 16))      # cada rebolo: de que altura sai, a grossura e o raio
FAISCAS, GLIFOS_EM = [(2.4 * i - 6, 2 + .8 * i, 4 - 2.4 * i) for i in range(6)], [(0, 4, -9 - 2 * i) for i in range(3)]      # onde as faíscas e os glifos descansam, dentro do rebolo de baixo

placa, trave = chapa(.2, None), viga(.15)
ouro, negro, esmalte = chapa(.04, None, OURO, gasto=FERRUGEM), chapa(.08, None, PRETO), chapa(.08, None, VERMELHO, gasto=FERRO)
cabelo, brasa = pelo(PRETO, 1, 1.4, 6), aceso(FOGO, 3)


def _letra(desenho):
    return np.array([[p == "#" for p in linha] for linha in desenho])


def gume(fuligem=False):
    """A beira do rebolo: as duas faixas escuras do bloco, uma em cada borda, e entre elas os riscos deitados de tanto girar.
    `fuligem`: o queimado do ferro, uma faixa só, no rebolo em que ela amola."""
    def pinta(t, lado, cubo):
        risco, faixa = t.ruido(9, 1.1), (t.y < 2) | (t.y > t.h - 3)
        t.tons(PEDRA, 3 + (risco > .56) - (risco < .3) + (t.y == 2))
        t.tons(FERRUGEM, 2, (t.grao() > .96) & (risco < .4))
        if fuligem:
            t.cor(PRETO[1], (t.y == t.h // 2) & (t.ruido(3, 1) > .42))
        t.tons(PEDRA, (t.y == 0) | (t.y == t.h - 2), faixa)
    return pinta


def mo(raio, tapa=0, eixo=0):
    """O rebolo visto de cima ou de baixo: os sulcos em volta do eixo, a quina gasta, e encostado no que vai em cima dele o anel escuro do miolo do bloco.
    `tapa`: o raio do que vai em cima. `eixo`: o raio do cubo de ferro, embaixo."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        r, a = np.hypot(x, z), campo(x, 0, z, 3.4)
        t.tons(PEDRA, 3 + (a > .66) - (a < .3) + (r > raio - 1.5) - (r % 5 < 1.2) - 2 * (lado == "down"))
        if tapa:
            t.tons(FERRUGEM, 1 + (a > .5), r < tapa + 2.5)
            t.cor(PRETO[1], r < tapa + 1)
        if eixo:
            t.tons(PRETO, 2 + (a > .5), r < eixo)
            t.tons(OURO, 2 + (a > .5), abs(r - eixo) < .8)
            t.cor(FUNDO, np.maximum(abs(x), abs(z)) < eixo * .4)
    return pinta


def rebolo(beira, de, grosso, raio, tampa, embaixo):
    """Um rebolo deitado. As faces compridas das caixas ficam dentro da pedra."""
    return [{**k, "faces": {**k["faces"], "east": nada, "west": nada, "down": embaixo}} for k in prisma(beira, (0, de + grosso / 2, 0), raio, grosso, lados=8, tampa=tampa)]


def tambor(pinta, de, grosso, raio, lados=8, tampa=nada):
    """Uma peça redonda que não gira, entre os rebolos ou na cintura: só a volta de fora aparece, e a tampa quando ela tem."""
    return [{**k, "faces": {**k["faces"], "east": nada, "west": nada, "down": nada, "up": tampa}} for k in prisma(pinta, (0, de + grosso / 2, 0), raio, grosso, lados=lados)]


def eixo(t, lado, cubo):
    """O eixo dos rebolos: ferro preto de bigorna, com rebites de ouro."""
    t.tons(PRETO, 1 + (t.ruido(3) > .5))
    t.rebites("linha", OURO)


def rosto(t, lado, cubo):
    """A máscara de aço polido, de queixo fino: olhos de brasa puxados, com o risco escuro por cima, a boca pequena de esmalte vermelho e um rebite de pinta."""
    negro(t, lado, cubo)
    meio = abs(t.x - (t.w - 1) / 2)
    mascara = (t.y > 0) & (meio <= np.array([5] * 10 + [4, 3, 1])[t.y])
    t.tons(ACO, 5 + (t.y < 3) - (t.y > 7) - (meio > 4) - (t.y > 10), mascara)
    olho = (meio > 1) & (meio < 5)
    t.cor(FUNDO, olho & (t.y >= 3) & (t.y <= 5) | (meio == 5) & (t.y == 2))
    t.tons(FOGO, 3 + (meio < 4), olho & ((t.y == 4) & (meio > 2) | (t.y == 5) & (meio < 4)), luz=True)
    t.cor(ACO[2], (meio < 1) & (t.y >= 6) & (t.y <= 7))
    t.tons(VERMELHO, 2 + (t.y == 10), (t.y == 9) & (meio < 2) | (t.y == 10) & (meio < 1))
    t.cor(OURO[3], (t.x == 10) & (t.y == 8))


def corpete(cadarco=False):
    """O espartilho: ferro liso, claro em cima e escuro embaixo, com as barbatanas de ouro de pé. `cadarco`: na cintura, o cadarço de ouro na frente e nas costas."""
    def pinta(t, lado, cubo):
        t.tons(FERRO, 3 + (t.y < 2) - (t.y > t.h - 3) + (lado == "up") - (lado == "down"))
        meio = abs(t.x - (t.w - 1) / 2)
        if cadarco and lado in ("north", "south"):
            t.cor(ESCURO, (meio < 1) & (t.y > 0))
            t.tons(OURO, 2 + (meio > 1), (meio < 2) & (t.y % 3 == 1))
        elif lado not in ("up", "down"):
            t.tons(OURO, 3 - (t.y > t.h - 3), (t.x - t.w // 2) % 4 == 2)
        t.cor(FERRO[0], t.beira() == 0)
    return pinta


def fornalha(t, lado, cubo):
    """O peito: a boca da fornalha tem o feitio de um coração."""
    corpete()(t, lado, cubo)
    meio = abs(t.x - (t.w - 1) / 2)
    boca = (meio < np.array([0, 0, 3, 4, 4, 3, 2, 1] + [0] * 8)[t.y]) & ((t.y > 2) | (meio > 1))
    perto = np.zeros_like(boca)
    perto[1:] |= boca[:-1]; perto[:-1] |= boca[1:]; perto[:, 1:] |= boca[:, :-1]; perto[:, :-1] |= boca[:, 1:]
    t.cor(FUNDO, perto)
    t.tons(FOGO, 2 + (t.ruido(2.5) > .4) + (t.y > 3) + (t.y > 5), boca, luz=True)


def gola(t, lado, cubo):
    """A gola alta: esmalte vermelho por dentro, bigorna por fora, e um friso de ouro em cima."""
    (esmalte if lado == "north" else negro)(t, lado, cubo)
    if lado != "down":
        t.tons(OURO, 3 + (t.x % 3 == 0), t.y == 0)


def manto(barra=False):
    """O manto: chapas de esmalte vermelho, mais escuro por dentro. `barra`: a de ouro, na chapa de baixo."""
    def pinta(t, lado, cubo):
        esmalte(t, lado, cubo)
        if lado == "north":
            t.tons(VERMELHO, 1 + (t.ruido(5) > .5))
        if barra:
            t.tons(OURO, 3 - (t.x % 4 == 0), t.y >= t.h - 2)
        t.cor(VERMELHO[0], (t.x == 0) | (t.x == t.w - 1))
    return pinta


def diadema(estado):
    """O aro da coroa, com um rubi de esmalte na testa, que fica roxo e aceso com o encantamento."""
    def pinta(t, lado, cubo):
        ouro(t, lado, cubo)
        if lado == "north":
            t.tons(*((ENCANTO, 4 - (t.y > 1)) if estado == "encantada" else (VERMELHO, 4 - (t.y > 1))), (abs(t.x - (t.w - 1) / 2) < 1) & (t.y > 0), luz=estado == "encantada")
    return pinta


def aro(t, lado, cubo):
    """A coroa vista de cima: o aro de ouro, e no meio o cabelo de ferro preto."""
    ouro(t, lado, cubo)
    t.tons(PRETO, 2 + (t.ruido(4) > .5), t.beira() >= 2)


def cabo(t, lado, cubo):
    """O cabo do cetro: ferro preto com anéis de ouro."""
    t.tons(PRETO, 2 + (t.x == 0) - (t.x == t.w - 1))
    t.tons(OURO, 3, t.y % 9 == 4)


def vidro(t, lado, cubo):
    """O orbe vazio: uma bola de vidro escuro, com os cantos apagados e um brilho."""
    longe = np.hypot(t.x - (t.w - 1) / 2, t.y - (t.h - 1) / 2)
    t.tons(PRETO, 3 - (longe > 2.2) - (longe > 3.3))
    t.cor(FUNDO, longe > 4.2)
    t.tons(PRETO, 6 - 2 * (t.y - 2), (t.x == 2) & (t.y >= 2) & (t.y <= 3))


def runa(t, lado, cubo):
    """A luz do orbe: o encantamento roubado, uma letra da mesa de encantamento em cada lado, com a beira acesa."""
    t.tons(ENCANTO, 1 + 2 * (t.beira() == 0) - (t.beira() == 1), luz=True)
    letra = np.zeros((t.h, t.w), bool)
    letra[2:7, 2:7] = _letra(GLIFOS[FACES.index(lado) % 3])
    t.cor(ENCANTO[4], letra, luz=True)


def lamina(estado):
    """Uma lâmina do leque: as costas escuras de um lado e o fio claro do outro. Encantada, as runas acendem no meio."""
    def pinta(t, lado, cubo):
        u = onde(t, lado, cubo)[0] - cubo["origin"][0]
        t.tons(ACO, 4 - (t.y == 0) - 3 * (u < 1) + 2 * (u > cubo["size"][0] - 1))
        if estado == "encantada" and lado in ("north", "south"):
            t.tons(ENCANTO, 2 + (t.y % 2), (abs(u - 2) < 1) & (t.y % 4 != 3) & (t.h > 6), luz=True)
    return pinta


def glifo(desenho):
    """Uma letra da mesa de encantamento, solta no ar: o resto da placa é furo."""
    def pinta(t, lado, cubo):
        if lado in ("north", "south"):
            t.tons(ENCANTO, 3 + (t.y < 2), _letra(desenho), luz=True)
    return pinta


BRACO = {"left": (-100, -20, 0), "right": (-66, 22, 0)}
CETRO, MAO = (66, 0, 0), (-70, 0, 0)


def corpo(estado="normal"):
    fio = lamina(estado)
    pontas = [(0, -5.3, 15), (0, 5.3, 11), *[(5.8 * s, z, a) for _, s in LADOS for z, a in ((-5.3, 11), (0, 8), (5.3, 8))]]
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 0, 0)),
        osso("skirt", "body", (0, 0, 0), [
            *[k for (_, de, grosso, _), (_, ate, _, _), raio in zip(RODAS, RODAS[1:], (12, 10)) for k in tambor(eixo, de + grosso - 1, ate - de - grosso + 2, raio)],
            *tambor(eixo, 27, 13.5, 4.5, 6), *tambor(ouro, 28.2, 1.4, 14), *tambor(ouro, 39.5, 2.6, 6.5, 6, ouro),
            *[(silhueta if k % 2 else dict)(c(ouro, [-.6, 23.4, -.6], [1.2, 15.8, 1.2], [35.3, 22.5 + 45 * k, 0], [0, 49.2, 0])) for k in range(8)]]),      # de longe a gaiola fica com uma vareta sim, uma não
        *[osso(f"wheel_{n}", "skirt", (0, de, 0), rebolo(gume(n == "mid"), de, grosso, raio, mo(raio, tapa), mo(raio, eixo=9) if n == "low" else nada), (0, 22.5, 0) if n == "mid" else None)
          for (n, de, grosso, raio), tapa in zip(RODAS, (22, 16, 7.5))],
        *[osso(f"spark_{i}", "skirt", p, [c(brasa, [p[0] - .6, p[1] - .6, p[2] - 1.5], [1.2, 1.2, 3])]) for i, p in enumerate(FAISCAS)],
        *[osso(f"glyph_{i}", "skirt", p, [c(glifo(GLIFOS[i]), [-2.5, p[1] - 2.5, p[2] - .15], [5, 5, .3])]) for i, p in enumerate(GLIFOS_EM)],
        osso("torso", "skirt", (0, 41, 0), [
            c(corpete(True), [-4.5, 40.5, -4], [9, 9.5, 8]), c(corpete(), [-7.5, 49, -6], [15, 12, 12], north=fornalha), c(trave, [-10, 59.5, -6.3], [20, 3, 12.6]),
            c(escuro(), [-2, 62, -2], [4, 5, 4]), c(ouro, [-3.5, 62.4, -3.5], [7, 1.6, 7]),
            c(gola, [-6.5, 60, 5.8], [13, 12, 1.5], [-12, 0, 0], [0, 60, 6.3]), *[par(s, gola, [5.5, 60, 5.3], [9, 13, 1.5], [-12, -38, -14], [5.5, 60, 6.3]) for _, s in LADOS]]),
        osso("cape", "torso", (0, 60.5, 6.8), [c(manto(), [-7, 45.5, 6.8], [14, 15, 1]), *[par(s, manto(), [7, 45.5, 6.8], [7, 15, 1], [0, -16, 0], [7, 53, 6.8]) for _, s in LADOS]], (22, 0, 0)),
        osso("cape_low", "cape", (0, 45.5, 6.8), [c(manto(True), [-8, 29.5, 6.9], [16, 16, 1]), *[par(s, manto(True), [8, 29.5, 6.9], [9, 16, 1], [0, -10, 0], [8, 38, 6.9]) for _, s in LADOS]], (-8, 0, 0)),
        osso("head", "torso", (0, 66, 0), [c(cabelo, [-6.5, 66, -6], [13, 13, 12], north=rosto), *[detalhe(par(s, ouro, [6.5, 67, -2], [1.2, 3.5, 2])) for _, s in LADOS]]),
        osso("crown", "head", (0, 79, 0), [c(diadema(estado), [-6.8, 78.2, -6.3], [13.6, 3, 12.6], up=aro, down=aro), *[silhueta(c(ouro, [x - .75, 81, z - .75], [1.5, a, 1.5])) for x, z, a in pontas]]),
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "torso", (11.5 * s, 60, 0), [par(s, placa, [10, 53, -4.5], [7.5, 9, 9]), detalhe(par(s, ouro, [12.2, 62, -1.5], [3, 3, 3])), par(s, escuro(), [12.3, 45, -1.5], [3, 9, 3])], (0, 0, -6 * s)),
            osso(f"forearm_{n}", f"arm_{n}", (13.8 * s, 46, 0), [par(s, trave, [11.6, 33, -2.2], [4.4, 13.5, 4.4]), par(s, ouro, [11.1, 42.5, -2.7], [5.4, 2.5, 5.4])], BRACO[n]))],
        osso("sceptre", "forearm_right", (-13.8, 31, 0), [
            par(-1, negro, [11.3, 29, -2.5], [5, 4.5, 5]), c(cabo, [-14.6, 23, -.8], [1.6, 40, 1.6]), c(ouro, [-15.1, 21.6, -1.3], [2.6, 2, 2.6]), c(ouro, [-16.8, 62.6, -3], [6, 1.6, 6]),
            *[detalhe(c(ouro, [-14.5 + 4.1 * a, 64, -.7 + 4.1 * b], [1.4, 5, 1.4])) for a in (-1, 1) for b in (-1, 1)]], CETRO),
        osso("orb", "sceptre", (-13.8, 68.2, 0), [c(vidro, [-17.8, 64.2, -4], [8, 8, 8])]),
        osso("orb_light", "orb", (-13.8, 68.2, 0), [c(runa, [-18.1, 63.9, -4.3], [8.6, 8.6, 8.6])]),
        osso("hand_left", "forearm_left", (13.8, 33, 0), [par(1, negro, [11.3, 29.5, -1.2], [5, 4, 2.4])], MAO),
        *[osso(f"blade_{i}", "hand_left", (x, 29.5, 0), [c(fio, [x - 2, 17.5, .3 * i - .8], [4, 12, 1]), silhueta(c(fio, [x, 12.5, .3 * i - .8], [2, 5, 1]))], (0, 10 * (i - 1), 20 * (i - 1))) for i, x in enumerate((12.2, 13.8, 15.4))]]


AMOLAR, ARRANCAR, FEITICO, RODOPIO, MORTE = 2.8, 3.4, 2.6, 3.2, 5.0
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
GIRO = {"low": -100, "mid": 150, "top": -230}                # graus por segundo de cada rebolo: o do meio roda ao contrário, e é nele que ela amola
ARMA, ORBE_APONTA, ORBE_LANCA = (0, 22, -52), (-4.5, 69, -52.5), (-6, 50.5, -62)       # a arma de quem está na frente dela, e o orbe quando ela aponta o cetro e quando solta o feitiço
QUEDA = ((3.16, (-2, 3.3, 3.1), (36, -19, 24)), (3.28, (-4, 11.1, -3.6), (95, -65, -5)), (3.4, (-6, 20.4, -12.8), (180, -32, -90)), (3.53, (-6, 20.4, -7.2), (180, 10, -90)), (3.66, (-6, 25.1, -9.3), (180, 58, -90)), (3.8, (-6, 29.4, -4), (180, 103, -90)), (3.95, (-6, 36.6, -3.2), (180, 148, -90)), (4.1, (-6, 37.6, -0.1), (180, 166, -90)), (4.25, (-6, 36.8, -3.4), (180, 148, -90)), (4.37, (-6, 35.5, -3.2), (180, 141, -90)), (4.5, (-6, 36.9, -3.5), (180, 148, -90)))      # a coroa escapa da cabeça tombada, quica no chão e sai rolando de lado para a frente, até deitar: (quando, lugar, giro), contados da cabeça, que já está de borco


def _solta(casa, dura, *voos):
    """Um osso escondido que sai, passa por uns lugares e volta para casa: cada voo é [(quando, lugar, tamanho), ...]. Em linha reta, para a ida e a volta não passarem do ponto."""
    anda, cresce = [(0, O)], [(0, UM)]
    for voo in voos:
        anda += [(voo[0][0] - .01, O), *[(t, tuple(a - b for a, b in zip(p, casa))) for t, p, _ in voo], (voo[-1][0] + .01, O)]
        cresce += [(voo[0][0] - .01, UM), *[(t, (k, k, k)) for t, _, k in voo], (voo[-1][0] + .01, UM)]
    return {"position": retas(*anda, (dura, O)), "scale": retas(*cresce, (dura, UM))}


def _arco(quando, dura, de, ate, alto, tam=(1.2, .5), n=4, eixo=1):
    """Os pontos de um voo em arco, de `de` até `ate`, encolhendo ou crescendo no caminho. `eixo`: para onde o arco estufa (1 é para cima)."""
    return [(round(quando + dura * k / n, 2), tuple(a + (b - a) * k / n + (alto * 4 * k / n * (1 - k / n) if e == eixo else 0) for e, (a, b) in enumerate(zip(de, ate))), tam[0] + (tam[1] - tam[0]) * k / n) for k in range(n + 1)]


def _mais_giro(voltas, de, ate, dura):
    """O rebolo acelera: `voltas` a mais entre `de` e `ate`, e no fim volta ao zero, que é a mesma pose."""
    n = 8
    return {"rotation": retas((0, O), *[(round(de + (ate - de) * k / n, 2), (0, 360 * voltas * (3 - 2 * k / n) * (k / n) ** 2, 0)) for k in range(n + 1)], (ate + .01, O), (dura, O))}


def _firme(*passos, n=5):
    """Chaves em linha reta que saem e chegam devagar em cada pose. A curva macia passa do ponto enquanto a pose espera: aqui ela encosta e fica."""
    sai = [passos[0]]
    for (t0, a), (t1, b) in zip(passos, passos[1:]):
        sai += [(round(t0 + (t1 - t0) * k / n, 2), tuple(x + (y - x) * (3 - 2 * k / n) * (k / n) ** 2 for x, y in zip(a, b))) for k in range(1 if a != b else n, n + 1)]
    return retas(*sai)


def _avesso(canal):
    """(a pose em que o canal acaba, as mesmas chaves contadas a partir dela): a queda toca por cima da pose de tombada, e por isso começa do avesso dela e acaba em zero."""
    fim = [k["post"] if isinstance(k, dict) else k for k in [canal[max(canal, key=float)]]][0]
    return fim, {t: {**k, "post": [a - b for a, b in zip(k["post"], fim)]} if isinstance(k, dict) else [a - b for a, b in zip(k, fim)] for t, k in canal.items()}


def movimentos():
    parado = {                                               # a saia sempre girando, e mais depressa com a distância andada; o corpo num balanço lento de rainha, o orbe boiando na garra e o leque abrindo e fechando
        **{f"wheel_{n}": {"rotation": [0, f"q.anim_time * {v} + q.modified_distance_moved * {v * 1.2}", 0]} for n, v in GIRO.items()},
        "torso": {"rotation": [onda(1.2, 50), onda(2.5, 25), onda(1, 35, 40)]}, "head": {"rotation": OLHAR}, "orb": {"position": [0, onda(.5, 90), 0]},
        "cape": {"rotation": [onda(1.5, 50, 120), 0, 0]}, "cape_low": {"rotation": [onda(2.5, 50, 60), 0, 0]},
        "arm_right": {"rotation": [onda(1.5, 50, 60), 0, 0]}, "forearm_left": {"rotation": [onda(3, 50, 30), 0, 0]}, "hand_left": {"rotation": [0, onda(6, 50, 80), 0]},
        **{f"blade_{i}": {"rotation": [0, 0, onda(4 * (i - 1), 70, 40 * i)]} for i in range(3)}}

    def rastro(i):
        """Na corrida, a faísca nasce numa das duas quinas de trás, onde o rebolo morde o chão, e voa para trás num arco."""
        x, y, z = FAISCAS[i]
        u = f"math.mod(q.modified_distance_moved * 1.3 + {round(i / 6, 2)}, 1)"
        return {"position": [(18 if i % 2 else -18) + 2 * (i // 2 - 1) - x, f"1.5 - {y} + math.sin({u} * 180) * {4 + i % 4}", f"21.5 - {z} + {u} * {13 + 2 * (i % 3)}"], "scale": f"1.2 - {u} * 0.7"}
    andar = {                                                # desliza: o rebolo de baixo morde o chão atrás e solta faíscas, e ela se inclina para a frente
        "skirt": {"rotation": [-3, 0, 0], "position": [0, 1.2, 0]}, "torso": {"rotation": [9, 0, 0]}, "head": {"rotation": [-6, 0, 0]}, "arm_right": {"rotation": [-6, 0, 0]},
        "cape": {"rotation": [8, 0, 0]}, "cape_low": {"rotation": [10, 0, 0]}, **{f"spark_{i}": rastro(i) for i in range(6)}}

    toca = (12.5, 15, -21.5)                                 # onde as lâminas encostam no rebolo do meio; ali a pedra passa para a frente e para a direita dela
    chispas = [[_arco(round(.98 + .085 * k, 2), .38, toca, (toca[0] - 11 - 4 * (k % 3), 3 + 4 * (k % 2), toca[2] - 13 - 5 * (k % 4)), 7 + 3 * (k % 3)) for k in range(i, 13, 6)] for i in range(6)]
    debruca = (15, 9, 9)
    treme = [(.95 + .1 * k, (debruca[0] + (k % 2), debruca[1], debruca[2] + .8 * (k % 2))) for k in range(11)]
    amolar = {                                               # ergue o leque, se debruça e deita as lâminas na beira do rebolo do meio, que dispara: as faíscas voam para a frente. No fim ela confere o fio
        "torso": {"rotation": chaves((0, O), (.5, (-6, -10, -5)), (.9, debruca), *treme, (2.05, debruca), (2.45, (-3, -8, 2)), (AMOLAR, O))},
        "arm_left": {"rotation": _firme((0, O), (.5, (-24, 0, -30)), (.9, (-18, 0, -7)), (2.05, (-18, 0, -7)), (2.45, (-30, 0, -24)), (AMOLAR, O))},
        "forearm_left": {"rotation": _firme((0, O), (.5, (-20, 0, 0)), (.9, (60, -1, 0)), (2.05, (60, -1, 0)), (2.45, (-14, 10, 0)), (AMOLAR, O))},
        "hand_left": {"rotation": _firme((0, O), (.5, O), (.9, (106, -36, 0)), (2.05, (106, -36, 0)), (2.45, (0, 30, 0)), (AMOLAR, O))},
        **{f"blade_{i}": {"rotation": _firme((0, O), (.5, (0, 0, 8 * (i - 1))), (.9, (0, 0, -12 * (i - 1))), (2.05, (0, 0, -12 * (i - 1))), (2.45, (0, 0, 10 * (i - 1))), (AMOLAR, O))} for i in range(3)},
        "head": {"rotation": chaves((0, O), (.5, (-10, -20, 0)), (.9, (16, -4, 0)), (2.05, (16, -4, 0)), (2.45, (-6, -24, 0)), (AMOLAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-8, 0, 4)), (.9, (-14, 0, 4)), (2.05, (-14, 0, 4)), (AMOLAR, O))}, "sceptre": {"rotation": chaves((0, O), (.5, O), (.9, (4, 0, -12)), (2.05, (4, 0, -12)), (AMOLAR, O))},
        "cape": {"rotation": chaves((0, O), (.5, (4, 0, 0)), (.9, (7, 0, 0)), (2.05, (7, 0, 0)), (2.45, (2, 0, 0)), (AMOLAR, O))},
        "cape_low": {"rotation": chaves((0, O), (.5, (-4, 0, 0)), (.9, (10, 0, 0)), (2.05, (10, 0, 0)), (2.45, (-3, 0, 0)), (AMOLAR, O))},
        "wheel_mid": _mais_giro(3, .8, 2.2, AMOLAR), **{f"spark_{i}": _solta(FAISCAS[i], AMOLAR, *chispas[i]) for i in range(6)}}

    puxa = [.95, 1.4, 1.85]                                  # quando cada glifo sai da arma
    chega = [t + .82 for t in puxa]

    def roubado(i):
        """O glifo aparece na arma, resiste tremendo, e é sugado para o orbe numa curva."""
        t, x = puxa[i], (5, -6, 1)[i]
        de = (ARMA[0] + x, ARMA[1] + 2 * i, ARMA[2])
        resiste = [(round(t + .12 + .07 * k, 2), (de[0] + (1.4 if k % 2 else -1.4), de[1] + 1 + k, de[2]), 2.1) for k in range(4)]
        voo = [(t, de, .05), *resiste, *_arco(t + .42, .4, (de[0], de[1] + 4, de[2]), ORBE_APONTA, 9 * (1 if i % 2 else -1), (2.1, .4), eixo=0)[1:]]
        return {**_solta(GLIFOS_EM[i], ARRANCAR, voo), "rotation": retas((0, O), (t + .4, O), (t + .82, (0, 360, 0)), (t + .83, O), (ARRANCAR, O))}

    def cada(pose, tranco, quando=chega, antes=.12):
        """A pose de puxar, com um tranco cada vez que um glifo chega (ou sai)."""
        return [k for t in quando for k in ((round(t - antes, 2), pose), (t, tranco))]
    aponta, ergue = .8, 3.0
    arrancar = {                                             # recua, aponta o cetro para a arma e chama com o leque: os glifos saem dela um por um e entram no orbe, que pisca a cada um e acende no terceiro. No fim ela ergue o orbe cheio
        "torso": {"rotation": chaves((0, O), (.45, (-8, 10, 0)), (aponta, (8, -6, 0)), *cada((8, -6, 0), (4, -6, 0)), (ergue, (-6, 0, 0)), (ARRANCAR, O))},
        "head": {"rotation": chaves((0, O), (.45, (-6, -8, 0)), (aponta, (10, 4, 0)), (chega[2], (10, 4, 0)), (ergue, (-14, 14, 0)), (ARRANCAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.45, (20, 0, 8)), (aponta, (-34, 0, 10)), (chega[2], (-34, 0, 10)), (ergue, (-56, 0, 6)), (ARRANCAR, O))},
        "forearm_right": {"rotation": chaves((0, O), (.45, (-20, 0, 0)), (aponta, (10, -22, 0)), (chega[2], (10, -22, 0)), (ergue, (-20, 0, 0)), (ARRANCAR, O))},
        "sceptre": {"rotation": chaves((0, O), (.45, (12, 0, 0)), (aponta, (74, 0, 0)), *cada((74, 0, 0), (66, 0, 0), antes=.1), (ergue, (70, 0, 0)), (ARRANCAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.45, (10, 0, -10)), (aponta, (-62, 0, -4)), *cada((-62, 0, -4), (-36, 0, -12), [t + .6 for t in puxa], .2), (ergue, (-10, 0, -20)), (ARRANCAR, O))},
        "forearm_left": {"rotation": chaves((0, O), (aponta, (38, -10, 0)), (chega[2], (38, -10, 0)), (ARRANCAR, O))},
        "hand_left": {"rotation": chaves((0, O), (aponta, (-14, 0, 0)), *cada((-14, 0, 0), (26, 0, 0), [t + .6 for t in puxa], .2), (ergue, O), (ARRANCAR, O))},
        **{f"blade_{i}": {"rotation": chaves((0, O), (aponta, (0, 0, 10 * (i - 1))), *cada((0, 0, 10 * (i - 1)), (0, 0, -7 * (i - 1)), [t + .6 for t in puxa], .2), (ergue, (0, 0, 8 * (i - 1))), (ARRANCAR, O))} for i in range(3)},
        "cape": {"rotation": _firme((0, O), (.45, (8, 0, 0)), (aponta, (-2, 0, 0)), (chega[2], (-2, 0, 0)), (ergue, (6, 0, 0)), (ARRANCAR, O))},
        "cape_low": {"rotation": _firme((0, O), (.45, (-6, 0, 0)), (aponta, (8, 0, 0)), (chega[2], (4, 0, 0)), (ergue, (-4, 0, 0)), (ARRANCAR, O))},
        "orb_light": {"scale": retas((0, SOME), (chega[0] - .01, SOME), *[k for t in chega[:2] for k in ((t, (1.3, 1.3, 1.3)), (t + .3, UM), (t + .31, SOME), (t + .44, SOME))], (chega[2], (1.4, 1.4, 1.4)), (chega[2] + .2, UM),
                                      (ergue, (1.2, 1.2, 1.2)), (ARRANCAR, UM))},
        **{f"glyph_{i}": roubado(i) for i in range(3)}}

    ergue, desce = .7, .98
    def lancado(i):
        """O glifo roubado sai do orbe e voa para a frente, crescendo e girando como uma lâmina."""
        t, ate = desce + .04 + .14 * i, (ORBE_LANCA[0] + 10 * (i - .6), 22 + 6 * i, -74)
        voo = [(t, ORBE_LANCA, .05), *_arco(t + .04, .56, ORBE_LANCA, ate, 4, (1.4, 3))[1:], (round(t + .7, 2), ate, .05)]
        return {**_solta(GLIFOS_EM[i], FEITICO, voo), "rotation": retas((0, O), (t, O), (round(t + .7, 2), (0, 0, 300 * (1 if i % 2 else -1))), (round(t + .71, 2), O), (FEITICO, O))}
    feitico = {                                              # ergue o orbe aceso por cima da coroa, a luz incha, e ela desce o cetro de uma vez e segura: os três glifos roubados saem dele voando para a frente
        "torso": {"rotation": _firme((0, O), (ergue, (-12, 8, 0)), (desce, (16, -8, 0)), (1.6, (16, -8, 0)), (FEITICO, O))}, "head": {"rotation": chaves((0, O), (ergue, (-16, -10, 0)), (desce, (6, 6, 0)), (1.6, (6, 6, 0)), (FEITICO, O))},
        "arm_right": {"rotation": _firme((0, O), (ergue, (-110, 0, 6)), (desce, (-40, 0, 6)), (1.6, (-40, 0, 6)), (FEITICO, O))}, "forearm_right": {"rotation": _firme((0, O), (ergue, (0, -22, 0)), (desce, (16, -20, 0)), (1.6, (16, -20, 0)), (FEITICO, O))},
        "sceptre": {"rotation": _firme((0, O), (ergue, (84, 0, 0)), (1.6, (84, 0, 0)), (FEITICO, O))},
        "arm_left": {"rotation": chaves((0, O), (ergue, (-30, 0, -40)), (desce, (30, 0, -30)), (1.6, (26, 0, -26)), (FEITICO, O))}, "forearm_left": {"rotation": chaves((0, O), (ergue, (-10, 0, 0)), (desce, (50, 0, 0)), (1.6, (46, 0, 0)), (FEITICO, O))},
        "cape": {"rotation": chaves((0, O), (ergue, (10, 0, 0)), (desce, (14, 0, 0)), (1.3, (-2, 0, 0)), (1.6, (4, 0, 0)), (FEITICO, O))},
        "cape_low": {"rotation": chaves((0, O), (ergue, (-6, 0, 0)), (desce, (16, 0, 0)), (1.3, (8, 0, 0)), (1.6, (-4, 0, 0)), (FEITICO, O))},
        "orb_light": {"scale": retas((0, UM), (ergue, (1.25, 1.25, 1.25)), (desce, (1.4, 1.4, 1.4)), (1.5, (1.1, 1.1, 1.1)), (1.8, UM), (FEITICO, UM))},
        **{f"glyph_{i}": lancado(i) for i in range(3)}}

    def volta(t):
        """Quanto ela já girou: toma impulso para trás, dispara, e freia em três voltas certas."""
        u = min(1, max(0, (t - .5) / 2.2))
        return 1080 * u * u * (3 - 2 * u) - (28 * np.sin(np.pi * t / .5) if t < .5 else 0)
    risca = [[_arco(round(.9 + .11 * k, 2), .4, (0, 1, -28), ((10 + 5 * (k % 3)) * (1 if k % 2 else -1), 9, -42 - 4 * (k % 4)), 8 + 3 * (k % 3)) for k in range(i, 12, 6)] for i in range(6)]
    rodopio = {                                              # vira pião: toma impulso, inclina a saia como uma serra e dá três voltas com o leque esticado, riscando o chão. O corpo sobe o que a beira do rebolo desceria
        "root": {"rotation": retas(*[(round(.1 * k, 2), (0, round(float(volta(.1 * k)), 1), 0)) for k in range(28)], (2.71, O), (RODOPIO, O))},
        "body": {"rotation": chaves((0, O), (.45, (-5, 0, 0)), (1, (14, 0, 0)), (2.2, (14, 0, 0)), (2.7, (-3, 0, 0)), (RODOPIO, O)), "position": chaves((0, O), (.45, (0, 2.6, 0)), (1, (0, 7.2, 0)), (2.2, (0, 7.2, 0)), (2.7, (0, 1.6, 0)), (RODOPIO, O))},
        "torso": {"rotation": chaves((0, O), (.45, (0, 24, 0)), (1, (-8, -10, 0)), (2.2, (-8, -10, 0)), (2.7, (4, -14, 0)), (RODOPIO, O))}, "head": {"rotation": chaves((0, O), (.45, (0, -20, 0)), (1, (-6, 10, 0)), (2.2, (-6, 10, 0)), (RODOPIO, O))},
        "arm_left": {"rotation": chaves((0, O), (.45, (-20, 0, 10)), (1, (0, 0, -78)), (2.2, (0, 0, -78)), (2.7, (-24, 0, -40)), (RODOPIO, O))}, "forearm_left": {"rotation": chaves((0, O), (.45, (-10, 0, 0)), (1, (96, 20, 0)), (2.2, (96, 20, 0)), (2.7, (10, 6, 0)), (RODOPIO, O))},
        "hand_left": {"rotation": chaves((0, O), (.45, O), (1, (70, 90, 0)), (2.2, (70, 90, 0)), (2.7, (0, 20, 0)), (RODOPIO, O))}, **{f"blade_{i}": {"rotation": chaves((0, O), (1, (0, 0, 12 * (i - 1))), (2.2, (0, 0, 12 * (i - 1))), (RODOPIO, O))} for i in range(3)},
        "arm_right": {"rotation": chaves((0, O), (.45, (10, 0, 0)), (1, (-100, 0, 20)), (2.2, (-100, 0, 20)), (2.7, (-30, 0, 6)), (RODOPIO, O))}, "sceptre": {"rotation": chaves((0, O), (.45, (-10, 0, 0)), (1, (100, 0, 0)), (2.2, (100, 0, 0)), (2.7, (30, 0, 0)), (RODOPIO, O))},
        "cape": {"rotation": chaves((0, O), (.45, (-2, 0, 0)), (1, (26, 0, 0)), (2.2, (30, 0, 0)), (2.7, (8, 0, 0)), (2.95, (-2, 0, 0)), (RODOPIO, O))},
        "cape_low": {"rotation": chaves((0, O), (.45, (-6, 0, 0)), (1, (34, 0, 0)), (2.2, (38, 0, 0)), (2.7, (20, 0, 0)), (2.95, (-6, 0, 0)), (RODOPIO, O))},
        "wheel_low": _mais_giro(-2, .5, 2.7, RODOPIO), "wheel_mid": _mais_giro(2, .5, 2.7, RODOPIO), "wheel_top": _mais_giro(-3, .5, 2.7, RODOPIO),
        **{f"spark_{i}": _solta(FAISCAS[i], RODOPIO, *risca[i]) for i in range(6)}}

    def moeda(t):
        """A saia bamba como uma moeda parando: (quanto inclina, para que lado). Inclina menos e roda mais depressa a cada volta."""
        u = min(1, max(0, (t - .3) / 2.6))
        return 15 * min(1, u * 6) * (1 - u) ** 1.4, 260 * (t - .3) + 130 * (t - .3) ** 2
    bamba, para = [(t, moeda(t)) for t in (round(.3 + .08 * k, 2) for k in range(34))], 3.0
    queda = {                                                # leva o tranco, a saia bamba como uma moeda parando e os rebolos freiam até parar; ela desaba dobrada por cima deles, o manto cai na gaiola, e a coroa sai rolando
        **{f"wheel_{n}": {"rotation": retas(*[(round(para * k / 10, 2), (0, v * para * k / 10 * (1 - k / 20), 0)) for k in range(11)], (MORTE, (0, v * para / 2, 0)))} for n, v in GIRO.items()},
        "skirt": {"rotation": chaves((0, O), *[(t, (round(a * np.cos(np.radians(f)), 2), 0, round(a * np.sin(np.radians(f)), 2))) for t, (a, f) in bamba], (MORTE, O)),
                  "position": chaves((0, O), *[(t, (0, round(28.5 * np.sin(np.radians(a)), 2), 0)) for t, (a, f) in bamba], (MORTE, O))},
        "torso": {"rotation": chaves((0, O), (.35, (-16, 0, 6)), (1.2, (-6, 0, -6)), (2.0, (10, 0, 4)), (2.6, (30, 0, 0)), (3.05, (105, 0, 0)), (3.2, (98, 0, 0)), (3.4, (102, 0, 0)), (MORTE, (102, 0, 0)))},
        "head": {"rotation": chaves((0, O), (.35, (-24, 10, 0)), (1.2, (-10, -8, 0)), (2.6, (10, 0, 0)), (3.05, (30, 0, 0)), (3.4, (20, 0, 0)), (MORTE, (20, 0, 0)))},
        "arm_left": {"rotation": chaves((0, O), (.35, (-50, 0, -40)), (1.2, (-10, 0, -20)), (2.6, (-30, 0, -10)), (3.05, (-110, 0, 7)), (3.4, (-123, 0, 7)), (MORTE, (-123, 0, 7)))},
        "forearm_left": {"rotation": chaves((0, O), (1.2, (20, 0, 0)), (2.6, (20, 0, 0)), (3.05, (26, -2, 0)), (MORTE, (26, -2, 0)))}, "hand_left": {"rotation": chaves((0, O), (2.6, (40, 0, 0)), (3.05, (120, -2, 0)), (3.4, (137, -2, 0)), (MORTE, (137, -2, 0)))},
        **{f"blade_{i}": {"rotation": chaves((0, O), (2.6, O), (3.4, (0, 0, 10 * (i - 1))), (MORTE, (0, 0, 10 * (i - 1))))} for i in range(3)},
        "arm_right": {"rotation": chaves((0, O), (.35, (-40, 0, 30)), (1.2, (-6, 0, 12)), (2.6, (-30, 0, 8)), (3.05, (-96, 0, 6)), (3.4, (-100, 0, 6)), (MORTE, (-100, 0, 6)))},
        "forearm_right": {"rotation": chaves((0, O), (2.6, O), (3.05, (-1, 19, 0)), (MORTE, (-1, 19, 0)))}, "sceptre": {"rotation": chaves((0, O), (.35, (14, 0, 0)), (1.2, (4, 0, 0)), (2.6, (-20, 0, -16)), (3.05, (-57, 0, -20)), (MORTE, (-57, 0, -20)))},
        "cape": {"rotation": chaves((0, O), (.35, (14, 0, 0)), (1.2, (-2, 0, 0)), (2.6, (6, 0, 0)), (3.0, (24, 0, 0)), (3.4, (-21, 0, 0)), (3.6, (-17, 0, 0)), (3.8, (-21, 0, 0)), (MORTE, (-21, 0, 0)))},
        "cape_low": {"rotation": chaves((0, O), (.35, (-8, 0, 0)), (1.2, (4, 0, 0)), (2.6, (-4, 0, 0)), (3.0, (22, 0, 0)), (3.5, (-27, 0, 0)), (3.75, (-17, 0, 0)), (4.0, (-21, 0, 0)), (MORTE, (-21, 0, 0)))},
        "crown": {canal: chaves((0, O), (2.95, O), (3.05, O), *[(t, k[i]) for t, *k in QUEDA], (MORTE, QUEDA[-1][i + 1])) for i, canal in enumerate(("position", "rotation"))}}
    tombada = {o: {canal: _avesso(k) for canal, k in canais.items()} for o, canais in queda.items()}
    caida, morte = ({o: {canal: k[i] for canal, k in canais.items()} for o, canais in tombada.items()} for i in (0, 1))
    return {"parado": sempre(parado), "andar": sempre(andar), "caida": sempre(caida), "amolar": gesto(AMOLAR, amolar), "arrancar": gesto(ARRANCAR, arrancar), "feitico": gesto(FEITICO, feitico),
            "rodopio": gesto(RODOPIO, rodopio), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="rainha_esmeril", titulo={"pt_BR": "Rainha Esmeril", "en_US": "Grindstone Queen"}, corpo=corpo, movimentos=movimentos, densidade=1, estados=("normal", "encantada", "tombada"),
    esconde={"normal": ("orb_light",), "tombada": ("orb_light",)}, repouso={"tombada": "caida"},
    faz="A rainha do Rei Bigorna. A saia é uma pedra de amolar que não para de girar. Na luta, ela arranca os encantamentos da sua arma e usa contra você.",
    no_estado={"arrancar": "encantada", "feitico": "encantada", "morte": "tombada"},
    acoes={"amolar": (AMOLAR, "minecraft:grindstone"), "arrancar": (ARRANCAR, "minecraft:enchanted_book"), "feitico": (FEITICO, "minecraft:lapis_lazuli"), "rodopio": (RODOPIO, "minecraft:shears"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"amolar": .5, "arrancar": .59, "feitico": .56, "rodopio": .575, "morte": .75},
    ovo=("#8C8E94", "#9652E8"), caixa=(2.6, 5.4), limites=(10, 9, 3.9), longe=40, vida=320)
