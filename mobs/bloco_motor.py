"""Bloco Motor: o bloco que solta um pulso de redstone por segundo. Com um pistão e barras de ferro, vira a britadeira.

É um bloco de verdade: as oito quinas de latão fecham 16 x 16 x 16, e as chapas de ferro ficam meio ponto para dentro delas. Cada lado tem o seu serviço: na frente a
vigia com o miolo de redstone, à esquerda o volante, à direita a alavanca, atrás a grelha e a tomada por onde o pulso sai, em cima as válvulas e o escape.
O que só aparece numa ação (o clarão, a fuligem, os riscos de pó no chão) mora dentro da carcaça, do tamanho certo, e sai de lá. O miolo também: a brasa
da vigia e a da tomada de trás crescem juntas, cada uma em volta do meio do seu buraco, até sair da chapa. No estado `ligado` o repouso gira o volante e dá a batida; as ações somam em
cima disso, e por isso mexem no volante pela velocidade (`_volante`) e nas válvulas pelo osso de cima (`_folga`)."""
import math

import numpy as np

from .base import Mob, anel, chaves, cubo as c, detalhe, gesto, osso, retas, sempre, silhueta
from .tinta import campo, nada, onde

FERRO_MOTOR = [(34, 36, 42), (52, 55, 63), (74, 78, 88), (100, 105, 116), (132, 138, 148)]
LATAO = [(112, 78, 28), (158, 116, 40), (204, 160, 60), (236, 204, 104), (250, 232, 160)]
REDSTONE = [(70, 6, 6), (120, 10, 8), (176, 18, 12), (228, 40, 24), (255, 96, 64)]
NEGRO = (16, 13, 17)
MEIO = 8                                                     # a altura do meio do bloco: a vigia, o volante e o miolo giram em volta dela
TOMADA = 4.5                                                 # e a da tomada de trás
LETRAS = {"O": (".##.", *["#..#"] * 4, ".##."), "I": (".##.",) * 6}


# ---------- a pintura ----------

def _rebite(t, x, y):
    """Um rebite de 2x2 no ferro, com a luz em cima e a sombra embaixo."""
    for a, b, tom in ((0, 0, 4), (1, 0, 3), (0, 1, 3), (1, 1, 1)):
        t.cor(FERRO_MOTOR[tom], t.caixa(x + a, y + b, 1, 1))
    t.cor(FERRO_MOTOR[0], t.caixa(x, y + 2, 2, 1))


