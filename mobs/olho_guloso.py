"""Olho Guloso: uma bola de couro quase preto, em chamas, com um olho só. A pupila é uma boca de lampreia, e é por ela que ele chupa o XP de quem passa.

A bola são cinco fatias de oito lados, uma em cima da outra (a do olho, duas mais estreitas e as duas tampas), e é pintada inteira pelo lugar de cada ponto: o olho dá a volta
nos três lados da frente da fatia do meio, e os rostos amassados (as cabeças que ele já engoliu, empurrando a pele por dentro) passam de um lado para o vizinho sem emenda.
O papo no meio das costas é pele fina: vazio, ele pende murcho, e no estado `cheio` estufa e acende com o verde do XP, com o fogo mais alto. `engolir` sai do papo murcho, e
por isso começa no avesso desse parado.

As pálpebras são grossas e giram em volta do centro até se encontrarem no meio do olho. Cada uma guarda dentro uma segunda, fina, que é a que pisca no parado: assim o piscar
nunca tira do lugar uma pálpebra que uma ação fechou. As rachaduras acesas do topo são uma chapa da coroa de fogo, para apagarem junto com ele, e os quatro orbes de XP
descansam escondidos no miolo."""
import math

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, passo, retas, sempre
from .pose import espelha, osso as lugar
from .tinta import FOGO, aceso, campo, nada, onde

PELE = [(20, 12, 22), (32, 20, 32), (46, 28, 42), (60, 37, 52), (76, 47, 62), (90, 56, 73), (104, 66, 84)]
ROSTO = [(62, 48, 74), (86, 70, 98), (112, 96, 122), (140, 124, 148)]
BRANCO = [(132, 104, 64), (184, 158, 100), (218, 200, 138), (238, 226, 172), (250, 244, 208)]
SANGUE = [(112, 18, 24), (168, 30, 32), (214, 58, 46)]
VERMELHO = [(64, 6, 16), (126, 12, 22), (188, 26, 26), (236, 66, 34), (255, 134, 62)]
CARNE = [(84, 26, 40), (136, 50, 60), (188, 92, 94)]
DENTE = [(150, 132, 104), (226, 216, 186), (255, 252, 236)]
GOELA = [(14, 4, 8), (50, 8, 18), (98, 16, 28)]
PAPO = [(66, 40, 58), (98, 62, 82), (130, 88, 104), (160, 116, 126), (188, 146, 148)]
XP = [(40, 104, 18), (94, 166, 22), (158, 220, 38), (214, 246, 88), (248, 255, 178)]
MEIO, RAIO, OMBRO, TAMPA = 15, 13, 10.8, 6.8                 # a altura do centro da bola, e do centro até o meio de um lado: na fatia do olho, nas duas vizinhas e nas tampas
OITAVO = math.tan(math.pi / 8)
QUINA = RAIO * OITAVO                                        # metade de um lado da fatia do olho
IRIS = 5.2
BOLSA = (0, -1, 5.5, 4.5)                                    # o papo nas costas: o centro, e metade da largura e da altura
CABECAS = (((1, .05, -.2), (0, 1, .12), 6.8, True), ((-1, -.12, .1), (.1, 1, -.3), 6.6, False),     # as cabeças por baixo da pele: (para onde olha, o que é em cima, raio, se grita)
           ((.66, .34, .7), (-.35, 1, .1), 6.4, False), ((-.68, -.66, -.3), (-.5, .6, .4), 5.8, True))
TENTACULOS = ((0, -8.2, 3.2, False, (6.5, 6, 5.5)), (3.6, -8, 2.6, False, (5.5, 5.5, 4.5)), (-3.6, -8, 2.6, False, (6, 5, 5)),      # (x, altura, largura, se a fita fica em pé, os três pedaços)
              (8.2, -4.4, 2.6, True, (6, 5, 4.5)), (-8.2, -4.4, 2.6, True, (5.5, 5.5, 4)))
ORBES = ((-2.6, -3, 0), (2.6, -3, 0), (-2.6, 3.5, 0), (2.6, 3.5, 0))
LADOS = (("left", 1), ("right", -1))
ABERTA, ARREGALA = 18, 9                                     # quanto cada pálpebra fica girada para fora do meio do olho, parada, e quanto gira a mais para arregalar
CANTO = 2.6                                                  # quanto as chapas de lado de uma pálpebra são mais curtas, na ponta de fora


def _real(t, lado, cubo):
    """Onde cada ponto fica de verdade, contando o giro do cubo e com a altura medida do centro da bola: as caixas de uma fatia dividem o mesmo desenho."""
    x, y, z = onde(t, lado, cubo)
    if "rotation" in cubo:
        m = lugar(espelha(cubo["pivot"]), cubo["rotation"])
        x, y, z = (sum(m.r[i][j] * v for j, v in enumerate((-x, y, z))) + m.t[i] for i in range(3))
        x = -x
    return x, y - MEIO, z


def fatia(raio, de, alto, **faces):
    """Uma fatia da bola, de oito lados: quatro caixas giradas em volta do eixo de pé, só com as faces de fora. Cada uma é um fio mais baixa que a anterior, para os tampos não brigarem na tela."""
    return [c(pele, [-raio * OITAVO, MEIO + de + .05 * k, -raio], [2 * raio * OITAVO, alto - .1 * k, 2 * raio], [0, 45 * k, 0] if k else None, (0, MEIO, 0), east=nada, west=nada, **faces) for k in range(4)]


