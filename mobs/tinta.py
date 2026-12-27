"""A pintura: poucos tons, borda dura, e cada material com o jeito dele.

Um pintor é uma função (tela, lado, cubo) que enche a tela de uma face. A tela é vista de fora: a frente como quem olha o bicho de frente, e a de cima
com a frente dele embaixo."""
import numpy as np
from PIL import Image, ImageDraw

from .leve import plano

LUZ = 18                     # alfa baixo = luz própria no material das entidades (o olho do Phantom do jogo usa 18); zero é furo

# cada material, do tom mais escuro ao mais claro; ferro, ferrugem, tijolo, couro e gelo saíram das folhas de referência
FERRO = [(58, 54, 52), (78, 75, 72), (100, 98, 94), (117, 116, 112), (134, 133, 128), (160, 158, 153), (196, 194, 190)]
FERRUGEM = [(58, 40, 33), (88, 58, 44), (116, 74, 52), (138, 90, 62), (158, 106, 74), (182, 130, 94), (206, 158, 120)]
COBRE = [(50, 45, 44), (82, 70, 63), (106, 90, 80), (126, 108, 96), (144, 126, 113), (168, 150, 135), (196, 180, 166)]
TIJOLO = [(52, 52, 51), (72, 74, 72), (88, 90, 88), (100, 101, 99), (110, 112, 109), (124, 125, 122), (142, 143, 140)]
COURO = [(38, 28, 25), (55, 42, 36), (70, 55, 47), (82, 65, 55), (94, 75, 63), (108, 87, 73), (126, 102, 84)]
MADEIRA = [(47, 38, 34), (66, 51, 41), (88, 66, 50), (110, 86, 64), (134, 107, 80), (158, 130, 98), (182, 154, 118)]
CARVAO = [(22, 20, 21), (34, 31, 32), (46, 42, 42), (60, 55, 54), (78, 72, 70)]
FOGO = [(96, 30, 14), (170, 56, 20), (226, 98, 26), (247, 156, 40), (254, 212, 82), (255, 246, 176)]
GELO = [(92, 142, 176), (128, 182, 210), (172, 214, 232), (208, 234, 244), (240, 250, 254)]
OSSO = [(98, 77, 67), (121, 110, 96), (149, 140, 121), (169, 155, 135), (195, 185, 161), (220, 217, 192), (238, 236, 220)]
ESCURO = (30, 25, 24)


