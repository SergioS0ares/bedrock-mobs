"""Vagão de Passageiros: o carro aberto do trenzinho de bitola estreita, para dois. Dois bancos de madeira virados para a frente, parede baixa com uma porta de
cada lado, e quatro postes segurando o teto de tábua com o toldo listrado. É a outra metade da Locomotiva, e segue o mesmo padrão dela.

O padrão do trem: a frente é o -z, as rodas são discos de oito lados com o meio em x = 5,5 e -5,5 pisando em y = 0, a caixa tem 20 de largura, o chassi acaba em
y = 8, e o engate fica em y = 6, saindo 2 de cada ponta. Os estados são a pintura dos lampiões: `apagado` e `aceso`, que também esquenta a madeira em volta."""
import math

import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .leve import plano
from .tinta import campo, nada, onde

VERDE = [(22, 48, 40), (30, 66, 54), (40, 86, 68), (54, 108, 84), (74, 130, 100)]
CREME = [(150, 132, 96), (190, 170, 124), (222, 204, 156), (240, 228, 190)]
PRETO = [(18, 18, 22), (30, 31, 37), (44, 46, 54), (62, 65, 74), (84, 88, 98)]
VERMELHO = [(96, 22, 20), (136, 32, 26), (176, 46, 34), (206, 70, 48)]
LATAO = [(112, 78, 28), (158, 116, 40), (204, 160, 60), (236, 204, 104), (250, 232, 160)]
MADEIRA = [(72, 46, 28), (102, 68, 40), (134, 94, 56), (164, 122, 78)]
LUME = [(232, 150, 40), (252, 200, 84), (255, 232, 150), (255, 250, 220)]
VIDRO = [(28, 34, 38), (44, 54, 58), (70, 86, 88)]

