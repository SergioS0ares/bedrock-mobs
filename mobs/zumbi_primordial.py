"""Zumbi Primordial: um dos antigos da cidade antiga, que quis a imortalidade pelo poder das almas. O primeiro zumbi, e a raiz dos zumbis e dos esqueletos.

A história está no corpo: o peito aberto, com a chama de alma que ele tentou segurar presa atrás das costelas; o sculk que nasce dessa ferida e toma o ombro e
metade da cabeça; um braço ainda de carne e o outro já só osso; o queixo pendurado por um fio; e o que sobrou de quem ele era: a saia e a capa em trapos do manto
de cerimônia, o colar e o diadema de ouro velho, e a lanterna de almas quebrada, que ele arrasta pela corrente presa no cinto.

O sculk é o do Golenzinho Corrompido (as mesmas tabelas e o mesmo pintor), desenhado pelo lugar no corpo: por isso a mancha continua de uma peça para a outra.
O anel do grito e a mancha em que ele derrete descansam escondidos dentro da bacia."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .golenzinho_corrompido import BRILHO, NEGRO, SCULK, onda_de_som, pinta_sculk
from .tinta import FERRO, OSSO, campo, escuro, nada, onde

CARNE = [(34, 42, 36), (54, 66, 54), (76, 92, 74), (96, 114, 90), (116, 134, 104), (138, 154, 122), (160, 174, 142)]
PANO = [(28, 42, 46), (42, 64, 68), (58, 86, 90), (78, 110, 112), (100, 134, 132), (128, 158, 152)]      # mais claro e mais cinza que o sculk: o mais escuro e o mais azul do corpo é sempre ele
OURO = [(46, 36, 18), (76, 60, 26), (108, 86, 36), (140, 112, 48), (170, 140, 64), (196, 168, 88), (220, 196, 124)]
ALMA = [(10, 44, 96), (16, 92, 160), (30, 150, 214), (84, 212, 240), (170, 244, 252), (236, 255, 255)]
VIDRO = [(38, 58, 78), (56, 84, 106), (86, 118, 138)]

# onde o sculk pegou: (x, y, z, raio), com o corpo em pé e reto. O +x é a esquerda dele: o lado do braço de osso
MANCHAS = ((1.4, 23.6, -2.8, 4.7), (6.2, 28.6, .4, 4.4), (3.4, 24.5, 3.6, 3.3), (3.4, 31, -1, 1.7), (2.2, 1.6, .8, 2.4), (-2.2, 1.2, 1, 1.9), (3.2, 12.6, 0, 1.6))
NUCA = 31.9                                                  # daqui para cima é o pescoço, o queixo e a cabeça: o sculk tomou a metade esquerda
TRONCO = ((-5, 19.5, -3), (5, 30.1, 3.5))


# ---------- a pintura ----------

def sculk(x, y, z):
    """Quanto de sculk tem em cada ponto: acima de zero, é sculk."""
    n = campo(x, y, z, 1.3) * 2 - 1
    sai = np.full(x.shape, -9.)
    for a, b, d, r in MANCHAS:
        sai = np.maximum(sai, r + 1.1 * n - np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - d) ** 2))
    return np.where(y > NUCA, np.maximum(sai, x - .7 + 1.5 * n), sai)


def _beira(t, lado, cubo, caixa):
    """A distância de cada ponto até a beira da peça, ou do bloco `caixa` (de, até) de que ela faz parte: o contorno segue o bloco, e não a emenda."""
    de, ate = caixa or (cubo["origin"], [o + s for o, s in zip(cubo["origin"], cubo["size"])])
    longe = [np.minimum(v - i, f - v) for v, i, f in zip(onde(t, lado, cubo), de, ate)]
    a, b = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}[lado]
    return np.minimum(longe[a], longe[b])


def tomado(pinta, contorno, caixa=None):
    """O material da peça, o sculk por cima onde ele pegou, e o contorno escuro."""
    def sai(t, lado, cubo):
        pinta(t, lado, cubo)
        x, y, z = onde(t, lado, cubo)
        quanto, beira = sculk(x, y, z), (_beira(t, lado, cubo, caixa) < .5) & (min(t.w, t.h) >= 4)
        pinta_sculk(t, quanto, x, y, z, None)
        t.cor(contorno, beira & (quanto <= 0))
        t.cor(SCULK[1], beira & (quanto > 0))
    return sai


def _carne(t, lado, cubo):
    """Carne podre, de um verde quase cinza: manchas de poucos tons e buracos escuros."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.7, 4)
    t.tons(CARNE, 3 + (a > .58) - (a < .36) + (lado == "up") - (lado == "down"))
    t.tons(CARNE, 1, campo(x, y, z, 1.1, 17) > .77)


def _costas(t, lado, cubo):
    """A pele colada no osso: a sombra de cada costela."""
    _carne(t, lado, cubo)
    if lado == "south":
        x, y, _ = onde(t, lado, cubo)
        t.cor(CARNE[1], (y % 2 < .5) & (abs(x) < 4.25))
        t.cor(CARNE[5], (y % 2 > 1.5) & (abs(x) < 4.25))