def _cabeca(t, p, olha, cima, raio, grita):
    """Um rosto empurrando a pele por dentro, visto de onde ele olha: a pele esticada é mais clara e fria que o couro, e as órbitas e a boca afundam."""
    n = np.array(olha) / np.linalg.norm(olha)
    a = np.cross(cima, n) / np.linalg.norm(np.cross(cima, n))
    fundo, u, v = (sum(k * e for k, e in zip(p, eixo)) for eixo in (n, a, np.cross(n, a)))
    u, v = u / raio, -v / raio
    r, lado = np.hypot(u, v * .88), abs(u)
    aqui = (fundo > 8) & (r < 1)
    t.tons(ROSTO, 1 + (v < -.3) - (v > .5) + (r < .8), aqui)
    t.tons(PELE, 1, aqui & (r > .9) & (v > -.1))             # a sombra embaixo de onde a pele estica
    orbita = np.hypot((lado - .4) / .27, (v + .12) / (.2 if grita else .08)) < 1
    t.tons(ROSTO, 3, aqui & (np.hypot((lado - .4) / .38, (v + .34) / .2) < 1) & ~orbita & (v < -.12))
    t.tons(ROSTO, 3, aqui & (lado < .1) & (v > -.16) & (v < .24))
    t.tons(PELE, 1, aqui & (lado < .2) & (v >= .24) & (v < .34))
    boca_ = np.hypot(u / .3, (v - .64) / .24) < 1 if grita else (lado < .38) & (abs(v - .56 - .22 * lado) < .07)
    t.tons(PELE, 0, aqui & (orbita | boca_))


def _olho(t, aqui, u, y):
    """O olho, nos três lados da frente da fatia do meio: os cantos de carne, o branco amarelado com as veias indo para a íris, e a íris vermelha, acesa. `u` dá a volta na bola."""
    longe, volta, oval = np.hypot(u, y), np.arctan2(y, u) / (2 * math.pi), np.hypot(u / 12.8, y / 6.4)
    t.tons(CARNE, 1 - (oval > 1.06), aqui & (oval < 1.12))
    branco = aqui & (oval < 1)
    t.tons(BRANCO, 3 + (campo(u, y, 0, 2.6, 3) > .62) - (campo(u, y, 0, 3.4) < .3) - (oval > .82) - (oval > .94), branco)
    for fios, cor, torto, perto in ((13, 1, .5, .2), (23, 2, .8, 1.2)):
        n = volta * fios + (campo(u, y, 0, 2.4, 3 * fios) - .5) * torto
        comeca = IRIS + perto + 2 * (np.sin(np.floor(n) * 12.99 + fios) * 43758.5 % 1)
        t.tons(SANGUE, cor, branco & (n % 1 < fios / 11 / np.maximum(longe, 1)) & (longe > comeca))
    raia = np.sin(volta * 2 * math.pi * 16 + campo(u, y, 0, 1.2) * 5) > .2
    t.tons(VERMELHO, 2 + raia + (longe < IRIS - 2), aqui & (longe < IRIS - .5), luz=True)
    t.cor(VERMELHO[0], aqui & (longe >= IRIS - .5) & (longe < IRIS))
    t.cor(GOELA[0], aqui & (longe < 2.2))


def pele(t, lado, cubo):
    """A bola, pintada pelo lugar: couro quase preto com poros e dobras curtas, mais claro em cima; as cabeças; as rachaduras queimadas do topo, de onde o fogo sai;
    nas costas a pele franzida em volta do papo; e na frente o olho."""
    x, y, z = _real(t, lado, cubo)
    a, b = campo(x, y, z, 3.6), campo(x, y, z, 1.2, 7)
    t.tons(PELE, 3 + (a > .45) + (a > .68) - (b < .24) + (lado == "up") - (lado == "down") + (y > 5.3) - (y < -5.3))
    t.tons(PELE, 1, (abs(campo(x, y, z, 2.6, 3) - .5) < .035) & (campo(x, y, z, 5, 17) > .5))
    t.cor(PELE[0], campo(x, y, z, .6, 23) > .84)
    for cabeca in CABECAS:
        _cabeca(t, (x, y, z), *cabeca)
    if lado == "up":
        t.cor(PELE[0], (abs(campo(x, 13, z, 2.4, 9) - .5) < .07) & (y > 9))
    elif lado != "down":
        bx, by, bw, bh = BOLSA
        longe, volta = np.maximum(abs(x - bx) / bw, abs(y - by) / bh), np.arctan2((y - by) / bh, (x - bx) / bw)
        t.tons(PELE, 4 - 3 * (np.sin(volta * 14 + campo(x, y, z, 2, 31) * 4) > .45), (z > 9) & (longe < 1.36))
        _olho(t, (z < -5.2) & (np.hypot(x, z) > RAIO - .1), np.where(abs(x) < QUINA, x, np.sign(x) * (QUINA + (abs(x) - QUINA + z + RAIO) / math.sqrt(2))), y)