def chapa(desenho=None):
    """Uma chapa da carcaça: ferro escuro manchado, o contorno, três rebites em cada beira, e por cima o `desenho(t, x, y, z)` do lado."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a = campo(x, y, z, 3.2)
        t.tons(FERRO_MOTOR, 1 + (a > .38) + (a > .7) + (lado == "up") - (lado == "down"))
        t.cor(FERRO_MOTOR[3 + (lado == "up")], (t.beira() == 1) & (t.y == 1))
        t.cor(FERRO_MOTOR[0], (t.beira() == 0) | (t.beira() == 1) & (t.y == t.h - 2))
        for k in (-6, 0, 6):
            for px, py in ((t.w // 2 - 1 + k, 2), (t.w // 2 - 1 + k, t.h - 5), (2, t.h // 2 - 1 + k), (t.w - 4, t.h // 2 - 1 + k)):
                _rebite(t, px, py)
        if desenho:
            desenho(t, x, y, z)
    return pinta


def frente(estado):
    """A vigia: o aro pintado (de longe o aro de verdade some), o vidro escuro com um reflexo, e atrás dele o miolo de redstone."""
    def desenho(t, x, y, z):
        r, p, q = np.hypot(x, y - MEIO), abs(x), abs(y - MEIO)
        t.tons(LATAO, 2 + (y > MEIO + 1) - (y < MEIO - 2), r < 5.2)
        t.cor(LATAO[0], (r >= 4.7) & (r < 5.2))
        t.cor(NEGRO, r < 3.5)
        miolo = (np.maximum(p, q) < 2) & (p + q < 3.5)
        t.tons(REDSTONE, int(estado == "ligado") + (np.maximum(p, q) < 1) + (x - y + MEIO < -1), miolo)
        t.cor(FERRO_MOTOR[4], (abs(x - y + MEIO + 3.5) < .3) & (r < 3) & (y > MEIO + .9))
        t.cor(FERRO_MOTOR[2], (abs(x - y + MEIO + 2.5) < .3) & (r < 3) & (y > MEIO + 1.8))
    return chapa(desenho)


def costas(estado):
    """A grelha, com o calor aparecendo nas frestas quando ligado, e os dois parafusos da tomada."""
    def desenho(t, x, y, z):
        grelha = (abs(x) < 5.5) & (y > 7.5) & (y < 13.5)
        fresta = (t.y - 4) % 3
        t.tons(FERRO_MOTOR, np.array([0, 3, 2])[fresta], grelha)
        if estado == "ligado":
            t.tons(REDSTONE, t.grao() > .45, grelha & (fresta == 0) & (abs(x) < 5))
        else:
            t.cor(NEGRO, grelha & (fresta == 0) & (abs(x) < 5))
        t.cor(FERRO_MOTOR[0], (abs(x) < 6) & (y > 7) & (y < 14) & ~grelha)
        for s in (-1, 1):
            t.tons(LATAO, 3 - (t.y % 2), (abs(x - 4.5 * s) < .5) & (abs(y - 4.5) < .5))
    return chapa(desenho)


def direita(estado):
    """A plaquinha de latão atrás da alavanca, lisa para as marcas aparecerem: o O do lado de trás, o I do lado da frente, e a lampadinha que acende quando ligado."""
    def desenho(t, x, y, z):
        t.cor(LATAO[0], (abs(z) < 5) & (y > 3.5) & (y < 12.5))
        t.tons(LATAO, 2 + (y > 11.5), (abs(z) < 4.5) & (y > 4) & (y < 12))
        for letra, lugar in (("O", 2.25), ("I", -3.75)):     # na sobra de fora da alavanca, que não cobre nenhuma das duas
            for i, linha in enumerate(LETRAS[letra]):
                for j, ponto in enumerate(linha):
                    if ponto == "#":
                        t.cor(LATAO[0], (abs(z - lugar - .5 * j) < .25) & (abs(y - 7.75 + .5 * i) < .25))
        lampada = (abs(z) < .5) & (abs(y - 10.5) < .5)
        t.cor(LATAO[0], (abs(z) < 1) & (abs(y - 10.5) < 1))
        if estado == "ligado":
            t.tons(REDSTONE, 3 + (y > 10.5), lampada, luz=True)
        else:
            t.cor(REDSTONE[0], lampada)
    return chapa(desenho)


def _mancal(t, x, y, z):
    """Onde o eixo do volante entra na chapa."""
    r = np.hypot(z, y - MEIO)
    t.cor(FERRO_MOTOR[0], r < 2.6)
    t.tons(LATAO, 1 + (y > MEIO), r < 2.1)


def _tampa(t, x, y, z):
    """Em cima: a emenda das duas chapas, o assento de cada válvula e a flange do escape."""
    t.cor(FERRO_MOTOR[0], abs(z - .75) < .26)
    t.cor(FERRO_MOTOR[4], abs(z - .25) < .26)
    for s in (-1, 1):
        r = np.hypot(x - 3.2 * s, z + 2.5)
        t.cor(FERRO_MOTOR[0], r < 2.7)
        t.tons(LATAO, 2 + (z > -2.5), r < 2.2)
        t.cor(NEGRO, r < 1.2)
    flange = np.maximum(abs(x), abs(z - 4))
    t.cor(FERRO_MOTOR[0], flange < 2.9)
    t.tons(LATAO, 1 + (z > 4), flange < 2.4)


def latao(tom=0, contorno=True):
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a = campo(x, y, z, 1.6, 4)
        t.tons(LATAO, 2 + tom + (a > .6) - (a < .28) + (lado == "up") - (lado == "down"))
        if contorno and min(t.w, t.h) >= 4:
            t.cor(LATAO[0], t.beira() == 0)
    return pinta


def quina(t, lado, cubo):
    """A cantoneira de latão: a luz em cima, a sombra embaixo, e a cabeça do parafuso no meio."""
    mais = (lado == "up") - (lado == "down")
    t.tons(LATAO, 2 + mais + (t.y == 1) - (t.y == t.h - 2))
    t.cor(LATAO[0], t.beira() == 0)
    m = t.w // 2
    t.tons(LATAO, 3 + mais + (t.x + t.y < 2 * m) - 3 * (t.x + t.y > 2 * m), (abs(t.x - m) < 2) & (abs(t.y - m) < 2))


def aro(t, lado, cubo):
    """Um gomo do aro da vigia. Os de cima pegam mais luz que os de baixo, e cada um leva o seu parafuso."""
    alto = round(math.cos(math.radians(cubo.get("rotation", (0, 0, 0))[2])) * 1.4)
    if lado == "north":
        t.tons(LATAO, 2 + alto + (t.y == 1) - (t.y == t.h - 2) * (alto < 1))
        t.cor(LATAO[0], (t.y == 0) | (t.y == t.h - 1))
        t.cor(LATAO[4], t.caixa(t.w // 2, 1, 1, 1))
        t.cor(LATAO[0], t.caixa(t.w // 2, 2, 1, 1))
    else:
        t.tons(LATAO, 1 + alto * (lado == "up") + (lado == "up") - (lado == "down") * (alto > -1))
        t.cor(LATAO[0], (t.y == 0) | (t.y == t.h - 1))


def raios(t, lado, cubo):
    """O volante, de frente: o aro largo e escuro com um fio de luz por fora, quatro raios finos e o cubo. O vão é de um tom só, para parecer fundo e não chapa.
    As caixas do disco estão giradas, e a conta desfaz o giro para o desenho de uma continuar na outra."""
    _, y, z = onde(t, lado, cubo)
    g = math.radians(cubo.get("rotation", (0, 0, 0))[0])
    y, z = (y - MEIO) * math.cos(g) + z * math.sin(g), z * math.cos(g) - (y - MEIO) * math.sin(g)
    r, fora = np.hypot(y, z), np.maximum(np.maximum(abs(y), abs(z)), (abs(y) + abs(z)) * math.sqrt(.5))    # `fora`: a distância até o meio, em oito lados
    t.cor(FERRO_MOTOR[0], fora > 0)
    t.tons(LATAO, 2 + (y > z), np.minimum(abs(y), abs(z)) < .5)
    t.tons(LATAO, 1 + 2 * (fora > 5), fora > 4)
    t.cor(LATAO[0], (fora > 4) & (fora < 4.5) | (t.y == 0) | (t.y == t.h - 1))
    t.cor(LATAO[0], r < 1.9)
    t.tons(LATAO, 2, np.maximum(abs(y), abs(z)) < 1)


def pneu(t, lado, cubo):
    """A banda do volante, vista de lado."""
    t.tons(LATAO, 2 + (t.beira() > 0))
    t.cor(LATAO[0], (t.x == 0) | (t.x == t.w - 1))


def ferro(tom=2):
    """Ferro liso e mais claro que a carcaça, para a alavanca e o eixo: a luz de um lado e a sombra do outro."""
    def pinta(t, lado, cubo):
        t.tons(FERRO_MOTOR, tom + (t.x == 0) - (t.x == t.w - 1) + (lado == "up") - (lado == "down"))
    return pinta


def mola(t, lado, cubo):
    """A haste da válvula, com a mola enrolada nela."""
    t.tons(FERRO_MOTOR, 1 + 2 * (t.y % 2 == 0) + (t.x == 0) * (t.y % 2 == 0))


def cabeca(t, lado, cubo):
    """A cabeça da válvula: um botão de latão."""
    if lado in ("up", "down"):
        t.tons(LATAO, 3 + (lado == "up") * (t.beira() == 1) - 2 * (t.beira() > 1) - (lado == "down"))
    else:
        t.tons(LATAO, 3 - t.y + (t.y == 0) * (t.x < t.w // 2))
    t.cor(LATAO[0], (t.beira() == 0) & (lado != "down") & ((lado == "up") | (t.y == t.h - 1)))


def cano(t, lado, cubo):
    """O toco do escape: ferro sujo de fuligem, com o anel de latão na boca."""
    if lado == "up":
        t.tons(LATAO, 2 + (t.y > t.h // 2))
        t.cor(NEGRO, t.beira() >= 1)
        t.cor(FERRO_MOTOR[0], (t.beira() == 1) & (t.y < t.h // 2))
        return
    a = t.ruido(2.4)
    t.tons(FERRO_MOTOR, 1 + (t.x == 1) + (a > .6) - (a < .3) * (t.y < 4))
    t.cor(FERRO_MOTOR[0], (t.x == 0) | (t.x == t.w - 1))
    t.tons(LATAO, 3 - t.y, t.y < 2)
    t.cor(LATAO[0], (t.y == 2) | (t.y < 2) & ((t.x == 0) | (t.x == t.w - 1)))


def tomada(estado):
    """A saída do pulso, atrás: a moldura de latão e o contato de redstone no fundo."""
    def pinta(t, lado, cubo):
        latao()(t, lado, cubo)
        if lado == "south":
            t.cor(NEGRO, t.beira() >= 2)
            t.tons(REDSTONE, (estado == "ligado") * 2 + (t.y < t.h // 2), t.beira() >= 3)
    return pinta


def brasa(t, lado, cubo):
    """O miolo aceso: quase branco de tão quente no meio, e mais vermelho na beira."""
    x, y, _ = onde(t, lado, cubo)
    longe = abs(x) + abs(y - MEIO)
    t.tons(REDSTONE, {"north": 4 - (longe > 1.9) - (longe > 2.6), "south": 4 - (t.beira() == 0)}.get(lado, 2), luz=True)


def clarao(t, lado, cubo):
    """O pulso forte: a luz transborda da vigia, e quatro raios que escurecem para a ponta."""
    x, y, _ = onde(t, lado, cubo)
    r = np.hypot(x, y - MEIO)
    t.tons(REDSTONE, 4 - (r > 2.2) - (r > 3.1) + (r > 3.6) - (r > 4.2), luz=True)


def po(t, lado, cubo):
    """Um risco de pó de redstone aceso no chão."""
    fino = np.minimum(t.x, t.w - 1 - t.x) if t.w < t.h else np.minimum(t.y, t.h - 1 - t.y)
    t.tons(REDSTONE, 3 + (fino > 0) - (t.grao() > .72), luz=True)


def fuligem(t, lado, cubo):
    """A fumaça escura do escape."""
    a = t.ruido(2.2)
    t.tons(FERRO_MOTOR, 0 + (a > .34) + (a > .68) + (lado == "up") - (lado == "down"))


# ---------- o corpo ----------

RAIO, VOLANTE = 6, 8.8                                       # o volante: do meio até um lado, e onde ele fica em x
VALVULAS = (("left", 1), ("right", -1))
RISCOS = (("front", 0, -1), ("back", 0, 1), ("left", 1, 0), ("right", -1, 0))


def _disco(pinta, banda):
    """O disco de oito lados do volante, em pé e de lado para a carcaça: quatro caixas giradas no eixo dele, cada uma um fio mais fina para as faces não brigarem."""
    largo = 2 * RAIO * math.tan(math.pi / 8)
    return [c(pinta, [VOLANTE - .7 + .06 * f, MEIO - RAIO, -largo / 2], [1.4 - .12 * f, 2 * RAIO, largo], [45 * k, 0, 0] if k else None, [VOLANTE, MEIO, 0], up=banda, down=banda, north=nada, south=nada)
            for k, f in enumerate((0, 2, 1, 3))]             # as duas dos raios são as mais grossas: a pintura delas fica por cima da das tortas


def corpo(estado="desligado"):
    liso = ferro()
    quinas = [c(quina, [x, y, z], [3.5, 3.5, 3.5]) for x in (-8, 4.5) for y in (0, 12.5) for z in (-8, 4.5)]
    riscos = [osso(f"streak_{n}", "body", (4.1 * x, .6, 4.1 * z), [c(po, [4.1 * x - (1.2 + 1.8 * abs(x)), .6, 4.1 * z - (1.2 + 1.8 * abs(z))], [2.4 + 3.6 * abs(x), .3, 2.4 + 3.6 * abs(z)], down=nada)]) for n, x, z in RISCOS]
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 0, 0), [
            c(chapa(), [-7.5, .5, -7.5], [15, 15, 15], north=frente(estado), south=costas(estado), east=direita(estado), west=chapa(_mancal), up=chapa(_tampa)), *quinas,
            *anel(aro, (0, MEIO, -8.2), 5, 3.4, 1.8),
            c(ferro(1), [7.4, MEIO - 1.2, -1.2], [.75, 2.4, 2.4], west=nada), silhueta(c(latao(-1, False), [-8.7, 4.6, -1.3], [1.3, 2, 2.6])),
            c(cano, [-1.5, 15.4, 2.5], [3, 2.7, 3]), c(tomada(estado), [-2, TOMADA - 2, 7.4], [4, 4, 1.1])]),
        osso("flywheel", "body", (VOLANTE, MEIO, 0), [*_disco(raios, pneu), detalhe(c(latao(1), [9.4, MEIO - 1.1, -1.1], [.7, 2.2, 2.2])), silhueta(c(latao(1, False), [9.4, MEIO + 3.7, -.6], [1.3, 1.2, 1.2]))]),
        osso("lever", "body", (-9.2, 5.6, 0), [silhueta(c(liso, [-9.7, 5.6, -.5], [1, 6, 1])), silhueta(c(latao(1, False), [-10.15, 11.2, -1], [2, 2, 2]))], (-30, 0, 0)),
        osso("valves", "body", (0, 16, -2.5)),
        *[osso(f"valve_{n}", "valves", (3.2 * s, 16, -2.5), [silhueta(c(mola, [3.2 * s - .8, 12.4, -3.3], [1.6, 4.7, 1.6], down=nada)), c(cabeca, [3.2 * s - 1.5, 17, -4], [3, 1.2, 3])]) for n, s in VALVULAS],
        # o miolo: a brasa da vigia e a da tomada, cada uma no osso dela: encolhida, ela fica no meio do buraco; o pivô está no fundo do bloco, e por isso crescer empurra ela para fora
        osso("core", "body", (0, MEIO, 0), [c(brasa, [-2.2, MEIO - 1.4, -7.25], [4.4, 2.8, 1.15], south=nada), c(brasa, [-1.4, MEIO - 2.2, -7.2], [2.8, 4.4, 1.1], south=nada)]),
        osso("core_back", "body", (0, TOMADA, 0), [c(brasa, [-.9, TOMADA - .9, 6.2], [1.8, 1.8, 1.4], north=nada)]),
        osso("flare", "body", (0, MEIO, -6.4), [c(clarao, [-w / 2, MEIO - h / 2, -6.8 + f], [w, h, .8 - f], south=nada) for f, (w, h) in zip((0, .06, .12, .18), ((6.4, 4), (4, 6.4), (9.5, 1), (1, 9.5)))]),
        osso("flare_back", "body", (0, TOMADA, 6.4), [c(brasa, [-1.3, TOMADA - 1.3, 6.2], [2.6, 2.6, .7], north=nada)]),
        osso("puff", "body", (0, 12.5, 4), [detalhe(c(fuligem, [-1.2, 11.3, 2.8], [2.4, 2.4, 2.4])), detalhe(c(fuligem, [.6, 12.9, 2], [1.7, 1.7, 1.7])), detalhe(c(fuligem, [-2.3, 11.8, 2.3], [1.5, 1.5, 1.5]))]),
        *riscos]


# ---------- como se mexe ----------

LIGAR, PULSO, ENGASGAR, DESLIGAR = 3.6, 2.4, 3.2, 3.8
O, UM = (0, 0, 0), (1, 1, 1)
GIRO = 360                                                   # graus por segundo do volante ligado: uma volta por pulso
ALAVANCA = 60                                                # do desligado ao ligado
PULO = 1.3                                                   # quanto a válvula sobe
BATIDA = 1.2                                                 # quanto o miolo cresce para sair da chapa
RASO = 1.07                                                  # e quanto a brasa da vigia vem para a frente: só um fio, que de longe não há aro em volta dela
APAGADO = (.8, .8, .8)                                       # o miolo vezes isto não sai da chapa nem na batida do repouso
FORA = (0, 0, -2.6)                                          # o clarão na frente do aro
ATRAS = (0, 0, 2.1)                                          # e o de trás, para fora da tomada


def _volante(dura, nos, base=GIRO):
    """As chaves do giro que a ação soma no volante. `nos`: (hora, graus por segundo) do volante de verdade, em linha reta de um nó ao outro; `base` é o que o repouso
    do estado já gira. O que sobra no último nó tem de ser um número inteiro de voltas: aí ele volta a zero de uma vez sem ninguém ver."""
    horas = sorted({round(float(h), 2) for h in (*np.arange(0, nos[-1][0], .1), *(h for h, _ in nos))})
    giro, sai = 0., []
    for antes, h in zip([0, *horas], horas):
        giro += (np.interp([antes, h], *zip(*nos)).mean() - base) * (h - antes)
        sai.append((h, (round(giro, 2), 0, 0)))
    return retas(*sai, (nos[-1][0] + .01, O), (dura, O))


def _folga(dura, *passos):
    """Quanto do pulo do repouso as válvulas dão durante a ação: (hora, parte). O osso de cima encolhe na altura e cada válvula estica o mesmo tanto no mesmo
    lugar: o corpo dela não muda, e o pulo, que é um deslocamento dentro do osso de cima, encolhe. As chaves vão em degraus pequenos para a conta fechar entre elas."""
    sai = []
    for (h0, k0), (h1, k1) in zip(passos, passos[1:]):
        n = max(1, math.ceil(abs(math.log(k1 / k0)) / math.log(1.35)))
        sai += [(h0 + (h1 - h0) * i / n, k0 * (k1 / k0) ** (i / n)) for i in range(n)]
    sai += [passos[-1], (dura, passos[-1][1])]
    return {"valves": {"scale": retas(*[(h, (1, k, 1)) for h, k in sai])}, **{f"valve_{n}": {"scale": retas(*[(h, (1, 1 / k, 1)) for h, k in sai])} for n, _ in VALVULAS}}


def _bafo(dura, sai, tamanho):
    """Uma baforada: sobe por dentro do escape, encolhida para caber nele, só cresce e roda depois da boca, some e volta para dentro da carcaça."""
    alto, dentro, some = [(0, 6, 0), (.1, 8.6, .1), (.5, 9.8, .7), (1.1, 12.4, 1.6)], (.6, .6, .6), (.05, .05, .05)
    return {"position": retas((0, O), (sai, O), (sai + .12, alto[0]), (sai + .26, alto[1]), (sai + .5, alto[2]), (sai + .85, alto[3]), (sai + .86, O), (dura, O)),
            "rotation": retas((0, O), (sai + .12, O), (sai + .85, (0, -50, 0)), (sai + .86, O), (dura, O)),
            "scale": retas((0, UM), (sai, dentro), (sai + .12, dentro), (sai + .26, (.75 * tamanho,) * 3), (sai + .5, (tamanho,) * 3), (sai + .85, some), (sai + .86, some), (sai + .96, UM), (dura, UM))}


def _risco(x, z):
    """Um risco de pó: desce para o chão por baixo do bloco, corre para fora esticando, e apaga encolhendo lá na ponta."""
    perto, longe = (8 * x, -.55, 8 * z), (14 * x, -.55, 14 * z)
    comprido, fim = (1 + .6 * abs(x), 1, 1 + .6 * abs(z)), (.4 - .3 * abs(x), 1, .4 - .3 * abs(z))
    return {"position": retas((0, O), (.6, O), (.61, (0, -.55, 0)), (.82, perto), (1, perto), (1.4, longe), (1.41, O), (PULSO, O)),
            "scale": retas((0, UM), (.61, UM), (.82, comprido), (1, comprido), (1.4, fim), (1.41, UM), (PULSO, UM))}


def movimentos():
    fase = "math.mod(q.anim_time, 1)"

    def miolo(*passos): return {n: {"scale": retas(*passos)} for n in ("core", "core_back")}

    def pulo(atraso): return [0, f"math.max(0, math.sin(q.anim_time * 360 + {atraso}) * 2 - 1) * {PULO}", 0]
    cresce = f"{fase} < 0.25 ? {BATIDA} - {fase} * 0.3 : 1"
    ligado = {                                               # a batida de um segundo: o miolo acende com a válvula esquerda, e a direita responde no meio do caminho
        "lever": {"rotation": (ALAVANCA, 0, 0)}, "flywheel": {"rotation": [f"q.anim_time * {GIRO}", 0, 0]}, "valve_left": {"position": pulo(60)}, "valve_right": {"position": pulo(-120)},
        "core": {"scale": [cresce, cresce, f"{fase} < 0.25 ? {RASO} : 1"]}, "core_back": {"scale": cresce}}
    ligar = {                                                # a alavanca vai, o bloco dá o tranco, o volante pega embalo, as válvulas acordam e o miolo dá as primeiras faíscas
        "lever": {"rotation": chaves((0, (-ALAVANCA, 0, 0)), (.14, (-ALAVANCA - 9, 0, 0)), (.36, (7, 0, 0)), (.5, O), (LIGAR, O))},
        "body": {"rotation": chaves((0, O), (.34, O), (.42, (0, 0, -1.8)), (.54, (0, 0, 1)), (.68, O), (LIGAR, O))},
        "flywheel": {"rotation": _volante(LIGAR, [(0, 0), (.5, 0), (3.5, GIRO)])}, **_folga(LIGAR, (0, .08), (1.5, .08), (2.5, 1)),
        **miolo((0, APAGADO), (1.7, APAGADO), (1.71, (.5, .5, 1)), (2.6, (.5, .5, 1)), (2.61, (.78, .78, 1)), (3.4, (.78, .78, 1)), (3.41, UM), (LIGAR, UM)), "puff": _bafo(LIGAR, 1.6, 1)}
    pulso = {                                                # agacha, o volante dispara, e o pulso estoura: o clarão na vigia e na tomada, as duas válvulas, e um risco para cada lado
        "body": {"scale": chaves((0, UM), (.3, (1.03, .95, 1.03)), (.54, (1.05, .92, 1.05)), (.64, (.96, 1.07, .96)), (.82, (1.01, .99, 1.01)), (1, UM), (PULSO, UM))},
        "flywheel": {"rotation": _volante(PULSO, [(0, GIRO), (.1, GIRO), (.6, GIRO + 450), (1.7, GIRO)])},
        **miolo((0, UM), (.05, UM), (.06, APAGADO), (1.5, APAGADO), (1.51, UM), (PULSO, UM)),
        "flare": {"position": retas((0, O), (.6, O), (.61, FORA), (1.15, FORA), (1.16, O), (PULSO, O)), "scale": retas((0, UM), (.6, (.6, .6, 1)), (.7, (1.35, 1.35, 1)), (.95, (1.15, 1.15, 1)), (1.15, (.3, .3, 1)), (1.16, UM), (PULSO, UM))},
        "flare_back": {"position": retas((0, O), (.6, O), (.61, ATRAS), (1.15, ATRAS), (1.16, O), (PULSO, O)), "scale": retas((0, UM), (.61, UM), (.7, (1.3, 1.3, 1)), (.95, (1.1, 1.1, 1)), (1.15, (.4, .4, 1)), (1.16, UM), (PULSO, UM))},
        **{f"valve_{n}": {"position": chaves((0, O), (.5, O), (.63, (0, 1.5, 0)), (.82, (0, .3, 0)), (1, O), (PULSO, O))} for n, _ in VALVULAS},
        "lever": {"rotation": chaves((0, O), (.58, O), (.66, (6, 0, 0)), (.8, (-4, 0, 0)), (.96, O), (PULSO, O))}, **{f"streak_{n}": _risco(x, z) for n, x, z in RISCOS}}
    treme = [(.6 + .09 * k, ((1.2 if k % 2 else -1.2) * (1 - k / 22), 0, (-3.4 if k % 2 else 3.4) * (1 - k / 22))) for k in range(16)]
    engasgar = {                                             # o volante trava, volta, dá um tranco; o bloco treme, tosse a fuligem, e pega de novo
        "flywheel": {"rotation": _volante(ENGASGAR, [(0, GIRO), (.3, GIRO), (.6, 0), (.85, 0), (.95, -160), (1.05, 0), (1.25, 0), (1.35, 272), (1.5, 0), (2, 0), (3, GIRO)])},
        "body": {"rotation": chaves((0, O), (.5, O), *treme, (2.1, O), (ENGASGAR, O)), "position": chaves((0, O), (1.5, O), (1.62, (0, -.3, 0)), (1.74, (0, .9, 0)), (1.9, O), (ENGASGAR, O)),
                 "scale": chaves((0, UM), (1.46, UM), (1.6, (1.05, .93, 1.05)), (1.74, (.97, 1.05, .97)), (1.95, UM), (ENGASGAR, UM))},
        **_folga(ENGASGAR, (0, 1), (.35, 1), (.65, .08), (2.1, .08), (2.8, 1)), **miolo((0, UM), (.4, UM), (.41, APAGADO), (2.5, APAGADO), (2.51, UM), (ENGASGAR, UM)),
        "flare": {"position": retas((0, O), (.95, O), (.96, FORA), (1.04, FORA), (1.05, O), (1.38, O), (1.39, FORA), (1.5, FORA), (1.51, O), (ENGASGAR, O)), "scale": retas((0, UM), (.9, (.4, .4, 1)), (1.2, (.4, .4, 1)), (1.3, (.55, .55, 1)), (1.6, (.55, .55, 1)), (1.8, UM), (ENGASGAR, UM))},
        "lever": {"rotation": chaves((0, O), (.5, O), *[(.6 + .18 * k, (5 if k % 2 else -4, 0, 0)) for k in range(7)], (1.95, O), (ENGASGAR, O))}, "puff": _bafo(ENGASGAR, 1.55, 2.2)}

    def ultimos(*pulos):
        return retas((0, O), *[k for h, quanto in pulos for k in ((h - .14, O), (h, (0, quanto, 0)), (h + .2, O))], (DESLIGAR, O))

    def ultimas(fundo):                                      # duas batidas inteiras e uma fraquinha
        cheio, fraco = (BATIDA, BATIDA, fundo), (.6, .6, fundo)
        return retas((0, cheio), (.2, cheio), (.21, UM), (1.1, UM), (1.11, cheio), (1.3, cheio), (1.31, UM), (2.3, UM), (2.31, fraco), (2.46, fraco), (2.47, UM), (DESLIGAR, UM))
    desligar = {                                             # começa andando: a alavanca volta de um estalo, o volante vai perdendo embalo, as batidas rareiam, e sai a última baforada
        "lever": {"rotation": chaves((0, (ALAVANCA, 0, 0)), (.14, (-7, 0, 0)), (.28, O), (DESLIGAR, O))},
        "flywheel": {"rotation": _volante(DESLIGAR, [(0, GIRO), (.4, GIRO), (3.6, 0)], 0)}, "valve_left": {"position": ultimos((.2, PULO), (1.3, .8))}, "valve_right": {"position": ultimos((.7, 1.1), (2.05, .45))},
        "core": {"scale": ultimas(RASO)}, "core_back": {"scale": ultimas(BATIDA)},
        # o tranco vem já na saída, com a alavanca: esconde que o volante não sabe em que ponto da volta estava
        "body": {"rotation": chaves((0, O), (.06, (0, 0, 2)), (.16, (0, 0, -1.2)), (.3, O), (DESLIGAR, O))}, "puff": _bafo(DESLIGAR, 2.6, 1.5)}
    return {"parado": sempre({}), "andar": sempre({}), "ligado": sempre(ligado), "ligar_motor": gesto(LIGAR, ligar), "pulso": gesto(PULSO, pulso), "engasgar": gesto(ENGASGAR, engasgar), "desligar_motor": gesto(DESLIGAR, desligar)}


MOB = Mob(
    nome="bloco_motor", titulo={"pt_BR": "Bloco Motor", "en_US": "Motor Block"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("desligado", "ligado"), repouso={"ligado": "ligado"}, fixo=True,
    faz="O motor da britadeira: um bloco de ferro e latão que não sai do lugar. Ligado na alavanca, gira o volante e solta um pulso de redstone por segundo.",
    no_estado={"ligar_motor": "ligado", "pulso": "ligado", "engasgar": "ligado"},
    acoes={"ligar_motor": (LIGAR, "minecraft:lever"), "pulso": (PULSO, "minecraft:redstone"), "engasgar": (ENGASGAR, "minecraft:coal"), "desligar_motor": (DESLIGAR, "minecraft:iron_ingot")},
    melhor={"ligar_motor": .58, "pulso": .37, "engasgar": .6, "desligar_motor": .8}, ovo=("#34373F", "#E42818"), caixa=(1.0, 1.0), limites=(3.2, 2.4, .8), vida=10)