class Tela:
    """Uma face em branco, com o que os pintores usam para encher ela."""
    def __init__(self, w, h, sorte):
        self.w, self.h, self.sorte = w, h, sorte
        self.px = np.zeros((h, w, 4), np.uint8)
        self.y, self.x = np.mgrid[0:h, 0:w]

    def imagem(self): return Image.fromarray(self.px)

    def ruido(self, celula=5, celula_y=None):
        """Manchas macias de 0 a 1, do tamanho de `celula`."""
        cy = celula_y or celula
        gx, gy = int(self.w / celula) + 3, int(self.h / cy) + 3
        g = np.array([[self.sorte.random() for _ in range(gx)] for _ in range(gy)])
        fx, fy = self.x / celula + self.sorte.random(), self.y / cy + self.sorte.random()
        ix, iy = fx.astype(int), fy.astype(int)
        s, q = fx - ix, fy - iy
        s, q = s * s * (3 - 2 * s), q * q * (3 - 2 * q)
        return (g[iy, ix] * (1 - s) + g[iy, ix + 1] * s) * (1 - q) + (g[iy + 1, ix] * (1 - s) + g[iy + 1, ix + 1] * s) * q

    def grao(self): return np.array([[self.sorte.random() for _ in range(self.w)] for _ in range(self.h)])

    def beira(self): return np.minimum(np.minimum(self.x, self.w - 1 - self.x), np.minimum(self.y, self.h - 1 - self.y))

    def tons(self, tabela, indice, onde=None, luz=False):
        """Pinta cada ponto com o tom do `indice` dele."""
        cor = np.array(tabela, np.uint8)[np.clip(np.asarray(indice).astype(int), 0, len(tabela) - 1)]
        cor = np.broadcast_to(cor, (self.h, self.w, 3))
        onde = np.ones((self.h, self.w), bool) if onde is None else onde
        self.px[onde, :3] = cor[onde]
        self.px[onde, 3] = LUZ if luz else 255

    def cor(self, cor, onde, luz=False):
        self.px[onde, :3] = cor
        self.px[onde, 3] = LUZ if luz else 255

    def caixa(self, x, y, w, h):
        return (self.x >= x) & (self.x < x + w) & (self.y >= y) & (self.y < y + h)

    def forma(self, pontos, linha=False):
        """Os pontos de dentro de um polígono, ou os de um risco."""
        img = Image.new("1", (self.w, self.h))
        (ImageDraw.Draw(img).line if linha else ImageDraw.Draw(img).polygon)([tuple(p) for p in pontos], fill=1)
        return np.array(img)

    def risco(self, pontos, cor=ESCURO, brilho=None):
        """Uma rachadura, com a luz na beira de baixo dela."""
        onde = self.forma(pontos, True)
        if brilho is not None:
            embaixo = np.zeros_like(onde)
            embaixo[1:] = onde[:-1]
            self.cor(brilho, embaixo & ~onde)
        self.cor(cor, onde)

    def rebite(self, x, y, tabela=FERRO):
        """Um rebite de 2x2, com a luz de cima e a sombra embaixo."""
        for a, b, tom in ((0, 0, 6), (1, 0, 4), (0, 1, 3), (1, 1, 1)):
            if 0 <= x + a < self.w and 0 <= y + b < self.h:
                self.cor(tabela[tom], self.caixa(x + a, y + b, 1, 1))
        self.cor(tabela[1], self.caixa(x, y + 2, 2, 1) & (self.y < self.h - 1))

    def rebites(self, jeito, tabela=FERRO, folga=2):
        if not jeito or min(self.w, self.h) < 4:
            return
        ex, ey = self.w - folga - 2, self.h - folga - 2
        if jeito == "cantos":
            if self.w < 9 or self.h < 9:
                jeito = "linha"
            else:
                for x in (folga, ex):
                    for y in (folga, ey):
                        self.rebite(x, y, tabela)
                return
        deitada = self.w >= self.h                          # em linha, pelo lado comprido
        longo = self.w if deitada else self.h
        n = max(2, round(longo / 8)) if longo > 8 else 1
        meio = (self.h if deitada else self.w) // 2 - 1
        for k in range(n):
            a = folga + round((longo - 2 - 2 * folga) * k / (n - 1)) if n > 1 else longo // 2 - 1
            self.rebite(*((a, meio) if deitada else (meio, a)), tabela)

    def moldura(self, tabela, contorno=True):
        """O contorno escuro da peça, e por dentro dele a luz em cima e a sombra embaixo."""
        c = 1 if contorno and min(self.w, self.h) >= 4 else 0
        if min(self.w, self.h) >= 6:
            dentro = self.beira() == c
            self.px[dentro & (self.y == c), :3] = tabela[5]
            self.px[dentro & (self.y == self.h - 1 - c), :3] = tabela[1]
        if c:
            self.cor(tabela[0], self.beira() == 0)


def onde(t, lado, cubo):
    """(x, y, z) de cada ponto da face, nas medidas do modelo: para um desenho que continua de uma peça para a outra."""
    canto, a, v, _ = plano(cubo)[lado]
    s, q = (t.x + .5) / t.w, (t.y + .5) / t.h
    x, y, z = (canto[k] + a[k] * s + v[k] * q for k in range(3))
    return -x, y, z


_NUVEM = np.random.default_rng(11).random((24, 24, 24))


def campo(x, y, z, celula, desvio=0):
    """Manchas macias de 0 a 1 no espaço do corpo, que não quebram na quina."""
    p = [v / celula + 40 + desvio for v in (x, y, z)]
    i = [np.floor(v).astype(int) for v in p]
    f = [(v - k) ** 2 * (3 - 2 * (v - k)) for v, k in zip(p, i)]
    sai = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1):
                peso = (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if d else 1 - f[2])
                sai = sai + peso * _NUVEM[(i[0] + a) % 24, (i[1] + b) % 24, (i[2] + d) % 24]
    return sai


_CACOS = np.random.default_rng(23).random((16, 16, 16, 4))