def palpebra(dentro):
    """Uma pálpebra: o couro da bola, um tom mais claro, com dois vincos quebrados acompanhando a beira que fecha o olho. Nessa beira, um fio de carne e os pontos de linha,
    que se cruzam com os da outra, e por baixo dela a carne de dentro. A de `dentro`, a que pisca, é mais clara."""
    def pinta(t, lado, cubo):
        x, y, z = _real(t, lado, cubo)
        cima = cubo["origin"][1] + cubo["size"][1] / 2 > MEIO
        beira = (t.h - 1 - t.y) if cima else t.y
        a, b = campo(x, y, z, 3.6), campo(x, y, z, 1.2, 7)
        t.tons(PELE, 4 + dentro + (a > .45) + (a > .68) - (b < .24) + (lado == "up") - (lado == "down") - 2 * (lado == "south"))      # o avesso, que aparece por trás quando ele arregala, fica na sombra
        t.tons(PELE, 2, (abs(campo(x, y, z, 2.6, 3) - .5) < .035) & (campo(x, y, z, 5, 17) > .5))
        t.cor(PELE[0], campo(x, y, z, .6, 23) > .84)
        vinco = np.floor(abs(y) * 2 - campo(x, 0, z, 5, 3) * 1.6)        # a beira sobe e desce um ponto ao longo da pálpebra, e o vinco some em alguns trechos
        t.tons(PELE, 1, ((vinco == 2) | (vinco == 5)) & (campo(x, 0, z, 3, 29 + vinco) > .36))
        if lado == ("down" if cima else "up"):
            t.tons(CARNE, a > .5)
        elif lado == "north":
            t.cor(PELE[0], beira == 1)
            t.cor(CARNE[1 + dentro], beira == 0)
            t.cor(DENTE[0], (beira < 3) & (beira > 0) & (t.x % 5 == (1 if cima else 3)))
    return pinta


def boca(t, lado, cubo):
    """A pupila: seis dentes em anel em volta da goela. Fora do círculo é furo, para ela crescer por cima da íris."""
    u, v = t.x - (t.w - 1) / 2, t.y - (t.h - 1) / 2
    r, gomo = np.hypot(u, v) / (t.w / 2), (np.arctan2(v, u) / (2 * math.pi) * 6 + .25) % 1
    t.tons(GOELA, 2 - (r < .7), r < 1)
    t.cor(GOELA[0], (r < .4) | (r >= .88) & (r < 1))
    t.tons(DENTE, 1 + (v < 0) - (r < .52), (r > .34) & (r < .88) & (abs(gomo - .5) < .44 * (r - .28) / .6))


def labareda(semente):
    """Línguas de fogo recortadas: claras no pé e vermelhas na ponta, mais altas no meio da chapa. O desenho vem do lugar, e por isso é o mesmo nos dois lados."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        (ox, oy, oz), (w, h, d) = cubo["origin"], cubo["size"]
        s, largo = (x - ox, w) if w > d else (z - oz, d)
        n = s / 3.6 + semente
        qual, dentro = np.floor(n), abs(n % 1 - .5) * 2
        sorte = (np.sin(qual * 12.99 + semente * 7.1) * 43758.5) % 1
        alto = h * (.5 + .5 * sorte) * (.55 + .45 * np.sin(np.clip(s / largo, 0, 1) * math.pi)) * (1 - dentro ** 1.6 * .8)
        v = (y - oy) / np.maximum(alto, .1)
        t.tons(FOGO, np.clip(5.4 - v * 3.6 - dentro * 1.4 - .6 * t.grao(), 1, 5), v < 1, luz=True)
    return pinta


def brasa(t, lado, cubo):
    """As rachaduras acesas do topo: só elas, o resto é furo. São as mesmas que a bola tem queimadas por baixo."""
    x, _, z = onde(t, lado, cubo)
    racha = abs(campo(x, 13, z, 2.4, 9) - .5)
    t.tons(FOGO, 2 + (racha < .025), (racha < .05) & (np.hypot(x, z) < 5.7), luz=True)


def papo(estado):
    """Pele fina, dois tons mais clara que o couro. Vazio, é murcho e em dobras; cheio, a luz do XP atravessa ela."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        dobra, bolha, veia = campo(x, y / 3.5, z, 1.3, 5), campo(x, y, z, 2, 21), abs(campo(x, y, z, 3.2, 14) - .5) < .035      # as dobras correm de cima para baixo, de pele que pende
        quina = (np.minimum(t.x, t.w - 1 - t.x) + np.minimum(t.y, t.h - 1 - t.y) < 3) & (lado == "south")      # as quinas escuras arredondam a bolsa
        if estado == "cheio":
            fundo = t.beira()                                # a luz é mais forte no meio de cada lado, onde a pele está mais esticada
            t.tons(XP, 0 + (fundo > 0) + (fundo > 2) + (bolha > .45) + (bolha > .66) - (dobra < .22), luz=True)
            t.cor(XP[0], veia & (fundo > 0), luz=True)
            t.tons(PAPO, 1 + (dobra > .06), (dobra < .12) | quina)
        else:
            t.tons(PAPO, 2 + (dobra > .42) + (dobra > .66) - (dobra < .28) + (lado == "up") - (lado == "down"))
            t.cor(PAPO[0], veia | quina)
    return pinta