def _osso(t, lado, cubo):
    """Osso velho: claro em cima, manchado, escuro nos lados."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.5, 9)
    t.tons(OSSO, 4 + (a > .6) - (a < .34) + (lado == "up") - (lado in ("down", "east", "west")))


def _pano(t, lado, cubo):
    """O manto de cerimônia, desbotado: dobras em pé, e nos panos compridos a barra de ouro velho e a beira desfiada."""
    x, y, z = onde(t, lado, cubo)
    dobra = np.sin(x * 2.1 + z * 1.7)
    t.tons(PANO, 3 + (dobra > .35) - (dobra < -.5) + (campo(x, y, z, 2.2, 5) > .64) + (lado == "up") - (lado == "down"))
    if t.h >= 14:
        t.tons(OURO, 2 + (t.x % 3 == 1), (t.y >= t.h - 6) & (t.y < t.h - 4))
        t.cor(PANO[0], (t.y == t.h - 1) & (t.x % 2 == 0))


def _cinto(t, lado, cubo):
    """A bacia: o pano, e em volta o cinto de ouro velho, de onde pendem a saia e a corrente."""
    _pano(t, lado, cubo)
    if lado not in ("up", "down"):
        t.tons(OURO, 4 - t.y * 2 + (t.x % 4 == 1), t.y < 3)


def _ouro(t, lado, cubo):
    """Ouro velho: escurecido e sem brilho, em gomos."""
    a = t.ruido(3)
    t.tons(OURO, 3 + (a > .6) - (a < .3) + (lado == "up") - (lado == "down"))
    if lado not in ("up", "down"):
        t.tons(OURO, 5, t.y == 0)
        t.cor(OURO[1], t.x % 4 == 3)


carne, osso_nu, pano, ouro = tomado(_carne, CARNE[0]), tomado(_osso, OSSO[0]), tomado(_pano, PANO[0]), tomado(_ouro, OURO[0])
peito, ferro = tomado(_carne, CARNE[0], TRONCO), escuro(FERRO, 2)


def costela(t, lado, cubo):
    """Costela limpa: perto da chama o sculk não pega."""
    _osso(t, lado, cubo)
    if lado in ("north", "south"):
        t.cor(OSSO[1], t.y == t.h - 1)


def vertebras(t, lado, cubo):
    """A espinha saltada nas costas: um nó de osso a cada medida e meia."""
    osso_nu(t, lado, cubo)
    if lado != "up":
        t.cor(OSSO[0], onde(t, lado, cubo)[1] % 1.5 < .5)


def crosta(t, lado, cubo):
    """A casca de sculk que cresceu por cima dele. Onde a mancha do corpo acaba, a beira dela acaba em degraus, na cor da carne."""
    x, y, z = onde(t, lado, cubo)
    _carne(t, lado, cubo)
    dentro = sculk(x, y, z) > -1
    pinta_sculk(t, np.where(dentro, 1., -1.), x, y, z, None, .93)
    if min(t.w, t.h) >= 4:
        t.cor(SCULK[0], (t.beira() == 0) & dentro)


def poca(t, lado, cubo):
    """A mancha do chão. Ela cresce muito: sem pontos de luz nem contorno, que virariam borrões."""
    t.tons(SCULK, 1 + (t.ruido(1.5) > .5) + (lado == "up") * (t.grao() > .6))


def raiz(ponta=False):
    """Um fio de sculk. `ponta`: acende um ponto só, na ponta de trás."""
    def pinta(t, lado, cubo):
        t.tons(SCULK, 1 + (t.ruido(1.6) > .45) + (lado == "up"))
        if ponta and lado in ("south", "up"):
            t.tons(BRILHO, 2, (t.x == 0) & (t.y == 0), luz=True)
    return pinta


def veia(t, lado, cubo):
    """O fio de sculk que segura o queixo: mais claro que a casca, com a luz correndo por ele, para aparecer contra ela."""
    t.tons(SCULK, 3 + (t.x == 0))
    t.tons(BRILHO, 1, (t.x == 0) & (t.y % 2 == 0), luz=True)


def chama(t, lado, cubo):
    """Fogo de alma: branco no miolo, azul nas beiras."""
    a, longe = t.ruido(2, 3), abs(t.x - (t.w - 1) / 2) / t.w
    t.tons(ALMA, 1 + (a > .3) + (a > .58) + (longe < .34) + (longe < .17), luz=True)


def oco(t, lado, cubo):
    """O lado de dentro do peito: negro, com a luz da chama batendo nas paredes."""
    x, y, z = onde(t, lado, cubo)
    perto = np.sqrt(x ** 2 + (y - 23.5) ** 2 + (z + 1) ** 2)
    t.cor(NEGRO, t.x >= 0)
    t.tons(SCULK, 1 + (perto < 3.4) + (campo(x, y, z, 1, 12) > .6), perto < 4.8)


def _dentes(t, onde_):
    """Uma fileira de dentes: um claro, um vão escuro."""
    t.tons(OSSO, 6 - (t.x % 4 == 1), onde_ & (t.x % 2 == 0))
    t.cor(CARNE[0], onde_ & (t.x % 2 == 1))


def rosto(t, lado, cubo):
    """A cara de zumbi: a sobrancelha pesada, a órbita vazia, o olho que o sculk acendeu, o buraco do nariz e os dentes de cima na beira."""
    carne(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    t.cor(CARNE[1], (y > 37.5) & (y < 38) & (abs(x + 2) < 1.5))
    t.cor(SCULK[0], (y > 37.5) & (y < 38) & (abs(x - 2) < 1.5))
    alto = (y > 36) & (y < 37.5)
    t.cor(NEGRO, alto & (abs(abs(x) - 2) < 1))
    t.cor(CARNE[5], (y > 35.5) & (y < 36) & (abs(x + 2) < 1))
    t.tons(BRILHO, 2 + (abs(x - 2) < .5) * 2, alto & (abs(x - 2) < 1), luz=True)
    t.cor(CARNE[0], (abs(x) < .5) & (y > 35.5) & (y < 36.5))
    t.cor(CARNE[1], (y > 35) & (y < 35.5) & (abs(x) < 3.5))
    _dentes(t, (y < 35) & (abs(x) < 3.5))


def boca(t, lado, cubo):
    """O céu da boca e a língua que não tem mais: escuro."""
    t.cor(NEGRO, t.x >= 0)
    t.tons(SCULK, 1, t.ruido(2) > .6)


def goela(t, lado, cubo):
    """A frente do pescoço: carne, e da boca para dentro o escuro da garganta."""
    carne(t, lado, cubo)
    t.cor(NEGRO, onde(t, lado, cubo)[1] > 31.5)


def queixo(t, lado, cubo):
    """A mandíbula: a carne do rosto que continua, os dentes de baixo só na beira da frente, e o escuro da boca por dentro."""
    carne(t, lado, cubo)
    if lado == "up":
        boca(t, lado, cubo)
        _dentes(t, t.y == t.h - 1)
    elif lado == "north":
        _dentes(t, (t.y == 0) & (t.x > 0) & (t.x < t.w - 1))
        t.cor(CARNE[1], (t.y == 1) & (t.x > 0) & (t.x < t.w - 1))


def colar(t, lado, cubo):
    """O colar largo da cidade antiga, deitado nos ombros, com a pedra do meio já morta: negra, com um resto de azul."""
    ouro(t, lado, cubo)
    if lado == "north":
        meio = abs(t.x - (t.w - 1) / 2)
        t.cor(NEGRO, (meio < 1.5) & (t.y > 0))
        t.cor(ALMA[1], (meio < 1) & (t.y == 1))


def florao(t, lado, cubo):
    """A ponta do diadema, que sobe da testa: é ela que diz que a faixa é uma coroa. Leva a mesma pedra morta do colar."""
    t.tons(OURO, 4 + (t.y == 1))
    t.cor(OURO[1], t.beira() == 0)
    if lado == "north":
        t.cor(NEGRO, t.caixa(1, t.h - 5, 2, 2))
        t.cor(ALMA[1], t.caixa(1, t.h - 5, 1, 1))


def mao(pele, sombra):
    """A mão: os dedos compridos riscados na metade de baixo."""
    def pinta(t, lado, cubo):
        pele(t, lado, cubo)
        if lado in ("north", "south"):
            t.cor(sombra, (t.x % 2 == 1) & (t.y >= t.h * .4))
        elif lado == "down":
            t.cor(sombra, t.x % 2 == 1)
    return pinta


def lanterna(t, lado, cubo):
    """A lanterna de almas, apagada: as colunas de ferro nos cantos, o vidro azul desbotado, um painel quebrado, e um resto de brasa azul no fundo."""
    t.tons(VIDRO, 1 + ((t.x + t.y) % 5 == 1) - (t.y >= t.h - 3))
    if lado == "west":
        t.cor(NEGRO, t.forma([(2, 1), (5, 2), (4, 4), (6, 7), (2, 6), (3, 4)]))
    t.tons(ALMA, 3 + (t.y == t.h - 2), t.caixa(t.w // 2 - 1, t.h - 3, 2, 2), luz=True)
    t.tons(FERRO, 2 - (t.y % 4 == 3), (t.x == 0) | (t.x == t.w - 1))


def argola(t, lado, cubo):
    """Uma argola de ferro, com o furo pintado: a do cinto e a da alça da lanterna, onde a corrente prende."""
    t.tons(FERRO, 4 - (t.y == t.h - 1))
    t.cor(NEGRO, t.beira() >= 1)


def corrente(t, lado, cubo):
    """A corrente: elo sim, elo não, um de frente e o outro de lado."""
    de_lado = onde(t, lado, cubo)[1] % 2 < 1
    t.tons(FERRO, np.where(de_lado, 2 * (t.x % 2), 4))


# ---------- o corpo ----------

LADOS = (("left", 1), ("right", -1))
OMBRO, COTOVELO = (6.75, 28.6, .25), (6.75, 19.8, .25)


def _perna(n, s):
    """A coxa, e a canela com o pé; do caroço de sculk do calcanhar sai a raiz, grossa e depois fina, que ele arrasta."""
    fina = 4.6 if s > 0 else 3.4
    raizes = [par(s, raiz(), [1.2, -.75, 2.2], [1.6, 1.2, 5.2], north=nada), detalhe(par(s, raiz(True), [1.6, -.7, 7.2], [.8, .8, fina], [0, (-18 if s > 0 else -9) * s, 0], [2, -.3, 7.2], north=nada))]
    return [osso(f"leg_{n}", "body", (2 * s, 15, 0), [par(s, carne, [.5, 7.5, -1.5], [3, 8, 3], up=nada)], (-10, 0, 0)),
            osso(f"shin_{n}", f"leg_{n}", (2 * s, 7.75, 0), [
                par(s, carne, [.75, 1, -1.25], [2.5, 7.25, 2.5]), par(s, carne, [.4, -.3, -3.75], [3.2, 1.75, 5.5], [-10, 0, 0], [2, 1, 0]),
                detalhe(par(s, crosta, [.9, -.3, .9], [2.2, 2.5, 1.7], [-10, 0, 0], [2, 1, 0], down=nada))], (20, 0, 0)),
            osso(f"roots_{n}", f"shin_{n}", (2 * s, 0, 2.2), raizes, (-10, 0, 0))]


def corpo(estado=None):
    costelas = [(21.6, 4.55, 4.55), (23.6, 4.55, 2.4), (25.6, 4.55, 4.55)]         # a altura de cada par, e o comprimento da esquerda e da direita: uma quebrou
    return [
        osso("root", None, (0, 0, 0)),
        # a saia de trapos pende do cinto em quatro panos abertos para fora: os dos lados ficam aqui, os da frente e de trás balançam
        osso("body", "root", (0, 17, 0), [
            c(tomado(_cinto, PANO[0]), [-3.6, 13.5, -2.2], [7.2, 4, 4.4]), c(argola, [3.55, 14.5, -.35], [.7, 1.9, 1.9]),
            par(1, pano, [3.65, 9.5, -3.1], [.3, 6.7, 6.2], [0, 0, -8], [3.8, 16.2, 0]), par(-1, pano, [3.65, 7, -3.1], [.3, 9.2, 6.2], [0, 0, -8], [3.8, 16.2, 0])]),
        osso("patch", "root", (0, 16.4, 0), [c(poca, [-2.5, 16.25, -1], [5, .3, 2], down=nada), c(poca, [-1.6, 16.2, -1.55], [3.2, .3, 3.1], down=nada), c(poca, [-2.1, 16.15, -1.3], [4.2, .3, 2.6], down=nada)]),
        osso("wave", "body", (0, 14.3, 0), [c(onda_de_som, [-1.2, 14.2, z], [2.4, .2, .2]) for z in (-1.1, .9)] + [c(onda_de_som, [x, 14.2, -.9], [.2, .2, 1.8]) for x in (-1.2, 1)]),
        osso("robe_front", "body", (0, 16.2, -2.5), [c(pano, [-4.5, 5.5, -2.65], [5, 10.7, .3]), c(pano, [.5, 8.5, -2.65], [4, 7.7, .3])], (-5, 0, 0)),
        osso("robe_back", "body", (0, 16.2, 2.5), [c(pano, [0, 4.5, 2.35], [4.8, 11.7, .3]), c(pano, [-4.8, 8, 2.35], [4.8, 8.2, .3])], (5, 0, 0)),
        *[b for n, s in LADOS for b in _perna(n, s)],
        # a corrente desce do cinto até o chão e sobe até a alça da lanterna, que fica no chão (é filha do `root`): ele anda, e ela arrasta
        osso("chain", "body", (4.5, 15.4, .6), [c(corrente, [4, .4, .1], [1, 15, 1], up=nada, down=nada)], (11.5, 0, -3.5)),
        osso("lantern", "root", (7, 0, 10.5), [
            c(ferro, [4.5, 0, 10.5], [5, 1, 5]), c(lanterna, [5, 1, 11], [4, 5, 4]), c(ferro, [4.5, 6, 10.5], [5, 1, 5]), silhueta(c(ferro, [6, 7, 12], [2, 1.5, 2])),
            c(argola, [6.65, 8.5, 12.05], [.7, 1.9, 1.9])], (25, 12, 0)),
        osso("chain_low", "lantern", (7, 9.4, 13), [c(corrente, [6.5, -1, 12.5], [1, 10.4, 1], up=nada, down=nada)], (-56, 0, 1)),
        osso("torso", "body", (0, 17.5, .5), [
            c(carne, [-3.25, 16.5, -1.9], [6.5, 4, 4.2]), c(peito, [-5, 19.5, -3], [10, 1.5, 6.5], up=oco),
            c(tomado(_costas, CARNE[0], TRONCO), [-5, 21, 1], [10, 6.5, 2.5], north=oco), *dois(peito, [3.5, 21, -3], [1.5, 6.5, 4], east=oco),
            c(tomado(_carne, CARNE[0], ((-5.5, 19.5, -3), (5.5, 30.1, 3.5))), [-5.5, 27.5, -3], [11, 2.6, 6.5], down=oco),
            c(carne, [-2, 29.5, .6], [4, 5.2, 2.4], north=goela, up=nada), c(colar, [-4.25, 28.7, -3.4], [8.5, 1.6, 7.2]),
            c(crosta, [3.2, 28.6, -2.6], [5.4, 3.2, 5.8]), c(pano, [-6, 27.2, -3.3], [3.4, 3.2, 7.2]), c(vertebras, [-.75, 21.2, 3.5], [1.5, 7, 1])], (16, 0, 0)),
        # o resto da capa, deitado nas costas curvadas: a espinha aparece no rasgo do meio
        osso("cape", "torso", (-3, 30, 4), [c(pano, [-5.4, 14.5, 3.95], [3.8, 15.6, .3]), c(pano, [1.2, 22.5, 3.55], [3.2, 7.2, .3])]),
        osso("soul", "torso", (0, 21.1, -1.1), [c(chama, [-2, 21.1, -2.4], [4, 3.6, 2.6], down=nada, south=nada), c(chama, [-1, 24.7, -2.9], [2, 2, 1.6], south=nada)]),
        *[osso(f"ribs_{n}", "torso", (5 * s, 24, -3.25), [silhueta(par(s, costela, [5.15 - (e if s > 0 else d), y, -3.75], [e if s > 0 else d, 1, 1], west=nada)) for y, e, d in costelas]) for n, s in LADOS],
        osso("head", "torso", (0, 33.5, 1.5), [
            c(carne, [-4, 34.5, -5], [8, 5.5, 8], north=rosto, down=boca), c(ouro, [-4.3, 37.9, -5.3], [7, 1.6, 8.6]), c(florao, [-.8, 37.7, -5.9], [1.6, 3.6, .6]),
            c(crosta, [3.4, 34.3, -3.8], [1.2, 6.3, 7.4]), c(crosta, [-.4, 39.4, -3.8], [3.8, 1.2, 7.4])], (-12, -6, 9)),
        # o queixo é a parte de baixo do rosto: solto do lado direito, pendurado no fio de sculk do canto esquerdo
        osso("jaw", "head", (3.5, 34.5, .5), [c(queixo, [-3.5, 32, -4.7], [7, 2.5, 5.2]), c(veia, [3.5, 32.3, -2.2], [1, 4.3, 1], up=nada, east=nada)], (15, 0, -12)),
        osso("arm_left", "torso", OMBRO, [c(osso_nu, [6, 19.3, -.5], [1.5, 10, 1.5], down=nada), c(osso_nu, [5.6, 27.6, -.9], [2.3, 2, 2.3])], (-78, -17, 0)),
        osso("forearm_left", "arm_left", COTOVELO, [
            c(osso_nu, [5.6, 11, -.85], [1, 9.3, 1], up=nada), c(osso_nu, [6.9, 11, .1], [1, 9.3, 1], up=nada), c(osso_nu, [5.7, 19, -.75], [2.1, 1.6, 2]),
            c(mao(_osso, OSSO[0]), [5.5, 7.3, -.5], [2.5, 4, 1.2], [26, 0, 0], [6.75, 11.2, 0])], (25, 0, 0)),
        osso("arm_right", "torso", [-OMBRO[0], *OMBRO[1:]], [par(-1, carne, [5.5, 19.3, -1.05], [2.5, 10, 2.6]), par(-1, pano, [5.3, 24.4, -1.25], [2.9, 5, 3])], (-106, 8, 0)),
        osso("forearm_right", "arm_right", [-COTOVELO[0], *COTOVELO[1:]], [
            par(-1, carne, [5.6, 11, -.95], [2.3, 9.3, 2.4]), par(-1, ouro, [5.4, 11.8, -1.15], [2.7, 1.4, 2.8], up=nada, down=nada),
            par(-1, mao(_carne, CARNE[0]), [5.5, 7.5, -.7], [2.5, 3.8, 1.5], [22, 0, 0], [6.75, 11.2, 0])], (10, 0, 0))]


NASCER, MORDER, ESCUTAR, GRITO, MORTE = 3.6, 1.6, 3.0, 3.2, 3.6
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
VOLTA = 55                                                   # passo curto, de quem arrasta os pés
POCA = (4.6, 1, 7.6)                                         # quanto a mancha cresce no chão: as três placas viram um redondo de uns 23 de largura, rente a ele
JOELHOS = -6.4                                               # quanto a bacia desce para os joelhos encostarem no chão


def _poca(entra, volta, *passos):
    """A mancha no chão: (instante, quanto do tamanho cheio). `entra`: até quando ela encolhe dentro da bacia, antes de ir para o chão.
    `volta`: a duração da ação, quando no fim a mancha some e volta para a bacia."""
    tamanho = [(t, tuple(max(.05, k * v) for v in POCA)) for t, k in passos]
    lugar, fim = [(t, (0, .15 * v[1] - 16.4, -3)) for t, v in tamanho], passos[-1][0]
    if entra:
        tamanho, lugar = [(0, UM), (entra, SOME)] + tamanho, [(0, O), (entra, O)] + lugar
    if volta:
        tamanho, lugar = tamanho + [(fim + .1, UM), (volta, UM)], lugar + [(fim + .01, O), (volta, O)]
    return {"scale": retas(*tamanho), "position": retas(*lugar)}


def movimentos():
    puxao = "math.sin(q.anim_time * 47) > 0.93 ? math.sin(q.anim_time * 2600) * 7 : math.sin(q.anim_time * 40) * 3"
    esquerda, canela = passo(24, 0, VOLTA), f"math.max(0, {passo(22, -70, VOLTA)})"
    parado = {                                               # balança no lugar, a cabeça dá um tranco de vez em quando, e o queixo fica batendo
        "body": {"rotation": [0, 0, onda(1.6, 50)]}, "torso": {"rotation": [onda(1.6, 70), onda(2, 35), 0]}, "head": {"rotation": [OLHAR[0], OLHAR[1], puxao]},
        "jaw": {"rotation": [onda(4, 85, 0, 2), 0, onda(3, 60)]}, "soul": {"scale": [onda(.08, 330, 0, 1), onda(.14, 470, 60, 1.02), onda(.08, 330, 0, 1)]},
        "arm_left": {"rotation": [onda(3, 60, 40), 0, 0]}, "forearm_left": {"rotation": [onda(5, 60, -30), 0, 0]}, "arm_right": {"rotation": [onda(2.5, 55, 120), 0, 0]}, "forearm_right": {"rotation": [onda(3, 55, 60), 0, 0]},
        "chain": {"rotation": [onda(1, 50, 30), 0, 0]}, "lantern": {"rotation": [onda(2, 45), 0, 0]},
        "robe_front": {"rotation": [onda(2, 50, 60), 0, 0]}, "robe_back": {"rotation": [onda(2, 50, 100), 0, 0]}, "cape": {"rotation": [onda(1.2, 45, 20, 1.2), 0, 0]},
        **{f"roots_{n}": {"rotation": [0, onda(5, 40, 90 * s), 0]} for n, s in LADOS}}
    andar = {                                                # arrasta: a perna esquerda dá o passo, e a direita vem atrás, devagar, sem sair do chão
        "body": {"rotation": [4, passo(4, 0, VOLTA), passo(4, 30, VOLTA)], "position": [0, f"math.abs({passo(.5, 0, VOLTA)}) - 0.5", 0]}, "torso": {"rotation": [f"{passo(3, 90, VOLTA)} + 4", passo(-5, 0, VOLTA), 0]},
        "head": {"rotation": [0, 0, passo(6, 60, VOLTA)]}, "jaw": {"rotation": [f"math.abs({passo(6, 20, VOLTA)})", 0, 0]},
        "leg_left": {"rotation": [esquerda, 0, 0]}, "shin_left": {"rotation": [canela, 0, 0]},
        "leg_right": {"rotation": [f"{passo(-9, -50, VOLTA)} + 7", 0, 0]}, "shin_right": {"rotation": [f"{passo(-5, -50, VOLTA)} + 3", 0, 0]},
        "arm_left": {"rotation": [passo(6, 0, VOLTA), 0, 0]}, "forearm_left": {"rotation": [passo(8, -40, VOLTA), 0, 0]}, "arm_right": {"rotation": [passo(-5, 40, VOLTA), 0, 0]},
        # a corrente estica para trás e a lanterna fica no chão, um pouco mais longe, dando trancos na quina da base
        "chain": {"rotation": [f"{passo(2, 0, VOLTA * 2)} + 5", 0, 0]}, "lantern": {"rotation": [f"math.abs({passo(4, 40, VOLTA)})", 0, 0], "position": [0, 0, 1.3]},
        # a saia da frente sobe com a coxa que avança, e a de trás com a canela que fica
        "robe_front": {"rotation": [f"math.min(0, {esquerda}) - 2", 0, 0]}, "robe_back": {"rotation": [f"math.max(0, {esquerda}) * 0.6 + {canela} * 0.3 + 2", 0, 0]},
        "cape": {"rotation": [f"math.abs({passo(4, 0, VOLTA)}) + 2", 0, 0]},
        # as raízes desfazem o giro da perna e da canela, e caem um pouco mais quando o calcanhar sobe: a ponta continua no chão, arrastando
        "roots_left": {"rotation": [f"-1 * {esquerda} - math.max(0, {esquerda}) * 0.75 - {canela} * 1.65", passo(10, 90, VOLTA * 2), 0]},
        "roots_right": {"rotation": [f"{passo(14, -50, VOLTA)} - 10 - math.max(0, 6.8 - {passo(9.5, -50, VOLTA)})", passo(10, -90, VOLTA * 2), 0]}}

    nascer = {                                               # enterrado até o peito: crava uma mão, a outra, se puxa para fora, e as raízes dos pés arrebentam
        "body": {"position": chaves((0, (0, -22, 0)), (.55, (0, -22, 0)), (.85, (0, -17, 0)), (1.2, (0, -17.5, 0)), (1.5, (0, -10, 0)), (1.85, (0, -10.5, 0)), (2.25, (0, -2, 0)), (2.5, (0, -2.5, 0)), (2.62, (0, 1.2, 0)), (2.9, O), (NASCER, O)),
                 "rotation": chaves((0, O), (.55, (0, 0, 4)), (.85, (0, 0, -5)), (1.5, (0, 0, 5)), (2.25, (0, 0, -3)), (2.9, O), (NASCER, O))},
        "torso": {"rotation": chaves((0, (24, 0, 0)), (.55, (20, 0, 0)), (.85, (30, -8, 0)), (1.2, (22, 0, 0)), (1.5, (32, 8, 0)), (1.85, (24, 0, 0)), (2.25, (14, 0, 0)), (2.62, (-12, 0, 0)), (3, (4, 0, 0)), (NASCER, O))},
        # as mãos ficam no chão enquanto o corpo sobe: os giros dos braços foram medidos para isso
        "arm_left": {"rotation": chaves((0, (-52, 0, 0)), (.3, (-88, 0, 0)), (.55, (-49, 0, 0)), (.85, (-42, 0, 0)), (1.2, (-36, 0, 0)), (1.5, (-28, 0, 0)), (1.85, (-17, 0, 0)), (2.25, (40, 0, 0)), (2.62, (24, 0, 0)), (3.1, O), (NASCER, O))},
        "arm_right": {"rotation": chaves((0, (-23, 0, 0)), (.55, (-16, 0, 0)), (.85, (-18, 0, 0)), (1, (-55, 0, 0)), (1.2, (-7, 0, 0)), (1.5, (7, 0, 0)), (1.85, (14, 0, 0)), (2.25, (74, 0, 0)), (2.62, (54, 0, 0)), (3.1, O), (NASCER, O))},
        "forearm_left": {"rotation": chaves((0, (-21, 0, 0)), (.3, (-49, 0, 0)), (.55, (-21, 0, 0)), (1.85, (-21, 0, 0)), (2.25, (-37, 0, 0)), (3.1, O), (NASCER, O))},
        "forearm_right": {"rotation": chaves((0, (-8, 0, 0)), (.85, (-8, 0, 0)), (1, (-36, 0, 0)), (1.2, (-8, 0, 0)), (1.85, (-8, 0, 0)), (2.25, (-24, 0, 0)), (3.1, O), (NASCER, O))},
        "head": {"rotation": chaves((0, (-30, 0, 0)), (.55, (-34, 10, 0)), (.85, (-20, -12, 8)), (1.5, (-28, 12, -8)), (2.25, (-10, 0, 0)), (2.62, (-24, 0, 0)), (3, (6, 0, 0)), (NASCER, O))},
        "jaw": {"rotation": chaves((0, (6, 0, 0)), (.55, (18, 0, 0)), (.85, (2, 0, 0)), (1.2, (20, 0, 0)), (1.5, (4, 0, 0)), (2.25, (22, 0, 0)), (2.62, (28, 0, 0)), (3, O), (NASCER, O))},
        "leg_left": {"rotation": chaves((0, O), (1.85, O), (2.25, (-70, 0, 0)), (2.62, (-20, 0, 0)), (2.9, O), (NASCER, O))}, "shin_left": {"rotation": chaves((0, O), (1.85, O), (2.25, (80, 0, 0)), (2.62, (20, 0, 0)), (2.9, O), (NASCER, O))},
        "leg_right": {"rotation": chaves((0, O), (2.25, O), (2.5, (20, 0, 0)), (2.62, (-30, 0, 0)), (2.9, O), (NASCER, O))},
        "robe_front": {"rotation": retas((0, O), (1.85, O), (2.05, (-52, 0, 0)), (2.25, (-76, 0, 0)), (2.62, (-36, 0, 0)), (2.9, O), (NASCER, O))},      # a saia sobe com o joelho que sai primeiro
        **{f"roots_{n}": {"rotation": chaves((0, (-80, 0, 0)), (2.5, (-80, 0, 0)), (2.62, (26, 0, 0)), (2.8, (-12, 0, 0)), (3, (6, 0, 0)), (3.2, O), (NASCER, O)), "scale": retas((0, UM), (2.3, UM), (2.5, (1, 1, 1.35)), (2.58, UM), (NASCER, UM))} for n, _ in LADOS},
        "patch": _poca(0, NASCER, (0, 1), (2.7, 1), (3.1, 0))}

    bote = chaves((0, O), (.35, (0, 0, 1)), (.52, (0, -.3, -3.5)), (.8, (0, -.3, -3.5)), (1.2, O), (MORDER, O))
    morder = {                                               # encolhe, e se joga da cintura para cima com os dois braços: o queixo cai inteiro e fecha num estalo
        "body": {"rotation": chaves((0, O), (.35, (-6, 0, 0)), (.52, (10, 0, 0)), (.8, (10, 0, 0)), (1.2, (2, 0, 0)), (MORDER, O)), "position": bote},
        "patch": {"position": bote},                         # a mancha mora dentro da bacia: vai junto com ela
        "torso": {"rotation": chaves((0, O), (.35, (-16, 0, 0)), (.52, (18, 0, 0)), (.8, (16, 0, 0)), (1.25, O), (MORDER, O))},
        "head": {"rotation": chaves((0, O), (.35, (-12, 0, 0)), (.52, (-52, 0, -6)), (.62, (-40, 0, -6)), (.8, (-42, 0, -4)), (1.25, (4, 0, 0)), (MORDER, O))},
        "jaw": {"rotation": retas((0, O), (.3, (-6, 0, 0)), (.46, (34, 0, 8)), (.56, (34, 0, 8)), (.62, (-18, 0, 10)), (.85, (-18, 0, 10)), (1.1, (8, 0, 0)), (1.3, O), (MORDER, O))},
        "arm_left": {"rotation": chaves((0, O), (.35, (10, -10, 0)), (.52, (-56, 14, 0)), (.62, (-48, 20, 0)), (.8, (-48, 20, 0)), (1.25, O), (MORDER, O))},
        "arm_right": {"rotation": chaves((0, O), (.35, (34, 10, 0)), (.52, (-24, -10, 0)), (.62, (-16, -16, 0)), (.8, (-16, -16, 0)), (1.25, O), (MORDER, O))},
        **{f"forearm_{n}": {"rotation": chaves((0, O), (.35, (-50 - k, 0, 0)), (.52, (-10 - k, 0, 0)), (.62, (16 - k, 0, 0)), (.8, (14 - k, 0, 0)), (1.25, O), (MORDER, O))} for n, k in (("left", 13), ("right", 0))},
        "leg_left": {"rotation": chaves((0, O), (.35, (6, 0, 0)), (.52, (-22, 0, 0)), (.8, (-22, 0, 0)), (1.25, O), (MORDER, O))}, "shin_left": {"rotation": chaves((0, O), (.35, (16, 0, 0)), (.52, (12, 0, 0)), (.8, (12, 0, 0)), (1.25, O), (MORDER, O))},
        "chain": {"rotation": chaves((0, O), (.35, (3, 0, 0)), (.52, (2, 0, 0)), (.8, (2, 0, 0)), (1.25, O), (MORDER, O))},                # a bacia vai para a frente, e a ponta da corrente fica onde estava
        "roots_right": {"rotation": chaves((0, O), (.35, O), (.52, (-62, 0, 0)), (.8, (-62, 0, 0)), (1.25, O), (MORDER, O))},  # o calcanhar de trás sobe: a raiz continua no chão
        "leg_right": {"rotation": chaves((0, O), (.35, (4, 0, 0)), (.52, (2, 0, 0)), (.8, (2, 0, 0)), (1.25, O), (MORDER, O))}, "shin_right": {"rotation": chaves((0, O), (.35, O), (.52, (28, 0, 0)), (.8, (28, 0, 0)), (1.25, O), (MORDER, O))},
        "soul": {"scale": chaves((0, UM), (.35, (.8, .8, .8)), (.52, (1.3, 1.25, 1.5)), (.9, UM), (MORDER, UM))},
        "robe_back": {"rotation": chaves((0, O), (.35, (-3, 0, 0)), (.52, (16, 0, 0)), (.9, (5, 0, 0)), (1.3, O), (MORDER, O))}, "robe_front": {"rotation": chaves((0, O), (.35, (1, 0, 0)), (.52, (-24, 0, 0)), (.8, (-24, 0, 0)), (1.25, O), (MORDER, O))}}

    treme = [(.55 + .07 * k, (5, 0, 1.6 if k % 2 else -1.6)) for k in range(25)]
    bate = [(.6 + .1 * k, (2 if k % 2 else -9, 0, 0)) for k in range(17)]
    escutar = {                                              # para, torce a cabeça para um lado e para o outro, e treme inteiro; as costelas tremem junto e a chama encolhe
        "head": {"rotation": chaves((0, O), (.25, O), (.5, (4, 48, 16)), (1.15, (6, 50, 18)), (1.45, (4, -44, -14)), (2.1, (6, -46, -16)), (2.45, (10, 0, 0)), (ESCUTAR, O))},
        "body": {"rotation": chaves((0, O), (.5, (0, 8, 0)), (1.15, (0, 8, 0)), (1.45, (0, -8, 0)), (2.1, (0, -8, 0)), (2.5, O), (ESCUTAR, O))},
        "torso": {"rotation": chaves((0, O), (.4, (5, 0, 0)), *treme, (2.4, (5, 0, 0)), (2.7, O), (ESCUTAR, O))}, "jaw": {"rotation": retas((0, O), (.3, (-9, 0, 0)), *bate, (2.4, O), (ESCUTAR, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.4, (24, 0, 0)), (2.3, (26, 0, 0)), (2.8, O), (ESCUTAR, O))} for n, _ in LADOS},
        **{f"forearm_{n}": {"rotation": chaves((0, O), (.4, (-20, 0, 0)), *((.6 + .12 * k, (-20 + (6 if (k + (s > 0)) % 2 else -6), 0, 0)) for k in range(14)), (2.8, O), (ESCUTAR, O))} for n, s in LADOS},
        **{f"ribs_{n}": {"rotation": retas((0, O), (.5, O), *((.6 + .1 * k, (0, (10 if k % 2 else 2) * s, 0)) for k in range(17)), (2.4, O), (ESCUTAR, O))} for n, s in LADOS},
        "soul": {"scale": chaves((0, UM), (.4, (.7, .6, .7)), (2.3, (.7, .6, .7)), (2.6, (1.15, 1.2, 1.15)), (ESCUTAR, UM))}}

    def anel(*pulsos):
        """O anel sai do peito, abre em volta dele e some: volta pequeno para dentro da bacia antes do pulso seguinte."""
        lugar, tamanho = [(0, O)], [(0, UM)]
        for t in pulsos:
            lugar += [(t, O), (t + .02, (0, 9.5, -2.5)), (t + .6, (0, 11, -2.5)), (t + .62, O)]
            tamanho += [(t + .02, UM), (t + .58, (10, 2.5, 10)), (t + .6, SOME), (t + .63, SOME), (t + .68, UM)]
        return {"position": retas(*lugar, (GRITO, O)), "scale": retas(*tamanho, (GRITO, UM))}
    uiva = [(.75 + .09 * k, (-20, 4 if k % 2 else -4, 3 if k % 4 < 2 else -3)) for k in range(17)]
    # os dois braços abrem na mesma altura: o de osso descansa mais caído e mais virado, e o giro dele desconta isso
    abre = {"left": ((20, 0, 0), (56, 9, -46), (52, 9, -42)), "right": ((30, 0, 0), (84, 0, 46), (80, 0, 42))}
    grito = {                                                # dobra em cima do peito, e abre tudo de uma vez: as costelas viram portas, a chama sobe e sai pela frente, e o anel sai
        "torso": {"rotation": chaves((0, O), (.5, (16, 0, 0)), (.75, (-34, 0, 0)), (2.2, (-30, 0, 0)), (2.7, (4, 0, 0)), (GRITO, O))}, "body": {"position": chaves((0, O), (.5, (0, -.8, 0)), (.75, (0, .3, 0)), (2.2, O), (GRITO, O))},
        "head": {"rotation": chaves((0, O), (.5, (18, 0, 0)), *uiva, (2.6, (6, 0, 0)), (GRITO, O))}, "jaw": {"rotation": retas((0, O), (.5, (-8, 0, 0)), (.72, (32, 0, 8)), (2.2, (28, 0, 8)), (2.5, O), (GRITO, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.5, a), (.75, b), (2.2, d), (2.7, O), (GRITO, O))} for n, (a, b, d) in abre.items()},
        **{f"forearm_{n}": {"rotation": chaves((0, O), (.5, (-40 - k, 0, 0)), (.75, (-26 - k, 0, 0)), (2.2, (-22 - k, 0, 0)), (2.7, O), (GRITO, O))} for n, k in (("left", 15), ("right", 0))},
        **{f"ribs_{n}": {"rotation": chaves((0, O), (.5, (0, 5 * s, 0)), (.75, (0, -104 * s, 0)), (1.2, (0, -96 * s, 0)), (2.2, (0, -100 * s, 0)), (2.6, O), (GRITO, O))} for n, s in LADOS},
        "soul": {"scale": chaves((0, UM), (.5, (.7, .6, .7)), (.75, (1.2, 1.5, 2.2)), (1.1, (1.05, 1.3, 1.8)), (1.45, (1.2, 1.55, 2.3)), (1.8, (1.05, 1.3, 1.8)), (2.2, (1.15, 1.45, 2.1)), (2.7, UM), (GRITO, UM))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.75, (0, 0, -6 * s)), (2.2, (0, 0, -6 * s)), (2.7, O), (GRITO, O))} for n, s in LADOS},
        "wave": anel(.78, 1.5)}

    # ele derrete encolhendo a bacia e tudo que pende dela, e afunda junto: (instante, altura, quanto os joelhos já afundaram). A lanterna fica
    derrete = [(1.7, 1, 0), (2.1, .5, -1.5), (2.5, .25, -3.5), (2.8, .12, -4), (3, .06, -2.5), (3.2, .03, -1.4), (MORTE, .03, -1.4)]
    cai = (0, JOELHOS, 0)
    morte = {                                                # cambaleia, cai de joelhos, a chama apaga, e ele derrete numa mancha de sculk
        "torso": {"rotation": chaves((0, O), (.25, (-22, 0, 6)), (.5, (-14, 0, -6)), (1, (14, 0, 0)), (1.6, (6, 0, 3)), (2, (16, 0, 0)), (MORTE, (16, 0, 0)))},
        "head": {"rotation": chaves((0, O), (.25, (-24, 10, 0)), (.5, (-10, -14, 0)), (1, (20, 0, 10)), (1.6, (26, 0, 8)), (MORTE, (26, 0, 8)))}, "jaw": {"rotation": chaves((0, O), (.25, (26, 0, 0)), (1, (18, 0, 0)), (MORTE, (22, 0, 0)))},
        "body": {"position": retas((0, O), (.5, O), (.95, cai), (1.05, (0, JOELHOS + .5, 0)), (1.2, cai), *((t, (0, fundo - 17 + alto * (17 + JOELHOS), 0)) for t, alto, fundo in derrete)),
                 "scale": retas((0, UM), *((t, (.9 + .1 * alto, alto, .9 + .1 * alto)) for t, alto, _ in derrete))},
        # de joelhos de verdade: a canela deita para trás com a ponta do pé no chão, e a saia de trás deita por cima dela
        **{f"leg_{n}": {"rotation": chaves((0, O), (.5, (-6, 0, 0)), (.95, (-8, 0, 0)), (MORTE, (-8, 0, 0)))} for n, _ in LADOS}, **{f"shin_{n}": {"rotation": chaves((0, O), (.5, (14, 0, 0)), (.95, (104, 0, 0)), (MORTE, (104, 0, 0)))} for n, _ in LADOS},
        "robe_back": {"rotation": chaves((0, O), (.5, O), (.95, (66, 0, 0)), (MORTE, (66, 0, 0)))}, "robe_front": {"rotation": chaves((0, O), (.5, O), (.95, (-28, 0, 0)), (MORTE, (-28, 0, 0)))},
        "chain": {"rotation": chaves((0, O), (.5, O), (.95, (8, 0, -4)), (MORTE, (8, 0, -4))), "scale": retas((0, UM), (.5, UM), (.95, (1, .6, 1)), (MORTE, (1, .6, 1)))},
        **{f"roots_{n}": {"rotation": chaves((0, O), (.5, O), (.95, (-128, 0, 0)), (MORTE, (-128, 0, 0))), "scale": retas((0, UM), (.5, UM), (.95, (1, 1, .6)), (MORTE, (1, 1, .6)))} for n, _ in LADOS},   # o calcanhar sobe, e a raiz escorre dele até o chão
        **{f"arm_{n}": {"rotation": chaves((0, O), (.25, (-30, 0, -20 * s)), (.5, (10, 0, 0)), (1, (78 - k, 0, 0)), (1.3, (70 - k, 0, 0)), (MORTE, (72 - k, 0, 0)))} for n, s, k in (("left", 1, 26), ("right", -1, 0))},
        **{f"forearm_{n}": {"rotation": chaves((0, O), (.25, (-30, 0, 0)), (1, (-14, 0, 0)), (MORTE, (-14, 0, 0)))} for n, _ in LADOS},
        **{f"ribs_{n}": {"rotation": chaves((0, O), (.25, (0, -30 * s, 0)), (1, (0, -16 * s, 0)), (MORTE, (0, -20 * s, 0)))} for n, s in LADOS},
        "soul": {"scale": retas((0, UM), (.25, (1.5, 1.2, 1.5)), (.5, (.8, .9, .8)), (.9, (1.3, 1.15, 1.3)), (1.3, (.5, .6, .5)), (1.6, SOME), (MORTE, SOME)), "position": retas((0, O), (1.59, O), (1.6, (0, 2, 3.3)), (MORTE, (0, 2, 3.3)))},
        "patch": _poca(.4, 0, (.41, 0), (1, 0), (1.5, .5), (2.3, 1), (MORTE, 1))}
    return {"parado": sempre(parado), "andar": sempre(andar), "nascer": gesto(NASCER, nascer), "morder": gesto(MORDER, morder), "escutar": gesto(ESCUTAR, escutar), "grito": gesto(GRITO, grito), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="zumbi_primordial", titulo={"pt_BR": "Zumbi Primordial", "en_US": "Primordial Zombie"}, corpo=corpo, movimentos=movimentos,
    faz="O primeiro zumbi, um antigo da cidade antiga tomado pelo sculk. Sai do chão, escuta, morde, e abre as costelas para soltar o grito das almas.",
    acoes={"nascer": (NASCER, "minecraft:sculk"), "morder": (MORDER, "minecraft:rotten_flesh"), "escutar": (ESCUTAR, "minecraft:sculk_sensor"), "grito": (GRITO, "minecraft:echo_shard"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"nascer": .42, "morder": .33, "escutar": .6, "grito": .36, "morte": .55},
    ovo=("#5A6E5A", "#24A8B4"), caixa=(.8, 2.3), limites=(5, 5, 1.3), vida=40)
