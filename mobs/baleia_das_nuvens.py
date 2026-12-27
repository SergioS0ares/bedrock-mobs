"""Baleia das Nuvens: uma baleia enorme e mansa que nada no céu dentro do seu banco de nuvens, com um jardim nas costas e um banco para dois.

O tronco é uma casca de quatro placas, tapada na frente pela cabeça e atrás pela anca: as faces que ninguém vê não são pintadas, porque um corpo deste tamanho
não caberia na folha. A pele é um desenho só, que continua de uma peça para a outra (`pele` sabe onde o azul vira creme e onde a boca sorri). As nuvens e a chuva
ficam presas no `root`, e não no corpo: quando ela desce para alguém subir, o corpo amassa as nuvens em vez de levar elas junto. No estado `chuva` as nuvens
escurecem e a chuva, que cai sempre, aparece. O arco-íris e o tufo do esguicho descansam dentro da cabeça."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, retas, sempre, silhueta
from .tinta import FERRO, FOGO, MADEIRA, campo, liso, nada, onde

DORSO = [(26, 32, 74), (38, 50, 108), (48, 70, 138), (50, 96, 152), (54, 122, 158), (76, 152, 166), (120, 188, 190)]   # do azul do anoitecer, em cima, ao verde-água
CREME = [(140, 118, 104), (190, 168, 142), (222, 204, 172), (242, 230, 202), (252, 246, 230)]
BOCA = [(96, 30, 50), (150, 54, 76), (206, 96, 112), (240, 150, 156)]
ROSA = [(214, 84, 140), (244, 132, 178), (255, 190, 214)]
LARANJA = [(214, 96, 26), (244, 148, 44), (255, 204, 96)]
NUVEM = [(164, 192, 226), (204, 222, 242), (236, 244, 252), (255, 255, 255)]
TEMPESTADE = [(56, 62, 84), (78, 88, 112), (106, 116, 140), (140, 150, 172)]
GRAMA = [(34, 86, 46), (54, 124, 54), (82, 158, 62), (120, 190, 76), (166, 216, 102)]
AGUA = [(58, 112, 214), (96, 156, 240), (176, 214, 255)]
ARCO = [(232, 64, 60), (246, 150, 46), (250, 222, 76), (96, 200, 96), (70, 150, 236), (150, 100, 216)]
NOITE = (14, 16, 34)
LADOS = (("left", 1), ("right", -1))
PINGO = 5                                                    # de quantos em quantos pontos o desenho da chuva repete


# ---------- a pintura ----------

def _meia(z, queixo=0):
    """A meia largura da cabeça ao longo do focinho, que afina em três degraus. O queixo é um ponto mais largo e dois mais comprido."""
    return np.where(z >= -38 - 2 * queixo, 21, np.where(z >= -47 - 2 * queixo, 17, 12)) + queixo


def _limite(x, z):
    """A altura em que o azul vira creme, ao longo do corpo. Na cabeça é a linha da boca, que de frente faz um U raso."""
    return np.where(z < -22, 28 + (np.abs(x) >= 5) + (np.abs(x) >= 9), np.where(z < 22, 27 - np.clip(z + 16, 0, None) * .2, 19.4 + (z - 22) * .24))


def pele(t, lado, cubo):
    """A pele da baleia: o dorso escurece para cima e tem pintas claras, como estrelas; a garganta e a barriga são creme, com os sulcos ao comprido."""
    x, y, z = onde(t, lado, cubo)
    lim, a, b, m = _limite(x, z), campo(x, y, z, 5, 2), campo(x, y, z, 1.2, 7), campo(x, y, z, 3, 12)
    h = (y - lim) / (52 - np.clip(z - 22, 0, None) * .2 - lim) + (a - .5) * .24
    t.tons(DORSO, (a > .38) + (a > .62) if lado == "up" else 1 + (h < .8) + (h < .56) + (h < .32) + (h < .12))
    t.cor(DORSO[6], (b > .87) & (h > .45))
    creme, embaixo = (y < lim) | (lado == "down"), lado in ("down", "north")
    sulco = (np.floor(np.abs(x)) % 4 == 1 if embaixo else np.floor(y) % 3 == 1) & (z < 14 - 8 * a) & ((y < 27) | (lado == "down"))
    t.tons(CREME, np.where(sulco, 1 + embaixo, 3 + (a > .62) - ((y > 26) & (lado != "down"))), creme)
    if lado == "up":
        longe = np.maximum(np.abs(x) - 17, np.abs(z) - 19)   # o musgo do canteiro pega na pele em volta dele
        t.tons(GRAMA, m > .62, (longe < 9 * (m - .42)) & (y > 47))
        t.cor(DORSO[4], (np.abs(x) < 2) & (z >= -36) & (z < -29))
        t.cor(NOITE, (np.abs(x) < 1) & (z >= -35) & (z < -30))  # o espiráculo
        for cx, cz in ((-14, -33), (-11, -30), (-15, -28), (-11, -26), (9, -45), (12, -42)):   # cracas
            t.cor(CREME[3], (x > cx) & (x < cx + 2) & (z > cz) & (z < cz + 2))
            t.cor(CREME[1], (x > cx + 1) & (x < cx + 2) & (z > cz + 1) & (z < cz + 2))
        return
    if lado != "down":                                       # a boca: atrás do olho o canto sobe e engrossa, no sorriso
        sobe = lim + np.clip((z + 32) * .75, 0, 6)
        t.cor(DORSO[0], (z < -24) & (y >= sobe - 1 - (z >= -27)) & (y < sobe))
        t.cor(ROSA[1], (z >= -29) & (z < -25) & (y >= 30) & (y < 32))


def olho(t, lado, cubo):
    """Escuro e redondo, dobrando a quina do focinho para aparecer também de frente, com um brilho na quina. A chapa é da cor da pele em volta: fechado, vira um risco."""
    pele(t, lado, cubo)
    x, y, z = onde(t, lado, cubo)
    s, v = np.where(lado == "north", np.abs(x) - 21, z + 38), y - 34.5   # ao longo da pele, a partir da quina, e a altura a partir do meio
    t.cor(NOITE, np.hypot((s - 1) / 4.6, v / 3.5) < 1)
    t.cor((84, 100, 160), (s > 3) & (s < 4) & (v > -2) & (v < -1))
    t.cor((255, 255, 255), (s > -1) & (s < 2) & (v > .5) & (v < 2.5), luz=True)


def ceu_da_boca(t, lado, cubo):
    """O que aparece quando ela canta: o céu da boca rosado, e as barbas em pente nas duas beiras."""
    x, y, z = onde(t, lado, cubo)
    t.tons(BOCA, 1 + (campo(x, y, z, 3, 1) > .5))
    t.tons(CREME, np.where(np.floor(z) % 2 == 0, 4, 0), np.abs(x) > _meia(z) - 3.5)


def lingua(t, lado, cubo):
    """A boca por dentro: o lábio creme, o fundo escuro e a língua."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 3, 4)
    t.tons(CREME, 3 + (a > .6))
    t.tons(BOCA, a > .5, (np.abs(x) < _meia(z, 1) - 2.5) & (np.abs(x) < _meia(z - 2.5, 1) - 2.5) & (z > -53.5))
    longe = np.hypot(x / 13, (z + 36) / 14)
    t.tons(BOCA, 2 + (longe < .6) - (np.abs(x) < 1), longe < 1)