def tentaculo(estado):
    """Uma fita de carne mole, em anéis. Cheio, o XP desce por ela e os anéis acendem."""
    def pinta(t, lado, cubo):
        _, y, _ = onde(t, lado, cubo)
        anel = np.floor(y / 1.5) % 3 == 0
        t.tons(PAPO, 1 + (t.ruido(2) > .5) + 2 * anel - (lado in ("south", "west")))
        if estado == "cheio":
            t.tons(XP, 2 + (t.ruido(2) > .5), anel, luz=True)
    return pinta


def _palpebra(s):
    """A pálpebra de cima (`s` = 1) ou a de baixo, escrita fechada e girada para abrir: três chapas, uma em cada lado do olho, e dentro delas as três da que pisca.
    A frente do olho é chata: a que pisca fica a 13,78 do centro, que é o que uma chapa precisa para girar os 18 graus por fora dela sem afundar, e a de fora é grossa
    o bastante para a de dentro não furar a frente dela no meio do caminho."""
    nome, m = "upper" if s > 0 else "lower", MEIO
    def chapas(pinta, fora, grosso, alto, sobe, **faces):
        meia = fora * OITAVO                                 # as dos lados são mais curtas na ponta de fora, para não passarem do lado da bola, e um fio mais para o meio do olho, para as beiras não brigarem na quina
        return [c(pinta, [-meia + CANTO * (giro > 0), m + (sobe if s > 0 else -sobe - alto) - .05 * s * (giro != 0), -fora], [2 * meia - CANTO * (giro != 0), alto, grosso], [0, giro, 0] if giro else None, (0, m, 0),
                  **faces, **{ponta: nada for ponta in (("west",) if giro > 0 else ("east",) if giro else ("east", "west"))}) for giro in (0, 45, -45)]      # a ponta que fica dentro da chapa vizinha não é pintada
    return [osso(f"lid_{nome}", "globe", (0, m, 0), chapas(palpebra(0), RAIO + 1.8, 1.7, 5.6, 0), (-ABERTA * s, 0, 0)),
            osso(f"lid_{nome}_inner", f"lid_{nome}", (0, m, 0), [detalhe(k) for k in chapas(palpebra(1), RAIO + .96, .18, 4.7, .1, south=nada, up=nada, down=nada)])]


def _tentaculo(i, mole, x, y, largo, em_pe, pedacos):
    """Um tentáculo: três fitas penduradas uma na outra, cada uma mais estreita, saindo das costas em volta do papo. A primeira entra um pouco na bola."""
    sai, y, z, pai = [], MEIO + y, 10.2 if em_pe else 10.9, "globe"
    for nome, longo, fino, gira in zip(("", "_mid", "_tip"), pedacos, (1, .8, .6), ((80, -x * 1.4, 0), (-12, 0, 0), (-28, 0, 0))):
        w, d = (.3 + .5 * fino, largo * fino) if em_pe else (largo * fino, .8)     # em pé, cada pedaço é mais fino: as faces de lado não ficam no mesmo plano
        sai.append(osso(f"tendril_{i}{nome}", pai, (x, y, z), [c(mole, [x - w / 2, y - longo, z - d / 2], [w, longo + 2.5 * (not nome), d], up=nada)], gira))
        y, pai = y - longo + .2, f"tendril_{i}{nome}"
    return sai


def corpo(estado="faminto"):
    pele_fina, mole, fogo, m = papo(estado), tentaculo(estado), [labareda(k) for k in (.3, 2.7, 5.2, 7.9, 10.4, 13.6)], MEIO
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, m, 0)),
        osso("globe", "body", (0, m, 0), [
            *fatia(RAIO, -5.2, 10.4), *fatia(OMBRO, 4.7, 5.3, down=nada), *fatia(OMBRO, -10, 5.3, up=nada), *fatia(TAMPA, 9.5, 3.5, down=nada), *fatia(TAMPA, -13, 3.5, up=nada)]),
        *_palpebra(1), *_palpebra(-1),
        osso("mouth", "globe", (0, m, -13.05), [c(boca, [-3.6, m - 3.6, -13.1], [7.2, 7.2, .08], south=nada)]),
        osso("crop", "globe", (0, m + BOLSA[1], 12.5), [c(pele_fina, [-5.5, m - 5.5, 12.6], [11, 9, 3]), c(pele_fina, [-4, m - 4.75, 15.6], [8, 6.5, 2.4]), detalhe(c(pele_fina, [-2.5, m - 4, 18], [5, 4, 1.6]))]),
        osso("crown", "globe", (0, m + 13, 0), [c(brasa, [-6, m + 13.02, -6], [12, .1, 12], down=nada)]),
        osso("flame_front", "crown", (0, m + 10, -7.6), [c(fogo[0], [-7.5, m + 9.8, -7.75], [15, 12, .3])], (-10, 0, 0)),
        osso("flame_back", "crown", (0, m + 10, 7.6), [c(fogo[1], [-7.5, m + 9.8, 7.45], [15, 12, .3])], (10, 0, 0)),
        *[osso(f"flame_{n}", "crown", (7.6 * s, m + 10, 0), [par(s, fogo[2 + (s < 0)], [7.45, m + 9.8, -7.5], [.3, 12, 15])], (0, 0, -10 * s)) for n, s in LADOS],
        osso("flame_core", "crown", (0, m + 13, 0), [c(fogo[4], [-5.5, m + 12.8, -.15], [11, 16, .3]), c(fogo[5], [-.15, m + 12.8, -5.5], [.3, 16, 11])]),
        *[b for i, (x, y, largo, em_pe, pedacos) in enumerate(TENTACULOS, 1) for b in _tentaculo(i, mole, x, y, largo, em_pe, pedacos)],
        *[osso(f"orb_{i}", "globe", (x, m + y, z), [c(aceso(XP, 2), [x - 1.2, m + y - 1.2, z - 1.2], [2.4, 2.4, 2.4])]) for i, (x, y, z) in enumerate(ORBES, 1)]]


