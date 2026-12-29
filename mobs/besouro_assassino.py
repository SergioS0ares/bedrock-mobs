"""Besouro Assassino: um besouro do subsolo, do tamanho de um boi, com o casco de ardósia abissal e duas tesouras na cara.

Mora no escuro e caça parado: recolhe as patas e a cabeça e vira uma pedra qualquer do túnel. A picareta fincada no casco é do último mineiro que
acreditou. Só os pontos acesos da emenda das asas entregam ele."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .pose import espelha, osso as transforma
from .tinta import FERRO, MADEIRA, campo, nada, onde

ARDOSIA = [(23, 25, 33), (41, 45, 56), (57, 62, 75), (74, 80, 95), (93, 100, 116), (124, 133, 150), (164, 174, 189)]
QUITINA = [(16, 15, 23), (30, 29, 42), (45, 44, 61), (63, 63, 84), (90, 92, 116), (132, 137, 160)]
CASTANHO = [(38, 14, 16), (72, 26, 24), (112, 42, 30), (152, 66, 38), (192, 100, 54), (228, 150, 88), (248, 206, 150)]
AMBAR = [(120, 62, 18), (172, 98, 24), (216, 142, 38), (242, 184, 66), (254, 220, 122)]
LIQUEN = [(52, 78, 70), (78, 112, 94), (116, 150, 120), (166, 194, 154)]
BRILHO = [(58, 150, 118), (108, 206, 158), (168, 242, 196), (228, 255, 232)]
CORDA = [(92, 70, 42), (136, 106, 64), (176, 144, 92), (210, 182, 128)]


def _pedra(t, lado, cubo):
    """As camadas da ardósia correm ao comprido do casco, como os sulcos de um besouro."""
    x, y, z = onde(t, lado, cubo)
    longo, atraves = (x, y) if lado in ("north", "south") else (z, abs(x) if lado in ("up", "down") else y)
    a, fio = campo(x, y, z, 6), campo(longo / 5, atraves / .8, x * 0 + (lado in ("up", "down")), 1)
    t.tons(ARDOSIA, 2 + (a > .5) + (fio > .52) - (fio < .24) + (lado == "up") - (lado == "down"))


ENTRA = (-4.6, 19.3, 4.2)                                    # onde a picareta furou o casco


def placa(t, lado, cubo):
    """Toda placa tem o contorno escuro e, por dentro, um fio de luz em cima: no escuro da caverna é ele que mostra a forma."""
    _pedra(t, lado, cubo)
    t.moldura(ARDOSIA)


def escudo(t, lado, cubo):
    """O escudo atrás da cabeça: só a beira da frente é clara, para ele não parecer um vidro com caixilho."""
    _pedra(t, lado, cubo)
    x, frente = abs(onde(t, lado, cubo)[0]), t.y == (t.h - 2 if lado == "up" else 1)
    t.cor(ARDOSIA[0], (t.beira() == 0) | ((x < .5) & (lado == "up")))
    t.cor(ARDOSIA[5], (t.beira() == 1) & frente)


PONTOS = ((2, .8), (5, 1), (8, 1), (11, .8), (14, .6), (17, .4))      # (onde, na emenda, e o tamanho): crescem no meio e somem no rabo


def asa_dura(t, lado, cubo):
    """A meia casca: pedra, o líquen que subiu pelo lado esquerdo, a rachadura da picareta no direito, e os pontos acesos rente à emenda."""
    _pedra(t, lado, cubo)
    x, y, z = onde(t, lado, cubo)
    if lado in ("up", "west", "east") and cubo["origin"][2] < 5:
        alto = y if lado != "up" else 20 - (x - 4.85) * .74                # uma mancha só, larga na barra de baixo e fina no alto
        cresce = 1 - abs(z - 6.5) / (6.6 - .3 * (alto - 5)) + 1.3 * (campo(alto, z, z * 0, 2) - .5) + .9 * (campo(alto, z, z * 0, .8, 7) - .5)
        t.tons(LIQUEN, 1 * (cresce > .55) + (cresce > .85) + (campo(alto, z, z * 0, 1, 5) > .66), (cresce > .3) & (x > 3))
    t.moldura(ARDOSIA)
    if lado == "up":
        t.cor(ARDOSIA[5], (t.beira() == 1) & (abs(x) > 1))
        t.cor(ARDOSIA[0], abs(x) < .6)                                       # a emenda, que se vê até de frente
        if cubo["origin"][2] < 5:
            longe = np.hypot(x - ENTRA[0], z - ENTRA[2])
            racha = longe * abs(np.sin(2 * np.arctan2(z - ENTRA[2], x - ENTRA[0]) + .9))
            t.cor(ARDOSIA[6], (racha < 1.1) & (longe < 5.2) | (longe < 2))
            t.cor(ARDOSIA[0], (racha < .55) & (longe < 5) | (longe < 1.5))
        if cubo["origin"][1] > 17 and min(abs(cubo["origin"][0]), abs(cubo["origin"][0] + cubo["size"][0])) < .2:
            for lugar, raio in PONTOS:
                ponto = np.hypot(abs(x) - 2.5, z - lugar)
                t.tons(BRILHO, ponto < .5 * (raio > .7), ponto < raio, luz=True)


def forro(t, lado, cubo):
    """O lado de dentro da casca: liso e escuro, com a beira grossa da pedra."""
    t.tons(CASTANHO, 1 + (t.ruido(5) > .5))
    t.cor(ARDOSIA[4], t.beira() == 0)


def ventre(t, lado, cubo):
    """Os anéis do corpo mole, que só aparecem quando a casca abre."""
    _, y, z = onde(t, lado, cubo)
    v = (y if lado == "south" else z) % 3
    t.tons(CASTANHO, 2 + (v < 1) - (v > 2.4) - (lado == "down") + (t.ruido(3) > .7))
    t.cor(CASTANHO[0], v > 2.6)


def quitina(t, lado, cubo):
    """Preto azulado e lustroso, com um risco de luz em cima."""
    t.tons(QUITINA, 2 + (t.ruido(3.5) > .55) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 4:
        t.cor(QUITINA[0], t.beira() == 0)
        t.cor(QUITINA[5 if lado == "up" else 4], (t.y == 1) & (t.beira() == 1))


def canela(t, lado, cubo):
    """A canela clareia para castanho perto do chão."""
    v = t.y / max(1, t.h - 1) if lado not in ("up", "down") else np.zeros((t.h, t.w))
    t.tons(QUITINA, 2 + (t.x == 0) + (t.ruido(3) > .6))
    t.tons(CASTANHO, 2 + (t.x == 0), v > .72 + .12 * (t.x % 2))


def espora(t, lado, cubo): t.tons(CASTANHO, 4 + (t.y == 0) + (t.beira() > 0))


def cara(t, lado, cubo):
    """A cara chata, com a boca escura atrás dos palpos."""
    quitina(t, lado, cubo)
    if lado == "north":
        t.cor(QUITINA[0], (abs(t.x - (t.w - 1) / 2) < 5) & (t.y > 6))


def olho(t, lado, cubo):
    t.tons(BRILHO, 1 + (t.beira() > 0) + (t.x + t.y < 4), luz=True)
    if lado == "north":
        t.cor(QUITINA[0], (abs(t.x - (t.w - 1) / 2) < 1) & (t.beira() > 0))


def tesoura(t, lado, cubo):
    """Castanho polido: o fio de dentro é claro, e escurece para fora."""
    v = t.y / max(1, t.h - 1)
    t.tons(CASTANHO, 3 + (lado == "up") - (lado == "down") + (t.ruido(3) > .6) - (v > .7) * (lado not in ("up", "down")))
    if min(t.w, t.h) >= 4:
        t.cor(CASTANHO[0], t.beira() == 0)
        t.cor(CASTANHO[5], (t.y == 1) & (t.beira() == 1) if lado != "up" else t.beira() == 1)


def gume(t, lado, cubo): t.tons(CASTANHO, 5 + (t.beira() > 0) - (lado == "down"))


def palpo(t, lado, cubo): t.tons(CASTANHO, 3 + (t.y == 0) - (t.y > 3))


def lasca(t, lado, cubo):
    """Onde a ponta quebrou: só o miolo é claro."""
    tesoura(t, lado, cubo)
    if lado == "north":
        t.tons(CASTANHO, 6 - (t.y > t.h / 2))


def antena(t, lado, cubo): t.tons(QUITINA, 4 + (t.y % 2))


def ponta_acesa(t, lado, cubo): t.tons(BRILHO, 2 + (t.beira() > 0), luz=True)


def asa_fina(t, lado, cubo):
    """Âmbar, com as nervuras abrindo da raiz para a ponta."""
    x, _, z = onde(t, lado, cubo)
    x = abs(x)
    veio, cruz = (x + z * .16) % 1.7 < .45, (z + (x // 1.7) * 1.6) % 3.6 < .45
    t.tons(AMBAR, 2 + (campo(x, x * 0, z, 3) > .5) + (z < 4))
    t.tons(AMBAR, 1, veio | cruz)
    t.cor(AMBAR[0], (t.beira() == 0) & (abs(z - 8) > .6))    # as duas chapas são uma asa só: sem risco na divisa


def cordame(t, lado, cubo): t.tons(CORDA, 1 + ((t.x + t.y) % 3 == 0) + (t.x == 0))


def _de_oficina(tabela):
    """A picareta: o contorno escuro e o fio de luz em cima, como o ícone dela no jogo."""
    def pinta(t, lado, cubo):
        t.tons(tabela, 5 + (t.ruido(3) > .55) + (lado == "up") - (lado == "down"))
        if min(t.w, t.h) >= 3:
            t.cor(tabela[0], t.beira() == 0)
    return pinta


ferro, cabo = _de_oficina(FERRO), _de_oficina(MADEIRA)


def caco(t, lado, cubo): t.tons(ARDOSIA, 4 + (t.ruido(2) > .5) + (lado == "up") - (lado == "down") * 2 - 2 * (t.y == t.h - 1))


# ---------- o corpo ----------

DOIS = (("left", 1), ("right", -1))
PATAS = (("front", -4, 36), ("mid", 3, 0), ("back", 9.5, -34))   # de onde sai cada pata, e para onde ela aponta


def _pata(s, n, nome, z, vira):
    """Coxa para cima, canela para baixo, e a espora em gancho no meio dela. As patas são do chão, e não do corpo: ele sobe e desce, e o pé não escorrega."""
    return [osso(f"leg_{nome}_{n}", "root", (7.5 * s, 7.5, z), [par(s, quitina, [7, 6, z - 1.4], [10, 3, 2.8], east=nada)], (0, vira * s, -28 * s)),
            osso(f"shin_{nome}_{n}", f"leg_{nome}_{n}", (16 * s, 7.5, z), [
                par(s, canela, [15, -3.9, z - 1], [2, 12.6, 2], down=nada), detalhe(par(s, espora, [16.5, 1.25, z - .5], [3, 1, 1], [0, 0, 38], [16.5, 2, z], east=nada, down=nada)),
                silhueta(par(s, espora, [14.9, -4, z - .75], [4.35, 1.1, 1.5], [0, 0, 17], [16, -3.5, z], east=nada))], (0, 0, 11 * s))]


def _dura(s, n):
    """Uma asa dura: oca, curva de placas inclinadas em volta da quina de cima, com a dobradiça na frente. A emenda de trás fica um fio para o lado: as beiras das placas não brigam."""
    return osso(f"case_{n}", "body", (7 * s, 17, .5), [
        par(s, asa_dura, [0, 17.4, .05 if s > 0 else .16], [5, 3, 9.5 if s > 0 else 9.3], [0, 0, 14], [0, 20.4, 9.5], down=forro), par(s, asa_dura, [4.85, 16.19, .1], [11.75, 3, 10], [0, 0, 48], [4.85, 19.19, 10], down=forro),
        par(s, asa_dura, [9.6, 5, 0], [3.2, 5.9, 13.4], east=forro),
        par(s, asa_dura, [-.06 * s, 17.4, 9.5], [6, 3, 12], [-56, 0, 14], [0, 20.4, 9.5], down=forro), par(s, asa_dura, [6.4, 16.19, 10], [8.5, 3, 8.5], [-50, 0, 48], [4.85, 19.19, 10], down=forro, north=nada),
        par(s, asa_dura, [0, 5.3, 12.9], [10, 5.4, 3.2], north=forro)])


def _mandibula(s, n, *ponta):
    """Três trechos em arco, cada um mais fino, com um dente no meio do lado de dentro."""
    return osso(f"mandible_{n}", "head", (3.8 * s, 5.8, -11.5), [
        par(s, tesoura, [2, 4.55, -18.5], [3.6, 3.5, 7.5], [0, -30, 0], [3.8, 6.3, -11.5], south=nada), par(s, tesoura, [5.9, 4.9, -23.25], [2.8, 2.8, 6.5], [0, 5, 0], [7.3, 6.3, -17.5], south=nada),
        par(s, gume, [4.2, 5.5, -20.5], [2.6, 1.4, 1.6], [0, 16, 0], west=nada, south=nada), *ponta], (-34, -44 * s, 0))


X, Y, Z = ENTRA[0], ENTRA[1] + 5.8, ENTRA[2] - 1.5           # o olho da picareta, onde o ferro encontra o cabo


def corpo(estado=None):
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 6, 9), [
            c(ventre, [-8, 5.25, -1], [16, 7.5, 12]), c(placa, [-9.5, 5, -7.2], [19, 4.4, 7.3]), c(_pedra, [-5, 9.2, -7.4], [10, 2.4, 7.4], up=nada, down=nada, east=nada, west=nada, south=nada),
            c(escudo, [-4, 15, -12.3], [8, 3, 12.5], [26, 0, 0], [0, 18, .2]), *dois(escudo, [4.5, 15, -12], [9.7, 3, 12.2], [26, 0, 32], [2.7, 18, .15], east=nada)]),
        *[osso(f"chip_{k}", "body", (x, 10, z), [c(caco, [x - 1.4, 8.7, z - 1.3], [2.8, 2.4, 2.6], [20, 35 * k, 0])]) for k, (x, z) in enumerate(((-6, -4), (-2, -4), (2, -4), (6, -4)))],
        osso("head", "body", (0, 8.5, -7), [
            c(cara, [-5.25, 5.25, -13], [10.5, 6, 6.5], south=nada), *dois(olho, [2.4, 8.6, -13.4], [2.9, 2.1, 2.4], south=nada, down=nada), *dois(quitina, [.4, 10.5, -13.9], [5.9, 1.5, 5], [0, 0, -13], [.4, 11, -12]),
            *[detalhe(p) for p in dois(palpo, [.6, 4.9, -13.9], [1.2, 2.6, 1.2], [0, 0, -16], south=nada)]]),
        _mandibula(1, "left", par(1, lasca, [6, 5.3, -25], [2.2, 2.2, 2.6], [0, 36, 0], [7, 6.3, -22.6], south=nada), par(1, lasca, [6.9, 5.4, -26], [1.2, 1.2, 1.2], [0, 36, 0], [7, 6.3, -22.6], south=nada)),
        _mandibula(-1, "right", par(-1, tesoura, [6.1, 5.4, -28.3], [1.8, 1.8, 6.2], [0, 44, 0], [7, 6.3, -22.6], south=nada)),
        *[osso(f"antenna_{n}", "head", (4 * s, 11.5, -11), [silhueta(par(s, antena, [3.6, 11.1, -16.5], [.8, .8, 9.5], south=nada)), par(s, ponta_acesa, [3.2, 10.7, -18.5], [1.6, 1.6, 2.25])], (-32, -46 * s, 0)) for n, s in DOIS],
        osso("wings", "body", (0, 14.3, 1)),
        *[osso(f"wing_{n}", "wings", (3 * s, 14.3, 1), [par(s, asa_fina, [.4, 14.3, 0], [5.6, .3, 8]), par(s, asa_fina, [1, 14.3, 8], [4.2, .3, 3.5])]) for n, s in DOIS],
        _dura(1, "left"), _dura(-1, "right"),
        osso("pickaxe", "case_right", ENTRA, [
            silhueta(c(ferro, [X - 1.3, Y - 1.8, Z - 1.7], [2.6, 3.6, 3.2])), silhueta(c(ferro, [X - 1, Y - 10, Z - 1.35], [2, 8.8, 2.6], [15, 0, 0], [X, Y - 1.2, Z])),
            silhueta(c(ferro, [X - 1, Y + 1.2, Z - 1.35], [2, 4.6, 2.6], [-15, 0, 0], [X, Y + 1.2, Z])), silhueta(c(ferro, [X - .75, Y + 5.2, Z - .1], [1.5, 3.6, 1.9], [-34, 0, 0], [X, Y + 5.4, Z + .8])),
            silhueta(c(cabo, [X - .9, Y - .9, Z + 1], [1.8, 1.8, 12.5])), detalhe(c(cordame, [X - 1.15, Y - 1.15, Z + 6.6], [2.3, 2.3, 1.8]))], (30, 40, 0)),
        osso("rope", "pickaxe", (X, Y - .6, Z + 7.5), [detalhe(c(cordame, [X - .45, Y - 3.8, Z + 7.05], [.9, 3.2, .9], up=nada, down=nada)), detalhe(c(cordame, [X - .85, Y - 5.2, Z + 6.65], [1.7, 1.5, 1.7]))], (-30, 0, 0)),
        *[b for s, n in ((1, "left"), (-1, "right")) for nome, z, vira in PATAS for b in _pata(s, n, nome, z, vira)]]


# ---------- como se mexe ----------

TESOURADA, ZUMBIR, PEDRA, CAVUCAR = 1.6, 3.4, 5.4, 3.0
O, UM, SUMIU = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
TRIPE = [(f"{nome}_{n}", s, 0 if (nome == "mid") == (s < 0) else 180) for n, s in DOIS for nome, *_ in PATAS]   # três patas no chão, três no ar
COXA, CANELA, DOBRA, JOELHO = 8.5, 11.3, -28, 11             # os tamanhos da pata, e os giros dela em pé (os de _pata)


def _estica(joelho, bica, vira, rola):
    """Onde fica o pé, contado do quadril, com a pata do lado +x nesses giros."""
    b, p, g, a = np.radians((joelho, bica, vira, rola))
    x, y = COXA - CANELA * np.sin(b), -CANELA * np.cos(b)
    x, y, z = x * np.cos(g) - y * np.sin(p) * np.sin(g), y * np.cos(p), -x * np.sin(g) - y * np.sin(p) * np.cos(g)
    return np.array((x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a), z))


def alcanca(vira, quadril, pe, bica):
    """Quanto a coxa e a canela giram para o pé ir `pe` para longe do lugar dele, com o quadril fora do lugar em `quadril`. `bica` leva a pata para a frente do corpo."""
    alvo = _estica(JOELHO, 0, vira, DOBRA) + pe - quadril
    joelho = np.degrees(np.arcsin(np.clip((COXA ** 2 + CANELA ** 2 - alvo @ alvo) / (2 * COXA * CANELA), -1, 1)))
    x, y, fundo = _estica(joelho, bica, 0, 0)
    gira = np.arctan2(fundo, x) - np.arcsin(np.clip(alvo[2] / np.hypot(x, fundo), -1, 1))
    rola = np.arctan2(y, x * np.cos(gira) + fundo * np.sin(gira)) - np.arctan2(alvo[1], alvo[0])
    return (bica, np.degrees(gira) - vira, np.degrees(rola) - DOBRA), joelho - JOELHO


def corpo_e_patas(dura, *poses, pes={}):
    """O corpo em cada hora, (tempo, desloca, gira), e as patas que o acompanham: os ossos delas são do chão, o quadril vai com o corpo, e o pé fica onde estava.
    `pes`: {(pata, lado): as horas de um pé que sai do lugar, (tempo, desloca, bica)}."""
    poses = [(0, O, O), *poses, (dura, O, O)]
    horas, ossos = [t for t, *_ in poses], {"body": {"position": chaves(*((t, p) for t, p, _ in poses)), "rotation": chaves(*((t, g) for t, _, g in poses))}}
    for n, s in DOIS:
        for nome, z, vira in PATAS:
            anda, coxa, canela = [], [], []
            for t, pe, bica in pes.get((nome, s), [(t, O, 0) for t in horas]):
                desloca, gira = ([float(np.interp(t, horas, [p[k][e] for p in poses])) for e in range(3)] for k in (1, 2))
                x, y, fundo = transforma(espelha((0, 6, 9)), gira, desloca)((-7.5 * s, 7.5, z))
                quadril = np.array((-x * s - 7.5, y - 7.5, fundo - z))
                (a, b, d), joelho = alcanca(vira, quadril, pe, bica)
                anda.append((t, tuple(round(float(v), 2) for v in quadril * (s, 1, 1))))
                coxa.append((t, tuple(round(float(v), 2) for v in (a, b * s, d * s))))
                canela.append((t, (0, 0, round(float(joelho * s), 2))))
            ossos |= {f"leg_{nome}_{n}": {"position": chaves(*anda), "rotation": chaves(*coxa)}, f"shin_{nome}_{n}": {"rotation": chaves(*canela)}}
    return ossos


def movimentos():
    parado = {
        "body": {"position": [0, onda(.35, 110), 0]}, "head": {"rotation": ["q.target_x_rotation * 0.25", "math.clamp(q.target_y_rotation, -45, 45) * 0.3", 0]}, "rope": {"rotation": [onda(4, 85), 0, onda(5, 60, 40)]},
        **{f"mandible_{n}": {"rotation": [0, f"({onda(5, 75, 20 * s)}) * {-s}", 0]} for n, s in DOIS},
        **{f"antenna_{n}": {"rotation": [onda(9, 130, 70 * s), onda(12, 85, 50 * s), 0]} for n, s in DOIS}}
    andar = {                                                # o passo de tripé dos insetos
        "body": {"rotation": [0, passo(1.5, 0, 200), passo(1.5, 90, 200)]}, "rope": {"rotation": [passo(10, 0, 200), 0, 0]},
        **{f"leg_{p}": {"rotation": [0, passo(15 * s, a, 200), f"math.max(0, {passo(17, a + 90, 200)}) * {-s}"]} for p, s, a in TRIPE},
        **{f"shin_{p}": {"rotation": [0, 0, f"math.max(0, {passo(12, a + 90, 200)}) * {s}"]} for p, s, a in TRIPE}}
    frente = [(0, O, 0), (.4, (-1, 3.5, 7), 0), (.62, (-1, 4, 7.5), 0), (.78, (0, 0, -2), 0), (1.2, (0, 0, -2), 0), (1.4, (0, 1.5, -1), 0), (TESOURADA, O, 0)]
    tesourada = {                                            # empina, abre tudo, e fecha com o corpo inteiro atrás
        **corpo_e_patas(TESOURADA, (.45, (0, .5, 3), (-14, 0, 0)), (.62, (0, .5, 3.4), (-15, 0, 0)), (.7, (0, 0, -.5), (-5, 0, 0)), (.78, (0, -.5, -4), (4, 0, 0)), (1.05, (0, -.3, -3.6), (2, 0, 0)), pes={("front", 1): frente, ("front", -1): frente}),
        "head": {"rotation": chaves((0, O), (.45, (-8, 0, 0)), (.62, (-8, 0, 0)), (.78, (6, 0, 0)), (1.05, (3, 0, 0)), (TESOURADA, O))},
        **{f"mandible_{n}": {"rotation": retas((0, O), (.4, (-2, -4 * s, 0)), (.68, (-2, -8 * s, 0)), (.78, (23, 64 * s, 0)), (.84, (23, 58 * s, 0)), (.9, (23, 63 * s, 0)), (1.15, (23, 62 * s, 0)), (TESOURADA, O))} for n, s in DOIS},
        **{f"antenna_{n}": {"rotation": chaves((0, O), (.45, (-30, 32 * s, 0)), (.78, (-46, 40 * s, 0)), (1.1, (-30, 20 * s, 0)), (TESOURADA, O))} for n, s in DOIS},
        "rope": {"rotation": chaves((0, O), (.45, (15, 0, 0)), (.8, (-40, 0, 0)), (1.05, (22, 0, 0)), (1.3, (-10, 0, 0)), (TESOURADA, O))}}
    bate, torce = "math.sin(q.anim_time * 2900) * 12", "24 + math.cos(q.anim_time * 2900) * 17"   # a asa torce enquanto bate, como a dos insetos: a face dela aparece ora de frente, ora de costas
    zumbir = {                                               # abre a casca, as asas de âmbar saem de baixo e viram um borrão
        **corpo_e_patas(ZUMBIR, (.25, (0, -1.4, 0), (3, 0, 0)), (.6, (0, 1.6, 0), (-8, 0, 0)), (2.6, (0, 1.6, 0), (-8, 0, 0)), (2.95, (0, -.8, 0), (1, 0, 0))),
        **{f"case_{n}": {"rotation": chaves((0, O), (.25, O), (.6, (68, 44 * s, -18 * s)), (.75, (62, 40 * s, -14 * s)), (2.55, (62, 40 * s, -14 * s)), (2.9, O), (ZUMBIR, O)),
                         "position": chaves((0, O), (.25, O), (.6, (4 * s, 2, 3)), (2.55, (4 * s, 2, 3)), (2.9, O), (ZUMBIR, O))} for n, s in DOIS},
        "wings": {"rotation": retas((0, O), (.4, O), (.75, (24, 0, 0)), (.8, (torce, 0, 0)), (2.4, (torce, 0, 0)), (2.45, (24, 0, 0)), (2.7, O), (ZUMBIR, O))},
        **{f"wing_{n}": {"rotation": retas((0, O), (.4, O), (.75, (0, 64 * s, 10 * s)), (.8, (0, 64 * s, f"10 * {s} + {bate} * {s}")), (2.4, (0, 64 * s, f"10 * {s} + {bate} * {s}")), (2.45, (0, 64 * s, 10 * s)), (2.7, O), (ZUMBIR, O)),
                         "scale": retas((0, UM), (.4, UM), (.75, (1.7, 1, 1.9)), (2.4, (1.7, 1, 1.9)), (2.7, UM), (ZUMBIR, UM))} for n, s in DOIS},
        **{f"mandible_{n}": {"rotation": chaves((0, O), (.25, (0, 10 * s, 0)), (.6, (7, -4 * s, 0)), (2.5, (7, -4 * s, 0)), (2.95, (15, 34 * s, 0)), (ZUMBIR, O))} for n, s in DOIS},
        **{f"antenna_{n}": {"rotation": chaves((0, O), (.6, (-24, 0, 0)), (2.5, (-24, 0, 0)), (ZUMBIR, O))} for n, _ in DOIS},
        "rope": {"rotation": chaves((0, O), (.4, (-20, 0, 0)), (.75, (-50, 0, 20)), (2.55, (-44, 0, 20)), (3, (18, 0, 0)), (ZUMBIR, O))}}
    volta, dentro, fora = 4.1, (0, -4.5, 2.6), (0, -4.5, -10.3)  # a antena corre deitada por dentro do corpo e sai pela fresta de baixo do escudo

    def deita(s): return 30, 36 * s, 0
    virar_pedra = {                                          # dobra as patas para baixo do casco, fecha as mandíbulas, recolhe a cabeça e senta; espia com uma antena, com a outra, e desdobra
        "body": {"position": chaves((0, O), (.2, (0, 1, 0)), (.42, (0, .6, 0)), (.75, (0, -4.9, 0)), (.83, (0, -4.6, 0)), (.92, (0, -4.9, 0)), (volta, (0, -4.9, 0)), (volta + .3, (0, .4, 0)), (volta + .6, (0, 1, 0)), (PEDRA, O))},
        "head": {"position": retas((0, O), (.34, O), (.46, (0, -2.4, 4)), (.54, (0, -2.4, 7.5)), (.62, (0, .4, 9.6)), (volta + .06, (0, .4, 9.6)), (volta + .13, (0, -2.4, 7)), (volta + .19, (0, -2.4, 4)), (volta + .28, O), (PEDRA, O))},
        **{f"mandible_{n}": {"rotation": retas((0, O), (.12, (0, -8 * s, 0)), (.3, (15, 68 * s, 0)), (volta + .28, (15, 68 * s, 0)), (volta + .6, (0, -8 * s, 0)), (PEDRA, O)),
                             "scale": retas((0, UM), (.22, UM), (.34, SUMIU), (volta + .28, SUMIU), (volta + .42, UM), (PEDRA, UM))} for n, s in DOIS},
        **{f"antenna_{n}": {"rotation": retas((0, O), (.2, O), (.4, deita(s)), (a + .3, deita(s)), (a + .42, (4, 44 * s, 0)), (a + .58, (10, 74 * s, 0)), (a + .74, (0, 12 * s, 0)), (a + .88, (8, 56 * s, 0)), (a + 1, deita(s)), (volta + .28, deita(s)), (volta + .5, (-14, 0, 0)), (PEDRA, O)),
                            "position": retas((0, O), (.34, O), (.6, dentro), (a, dentro), (a + .3, fora), (a + 1, fora), (a + 1.2, dentro), (volta, dentro), (volta + .28, O), (PEDRA, O))} for n, s, a in (("left", 1, 2.1), ("right", -1, 2.7))},
        **{f"leg_{nome}_{n}": {"rotation": retas((0, O), (.22, O), (.42, (0, 0, 28 * s)), (volta + .22, (0, 0, 28 * s)), (volta + .4, O), (PEDRA, O)), "position": retas((0, O), (.2, (0, 1.2, 0)), (.42, (-6 * s, -3, 0)), (volta + .22, (-6 * s, -3, 0)), (volta + .31, (-3 * s, 1, 0)), (volta + .4, (0, 1.4, 0)), (volta + .65, O), (PEDRA, O)),
                               "scale": retas((0, UM), (.46, UM), (.62, SUMIU), (volta, SUMIU), (volta + .12, UM), (PEDRA, UM))} for n, s in DOIS for nome, *_ in PATAS},
        **{f"shin_{nome}_{n}": {"rotation": retas((0, O), (.08, O), (.3, (0, 0, 72 * s)), (volta + .27, (0, 0, 72 * s)), (volta + .52, O), (PEDRA, O))} for n, s in DOIS for nome, *_ in PATAS},
        "rope": {"rotation": chaves((0, O), (.7, (-24, 0, 0)), (.95, (14, 0, 0)), (1.25, (-6, 0, 0)), (1.55, O), (volta, O), (volta + .5, (22, 0, 0)), (PEDRA, O))}}
    golpes = [.5 + .24 * k for k in range(8)]                # uma pata, depois a outra
    abaixa, inclina = (0, 2.6, -1), 17

    def cava(s):
        """O pé vai na frente da cabeça, crava, e raspa para trás rente ao chão."""
        meus, x = golpes[::2] if s > 0 else golpes[1::2], [(0, O, 0)]
        for g in meus:
            x += [(g - .16, (-5.5, 5.5, -9), -50), (g - .04, (-8, 2.8, -9), -58), (g + .07, (-8, 2.4, -4), -46), (g + .17, (-6, 1.8, 0), -26)]
        return [*x, (2.62, (-2, 2, 0), -10), (CAVUCAR, O, 0)]

    def voa(k):
        """Um caco sai de onde o pé raspou, passa por cima do casco e cai atrás. O corpo está inclinado: as alturas são as dele, e não as do chão."""
        s, x, z, sai = (1, -1)[k % 2], (-6, -2, 2, 6)[k], -4, [golpes[k], golpes[k + 4]]

        def ate(*lugar): return tuple(a - b for a, b in zip(lugar, (x, 10, z)))      # conta a partir de onde ele descansa, dentro do escudo
        anda, cresce = [(0, O)], [(0, UM), (.01, SUMIU)]
        for g in sai:
            anda += [(g, O), (g + .01, ate(8.5 * s, 4.5, -13)), (g + .3, ate(12 * s, 27, -4)), (g + .5, ate(9 * s, 25, 10)), (g + .78, ate(8 * s, -4, 25)), (g + .79, O)]
            cresce += [(g + .01, SUMIU), (g + .05, UM), (g + .7, UM), (g + .78, SUMIU)]
        return {"position": retas(*anda, (CAVUCAR, O)), "scale": retas(*cresce, (CAVUCAR - .01, SUMIU), (CAVUCAR, UM)), "rotation": retas((0, O), (CAVUCAR - .01, (900, 400 * s, 0)), (CAVUCAR, O))}
    cavucar = {                                              # baixa a cara para o buraco e raspa a rocha com as patas da frente
        **corpo_e_patas(CAVUCAR, (.32, abaixa, (inclina, 0, 0)), *[(g, abaixa, (inclina, 3 * (-1) ** k, 2 * (-1) ** k)) for k, g in enumerate(golpes)], (2.6, (0, .8, -.3), (6, 0, 0)), pes={("front", s): cava(s) for _, s in DOIS}),
        "head": {"rotation": chaves((0, O), (.35, (3, 0, 0)), *[(g, (3, 5 * (-1) ** k, 0)) for k, g in enumerate(golpes)], (CAVUCAR, O))},
        **{f"mandible_{n}": {"rotation": chaves((0, O), (.35, (-9, 14 * s, 0)), (2.4, (-9, 14 * s, 0)), (2.75, (-3, 12 * s, 0)), (CAVUCAR, O))} for n, s in DOIS},
        **{f"antenna_{n}": {"rotation": chaves((0, O), (.35, (-26, 24 * s, 0)), (2.4, (-26, 24 * s, 0)), (CAVUCAR, O))} for n, s in DOIS},
        **{f"chip_{k}": voa(k) for k in range(4)},
        "rope": {"rotation": chaves((0, O), *[(g, (0, 0, 14 * (-1) ** k)) for k, g in enumerate(golpes)], (CAVUCAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "tesourada": gesto(TESOURADA, tesourada), "zumbir": gesto(ZUMBIR, zumbir), "virar_pedra": gesto(PEDRA, virar_pedra), "cavucar_chao": gesto(CAVUCAR, cavucar)}


MOB = Mob(
    nome="besouro_assassino", titulo={"pt_BR": "Besouro Assassino", "en_US": "Killer Beetle"}, corpo=corpo, movimentos=movimentos,
    faz="Caça nos túneis fundos fingindo que é uma pedra. Quando o mineiro chega perto, a pedra abre as mandíbulas.",
    acoes={"tesourada": (TESOURADA, "minecraft:shears"), "zumbir": (ZUMBIR, "minecraft:phantom_membrane"), "virar_pedra": (PEDRA, "minecraft:deepslate"), "cavucar_chao": (CAVUCAR, "minecraft:iron_shovel")},
    melhor={"tesourada": .36, "zumbir": .4065, "virar_pedra": .35, "cavucar_chao": .52}, ovo=("#394050", "#6CCE9E"), caixa=(1.6, 1.2), limites=(5, 4, 1.4), vida=40)