RAIO, BITOLA, EIXOS = 3.5, 5.5, (-10, 10)                    # as rodas: 7 de diâmetro, e onde fica cada eixo
PISO, MURO, FORRO = 8, 16, 30.5                              # o chão do carro, o alto da parede e o teto por baixo
TETO = FORRO + 4.2                                           # em cima dos três degraus do teto, onde vai a bagagem
ASSENTO = 10.5
LUGARES = ((0, ASSENTO, -4), (0, ASSENTO, 11))               # onde senta cada passageiro: o de trás com os pés no encosto da frente
LAMPIAO = (23.75, 17)                                        # a altura e o z do vidro de cada lampião: na beira do teto, atrás da cabeça de quem senta no fundo
DOIS = (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####")


# ---------- a pintura ----------

def com_luz(pinta, estado):
    """No `aceso`, a face que olha para um lampião pega o tom quente dele: mais forte de perto."""
    if estado != "aceso":
        return pinta

    def quente(t, lado, cubo):
        pinta(t, lado, cubo)
        canto, a, v, n = (np.array(k, float) for k in plano(cubo)[lado])
        p = canto + a * ((t.x + .5) / t.w)[..., None] + v * ((t.y + .5) / t.h)[..., None]
        for z in (-LAMPIAO[1], LAMPIAO[1]):
            vai = np.array((0, LAMPIAO[0], z)) - p
            longe = np.linalg.norm(vai, axis=-1)
            for raio in (16, 9.5):
                m = (longe < raio) & (vai @ n > .5)
                t.px[m, :3] = (t.px[m, :3] * .72 + np.array((255, 190, 92)) * .28).astype(np.uint8)
    return quente


def tabua(eixo, largo, tom=1):
    """Tábuas: `eixo` é a medida que atravessa elas, e `largo` a largura de cada uma. A junta é escura e cada tábua tem o seu tom."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        u = {"x": x, "y": y, "z": z}[eixo] + 400
        veio, qual = campo(x, y, z, 1.5), np.floor(u / largo)
        t.tons(MADEIRA, tom + (qual * 7 % 5 < 2) + (veio > .7) - (veio < .24) + (lado == "up") - (lado == "down"))
        t.cor(MADEIRA[0], u % largo < .5)
    return pinta


def cumeeira(t, lado, cubo):
    """O degrau de cima do teto: as tábuas mais claras, e o latão do bagageiro riscado onde ele pisa."""
    tabua("x", 2.5, 1)(t, lado, cubo)
    x, _, z = onde(t, lado, cubo)
    t.cor(LATAO[1], (np.maximum(abs(x) - 5.5, abs(z) - 8) > -.5) & (abs(x) < 5.5) & (abs(z) < 8))


def beiral(t, lado, cubo):
    """A beira de cada degrau do teto: uma tábua escura com a luz em cima."""
    t.tons(MADEIRA, 1 - (t.y == t.h - 1) + (t.y == 0))


def chassi(t, lado, cubo):
    """A longarina de ferro preto, com uma fila de rebites."""
    a = t.ruido(5)
    t.tons(PRETO, 1 + (a > .5) - (lado == "down"))
    if lado != "down":
        t.cor(PRETO[3], t.y == 1)
        t.cor(PRETO[4], (t.y == 3) & (t.x % 6 == 2))
        t.cor(PRETO[0], (t.y == 0) | (t.y == t.h - 1))


def travessa(t, lado, cubo):
    """A travessa vermelha do para-choque, com as pontas de ferro."""
    t.tons(VERMELHO, 2 + (lado == "up") - (lado == "down"))
    if lado in ("north", "south"):
        t.cor(VERMELHO[3], t.y == 1)
        t.cor(VERMELHO[0], t.beira() == 0)
        t.cor(PRETO[1], (t.x < 3) | (t.x >= t.w - 3))
        t.cor(PRETO[4], ((t.x == 1) | (t.x == t.w - 2)) & (t.y == 1))


def gancho(t, lado, cubo):
    """A cabeça do engate, de ferro mais claro que a haste, com o pino de latão na barra da ponta."""
    t.tons(PRETO, 3 + (lado == "up") - (lado == "down"))
    if lado in ("north", "south"):
        t.cor(PRETO[1], t.beira() == 0)
        if t.w > 4:
            t.cor(LATAO[3], t.caixa(t.w // 2 - 1, 1, 2, 2))


def pino(t, lado, cubo):
    """A cabeça do pino de latão, em cima do dente do engate."""
    t.tons(LATAO, 3 - (t.y > 0))


def calota(t, lado, cubo):
    """A roda vista de lado: o aro de aço, quatro raios vermelhos e o cubo de latão. Cada ponto é pintado pelo lugar de verdade dele, já com o giro da caixa:
    o desenho emenda nas quatro caixas do disco, e os raios mostram a roda girando."""
    _, y, z = onde(t, lado, cubo)
    a, y, z = math.radians(cubo.get("rotation", [0])[0]), y - RAIO, z - cubo["origin"][2] - cubo["size"][2] / 2
    y, z = y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)
    r, raio = np.hypot(y, z), np.minimum(abs(y), abs(z)) < .55
    t.tons(PRETO, 1 + (r > 3) * 2)
    t.tons(VERMELHO, 1, r < 2.7)
    t.cor(PRETO[0], (r < 2.2) & ~raio)
    t.tons(VERMELHO, 2 + (r < 1.6), (r < 2.2) & raio)
    t.tons(LATAO, 1 + (r < .5) * 2, r < 1)


def aro(t, lado, cubo):
    """O aço que pisa no trilho, mais gasto numa beira."""
    t.tons(PRETO, 3 - (t.x == 0) + (t.x == t.w - 1))


def ferro(t, lado, cubo):
    t.tons(PRETO, 1 + (t.ruido(3) > .55))


def parede(t, lado, cubo):
    """O verde liso do lado de dentro, e em cima o corrimão creme."""
    a = t.ruido(6)
    if lado == "up":
        t.tons(CREME, 2 + (a > .55))
        return
    t.tons(VERDE, 1 + (a > .55))
    t.cor(VERDE[0], (t.y == 0) | (t.y == t.h - 1))


def painel(numero=False):
    """A parede por fora: o verde com o friso creme embaixo do corrimão, e na da frente a placa de latão com o 2."""
    def pinta(t, lado, cubo):
        a = t.ruido(6)
        t.tons(VERDE, 2 + (a > .58) - (a < .2))
        t.cor(VERDE[4], t.y == 3)
        t.cor(CREME[2], t.y == 1)
        t.cor(CREME[1], (t.y == t.h - 3) & (t.x > 1) & (t.x < t.w - 2))
        t.cor(VERDE[0], (t.y == 0) | (t.y == 2) | (t.y >= t.h - 1))
        if numero:
            x, y = t.w // 2 - 4, 4
            t.tons(LATAO, 3 - (t.y > y + 4) - (t.y == y + 10), t.caixa(x, y, 9, 11))
            t.cor(PRETO[0], t.caixa(x + 1, y + 1, 7, 9))
            for i, linha in enumerate(DOIS):
                for j, ponto in enumerate(linha):
                    if ponto == "#":
                        t.cor(CREME[3], t.caixa(x + 2 + j, y + 2 + i, 1, 1))
    return pinta


def porta(t, lado, cubo):
    """A porta: uma almofada clara com moldura creme e a maçaneta de latão do lado que abre."""
    a = t.ruido(5)
    t.tons(VERDE, 3 + (a > .6) - (a < .25) + (lado == "up"))
    if lado in ("east", "west"):
        t.cor(CREME[2], t.caixa(2, 4, t.w - 4, t.h - 6) & ~t.caixa(3, 5, t.w - 6, t.h - 8) | (t.y == 1))
        t.cor(VERDE[0], (t.beira() == 0) | (t.y == 2))
        x = 4 if lado == "west" else t.w - 6
        t.tons(LATAO, 4 - (t.y > t.h // 2), t.caixa(x, t.h // 2 - 1, 2, 3))
    else:
        t.cor(VERDE[0], t.beira() == 0)


def poste(t, lado, cubo):
    """Um poste creme torneado: o pé e o capitel mais claros, e a luz de um lado."""
    t.tons(CREME, 2 + (t.x == 1) - (t.x == t.w - 1))
    t.cor(CREME[0], (t.x == 0) | (t.y == t.h - 1) | (t.y == 3) | (t.y == t.h - 17))
    t.cor(CREME[3], ((t.y < 3) | (t.y > t.h - 17)) & (t.x > 0) & (t.x < t.w - 1) & (t.y != t.h - 1))


def toldo(t, lado, cubo):
    """A lona listrada de vermelho e creme, com a barra mais escura."""
    creme = (t.x // 2) % 2 == 0
    t.tons(CREME, 3 - (t.y == t.h - 1) * 2, creme)
    t.tons(VERMELHO, 2 - (t.y == t.h - 1) * 2, ~creme)


def bagageiro(t, lado, cubo):
    """A grade do bagageiro: o cano de latão em cima e os pezinhos; o vão é pintado de sombra."""
    t.cor(MADEIRA[0], t.x >= 0)
    t.tons(LATAO, 2 + (t.y == 0), (t.y == 0) | (t.x % 6 == 0) | (t.x == t.w - 1))


def mala(couro, tom=1):
    """Uma mala de couro com duas correias creme e os cantos de latão."""
    def pinta(t, lado, cubo):
        a = t.ruido(4)
        t.tons(couro, tom + (a > .5) + (lado == "up"))
        t.cor(couro[0], t.beira() == 0)
        if lado in ("north", "south", "up"):
            correia = (t.x == t.w // 4) | (t.x == t.w - 1 - t.w // 4)
            t.tons(CREME, 2 - (t.y == t.h - 1), correia)
            t.cor(LATAO[3], correia & (t.y == (1 if lado == "up" else 2)))
            canto = ((t.x < 2) | (t.x >= t.w - 2)) & ((t.y < 2) | (t.y >= t.h - 2)) & (t.beira() == 0)
            t.cor(LATAO[2], canto)
    return pinta


def vidro(estado):
    """O lampião: a armação de latão e, atrás do vidro, a chama. Aceso, o vidro inteiro tem luz própria."""
    def pinta(t, lado, cubo):
        t.tons(LATAO, 2 + (lado == "up") - (lado == "down") + (t.y == 0))
        if lado in ("up", "down"):
            return
        t.cor(LATAO[0], t.y == t.h - 1)
        dentro = t.beira() > 0
        if estado == "aceso":
            meio = abs(t.x - (t.w - 1) / 2) < .8
            t.tons(LUME, 1 + meio + (meio & (t.y > 2) & (t.y < t.h - 2)) - (t.y == 1), dentro, luz=True)
        else:
            t.tons(VIDRO, 1 + (t.x + t.y == 4) - (t.y > t.h - 4), dentro)
            t.cor(CREME[0], dentro & (abs(t.x - (t.w - 1) / 2) < 1) & (t.y == t.h - 3))     # o pavio frio
    return pinta


def balaustre(t, lado, cubo):
    """O cano de latão de segurar, ao lado da porta."""
    t.tons(LATAO, 3 - (t.x == t.w - 1) * 2 - (t.y % 9 == 4))


def chapeu(t, lado, cubo):
    """A tampa de latão do lampião."""
    t.tons(LATAO, 1 + (lado == "up") * 2 + (t.x + t.y < 3))
    t.cor(LATAO[0], (t.beira() == 0) & (lado != "up"))


# ---------- o corpo ----------

def _roda(x, z):
    """Um disco de oito lados em pé, de lado para o trilho: quatro caixas giradas no eixo, cada uma um fio mais fina para as calotas não brigarem na tela."""
    largo = 2 * RAIO * math.tan(math.pi / 8)
    return [c(aro, [x - (2 - .12 * k) / 2, 0, z - largo / 2], [2 - .12 * k, 2 * RAIO, largo], [45 * k, 0, 0] if k else None, [x, RAIO, z], east=calota, west=calota, north=nada, south=nada) for k in range(4)]


def _rodeiro(nome, z):
    """Um eixo com as duas rodas dele."""
    return osso(nome, "root", (0, RAIO, z), [*_roda(BITOLA, z), *_roda(-BITOLA, z), detalhe(c(ferro, [1 - BITOLA, RAIO - .6, z - .6], [2 * BITOLA - 2, 1.2, 1.2], east=nada, west=nada))])


def _lampiao(nome, s, estado):
    """Pendurado na beira do teto de uma ponta (`s` = -1 na da frente): a corrente, a tampa e o vidro. Fica abaixo da linha dos olhos de quem vai sentado,
    e é mais fino no comprimento do carro para sobrar folga até a cabeça do passageiro de trás."""
    z = LAMPIAO[1] * s
    return osso(nome, "body", (0, FORRO, z), [
        silhueta(c(ferro, [-.4, 26.5, z - .4], [.8, 4, .8])), silhueta(c(chapeu, [-1.7, 25.5, z - 1.1], [3.4, 1, 2.2])), c(vidro(estado), [-1.25, 22, z - 1], [2.5, 3.5, 2])])


def corpo(estado="apagado"):
    def luz(p): return com_luz(p, estado)
    fora, dentro, forro, coluna, lona = painel(), luz(parede), luz(tabua("x", 2.5, 1)), luz(poste), luz(toldo)
    banco, encosto, estribo = luz(tabua("z", 2, 2)), luz(tabua("y", 2.5, 1)), tabua("z", 2.5, 2)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, PISO, 0), [
            c(chassi, [-10, 6, -17], [20, 2, 34], up=luz(tabua("z", 3, 1))), *[c(travessa, [-7, 5, z], [14, 2, .6]) for z in (-17.6, 17)],
            c(chassi, [-4.5, 1.5, -6], [9, 4.5, 12]),        # a caixa do freio: de frente, fecha o vão entre as rodas
            # as paredes: de cada lado um pedaço na frente da porta e outro atrás, e as duas pontas
            *dois(dentro, [9, PISO, -15], [1, MURO - PISO, 15.5], west=painel(True)), *dois(dentro, [9, PISO, 7.5], [1, MURO - PISO, 7.5], west=fora),
            c(dentro, [-8, PISO, -17], [16, MURO - PISO, 1], north=fora), c(dentro, [-8, PISO, 16], [16, MURO - PISO, 1], south=fora),
            par(-1, porta, [9.1, PISO, .5], [.8, MURO - PISO, 7]), detalhe(par(-1, estribo, [10, 6, 1.5], [.7, 3, 5])),
            *[p for z in (-17, 15) for p in dois(coluna, [8, PISO, z], [2, FORRO - PISO, 2])], *[detalhe(p) for z in (-.3, 7.5) for p in dois(balaustre, [9.1, MURO, z], [.8, FORRO - MURO, .8])],
            # os dois bancos, virados para a frente: o de trás encosta na parede do fundo. O encosto e os braços passam da parede, para o banco aparecer de lado
            *[k for z, meio in ((-8.5, 9), (8.5, 8)) for k in (c(banco, [-9, PISO, z], [18, ASSENTO - PISO, 6.5]), c(encosto, [-meio, PISO, z + 6.5], [2 * meio, 13, 1]),
                                                             *dois(encosto, [8.2, ASSENTO, z], [.8, 7.5, 6.5]))],
            # o teto sobe em três degraus, cada um com a tábua um tom mais clara; acaba 1 além da parede da ponta, para não encostar no teto do carro vizinho
            c(beiral, [-11.5, FORRO, -18], [23, 1.5, 36], up=tabua("x", 2.5, -1), down=forro), c(beiral, [-8.5, FORRO + 1.5, -15.5], [17, 1.5, 31], up=tabua("x", 2.5, 0)),
            c(beiral, [-6, FORRO + 3, -13], [12, 1.2, 26], up=cumeeira),
            *dois(lona, [11.2, FORRO - 2, -18], [.3, 2, 36]), *[c(lona, [-11.2, FORRO - 2, z], [22.4, 2, .3]) for z in (-18, 17.7)],
            *[detalhe(p) for p in dois(bagageiro, [5.2, TETO, -8], [.3, 1.4, 16])], *[detalhe(c(bagageiro, [-5.2, TETO, z], [10.4, 1.4, .3])) for z in (-8, 7.7)],
            detalhe(c(mala(MADEIRA, 0), [-4.2, TETO, -6.6], [4.6, 2.2, 3.2], [0, -20, 0]))],
            seat_1=LUGARES[0], seat_2=LUGARES[1]),
        _rodeiro("axle_front", EIXOS[0]), _rodeiro("axle_back", EIXOS[1]),
        # o engate: a haste, a barra da ponta e um dente voltando de um lado só. O de trás é o da frente virado de costas, para os dentes de dois carros casarem
        *[osso(f"coupler_{n}", "body", (0, 6, 17 * s), [c(ferro, [-.6, 5.3, min(15 * s, 18.3 * s)], [1.2, 1.4, 3.3]), silhueta(c(gancho, [-1.9, 4.9, min(18.3 * s, 19 * s)], [3.8, 2.2, .7])),
                                                         silhueta(par(s, gancho, [1.2, 4.9, min(17.6 * s, 18.3 * s)], [.7, 2.2, .7], up=pino))]) for n, s in (("front", -1), ("back", 1))],
        osso("door_left", "body", (10, PISO, 7.5), [c(porta, [9.1, PISO, .5], [.8, MURO - PISO, 7])]),
        osso("step_left", "body", (10, 6, 4), [detalhe(c(estribo, [10, 6, 1.5], [.7, 3, 5]))]),
        _lampiao("lantern_front", -1, estado), _lampiao("lantern_back", 1, estado),
        osso("suitcase", "body", (0, TETO, 2), [c(mala(VERMELHO), [-4, TETO, -.5], [8, 3, 5]), detalhe(c(ferro, [-1.2, TETO + 3, 1.6], [2.4, .7, .8]))], (0, 14, 0))]


# ---------- como se mexe ----------

EMBARCAR, ACENDER, SACOLEJAR, ENGATAR = 3.2, 1.8, 1.6, 2.2
O, UM = (0, 0, 0), (1, 1, 1)
GRAUS = 16 / (math.pi * 2 * RAIO) * 360                      # quanto a roda gira por bloco andado
RODA = [f"q.modified_distance_moved * {GRAUS:.2f}", 0, 0]


def movimentos():
    # as rodas giram aqui, e não no andar: o andar some quando ele para, e a roda voltaria para o começo
    parado = {
        "axle_front": {"rotation": RODA}, "axle_back": {"rotation": RODA},
        "lantern_front": {"rotation": [onda(1.2, 85), 0, onda(2.6, 70)]}, "lantern_back": {"rotation": [onda(1.2, 85, 60), 0, onda(2.6, 70, 130)]}}
    andar = {                                                # balança de um lado para o outro em cima dos eixos, e os lampiões vão atrás, mais de lado que para a frente
        "body": {"rotation": [passo(.5, 40, 180), 0, passo(1.3, 0, 90)], "position": [0, f"math.abs({passo(.3, 0, 180)})", 0]},
        "lantern_front": {"rotation": [passo(2.5, 30, 180), 0, passo(9, -50, 90)]}, "lantern_back": {"rotation": [passo(2.5, 100, 180), 0, passo(9, -15, 90)]},
        "suitcase": {"position": [0, f"math.abs({passo(.35, 60, 180)})", 0]}}
    embarcar = {                                             # o estribo desce, a porta da esquerda abre para trás, alguém pisa, e fecha tudo na ordem contrária
        "step_left": {"rotation": chaves((0, O), (.3, (0, 0, 94)), (.42, (0, 0, 87)), (.55, (0, 0, 90)), (2.6, (0, 0, 90)), (2.8, (0, 0, 25)), (2.92, O), (EMBARCAR, O))},
        "door_left": {"rotation": chaves((0, O), (.3, O), (.45, (0, -25, 0)), (.75, (0, -112, 0)), (.95, (0, -102, 0)), (2.1, (0, -104, 0)), (2.36, (0, -40, 0)), (2.5, O), (2.6, (0, -3, 0)), (2.72, O), (EMBARCAR, O))},
        "body": {"rotation": chaves((0, O), (1.1, O), (1.3, (0, 0, 2.6)), (1.55, (0, 0, .6)), (1.75, (0, 0, 1.6)), (2.1, O), (2.5, O), (2.58, (0, 0, .8)), (2.8, O), (EMBARCAR, O))},
        **{f"lantern_{n}": {"rotation": chaves((0, O), (1.1, O), (1.4, (0, 0, -9)), (1.8, (0, 0, 6)), (2.2, (0, 0, -3)), (2.6, O), (EMBARCAR, O))} for n in ("front", "back")}}
    acender = {                                              # o pavio pega: cada lampião encolhe, estoura e assenta, o de trás um instante depois. Cresce menos no comprimento do carro
        **{f"lantern_{n}": {"scale": chaves((0, UM), (a + .2, (.86, .86, .9)), (a + .38, (1.4, 1.4, 1.15)), (a + .62, UM), (a + .84, (1.2, 1.2, 1.08)), (a + 1.1, UM), (ACENDER, UM)),
                            "rotation": chaves((0, O), (a + .38, (0, 0, 10 * s)), (a + .7, (0, 0, -7 * s)), (a + 1, (0, 0, 3 * s)), (a + 1.3, O), (ACENDER, O))} for n, a, s in (("front", 0, 1), ("back", .25, -1))}}
    sacolejar = {                                            # o eixo da frente passa na emenda do trilho, e logo o de trás: dois pulos, e tudo que está solto balança
        # a caixa sobe menos que o pulo do eixo mais o que a roda entra no chassi: ela não descola da roda
        **{o: {"position": retas((0, O), (t - .1, O), (t, (0, 1, 0)), (t + .05, (0, 1, 0)), (t + .16, O), (SACOLEJAR, O))} for o, t in (("axle_front", .12), ("axle_back", .42))},
        "body": {"position": chaves((0, O), (.14, (0, 1.1, 0)), (.3, (0, -.2, 0)), (.44, (0, 1, 0)), (.62, (0, -.4, 0)), (.8, (0, .3, 0)), (1, O), (SACOLEJAR, O)),
                 "rotation": chaves((0, O), (.14, (-3, 0, 1.5)), (.3, (0, 0, -2.5)), (.44, (2, 0, 2)), (.62, (-1, 0, -1.2)), (.8, (0, 0, .6)), (1, O), (SACOLEJAR, O))},
        # os lampiões balançam largo de lado, onde têm folga até os postes; para a frente e para trás é pouco, e o de trás nunca vai na direção da cabeça do passageiro
        "lantern_front": {"rotation": chaves((0, O), (.2, (-6, 0, -32)), (.5, (5, 0, 36)), (.8, (-3, 0, -24)), (1.08, (1, 0, 13)), (1.34, (0, 0, -5)), (SACOLEJAR, O))},
        "lantern_back": {"rotation": chaves((0, O), (.3, (3, 0, 30)), (.6, (7, 0, -36)), (.9, (2, 0, 22)), (1.16, (1, 0, -11)), (1.4, (0, 0, 4)), (SACOLEJAR, O))},
        "suitcase": {"position": chaves((0, O), (.14, O), (.3, (0, 3.4, .6)), (.46, O), (.58, (0, 1.3, .9)), (.7, (0, 0, 1)), (1.2, (0, 0, 1)), (1.45, O), (SACOLEJAR, O)),
                     "rotation": chaves((0, O), (.14, O), (.3, (-10, -16, 7)), (.46, (0, -22, 0)), (.58, (5, -27, -4)), (.7, (0, -28, 0)), (1.2, (0, -28, 0)), (1.45, O), (SACOLEJAR, O))}}
    # o trem estica: o carro dá um tranco curto para a frente. É pouco, porque no jogo o passageiro fica preso à entidade e não vai junto com o osso
    tranco = ((0, 0), (1.0, 0), (1.12, -.9), (1.28, -.3), (1.42, -.45), (1.62, -.15), (1.85, 0), (ENGATAR, 0))
    engatar = {                                              # os ganchos saem, batem, giram para travar, e vem o tranco: a caixa empina, os lampiões e a mala ficam para trás
        **{f"coupler_{n}": {"position": retas((0, O), (.4, (0, 0, 2.6 * s)), (.55, (0, 0, 2.6 * s)), (.6, (0, 0, 1.5 * s)), (.7, (0, 0, 1.9 * s)), (1.75, (0, 0, 1.9 * s)), (2.05, O), (ENGATAR, O)),
                            "rotation": retas((0, O), (.7, O), (.9, (0, 0, 90)), (1.75, (0, 0, 90)), (2.05, O), (ENGATAR, O))} for n, s in (("front", -1), ("back", 1))},
        "root": {"position": chaves(*((t, (0, 0, z)) for t, z in tranco))},
        **{o: {"rotation": chaves(*((t, (-z * GRAUS / 16, 0, 0)) for t, z in tranco))} for o in ("axle_front", "axle_back")},
        "body": {"rotation": chaves((0, O), (.55, O), (.62, (0, 0, .8)), (.75, O), (1, O), (1.14, (-3, 0, 0)), (1.3, (1, 0, 0)), (1.5, (-.6, 0, 0)), (1.75, O), (ENGATAR, O))},
        **{f"lantern_{n}": {"rotation": chaves((0, O), (.55, O), (.66, (4, 0, 0)), (.8, O), (1, O), (1.2, (12, 0, 0)), (1.45, (-1, 0, 0)), (1.7, (5, 0, 0)), (1.92, (-1, 0, 0)), (2.1, O), (ENGATAR, O))} for n in ("front", "back")},
        "suitcase": {"position": chaves((0, O), (1.05, O), (1.2, (0, 0, 1.6)), (1.75, (0, 0, 1.6)), (2.05, O), (ENGATAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "embarcar": gesto(EMBARCAR, embarcar), "acender": gesto(ACENDER, acender), "sacolejar": gesto(SACOLEJAR, sacolejar), "engatar": gesto(ENGATAR, engatar)}


MOB = Mob(
    nome="vagao_de_passageiros", titulo={"pt_BR": "Vagão de Passageiros", "en_US": "Passenger Car"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("apagado", "aceso"),
    faz="Carro aberto do trenzinho, com dois bancos de madeira para dois passageiros e um lampião em cada ponta. Engata atrás da Locomotiva.", no_estado={"acender": "aceso"},
    acoes={"embarcar": (EMBARCAR, "minecraft:iron_door"), "acender": (ACENDER, "minecraft:lantern"), "sacolejar": (SACOLEJAR, "minecraft:rail"), "engatar": (ENGATAR, "minecraft:iron_ingot")},
    melhor={"embarcar": .45, "acender": .22, "sacolejar": .19, "engatar": .52}, ovo=("#285644", "#DECC9C"), caixa=(1.3, 1.9), limites=(3.6, 3, 1.2), vida=30,
    # os dois sentam um atrás do outro, nos pontos `seat_1` e `seat_2` do modelo; aqui o z é positivo para a frente. Trilho, engate e condução são com o seu mod
    componentes={"minecraft:rideable": {"seat_count": 2, "family_types": ["player"], "interact_text": "action.interact.ride.horse", "seats": [
        {"min_rider_count": n, "max_rider_count": 2, "position": [x, round(y / 16 - .2, 2), round(-z / 16, 2)]} for n, (x, y, z) in enumerate(LUGARES)]}})