SUGAR, ENGOLIR, FECHAR, MORTE = 4.0, 2.4, 3.8, 2.8
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
MURCHO, INCHA, ALTO = (.9, .9, .6), (1.35, 1.3, 1.6), 1.3    # o papo vazio, o papo cheio, e a altura do fogo de quem está cheio
PENDE, CAI = (-28, 0, 0), (0, -1.5, -1.6)                    # o papo vazio pende das costas: o giro, e quanto ele desce e entra na bola para a beira de cima não descolar
PISCA = "math.clamp(1 - math.abs(math.mod(q.anim_time, 4.6) - 4.4) / 0.16, 0, 1)"
VOO = 1.05                                                   # quanto um orbe leva para chegar na boca
CHEGAM = [.56 + .28 * k + VOO for k in range(8)]
TODOS = range(1, len(TENTACULOS) + 1)
DE_BAIXO, DE_LADO = ([i for i in TODOS if TENTACULOS[i - 1][3] == em_pe] for em_pe in (False, True))
MOLES = ((-64, 60, 40), (-60, 66, 14), (-76, 62, 52), (-66, 50, 50), (-80, 4, 100))       # como cada tentáculo fica na morte: escorre pelas costas e deita no chão, cada um numa curva
CIMA_E_BAIXO = (("upper", 1), ("lower", -1))
FOGOS = (("front", 0), ("core", 190), ("back", 130), ("left", 250), ("right", 70))           # cada chapa de fogo treme no seu tempo


def _flutua(cheio):
    """O parado dos dois estados: boia no ar, o fogo treme, os tentáculos ondulam, a pupila acompanha você, e de vez em quando ele pisca com a pálpebra de dentro."""
    def treme(f, quanto=1): return f"1 + math.sin(q.anim_time * 700 + {f}) * {.1 * quanto} + math.sin(q.anim_time * 1130 + {f * 2}) * {.06 * quanto}"
    cheio_de = INCHA if cheio else MURCHO
    return {
        "body": {"position": [0, onda(1.3, 85), 0], "rotation": [onda(2, 60, 40), 0, onda(2.5, 48)]}, "globe": {"rotation": OLHAR},
        **{f"lid_{o}_inner": {"rotation": [f"{PISCA} * {s * (ABERTA + .5)}", 0, 0]} for o, s in CIMA_E_BAIXO},
        "mouth": {"scale": [onda(.05, 140, 0, 1), onda(.05, 140, 0, 1), 1], "position": ["math.clamp(q.target_y_rotation, -55, 55) * -0.022", "q.target_x_rotation * -0.022", 0]},
        "crop": {"scale": [onda(.03, 100, 0, cheio_de[0]), onda(.03, 100, 180, cheio_de[1]), onda(.04, 100, 0, cheio_de[2])], **({} if cheio else {"rotation": PENDE, "position": CAI})},
        **{f"flame_{n}": {"scale": [1, f"({treme(f, 1.3 if n == 'core' else 1)}) * {ALTO if cheio else 1}", 1], "rotation": [onda(4, 250, f) if n not in ("left", "right") else 0, 0, onda(4, 250, f) if n not in ("front", "back") else 0]}
           for n, f in FOGOS},
        **{f"tendril_{i}{o}": {"rotation": [onda(a, 120, 80 * i - atraso), onda(a * .5, 80, 80 * i - atraso), 0]} for i in TODOS for o, a, atraso in (("", 6, 0), ("_mid", 10, 60), ("_tip", 14, 120))}}


def _palpebras(*passos):
    """As duas pálpebras juntas: 1 é fechada, 0 é como ela fica parada, -1 é arregalada. Em linha reta, para uma não passar do meio do olho e entrar na outra."""
    return {f"lid_{o}": {"rotation": retas(*((t, (s * k * (ABERTA if k > 0 else ARREGALA), 0, 0)) for t, k in passos))} for o, s in CIMA_E_BAIXO}


def _sem_piscar(dura, volta=True):
    """Enquanto o olho está arregalado, a pálpebra de piscar fica encolhida no miolo."""
    return {f"lid_{o}_inner": {"scale": retas((0, UM), (.05, SOME), (dura - .05, SOME), (dura, UM if volta else SOME))} for o, _ in CIMA_E_BAIXO}