def cacos(x, y, z, tamanho, desvio=0):
    """O corpo quebrado em cacos: (a distância até a divisa mais perto, um sorteio de 0 a 1 para o caco inteiro). As divisas continuam de uma peça para a outra."""
    p = np.stack([x, y, z], -1) / tamanho + 64 + desvio
    canto, perto, qual = np.floor(p).astype(int), [], []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1):
                c = canto + (a, b, d)
                s = _CACOS[c[..., 0] % 16, c[..., 1] % 16, c[..., 2] % 16]
                perto.append(np.sqrt(((c + .15 + .7 * s[..., :3] - p) ** 2).sum(-1)))
                qual.append(s[..., 3])
    perto, qual = np.stack(perto, -1), np.stack(qual, -1)
    ordem = np.argsort(perto, -1)
    primeiro, segundo = (np.take_along_axis(perto, ordem[..., k:k + 1], -1)[..., 0] for k in (0, 1))
    return (segundo - primeiro) * tamanho / 2, np.take_along_axis(qual, ordem[..., :1], -1)[..., 0]


def pelo(tabela, tom=2, mecha=1.4, longo=4, ponta=True):
    """Pelo curto em mechas, mais claro em cima e escuro embaixo."""
    def pinta(t, lado, c):
        r, a = t.ruido(mecha, longo), t.ruido(5)
        i = tom + (r > .36) + (r > .66) - (a < .25)
        if lado == "up":
            i = i + 1
        elif lado == "down":
            i = i - 1
        elif ponta:
            i = i + (t.y < 1) - (t.y > t.h * .75)
        t.tons(tabela, i)
    return pinta


# ---------- metal ----------

def _enferruja(t, quanto, tabela=FERRUGEM, celula=6, onde=True):
    """Ferrugem em `quanto` da face, juntando mais nas beiras."""
    if quanto <= 0:
        return
    r = t.ruido(celula) + .14 * t.ruido(2.2) + .2 * (t.beira() < 3)
    corte = np.quantile(r, 1 - min(.999, quanto))
    fundo = (r - corte) / max(1e-6, r.max() - corte)
    t.tons(tabela, 2 + (fundo > .14) + (fundo > .55), (r >= corte) & onde)


def chapa(ferrugem=.3, rebites="cantos", tabela=FERRO, contorno=True, tom=0, brilho=True, gasto=FERRUGEM):
    """Uma chapa de sucata: cinza manchado, um reflexo atravessado, ferrugem e rebites."""
    def pinta(t, lado, c):
        a = t.ruido(6)
        i = 2 + tom + (a > .38) + (a > .66)
        if brilho and min(t.w, t.h) >= 8:                   # o reflexo, atravessado como nas folhas
            i = i + (((t.x + t.y + t.sorte.randrange(9)) % 19 < 4) & (t.ruido(5) > .4))
        t.tons(tabela, i + (lado == "up") - (lado == "down"))
        _enferruja(t, ferrugem, gasto)
        t.moldura(tabela, contorno)
        t.rebites(rebites, tabela)
    return pinta


def viga(ferrugem=.12, tabela=FERRO, rebites="linha"):
    """Uma viga da moldura: mais lisa e clara, com rebites em fila."""
    return chapa(ferrugem, rebites, tabela, tom=1)


def escuro(tabela=FERRO, tom=1):
    """Eixos, cabos e juntas: ferro sem brilho."""
    def pinta(t, lado, c):
        t.tons(tabela, tom + (t.ruido(4) > .55))
        if min(t.w, t.h) >= 4:
            t.cor(tabela[0], t.beira() == 0)
    return pinta


def furo(fora=None, beira=2, cor=ESCURO):
    """A boca de um cano: a parede em volta e o escuro dentro."""
    def pinta(t, lado, c):
        (fora or chapa(.1, None))(t, lado, c)
        dentro = t.beira() >= beira
        t.cor(cor, dentro)
        t.cor(tuple(v // 2 for v in cor), dentro & (t.beira() > beira))
    return pinta


def liso(tabela, tom=3, variacao=.6, celula=4, contorno=False):
    def pinta(t, lado, c):
        r = t.ruido(celula)
        t.tons(tabela, tom + (r > variacao) - (r < 1 - variacao) + (lado == "up") - (lado == "down"))
        if contorno and min(t.w, t.h) >= 4:
            t.cor(tabela[0], t.beira() == 0)
    return pinta


def aceso(tabela, tom=3):
    """Luz própria, mais clara no meio."""
    def pinta(t, lado, c):
        longe = np.maximum(abs(t.x - (t.w - 1) / 2) / max(1, t.w), abs(t.y - (t.h - 1) / 2) / max(1, t.h))
        t.tons(tabela, tom + (longe < .34) + (longe < .17), luz=True)
    return pinta


def nada(t, lado, c):
    """Uma face que não aparece."""