def barbatana(t, lado, cubo):
    """Nadadeiras e cauda: o azul do dorso por cima, mais claro na beira de trás, e o creme por baixo."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 3, 6)
    if lado == "down":
        t.tons(CREME, 3 - (a < .3))
        t.cor(CREME[1], t.beira() == 0)
        return
    fundo = (z - cubo["origin"][2]) / cubo["size"][2]        # 0 na beira da frente
    t.tons(DORSO, 1 + (a > .55) + (fundo > .72) + (fundo > .9))
    t.cor(DORSO[6], campo(x, y, z, 1.2, 7) > .88)


def nuvem(estado="sol"):
    """Branca em cima, com a sombra em gomos; por baixo fica clara, porque é de lá que mais se vê a baleia. Na chuva, cinza de tempestade."""
    tabela = TEMPESTADE if estado == "chuva" else NUVEM

    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a = campo(x, y, z, 3, 4)
        if lado in ("up", "down"):
            t.tons(tabela, 3 - (a < .3) if lado == "up" else 2 + (a > .5))
            return
        alto, gomo = (y - cubo["origin"][1]) / cubo["size"][1], np.abs(np.sin((x + z) * .5))
        t.tons(tabela, 3 - (alto < .3 + .3 * gomo) - (alto < .16 * gomo + .1) - ((alto < .8) & (a < .25)))
    return pinta


def chuva(t, lado, cubo):
    """Riscos de água com furo entre eles. O desenho repete a cada PINGO pontos, para a queda emendar."""
    fase = np.array([t.sorte.randrange(PINGO) for _ in range(t.w)])
    tem = np.array([k % 2 == 0 and t.sorte.random() < .8 for k in range(t.w)])
    gota = (t.y + fase[None, :]) % PINGO
    t.tons(AGUA, gota, tem[None, :] & (gota < 3))


def arco_iris(t, lado, cubo):
    """Seis faixas em arco, acesas. O resto da chapa é furo."""
    faixa = np.floor(t.w / 2 - np.hypot(t.x - (t.w - 1) / 2, t.h - .5 - t.y))
    t.tons(ARCO, faixa, (faixa >= 0) & (faixa < len(ARCO)), luz=True)


def bandeirinhas(t, lado, cubo):
    """O cordão de festa junina: uma bandeirinha a cada quatro pontos, pendurada no fio que faz barriga."""
    fio = np.round(np.sin(np.pi * t.x / max(1, t.w - 1))).astype(int)
    baixo, k = t.y - fio, t.x % 4
    cores = np.array([ROSA[1], ARCO[2], NUVEM[3], LARANJA[1], ARCO[4]])[(t.x // 4) % 5]
    onde_tem = ((baixo == 1) | (baixo == 2)) & (k < 3) | (baixo == 3) & (k == 1)
    t.px[onde_tem, :3], t.px[onde_tem, 3] = cores[onde_tem], 255
    t.cor(MADEIRA[1], baixo == 0)


def canteiro(t, lado, cubo):
    """A caixa de tábuas cheia de grama até a borda, com flores miúdas e um caminho de pedras até o banco."""
    x, y, z = onde(t, lado, cubo)
    a, b = campo(x, y, z, 2.4, 3), campo(x, y, z, 1, 8)
    if lado != "up":
        t.tons(MADEIRA, 3 + (a > .5) - (t.y == t.h - 1))
        t.cor(MADEIRA[1], t.x % 6 == 0)
        t.tons(GRAMA, 2 + (b > .5), (t.y == 0) | (t.y == 1) & (b > .6))
        return
    t.tons(GRAMA, 2 + (a > .42) + (a > .68) - (a < .2))
    sorte = t.grao()
    for cor, corte in ((ROSA[1], .972), (LARANJA[2], .944), (NUVEM[3], .92)):
        t.cor(cor, (sorte > corte) & (sorte <= corte + .028))
    for px, pz in ((-2, -16), (0, -12), (-2, -8), (0, -4)):
        t.cor((176, 180, 176), (x > px) & (x < px + 2) & (z > pz) & (z < pz + 2))
    t.tons(MADEIRA, 4 + (b > .5), t.beira() < 2)
    t.cor(MADEIRA[1], t.beira() == 0)


def banco(t, lado, cubo):
    """Ripas claras, com a junta escura entre elas."""
    t.tons(MADEIRA, 4 + (t.ruido(4, 1.5) > .55) + (lado == "up") - (lado == "down"))
    t.cor(MADEIRA[1], (t.y % 3 == 2) & (t.y < t.h - 1) & (t.w > 8))


def copa(t, lado, cubo):
    """Folhas em tufos, com cachos de flor cor-de-rosa."""
    x, y, z = onde(t, lado, cubo)
    a, b = campo(x, y, z, 2.2, 3), campo(x, y, z, 3.4, 9)
    t.tons(GRAMA, 1 + (a > .35) + (a > .6) + (lado == "up") - (lado == "down"))
    t.tons(ROSA, (a > .4).astype(int) + (a > .65), b > .64)
    t.cor(GRAMA[0], (t.beira() == 0) & (a < .45))


def lanterna(t, lado, cubo):
    """A armação de ferro e a luz quente dentro."""
    t.cor(FERRO[0], t.beira() >= 0)
    if lado not in ("up", "down"):
        t.tons(FOGO, 5 - (t.y > t.h / 2), t.beira() > 0, luz=True)


def flor(tabela):
    def pinta(t, lado, cubo):
        t.tons(tabela, 1 + (lado == "up") - (lado == "down"))
        if lado == "up" and t.w >= 3:
            t.cor(ARCO[2], t.beira() > 0)
    return pinta


def alca(t, lado, cubo):
    """A alça do regador: o miolo é a grama que aparece por dentro dela."""
    lata(t, lado, cubo)
    t.cor(GRAMA[1], t.beira() > 0)


tronco, poste, talo, lata = liso(MADEIRA, 1, .55, 2), liso(FERRO, 1), liso(GRAMA, 1), liso(FERRO, 5, .6, 2)


# ---------- o corpo ----------

def _flor(cor, x, z, alto):
    """Uma flor de pé no canteiro: com talo, ou rasteira (`alto` zero)."""
    return [detalhe(c(talo, [x + .8, 56, z + .8], [.8, alto, .8], down=nada))] * (alto > 0) + [detalhe(c(flor(cor), [x, 56 + alto, z], [2.4, 1.6, 2.4], **({} if alto else {"down": nada})))]


def _nadadeira(s):
    """Comprida como a da jubarte, em duas partes, para bater como asa."""
    n = "left" if s > 0 else "right"
    return [
        osso(f"fin_{n}", "body", (22 * s, 23, -10), [par(s, barbatana, [20, 21.5, -17], [30, 3, 13], east=nada)], (0, -18 * s, 10 * s)),
        osso(f"fin_tip_{n}", f"fin_{n}", (49 * s, 23, -10), [
            par(s, barbatana, [47, 21.75, -16], [19, 2.5, 10.5], east=nada), par(s, barbatana, [65, 22, -14.5], [10, 2, 7.5], east=nada)], (0, -8 * s, 6 * s))]


def _chuva(x, y, z):
    """Duas chapas em cruz embaixo de uma nuvem: o topo fica dentro dela mesmo quando a chuva desce um PINGO."""
    return [c(chuva, [x - 6, y, z], [12, 20, .2]), c(chuva, [x, y, z - 6], [.2, 20, 12])]


def corpo(estado="sol"):
    ceu, branca = nuvem(estado), nuvem()
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 33, 0), [
            *dois(pele, [15.5, 48, -22], [4.5, 4, 44], east=nada, down=nada), *[c(pele, [-15.5, 48, z], [31, 4, 4.5], down=nada, **{lado: nada}) for z, lado in ((-22, "south"), (17.5, "north"))],
            c(pele, [-20, 14, -22], [40, 4, 44], up=nada), *dois(pele, [20, 18, -22], [4, 30, 44], east=nada)]),
        # a cabeça é oca, como o tronco. As laterais sobem até o canto chanfrado do tronco e não passam dele: nem fresta, nem ponta para fora. O focinho afina e abaixa em dois degraus
        osso("head", "body", (0, 36, -19), [
            c(nada, [-17, 27, -38], [34, 19, 20], down=ceu_da_boca), c(pele, [-17, 46, -38], [34, 4, 20], south=nada, down=nada),
            *dois(pele, [17, 27, -38], [4, 20.9, 20], south=nada, east=nada, down=ceu_da_boca),
            c(pele, [-17, 27, -47], [34, 19, 9], south=nada, down=ceu_da_boca), c(pele, [-12, 27, -54], [24, 13, 7], south=nada, down=ceu_da_boca)]),
        osso("eyes", "head", (0, 34.5, -35), [*dois(olho, [21, 31, -38], [.3, 7, 6], east=nada), *dois(olho, [17, 31, -38.3], [4, 7, .3], south=nada)]),
        osso("jaw", "head", (0, 27, -22), [
            c(pele, [-18, 14.1, -40], [36, 4, 22], south=nada, up=nada), c(nada, [-18, 18.1, -40], [36, 8.9, 22], up=lingua),
            *dois(pele, [18, 18.1, -40], [4, 8.9, 22], south=nada, east=nada, up=lingua),
            c(pele, [-18, 15.1, -49], [36, 11.9, 9], south=nada, up=lingua), c(pele, [-13, 17.1, -56], [26, 9.9, 7], south=nada, up=lingua)]),
        osso("spout", "head", (0, 36, -32), [detalhe(c(branca, [-4, 36, -36], [8, 6, 8])), detalhe(c(branca, [-2.5, 41.5, -34.5], [5, 4, 5]))]),
        osso("rainbow", "head", (0, 30, -28), [detalhe(c(arco_iris, [-11, 30, -28.1], [22, 11, .2], [0, g, 0])) for g in (45, -45)]),   # em X: de qualquer lado aparece um arco
        # a anca e o começo da cauda são dois anéis, chanfrados como o tronco: cada peça de trás entra no furo da da frente e passa meio ponto dele, e a onda da cauda não abre fresta
        osso("hip", "body", (0, 33, 20), [
            c(pele, [-19.95, 47, 18], [39.9, 2, 15], north=nada, down=nada), c(pele, [-19.95, 17.5, 18], [39.9, 4, 15], north=nada, up=nada),
            *dois(pele, [16, 18.05, 18], [4.5, 29.9, 14.9], north=nada, east=nada),
            c(pele, [-16, 45, 33], [32, 2.5, 12], north=nada, down=nada), c(pele, [-16, 21.5, 33], [32, 4.5, 12], north=nada, up=nada),
            *dois(pele, [11, 26, 33], [5, 19, 12], north=nada, east=nada)]),
        osso("tail", "hip", (0, 36, 44), [c(pele, [-11.5, 25.5, 43], [23, 20, 15], north=nada)]),
        osso("tail_tip", "tail", (0, 36.5, 58), [c(pele, [-7, 30, 56], [14, 13, 14], north=nada)]),
        osso("fluke", "tail_tip", (0, 36.5, 69), [
            c(barbatana, [-5, 34.4, 66], [10, 4.2, 10]),
            *[par(s, barbatana, [2, 34.5 + .07 * s, 65], [28, 4, 14], [0, -22, 0], [2, 36.5, 69]) for s in (1, -1)]]),
        *_nadadeira(1), *_nadadeira(-1),
        # o jardim é do tamanho de quem senta: banco de quase dois blocos, árvore atrás dele e poste mais altos que a cabeça dos dois
        osso("garden", "body", (0, 52, 0), [
            c(canteiro, [-17, 52, -19], [34, 4, 38], down=nada),
            c(banco, [-15, 60.5, 0], [30, 1.5, 8]), c(banco, [-15, 64.5, 7.25], [30, 5.5, 1]),
            *map(silhueta, dois(banco, [13.25, 56, 7], [1.5, 14.5, 1.5], down=nada)), *dois(banco, [13.25, 56, .5], [1.5, 4.5, 1.5], down=nada, up=nada),
            silhueta(c(poste, [14, 56, -18], [1.5, 23, 1.5], down=nada)), c(lanterna, [12.75, 79, -19.25], [4, 5, 4]), detalhe(c(poste, [12.25, 84, -19.75], [5, 1, 5])),
            detalhe(c(lata, [-14.5, 56, -16], [5, 5, 4], down=nada)), detalhe(c(lata, [-10, 57, -14.5], [6, 1, 1], [0, 0, -35], [-9.5, 57.5, -14])),
            detalhe(c(lata, [-5.2, 56.4, -15], [1, 2.2, 2], [0, 0, -35], [-9.5, 57.5, -14])), detalhe(c(alca, [-17.5, 57, -14.5], [3, 4, 1])),
            *_flor(ROSA, -14, -6, 3), *_flor(LARANJA, 5, -16, 2), *_flor(NUVEM[1:], -7, -10, 0),
            c(copa, [-14, 56, 13.5], [6, 3.5, 5], down=nada)], seat_1=(8, 62, 3.5), seat_2=(-8, 62, 3.5)),
        osso("tree", "garden", (13, 56, 15), [c(tronco, [11, 56, 13], [4, 17, 4], down=nada), c(copa, [5, 73, 9], [16, 12, 15]), c(copa, [8, 85, 12], [10, 6, 9], down=nada)]),
        osso("flags", "garden", (15.25, 79, -3.5), [detalhe(c(bandeirinhas, [15.15, 74.5, -16.5], [.2, 5, 26]))]),
        # dois tufos sobem pelo flanco, para fora do contorno: de cima e de frente também se vê que ela nada numa nuvem
        osso("cloud_left", "root", (26, 2, 0), [c(ceu, [15, 2, -13], [18, 10, 24]), c(ceu, [23, 9, 4], [16, 14, 15]), c(ceu, [27, 21, 9], [9, 5, 8], down=nada)]),
        osso("cloud_right", "root", (-26, 3, 6), [c(ceu, [-34, 3, -5], [18, 10, 22]), c(ceu, [-39, 10, 13], [17, 13, 14]), c(ceu, [-30, 5, -14], [13, 7, 11])]),
        osso("cloud_front", "root", (22, 5, -34), [c(ceu, [15, 5, -41], [15, 8, 13]), c(ceu, [23, 10, -31], [9, 6, 9])]),
        osso("cloud_belly", "root", (0, 0, 4), [c(ceu, [-13, 0, -5], [26, 8, 22]), c(ceu, [-9, 7, -11], [18, 8, 18], up=nada)]),
        osso("cloud_trail", "root", (0, 9, 38), [c(ceu, [-10, 9, 28], [20, 9, 18]), c(ceu, [3, 14, 42], [11, 7, 10])]),
        osso("cloud_wisp", "root", (0, 16, 62), [c(ceu, [-8, 16, 54], [14, 7, 12]), c(ceu, [3, 21, 67], [9, 5, 8]), c(ceu, [-6, 25, 79], [7, 4, 6])]),
        osso("rain", "root", (0, 8, 0), [*_chuva(24, -13, -1), *_chuva(-25, -12, 6), *_chuva(0, -14, 6), *_chuva(0, -6, 37)])]


# ---------- como se mexe ----------

CANTAR, CHOVER, JORRAR, POUSAR = 3.4, 3.8, 3.2, 7.4
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
NUVENS = ("cloud_left", "cloud_right", "cloud_front", "cloud_belly", "cloud_trail", "cloud_wisp")
CAUDA = ("hip", "tail", "tail_tip", "fluke")
VOLTA = 60                                                   # graus por segundo do vai e vem do corpo e da cauda: um a cada seis segundos
ASA, PONTA = 18, 14                                           # quantos graus a nadadeira e a ponta dela sobem na batida
CICLO, BATIDA = 6, 2                                         # as nadadeiras: uma batida de 2 s a cada 6 s, e o resto do tempo planando
BOIA = f"math.sin(q.life_time * {VOLTA} + 30) * 1.2"         # o sobe e desce de quem paira. Como a batida, usa o tempo de vida: pousada, ela fica quieta


def _bate(quanto, comeca):
    """Uma batida de asa por ciclo, macia nas duas pontas, e zero no resto: sobe `quanto` graus e desce. Usa o tempo de vida do bicho, que é o mesmo relógio
    para o parado e para as ações: `pousar` soma o contrário e a nadadeira fica quieta no chão."""
    return f"{quanto} * (0.5 - 0.5 * math.cos(math.clamp((math.mod(q.life_time, {CICLO}) - {comeca}) / {BATIDA}, 0, 1) * 360))"


def _nadadeiras(dura, *passos, ponta=.5):
    """As duas nadadeiras juntas: (tempo, quanto desce). A ponta dobra um pouco depois, e menos."""
    return {f"{o}_{n}": {"rotation": chaves((0, O), *((t + atraso, (0, 0, g * k * s)) for t, g in passos), (dura, O))} for n, s in LADOS for o, k, atraso in (("fin", 1, 0), ("fin_tip", ponta, .1))}


def _curva(*passos):
    """Como `chaves`, mas um passo ((de, até), pose) é uma espera: duas chaves em linha reta, e a pose fica parada de verdade. Só com a curva macia ela
    passaria do ponto ao chegar e ao sair, e a nadadeira deitada afundaria no chão."""
    sai = {}
    for t, pose in passos:
        sai |= retas((t[0], pose), (t[1], pose)) if isinstance(t, tuple) else chaves((t, pose))
    return sai


def _treme(de, ate, quanto, eixo="z", cada=.08):
    """Um tremor em linha reta entre dois instantes: de um lado para o outro (z), ou torcendo no lugar (y)."""
    n = round((ate - de) / cada)
    return [(de + cada * k, tuple(quanto * (-1) ** k * (0 < k < n) * (e == eixo) for e in "xyz")) for k in range(n + 1)]


def movimentos():
    pisca = "math.mod(q.anim_time, 5.5) > 5.32 ? 0.15 : 1"
    parado = {                                               # paira devagar: as nadadeiras batem como asas, a onda desce pela cauda, e cada nuvem boia no seu tempo
        "body": {"position": [0, BOIA, 0], "rotation": [onda(1, VOLTA, 120), 0, 0]},
        "head": {"rotation": [f"math.clamp(q.target_x_rotation, -20, 20) * 0.15 + {onda(1, VOLTA, 60)}", "math.clamp(q.target_y_rotation, -30, 30) * 0.12", 0]},
        "jaw": {"rotation": [onda(.8, VOLTA, 0, .8), 0, 0]}, "eyes": {"scale": [1, pisca, 1]},
        **{f"fin_{n}": {"rotation": [0, 0, _bate(-ASA * s, .2)]} for n, s in LADOS}, **{f"fin_tip_{n}": {"rotation": [0, 0, _bate(-PONTA * s, .45)]} for n, s in LADOS},
        **{o: {"rotation": [onda(2.5 + 1.5 * k, VOLTA, -50 * k), 0, 0]} for k, o in enumerate(CAUDA)},
        **{o: {"position": [onda(.6, 31, 70 * k), onda(.8, 47, 100 * k), 0], "scale": onda(.025, 47, 100 * k + 90, 1)} for k, o in enumerate(NUVENS)},
        "tree": {"rotation": [onda(1.5, 70, 40), 0, onda(2.5, 90)]}, "flags": {"rotation": [0, 0, onda(7, 130)]},
        "rain": {"position": [0, f"-math.mod(q.anim_time * 18, {PINGO})", 0]}}
    andar = {                                                # nadando para a frente: o corpo nivela, a cauda bate mais forte e as nadadeiras vão para trás
        "body": {"rotation": [2, 0, 0]}, **{o: {"rotation": [onda(2 + 1.5 * k, VOLTA, -50 * k), 0, 0]} for k, o in enumerate(CAUDA)},
        **{f"fin_{n}": {"rotation": [0, -16 * s, 0]} for n, s in LADOS}, **{f"fin_tip_{n}": {"rotation": [0, -10 * s, 0]} for n, s in LADOS}}

    notas = (.9, 1.3, 1.7, 2.1, 2.5)
    cantar = {                                               # toma fôlego, ergue a cabeça e solta o canto de olhos fechados: o corpo estufa em cada nota e o jardim treme
        "head": {"rotation": chaves((0, O), (.4, (5, 0, 0)), *((t, (-13 + 2 * (k % 2), 0, 0)) for k, t in enumerate(notas)), (3, (2, 0, 0)), (CANTAR, O))},
        "jaw": {"rotation": chaves((0, O), (.4, O), *((t, (21 - 5 * (k % 2), 0, 0)) for k, t in enumerate(notas)), (2.95, O), (CANTAR, O))},
        "body": {"scale": chaves((0, UM), (.4, (.98, .97, .98)), *((t, (1.05 - .02 * (k % 2),) * 3) for k, t in enumerate(notas)), (3, (.99, .99, .99)), (CANTAR, UM)),
                 "rotation": chaves((0, O), (.4, (2, 0, 0)), (.9, (-5, 0, 0)), (2.5, (-5, 0, 0)), (3, (1, 0, 0)), (CANTAR, O))},
        "eyes": {"scale": retas((0, UM), (.8, UM), (.9, (1, .25, 1)), (2.6, (1, .25, 1)), (2.7, UM), (CANTAR, UM))},
        "garden": {"rotation": retas((0, O), *_treme(.9, 2.7, 1.4, "y"), (CANTAR, O))}, "tree": {"rotation": retas((0, O), *_treme(.9, 2.7, -5), (CANTAR, O))},
        **_nadadeiras(CANTAR, (.4, 7), (.9, -17), (2.5, -15), (3, 4)),
        "tail_tip": {"rotation": chaves((0, O), (.9, (7, 0, 0)), (2.5, (6, 0, 0)), (CANTAR, O))}, "fluke": {"rotation": chaves((0, O), (.9, (14, 0, 0)), (2.5, (12, 0, 0)), (CANTAR, O))}}

    apertos, folgas = (1.5, 2.1, 2.7), (1.8, 2.4)

    def aperta(forte, solto, antes, fim=O):
        """Do descanso `fim` ao `antes` de tomar impulso, e daí os três apertos com as duas folgas no meio."""
        return chaves((0, fim), (1, antes), *sorted([(t, forte) for t in apertos] + [(t, solto) for t in folgas]), (3.3, fim), (CHOVER, fim))

    chover = {                                               # sobe abrindo as nadadeiras, e senta nas nuvens para espremer: três apertos, e a chuva desce
        "body": {"position": aperta((0, -7, 0), (0, -2.5, 0), (0, 4, 0)), "rotation": chaves((0, O), (1, (-2, 0, 0)), *((t, (3, 0, 3 * (-1) ** k)) for k, t in enumerate(sorted(apertos + folgas))), (3.3, O), (CHOVER, O))},
        **{o: {"scale": aperta((1.3, .6, 1.3), (1.1, .95, 1.1), (1.1, 1.2, 1.1), UM)} for o in NUVENS[:4]},
        **_nadadeiras(CHOVER, (1, -10), (1.5, 24), (1.8, 12), (2.1, 24), (2.4, 12), (2.7, 20), (3.3, 0)),
        "head": {"rotation": chaves((0, O), (1, (-3, 0, 0)), (1.5, (6, 0, 0)), (2.7, (6, 0, 0)), (3.3, O), (CHOVER, O))},
        "eyes": {"scale": retas((0, UM), *[k for t in apertos for k in ((t - .1, UM), (t, (1, .25, 1)), (t + .2, (1, .25, 1)), (t + .3, UM))], (CHOVER, UM))},
        "rain": {"scale": retas((0, SOME), (1.49, SOME), (1.5, (1, .05, 1)), (2.1, UM), (CHOVER, UM))}}   # até o primeiro aperto, a chuva espera encolhida no meio da nuvem da barriga

    jorrar = {                                               # enche o peito e sopra: o tufo de nuvem sobe do espiráculo e o arco-íris abre por cima da cabeça
        "body": {"scale": chaves((0, UM), (.5, (1.03, 1.04, 1.03)), (.75, (.97, .96, .97)), (1.1, UM), (JORRAR, UM)), "position": chaves((0, O), (.5, (0, 1, 0)), (.75, (0, -2, 0)), (1.2, O), (JORRAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (4, 0, 0)), (.75, (-7, 0, 0)), (1.3, (-4, 0, 0)), (2.6, (-3, 0, 0)), (JORRAR, O))},
        "jaw": {"rotation": chaves((0, O), (.75, (6, 0, 0)), (1.3, (3, 0, 0)), (2.6, (3, 0, 0)), (JORRAR, O))},
        "eyes": {"scale": retas((0, UM), (.65, UM), (.75, (1, .25, 1)), (2.5, (1, .25, 1)), (2.6, UM), (JORRAR, UM))},
        "spout": {"scale": retas((0, UM), (.69, UM), (.7, SOME), (.72, SOME), (1, (1.7, 1.7, 1.7)), (1.3, (1.5, 1.5, 1.5)), (2.5, (1.9, 1.3, 1.9)), (2.85, SOME), (2.95, SOME), (2.96, UM), (JORRAR, UM)),
                  "position": retas((0, O), (.7, O), (.72, (0, 12, 0)), (1, (0, 15, 0)), (2.5, (0, 20, 0)), (2.85, (0, 24, 0)), (2.9, O), (JORRAR, O))},
        "rainbow": {"scale": retas((0, UM), (.69, UM), (.7, SOME), (1, SOME), (1.25, (1.7, .6, 1.7)), (1.5, (1.7, 1.7, 1.7)), (2.5, (1.7, 1.7, 1.7)), (2.8, SOME), (2.95, SOME), (2.96, UM), (JORRAR, UM)),
                    "position": retas((0, O), (.7, O), (.72, (0, 20, 0)), (2.85, (0, 20, 0)), (2.9, O), (JORRAR, O))},
        **_nadadeiras(JORRAR, (.5, 6), (.75, -18), (1.1, 8), (1.5, -10), (2, 0))}

    def quieta(asa, ponta):
        """A pose da nadadeira esquerda sem a batida do parado, que continua tocando por baixo: a chave soma o contrário dela."""
        return (0, 14, f"{asa} + {_bate(ASA, .2)}"), (0, 6, f"{ponta} + {_bate(PONTA, .45)}")

    (deita, estica), (sobe, dobra) = quieta(-20, -19), quieta(-62, -101)
    # desce até amassar as nuvens e deita de lado, com a nadadeira esquerda no chão. Depois a nadadeira dobra por cima do flanco e pousa a ponta na beira do canteiro,
    # com o creme de baixo virado para fora: é a prancha por onde se sobe. Só então ela volta a subir
    pousar = {
        "body": {"position": _curva((0, O), (2.3, (0, -6, 0)), ((2.6, 5.9), (0, f"-6 - {BOIA}", 0)), (6.9, (0, 2, 0)), (POUSAR, O)),
                 "rotation": _curva((0, O), (.8, (0, 0, -3)), ((2.5, 5.9), (2, 0, 24)), (6.9, (0, 0, -2)), (POUSAR, O))},
        **{o: {"scale": _curva((0, UM), ((2.4, 5.9), (1.15, .55, 1.15)), (6.9, (.95, 1.1, .95)), (POUSAR, UM)),
               **({"position": _curva((0, O), ((2.4, 5.9), (0, 0, 13)), (POUSAR, O))} if o == "cloud_left" else {})} for o in NUVENS[:4]},   # a nuvem do lado da rampa vai para trás: a nadadeira deita no chão, e não dentro dela
        "fin_left": {"rotation": _curva((0, O), (1, (0, 0, -14)), ((2.7, 4.1), deita), ((4.9, 5.7), sobe), (6.8, (0, 0, -20)), (POUSAR, O))},
        "fin_tip_left": {"rotation": _curva((0, O), (1.1, (0, 0, -8)), ((2.7, 4.1), estica), ((4.9, 5.7), dobra), (6.5, (0, 0, -30)), (POUSAR, O))},
        "fin_right": {"rotation": _curva((0, O), ((2.5, 5.9), (0, 0, 20)), (6.9, (0, 0, -10)), (POUSAR, O))},
        "head": {"rotation": _curva((0, O), ((2.7, 5.8), (-4, -8, 0)), (POUSAR, O))},
        **{o: {"rotation": _curva((0, O), ((2.6, 5.9), (-3 - k, 0, 0)), (POUSAR, O))} for k, o in enumerate(CAUDA)},
        "eyes": {"scale": retas((0, UM), (3.4, UM), (3.48, (1, .15, 1)), (3.6, (1, .15, 1)), (3.68, UM), (POUSAR, UM))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "cantar": gesto(CANTAR, cantar), "chover": gesto(CHOVER, chover), "jorrar": gesto(JORRAR, jorrar), "pousar": gesto(POUSAR, pousar)}


MOB = Mob(
    nome="baleia_das_nuvens", titulo={"pt_BR": "Baleia das Nuvens", "en_US": "Cloud Whale"}, corpo=corpo, movimentos=movimentos, densidade=1, estados=("sol", "chuva"),
    faz="Voa devagar com um jardim nas costas, e leva dois no banco. Canta, solta arco-íris, chove na plantação e desce para você subir.",
    esconde={"sol": ("rain",)}, no_estado={"chover": "chuva"},
    acoes={"cantar": (CANTAR, "minecraft:goat_horn"), "chover": (CHOVER, "minecraft:water_bucket"), "jorrar": (JORRAR, "minecraft:glass_bottle"), "pousar": (POUSAR, "minecraft:saddle")},
    melhor={"cantar": .5, "chover": .71, "jorrar": .5, "pousar": .46}, ovo=("#32468A", "#F484B2"), caixa=(3.4, 2.6), limites=(12, 9, 2.5), longe=40, vida=80, voa=True,
    # dois lugares no banco do jardim, para conferir os pontos `seat_1` e `seat_2` do modelo. Guiar o voo é com o seu mod
    componentes={"minecraft:rideable": {"seat_count": 2, "family_types": ["player"], "interact_text": "action.interact.ride.horse", "seats": [
        {"min_rider_count": 0, "max_rider_count": 2, "position": [.5, 3.68, -.22]}, {"min_rider_count": 1, "max_rider_count": 2, "position": [-.5, 3.68, -.22]}]}})