def _tentaculos(*pedacos, quais=TODOS, estica=None, abre=0):
    """Os tentáculos `quais` com o mesmo gesto, cada um um pouco atrasado: (tempo, giro para trás) do pedaço de cima, do meio e da ponta. `estica` alonga o do meio, e a ponta vai junto.
    `abre`: quanto o de cima abre para o lado dele conforme vem para a frente, para passar por fora da bola."""
    def gira(passos, i, fora): return chaves(*((t if t in (passos[0][0], passos[-1][0]) else t + .03 * i, (g, 0, fora * min(1, max(0, -g) / 60))) for t, g in passos))
    return {f"tendril_{i}{o}": {"rotation": gira(passos, i, -math.copysign(abre, TENTACULOS[i - 1][0]) * (not o)), **({"scale": chaves(*estica)} if estica and o == "_mid" else {})}
            for i in quais for o, passos in zip(("", "_mid", "_tip"), pedacos)}


def _espiral(i):
    """Um orbe de XP: pula do miolo para três blocos na frente do olho e vem numa espiral larga, de volta e meia, para dentro da boca. Cada um faz a viagem duas vezes."""
    x, y, z = ORBES[i]
    anda, tam = [(0, O)], [(0, UM)]
    for t0 in (.55 + .28 * i, .55 + .28 * (i + 4)):
        volta = [(u, 17 * (1 - u) ** .8, math.radians(90 * i + 540 * u)) for u in (k / 12 for k in range(13))]
        anda += [(t0, O), *((t0 + .01 + VOO * u, (round(r * math.cos(g) - x, 2), round(r * math.sin(g) - y, 2), round(-13.3 - 48 * (1 - u ** 1.5) - z, 2))) for u, r, g in volta), (t0 + VOO + .03, O)]
        tam += [(t0, UM), (t0 + .01, (1.6, 1.6, 1.6)), (t0 + .01 + VOO * .75, (1.4, 1.4, 1.4)), (t0 + .01 + VOO, (.5, .5, .5)), (t0 + VOO + .03, UM)]
    return {"position": retas(*anda, (SUGAR, O)), "scale": retas(*tam, (SUGAR, UM))}


def _estouro(i):
    """Um orbe de XP espirrando do papo que estourou: sai para trás, cai e some."""
    x, y, z = ORBES[i]
    de, ate = (-x, BOLSA[1] - y, 15 - z), ((-13, 12, -7, 8)[i] - x, (4, -3, 11, 8)[i] - y, (30, 28, 34, 32)[i] - z)
    voo = [(.45 + .8 * u, tuple(round(a + (b - a) * u + (10 * u * (1 - u) - 12 * u * u) * (k == 1), 2) for k, (a, b) in enumerate(zip(de, ate)))) for u in (0, .2, .4, .6, .8, 1)]
    return {"position": retas((0, O), (.44, O), *voo, (1.27, O), (MORTE, O)), "scale": retas((0, UM), (.44, UM), (.45, (1.5, 1.5, 1.5)), (.9, (1.3, 1.3, 1.3)), (1.25, (.3, .3, .3)), (1.27, SOME), (MORTE, SOME))}


def movimentos():
    def leva(fundo, fogo): return {"body": {"rotation": [fundo, 0, 0]}, "crown": {"rotation": [fogo, 0, 0]}, **{f"tendril_{i}": {"rotation": [-fundo + 4, 0, 0]} for i in TODOS}, **{f"tendril_{i}{o}": {"rotation": [f"{reto} + {passo(7, 70 * i - atraso, 30)}", 0, 0]} for i in TODOS for o, reto, atraso in (("_mid", 10, 0), ("_tip", 20, 70))}}
    andar = leva(14, -14)                                    # inclina para onde vai, com o fogo para trás e os tentáculos esticados na esteira
    andar_cheio = leva(8, -10)                               # pesado: inclina menos, e o papo balança
    andar_cheio["body"] |= {"position": [0, f"math.abs({passo(1, 0, 22)}) - 1.4", 0]}
    andar_cheio["crop"] = {"rotation": [passo(5, 0, 22), 0, passo(6, 60, 22)]}

    aberta = (1.3, 1.3, 1)
    def vai(a, b, c, d, antes=8):                            # um pedaço de tentáculo: toma impulso para trás, vem para a frente e fica, ondulando. As chaves de passagem seguram a curva, que senão passaria do ponto e entraria na bola
        return (0, 0), (.3, antes), (.55, a * .64), (.75, a), (1.6, b), (2.5, c), (3.5, d), (3.7, d * .6), (SUGAR, 0)
    def estica(k): return (0, UM), (.3, UM), (.6, (1, 1 + (k - 1) * .7, 1)), (.75, (1, k, 1)), (3.5, (1, k, 1)), (3.7, (1, 1 + (k - 1) * .55, 1)), (SUGAR, UM)
    mordidas = [p for t in CHEGAM for p in ((t - .02, aberta), (t + .04, UM), (t + .2, aberta))]
    sugar = {                                                # arregala, a pupila vira boca, os tentáculos vêm por baixo para a frente, e os orbes entram girando, uma mordida por orbe
        "globe": {"rotation": chaves((0, O), (.3, (-12, 0, 0)), (.7, (7, 0, 0)), (3.6, (5, 0, 0)), (SUGAR, O)), "position": chaves((0, O), (.3, (0, 0, 2)), (.7, (0, 0, -2.5)), (3.6, (0, 0, -2)), (SUGAR, O))},
        **_palpebras((0, 0), (.3, .35), (.65, -1), (3.6, -1), (3.8, .4), (SUGAR, 0)), **_sem_piscar(SUGAR),
        "mouth": {"scale": retas((0, UM), (.3, (.75, .75, 1)), (.65, aberta), *mordidas, (SUGAR, UM))},
        "crop": {"scale": chaves((0, UM), (1.5, UM), *[p for t in CHEGAM for p in ((t + .12, (1.14, 1.14, 1.5)), (t + .25, (1.03, 1.03, 1.1)))], (SUGAR, UM))},
        "crown": {"scale": chaves((0, UM), (.65, (1, 1.15, 1)), (3.6, (1, 1.2, 1)), (SUGAR, UM))},
        **_tentaculos(vai(-76, -74, -77, -75), vai(-57, -55, -58, -56, 10), vai(-13, -10, -16, -11, 14), quais=DE_BAIXO, estica=estica(2.3)),
        **_tentaculos(vai(-70, -68, -72, -69), vai(-72, -69, -74, -71, 10), vai(-14, -8, -18, -12, 14), quais=DE_LADO, estica=estica(2.6), abre=26),
        **{f"orb_{i + 1}": _espiral(i) for i in range(4)}}

    murcho, baixo = tuple(a / b for a, b in zip(MURCHO, INCHA)), (1, 1 / ALTO, 1)
    engolir = {                                              # começa com o papo murcho e o fogo baixo: aperta o olho e o papo, o gole desce, o papo estufa aceso e o fogo salta
        "globe": {"scale": chaves((0, UM), (.25, (1.07, .9, 1.07)), (.55, (.94, 1.1, .94)), (.9, (1.03, .97, 1.03)), (1.3, UM), (ENGOLIR, UM)), "rotation": chaves((0, O), (.25, (14, 0, 0)), (.6, (-12, 0, 0)), (1.1, (3, 0, 0)), (1.6, O), (ENGOLIR, O))},
        "body": {"position": chaves((0, O), (.25, (0, -1.5, 0)), (.6, (0, 2, 0)), (1.2, O), (ENGOLIR, O))},
        **_palpebras((0, 0), (.25, 1), (.45, 1), (.8, -.5), (1.4, 0), (1.7, .45), (2.1, .45), (ENGOLIR, 0)),
        "mouth": {"scale": chaves((0, UM), (.2, (.6, .6, 1)), (.8, (1.1, 1.1, 1)), (1.4, UM), (ENGOLIR, UM))},
        "crop": {"scale": retas((0, murcho), (.22, (.6, .6, .2)), (.4, (.6, .6, .2)), (.8, (1.14, 1.14, 1.2)), (1.1, (.95, .95, .92)), (1.4, (1.03, 1.03, 1.05)), (1.8, UM), (ENGOLIR, UM)),
                 "rotation": retas((0, PENDE), (.4, PENDE), (.8, O), (ENGOLIR, O)), "position": retas((0, CAI), (.4, CAI), (.8, O), (ENGOLIR, O))},
        **{f"flame_{n}": {"scale": chaves((0, baixo), (.5, baixo), (.85, (1.05, 1.3, 1.05)), (1.25, (1, .92, 1)), (1.7, UM), (ENGOLIR, UM))} for n, _ in FOGOS},
        **_tentaculos(((0, 0), (.3, -14), (.7, 10), (1.3, -4), (ENGOLIR, 0)), ((0, 0), (.3, -18), (.75, 14), (1.4, -5), (ENGOLIR, 0)), ((0, 0), (.3, -26), (.8, 22), (1.45, -8), (ENGOLIR, 0)))}

    treme = [(.5 + .12 * k, (0, 0, 2.2 if k % 2 else -2.2)) for k in range(9)]
    def recolhe(a): return (0, 0), (.25, a * .7), (.4, a), (.6, a), (2.9, a), (3.1, a), (3.3, a * .6), (3.5, 8), (FECHAR, 0)        # um pedaço de tentáculo dobrado para baixo da bola, sem a curva passar do ponto
    fechar = {                                               # baixa a pálpebra e vira uma bola de couro, com os tentáculos enrolados por baixo; espia para um lado e para o outro, e só então abre
        **_palpebras((0, 0), (.3, 1), (1.7, 1), (2, .7), (2.7, .7), (2.85, 1), (3.1, 1), (3.45, -.8), (FECHAR, 0)),
        "body": {"position": chaves((0, O), (.3, (0, -2.5, 0)), (3.1, (0, -2.5, 0)), (3.45, (0, 1, 0)), (FECHAR, O)), "rotation": chaves((0, O), (.3, (-8, 0, 0)), *treme, (1.7, (-8, 0, 0)), (3.1, (-8, 0, 0)), (3.45, (4, 0, 0)), (FECHAR, O))},
        "globe": {"scale": chaves((0, UM), (.3, (.93, .93, .93)), (3.1, (.93, .93, .93)), (3.45, (1.04, 1.04, 1.04)), (FECHAR, UM))},
        "mouth": {"scale": chaves((0, UM), (.3, (.7, .7, 1)), (3.1, (.7, .7, 1)), (3.5, UM), (FECHAR, UM)), "position": chaves((0, O), (2, O), (2.2, (-2.4, 0, 0)), (2.45, (2.4, 0, 0)), (2.7, O), (FECHAR, O))},
        "crown": {"scale": chaves((0, UM), (.35, (.4, .35, .4)), (1.7, (.4, .3, .4)), (2.3, (.4, .42, .4)), (3.1, (.4, .35, .4)), (3.45, (1.1, 1.25, 1.1)), (FECHAR, UM))},
        "crop": {"scale": chaves((0, UM), (.35, (.85, .85, .7)), (3.1, (.85, .85, .7)), (3.5, UM), (FECHAR, UM))},
        **_tentaculos(recolhe(-76), recolhe(-56), recolhe(22), quais=DE_BAIXO), **_tentaculos(recolhe(-72), recolhe(-62), recolhe(4), quais=DE_LADO, abre=28)}

    ergue, sobe = (tuple(-v for v in k) for k in (PENDE, CAI))
    morte = {                                                # arregala, o papo estoura e espirra o XP, o fogo apaga, a pálpebra cai, e ele murcha no chão com o papo em trapo
        **_palpebras((0, 0), (.25, -1), (1, -1), (1.3, 0), (1.9, .8), (2.3, 1), (MORTE, 1)), **_sem_piscar(MORTE, False),
        "body": {"position": retas((0, O), (.3, (0, 2, 0)), (1.3, (0, -1, 0)), (1.75, (0, -7.4, 0)), (1.9, (0, -6.2, 0)), (2.05, (0, -7.4, 0)), (MORTE, (0, -7.4, 0)))},
        "globe": {"scale": chaves((0, UM), (.3, (1.05, 1.05, 1.05)), (.5, (.96, .96, .96)), (1.2, (.92, .9, .92)), (2, (.68, .6, .68)), (MORTE, (.66, .58, .66))), "rotation": chaves((0, O), (.3, (-14, 0, 0)), (1.2, (6, 0, 4)), (2, (10, 0, 16)), (MORTE, (12, 0, 18)))},
        "mouth": {"scale": chaves((0, UM), (.25, (1.2, 1.2, 1)), (1, (1.15, 1.15, 1)), (1.8, (.7, .7, 1)), (MORTE, (.7, .7, 1)))},
        "crop": {"scale": retas((0, UM), (.3, (1.3, 1.3, 2.4)), (.42, (1.45, 1.45, 3.2)), (.5, (1.1, .9, 1.2)), (1.2, (1.1, .75, .5)), (MORTE, (1.1, .75, .5))),
                 "position": retas((0, O), (.3, sobe), (.42, sobe), (.5, O), (1.2, (0, -1, .6)), (MORTE, (0, -1, .6))), "rotation": retas((0, O), (.3, ergue), (.42, ergue), (.5, O), (1.2, (-10, 0, 9)), (MORTE, (-10, 0, 9)))},
        "crown": {"scale": retas((0, UM), (.4, UM), (.6, (1.1, 1.3, 1.1)), (.75, (.74, 1.05, .74)), (.9, (.7, .5, .7)), (1.1, (.7, .75, .7)), (1.45, (.35, .28, .35)), (1.55, SOME), (MORTE, SOME)), "position": retas((0, O), (1.45, O), (1.55, (0, -8, 0)), (MORTE, (0, -8, 0)))},
        **{o: canais for i, (cai, dobra, deita) in zip(TODOS, MOLES) for o, canais in _tentaculos(((0, 0), (.3, 14), (1.2, -20), (2, cai * .9), (MORTE, cai)), ((0, 0), (.3, 12), (1.2, -12), (2, dobra * .9), (MORTE, dobra)),
                                                                                                    ((0, 0), (.3, 16), (1.2, -10), (2, deita * .9), (MORTE, deita)), quais=(i,)).items()},
        **{f"orb_{i + 1}": _estouro(i) for i in range(4)}}
    return {"parado": sempre(_flutua(False)), "andar": sempre(andar), "parado_cheio": sempre(_flutua(True)), "andar_cheio": sempre(andar_cheio),
            "sugar": gesto(SUGAR, sugar), "engolir": gesto(ENGOLIR, engolir), "fechar": gesto(FECHAR, fechar), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="olho_guloso", titulo={"pt_BR": "Olho Guloso", "en_US": "Greedy Eye"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("faminto", "cheio"), repouso={"cheio": "parado_cheio"}, passeio={"cheio": "andar_cheio"},
    faz="Uma bola de couro em chamas com um olho só, que voa atrás de você. A pupila é uma boca: ele chupa o seu XP, e o papo das costas estufa e acende de verde quando enche.",
    no_estado={"engolir": "cheio"}, acoes={"sugar": (SUGAR, "minecraft:experience_bottle"), "engolir": (ENGOLIR, "minecraft:glowstone_dust"), "fechar": (FECHAR, "minecraft:leather"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"sugar": .39, "engolir": .38, "fechar": .62, "morte": .55}, ovo=("#2E1C2A", "#F79C28"), caixa=(1.6, 1.75), limites=(9, 6, 1.3), vida=40, voa=True)
