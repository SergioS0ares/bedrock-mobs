"""Britadeira: a ferramenta que quebra bloco em 3x3, feita de um bloco motor, um pistão e barras de ferro. É um modelo de vitrine, em pé na ponta.

De cima para baixo: o guidão de duas mãos, o motor (carcaça de ferro, cantoneiras de latão, a vigia de redstone e o volante), o pistão do jogo virado para baixo,
a gaiola de barras de ferro em volta da haste, e a ponta: uma sapata com nove cravos, três por três, que se contam também de cima. A pintura não pisca sozinha: o núcleo aceso é o osso `core`,
que no `parado` fica encolhido dentro da carcaça e no `ligada` bate no compasso. As lascas e os dois sopros (o vapor da gaiola, a fumaça do escapamento e a poeira do chão são os mesmos
ossos) ficam guardados dentro da carcaça e do pistão até a hora deles. Nas ações, o pistão desce o que a ferramenta sobe: quem pula é o corpo, e a ponta fica no chão."""
import math

import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, retas, sempre, silhueta
from .tinta import COURO, nada, onde

# as cores do invento, as mesmas do Bloco Motor
FERRO_MOTOR = [(34, 36, 42), (52, 55, 63), (74, 78, 88), (100, 105, 116), (132, 138, 148)]
LATAO = [(112, 78, 28), (158, 116, 40), (204, 160, 60), (236, 204, 104), (250, 232, 160)]
REDSTONE = [(70, 6, 6), (120, 10, 8), (176, 18, 12), (228, 40, 24), (255, 96, 64)]
MADEIRA_DO_PISTAO = [(92, 70, 40), (124, 96, 56), (156, 124, 76), (186, 154, 100)]
PEDRA = [(62, 62, 64), (88, 88, 90), (116, 116, 118), (146, 146, 148)]
GRADE = [(60, 62, 66), (96, 99, 104), (138, 141, 146), (176, 179, 183)]
PANO = [(74, 26, 22), (118, 42, 32), (156, 64, 44), (222, 184, 146)]
ESMALTE = [(170, 158, 130), (214, 204, 176), (240, 234, 212)]
VAPOR = [(150, 158, 170), (198, 204, 212), (234, 238, 242)]
VIDRO = (22, 12, 16)
PEDREGULHO = np.array([[int(tom) for tom in fila] for fila in (    # as pedras do corpo do pistão, em tons de PEDRA: 0 é a junta
    "3332033320223320", "3222032222032221", "2221022210022210", "0000100033200000", "3203332032222033", "2203222202221032",
    "2102222100100322", "0000110033320210", "3332003320222200", "3222103222022103", "2222102221000032", "0110000110332021")])
MOTOR, RAIO = 22, 3.5                                        # a altura do meio do motor, e o raio do volante
GIRO, PRESSAO, APERTO = 540, 100, 20                         # o volante em graus por segundo; quanto o ponteiro sobe e o gatilho fecha com ela ligada
LADOS = (("left", 1), ("right", -1))
ESCAPE = (3.9, 28.4, 2.6)                                    # a boca do escapamento
CRAVOS = (-2.8, 0, 2.8)                                      # as três fileiras de cravos, num sentido e no outro
SOPRO = (1.6, 18, 0)                                         # onde o sopro esquerdo fica guardado, entre o pistão e o motor
LASCA, LASCAS = 22, ((-2.6, -1.4, 2), (2.6, 1.4, 1.7), (-2.4, 1.6, 1.4), (2.4, -1.6, 1.5), (0, 0, 1.8))       # a altura em que as lascas ficam guardadas, dentro da carcaça; (x, z, tamanho) de cada uma


def carcaca(t, lado, cubo):
    """Chapa de ferro escuro rebitada, com uma cantoneira de latão em cada quina."""
    a = t.ruido(5)
    t.tons(FERRO_MOTOR, 1 + (a > .3) + (a > .62) + (lado == "up") - (lado == "down"))
    t.cor(FERRO_MOTOR[0], (t.beira() == 0) | (t.y == t.h // 2) & (lado in ("south", "east", "west")))
    for y in (2, t.h - 4):                                   # uma fila de rebites em cima e outra embaixo, com a sombra de cada um
        rebite = (t.y == y) & (t.x % 4 == 1) & (t.x > 4) & (t.x < t.w - 5)
        t.cor(FERRO_MOTOR[4], rebite)
        t.cor(FERRO_MOTOR[0], np.roll(rebite, 1, 0))
    dx, dy = np.minimum(t.x, t.w - 1 - t.x), np.minimum(t.y, t.h - 1 - t.y)
    t.tons(LATAO, 1 + 2 * (np.minimum(dx, dy) > 0) + (dx + dy == 2) - (t.y > t.h / 2), dx + dy < 5)
    t.cor(LATAO[0], dx + dy == 4)


def placa(t, lado, cubo):
    """O lado direito do motor, com a plaquinha de latão do fabricante."""
    carcaca(t, lado, cubo)
    letreiro = t.caixa(t.w - 7, t.h // 2 + 1, 5, 3)
    t.tons(LATAO, 3 - (t.y == t.h // 2 + 3), letreiro)
    t.cor(LATAO[0], letreiro & (t.y == t.h // 2 + 2) & (t.x > t.w - 7) & (t.x < t.w - 3))


def vigia(t, lado, cubo):
    """A frente do motor: o aro de latão, o vidro, e atrás dele o núcleo de redstone apagado."""
    carcaca(t, lado, cubo)
    x, y = t.x - (t.w - 1) / 2, t.y - (t.h - 1) / 2
    r = np.hypot(x, y)
    t.cor(FERRO_MOTOR[0], r < 6.7)
    t.tons(LATAO, 2 + (x + y < -2) + (x + y < -6) - (x + y > 3) - (x + y > 7), r < 5.9)
    t.cor(LATAO[0], (r < 4.6) & (r >= 4.1))
    t.cor(VIDRO, r < 4.1)
    t.tons(REDSTONE, r < 1.6, r < 2.9)
    t.cor(GRADE[3], (abs(x + 2.5) < .6) & (abs(y + 2.5) < .6))


def brasa(t, lado, cubo):
    """O núcleo aceso: redstone com luz própria, mais claro no meio."""
    longe = np.maximum(abs(t.x - (t.w - 1) / 2), abs(t.y - (t.h - 1) / 2))
    t.tons(REDSTONE, 4 - (longe > 1) - (longe > 2.2), luz=True)


def latao(t, lado, cubo):
    a = t.ruido(3)
    t.tons(LATAO, 2 + (a > .55) - (a < .25) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 3:
        t.cor(LATAO[0], t.beira() == 0)


def aro(k):
    """A tampa de uma das quatro caixas do volante. Cada uma leva a roda inteira, desvirada do giro dela: qualquer que fique por cima mostra a continuação certa dos raios."""
    def pinta(t, lado, cubo):
        _, y, z = onde(t, lado, cubo)
        a = math.radians(45 * k)
        u, v = z * math.cos(a) - (y - MOTOR) * math.sin(a), z * math.sin(a) + (y - MOTOR) * math.cos(a)
        r, raio = np.hypot(u, v), np.minimum(abs(u), abs(v))
        t.cor(FERRO_MOTOR[0], r < 9)
        t.tons(LATAO, 3, raio < .5)
        t.tons(LATAO, 2 - (r < RAIO - .55), r > RAIO - 1)
        t.cor(LATAO[1], r < 1.1)
    return pinta


def volante(x, grosso):
    """O volante: um disco de oito lados em pé, de lado, feito de quatro caixas giradas no eixo x. Cada caixa é um fio mais fina que a anterior, para as tampas não brigarem."""
    largo = 2 * RAIO * math.tan(math.pi / 8)
    return [c(latao, [x - (grosso - .12 * k) / 2, MOTOR - RAIO, -largo / 2], [grosso - .12 * k, 2 * RAIO, largo], [45 * k, 0, 0] if k else None, [x, MOTOR, 0], east=aro(k), west=aro(k)) for k in range(4)]


def mostrador(t, lado, cubo):
    """O manômetro: o aro graduado, o esmalte claro, e a faixa vermelha do perigo no canto de cima."""
    t.tons(LATAO, 1 + 2 * ((t.x + t.y) % 2))
    dentro = t.beira() > 0
    t.tons(ESMALTE, 1 + (t.y < t.h - 3), dentro)
    t.cor(REDSTONE[3], dentro & (t.x >= t.w - 3) & (t.y <= 2) & (t.x - t.y >= t.w - 5))
    t.cor(LATAO[0], (np.minimum(t.x, t.w - 1 - t.x) + np.minimum(t.y, t.h - 1 - t.y)) == 0)


def ponteiro(t, lado, cubo):
    t.cor(VIDRO, t.y >= 0)


def cano(t, lado, cubo):
    """O escapamento: ferro escuro com a boca de latão."""
    t.tons(FERRO_MOTOR, 1 + (t.x < t.w / 2))
    t.tons(LATAO, 2 + (t.x < t.w / 2), t.y < 2)
    t.cor(FERRO_MOTOR[0], t.y == t.h - 1)


def valvula(t, lado, cubo):
    """Uma válvula: a haste escura e o chapéu de latão."""
    t.tons(FERRO_MOTOR, 1 + (t.x < t.w / 2))
    t.tons(LATAO, 3 - (t.y == 1) - (t.x == t.w - 1), t.y < 2)


def boca(t, lado, cubo):
    latao(t, lado, cubo)
    t.cor(VIDRO, t.beira() > 0)


def pedra(t, lado, cubo):
    """O corpo do pistão: o pedregulho do jogo, com a junta fina e escura, e embaixo a boca de onde sai a haste."""
    t.tons(PEDRA, PEDREGULHO[t.y % 12, (t.x + 5 * (lado in ("east", "west"))) % 16])
    t.cor(PEDRA[0], t.beira() == 0)
    if lado == "down":
        t.cor(VIDRO, t.beira() > 3)


def tabua(t, lado, cubo):
    """A cabeça do pistão do jogo: a moldura clara, as tábuas com a emenda escura, e um prego em cada quina."""
    if lado in ("up", "down"):
        t.tons(MADEIRA_DO_PISTAO, 2 + (t.ruido(6, 1.5) > .6))
        t.cor(MADEIRA_DO_PISTAO[0], (t.y % 4 == 3) | (t.beira() == 0) | (t.beira() == 2))
        t.cor(MADEIRA_DO_PISTAO[3], t.beira() == 1)
        return
    t.tons(MADEIRA_DO_PISTAO, 3 - (t.y > 1) - (t.y == t.h - 1) * 2)
    t.cor(MADEIRA_DO_PISTAO[0], (t.x == 0) | (t.x == t.w - 1) | (t.x == t.w // 2) & (t.y > 0))
    t.cor(MADEIRA_DO_PISTAO[1], (t.y == 1) & ((t.x == 2) | (t.x == t.w - 3)))


def haste(t, lado, cubo):
    """A haste clara do pistão, de quina escura."""
    t.tons(MADEIRA_DO_PISTAO, 3 - (t.x >= t.w / 2) - 2 * ((t.x == 0) | (t.x == t.w - 1)))


def grade(t, lado, cubo):
    """As barras de ferro do jogo: varetas em pé e uma travessa em cima e outra embaixo, com o vão furado. O do meio é mais largo, para a haste aparecer."""
    borda = np.minimum(t.x, t.w - 1 - t.x)
    t.tons(GRADE, 3 - 2 * ((borda == 1) | (borda == 5)), (borda < 2) | (borda == 4) | (borda == 5))
    t.tons(GRADE, 3 - 2 * (t.y == 1), t.y < 2)
    t.tons(GRADE, 2 - 2 * (t.y == t.h - 1), t.y >= t.h - 2)


def trilho(t, lado, cubo):
    """Uma barra de ferro inteira: luz de um lado, sombra do outro, e um nó de tanto em tanto."""
    comprido = t.x if t.w > t.h else t.y
    fino, n = (t.y, t.h) if t.w > t.h else (t.x, t.w)
    t.tons(GRADE, 2 + (fino == 0) - (fino == n - 1) - (comprido % 6 == 5) + (comprido % 6 == 0) * (fino > 0))
    if lado == "down":
        t.tons(GRADE, 1 + (fino == 0))


def punho(t, lado, cubo):
    """A manopla de couro enrolado, com a ponteira de latão."""
    if lado in ("east", "west"):
        latao(t, lado, cubo)
        return
    t.tons(COURO, 4 + (t.y == 1) - (t.y >= t.h - 2) - 2 * (t.x % 2 == 0) + (lado == "up"))
    t.cor(COURO[1], t.beira() == 0)


def aco(po=0):
    """O aço da ponta: riscado de tanto bater, e com `po` de pedra grudado embaixo."""
    def pinta(t, lado, cubo):
        g = t.grao()
        t.tons(GRADE, 1 + (t.x < t.w * .6) + (lado == "up") - (lado == "down"))
        t.cor(GRADE[3], ((t.x + t.y * 2) % 7 == 0) & (g > .3) | (t.x == 1) & (t.w < 8))
        if min(t.w, t.h) >= 3:
            t.cor(GRADE[0], t.beira() == 0)
        if lado not in ("up", "down"):
            t.tons(PEDRA, 2 + (g > .6), (g > 1 - po) & (t.y >= t.h * .45))
    return pinta


def sapata(t, lado, cubo):
    """A chapa da ponta, escura e riscada; em cima, as cabeças dos nove cravos, três por três (a do meio é a própria haste)."""
    g = t.grao()
    t.tons(GRADE, 1 - (g < .25))
    if lado != "up":
        t.cor(GRADE[2], ((t.x + 2 * t.y) % 9 == 0) & (g > .3))
        t.cor(GRADE[0], (t.beira() == 0) & (t.y > 0))
        return
    t.cor(GRADE[0], t.beira() == 0)
    x, _, z = onde(t, lado, cubo)
    for a in CRAVOS:
        for b in CRAVOS:
            u, v = x - a, z - b
            t.cor(GRADE[0], (abs(u) < 1.3) & (abs(v) < 1.3))
            t.tons(GRADE, 3 - (u - v > .6), (abs(u) < .8) & (abs(v) < .8))


def cravo(t, lado, cubo):
    """Um dos nove cravos: aço claro gasto, escuro onde entra na chapa."""
    t.tons(GRADE, 3 - (t.x == t.w - 1) - (lado == "down"))
    t.cor(GRADE[0], (t.y == 0) & (lado not in ("up", "down")))


def ponteiro_do_cravo(t, lado, cubo):
    """A ponta do cravo, com o pó da pedra grudado."""
    t.tons(PEDRA, 3 - (t.x == t.w - 1))


def pano(t, lado, cubo):
    """O lenço de limpar graxa, amarrado no guidão: vermelho queimado de bolinha clara."""
    t.tons(PANO, 1 + (t.ruido(2.5) > .5) + (lado == "up"))
    t.cor(PANO[3], (t.x % 4 == 2) & (t.y % 4 == 2) | (t.x % 4 == 0) & (t.y % 4 == 0) & (t.beira() > 0))
    t.cor(PANO[0], t.beira() == 0)


def no(t, lado, cubo):
    t.tons(PANO, 2 - (t.y == t.h - 1) - (t.x == t.w - 1))


def gatilho(t, lado, cubo):
    """A alavanca vermelha: luz em cima, contorno escuro."""
    t.tons(REDSTONE, 3 - (t.y > 0))
    t.cor(REDSTONE[0], (t.y == t.h - 1) | (t.x == 0) | (t.x == t.w - 1))


def vapor(t, lado, cubo):
    """Um tufo branco, mais claro em cima."""
    t.tons(VAPOR, 1 + (t.ruido(2) > .5) + (lado == "up") - (lado == "down") - (t.y >= t.h - 1) * (lado != "up"))


def lasca(t, lado, cubo):
    t.tons(PEDRA, 2 + (t.grao() > .5) + (lado == "up") - (lado == "down"))
    t.cor(PEDRA[0], (t.x + t.y == t.w - 1) & (t.grao() > .4))


def corpo(estado="desligada"):
    gaiola = [c(grade, [-3.65, 9, z], [7.3, 3.5, .3]) for z in (-3.65, 3.35)] + [c(grade, [x, 9, -3.64], [.3, 3.5, 7.28]) for x in (-3.65, 3.35)]
    cravos = [silhueta(p) for x in CRAVOS for z in CRAVOS for p in (c(cravo, [x - .9, .9, z - .9], [1.8, 1.5, 1.8]), c(ponteiro_do_cravo, [x - .5, 0, z - .5], [1, 1, 1], up=nada))]
    return [
        osso("root", None, (0, 0, 0)),
        osso("tool", "root", (0, 0, 0), [
            c(trilho, [-9.6, 29.75, -.75], [19.2, 1.5, 1.5]), *dois(punho, [6.6, 29.25, -1.25], [3.5, 2.5, 2.5]), *dois(trilho, [5.2, 13.9, -.75], [1.5, 15.9, 1.5]),
            c(aco(), [-6.7, 13, -1.4], [13.4, 1, 2.8]), c(pedra, [-4, 12.5, -4], [8, 6, 8], up=nada), *gaiola,
            silhueta(c(latao, [4.9, MOTOR - 1.1, -1.1], [2, 2.2, 2.2], east=nada, west=nada)), silhueta(c(latao, [-7.4, 27.7, -1.05], [2.4, 1.7, 2.1]))]),
        osso("motor", "tool", (0, MOTOR, 0), [
            c(carcaca, [-5, 18.5, -4.5], [10, 7, 9], north=vigia, east=placa), detalhe(c(latao, [-3, 25.3, -3.7], [1, .8, 1])), silhueta(c(latao, [-4.5, 25.9, -4.3], [4, 4, 1.2], north=mostrador)),
            silhueta(c(cano, [2.9, 25.3, 1.6], [2, 2.6, 2], up=boca))]),
        osso("core", "motor", (0, MOTOR, -3.5), [c(nada, [-.75, MOTOR - 1.5, -4.62], [1.5, 3, .3], north=brasa), c(nada, [-1.5, MOTOR - .75, -4.68], [3, 1.5, .3], north=brasa)]),
        osso("needle", "motor", (-2.5, 27.9, -4.3), [c(nada, [-2.75, 27.7, -4.45], [.5, 1.7, .3], north=ponteiro)], (0, 0, -125)),
        osso("flywheel", "motor", (7.5, MOTOR, 0), [*volante(7.5, 1.4), c(latao, [8.1, MOTOR - .7, -.7], [.5, 1.4, 1.4])]),
        *[osso(f"valve_{n}", "motor", (x, 25.5, 1.7), [detalhe(c(valvula, [x - .75, 25, 1], [1.5, 2, 1.5], up=latao))]) for n, x in (("left", -1.1), ("right", -3.1))],
        osso("trigger", "tool", (-7, 28.6, 0), [silhueta(c(gatilho, [-10.3, 27.95, -.75], [3.4, 1.2, 1.5]))], (0, 0, -APERTO)),
        osso("rag", "tool", (1.3, 30.5, 0), [silhueta(c(pano, [.3, 29.4, -1.1], [2, 2.2, 2.2])), detalhe(c(no, [.7, 29.55, -1.75], [1.2, 1.2, .8])), silhueta(c(pano, [-.1, 25.8, -1.4], [2.8, 3.9, .3]))], (0, 0, -5)),
        osso("piston", "tool", (0, 13, 0), [c(haste, [-1.5, 8.9, -1.5], [3, 7.6, 3]), c(tabua, [-4, 7, -4], [8, 2, 8])]),
        osso("bit", "piston", (0, 7, 0), [c(aco(.25), [-1.3, 3.6, -1.3], [2.6, 4.7, 2.6]), c(latao, [-1.9, 6.2, -1.9], [3.8, .8, 3.8], up=nada), c(sapata, [-4, 2.3, -4], [8, 1.4, 8]), *cravos]),
        *[osso(f"puff_{n}", "root", (SOPRO[0] * s, *SOPRO[1:]), [detalhe(dois(vapor, [.4, 16.8, -1.2], [2.4, 2.4, 2.4])[s < 0]), detalhe(dois(vapor, [2, 18.3, -.2], [1.5, 1.5, 1.5])[s < 0])]) for n, s in LADOS],
        *[osso(f"chip_{i}", "root", (x, LASCA, z), [detalhe(c(lasca, [x - g / 2, LASCA - g / 2, z - g / 2], [g, g, g]))]) for i, (x, z, g) in enumerate(LASCAS)]]


O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
DAR_PARTIDA, BRITAR, SUPERAQUECER, DESLIGAR = 3.0, 2.8, 3.8, 2.6
BATIDAS = [.35 + .14 * k for k in range(14)]                 # a hora de cada pancada do britar


def _volante(angulo, ate, fim, dura):
    """As chaves do volante numa ação do estado `ligada`. `angulo(t)` é onde ele deve estar; o giro do repouso, que toca junto, é descontado, e sobra um número de voltas inteiras."""
    passos = [(round(.05 * k, 2), (round(angulo(.05 * k) - GIRO * .05 * k, 2), 0, 0)) for k in range(round(ate / .05) + 1)]
    assert passos[-1][1][0] % 360 == 0, passos[-1]
    return retas(*passos, (fim, passos[-1][1]), (fim + .01, O), (dura, O))


def _pisca(horas, dura):
    """O núcleo aceso só nos trechos de `horas`; depois do último ele fica aceso."""
    chaves_ = [(0, SOME)]
    for liga, desliga in horas:
        chaves_ += [(liga - .01, SOME), (liga, UM)] + ([(desliga, UM), (desliga + .01, SOME)] if desliga else [])
    return retas(*chaves_, (dura, UM))


def _lasca(i, voos):
    """Uma lasca: sai do chão na beira da sapata, faz o arco e some onde cai. `voos`: (a hora, para que lado em graus, até onde, que altura)."""
    x0, z0, g = LASCAS[i]
    anda, cresce, roda = [(0, O)], [(0, UM), (.1, SOME)], [(0, O)]
    for t, lado, longe, alto in voos:
        a = math.radians(lado)
        arco = [(round(t + .5 * u, 2), ((4.8 + (longe - 4.8) * u) * math.sin(a) - x0, g / 2 + 4 * alto * u * (1 - u) - LASCA, -(4.8 + (longe - 4.8) * u) * math.cos(a) - z0)) for u in (0, .2, .4, .6, .8, 1)]
        anda += [(t - .02, O), (t - .01, arco[0][1]), *arco[1:], (t + .56, arco[-1][1]), (t + .57, O)]
        cresce += [(t - .01, SOME), (t + .04, UM), (t + .5, UM), (t + .56, SOME)]
        roda += [(t, O), (t + .5, (300, 200, 0)), (t + .57, O)]
    return {"position": retas(*anda, (BRITAR, O)), "scale": retas(*cresce, (BRITAR - .15, SOME), (BRITAR, UM)), "rotation": retas(*roda, (BRITAR, O))}


def _sopro(s, dura, sopros, estica=1):
    """Vapor, fumaça ou poeira: sai pequeno de um ponto, incha no caminho e some. `sopros`: (a hora, quanto dura, de onde, até onde, que tamanho); os lugares são escritos para o lado esquerdo. `estica`: o jato comprido, para os lados."""
    anda, cresce = [(0, O)], [(0, UM), (.1, SOME)]
    for t, tempo, de, ate, tam in sopros:
        de, ate = ([(a[0] - SOPRO[0]) * s, a[1] - SOPRO[1], a[2] - SOPRO[2]] for a in (de, ate))
        meio = [d + (a - d) * .6 for d, a in zip(de, ate)]
        anda += [(t - .02, O), (t - .01, de), (round(t + tempo * .3, 2), meio), (t + tempo, ate), (t + tempo + .01, O)]
        cresce += [(t - .01, SOME), (t + .03, (.4, .4, .4)), (round(t + tempo * .3, 2), (tam * estica, tam * .75, tam * .75)), (round(t + tempo * .7, 2), (tam * estica, tam, tam)), (t + tempo, SOME)]
    return {"position": retas(*anda, (dura, O)), "scale": retas(*cresce, (dura - .15, SOME), (dura, UM))}


def _menos(passos):
    """O pistão desce o que a ferramenta sobe: a ponta não sai do chão."""
    return [(t, (0, -v[1], 0)) for t, v in passos]


def movimentos():
    parado = {"rag": {"rotation": [onda(4, 70), 0, onda(3, 50, 30)]}, "core": {"scale": SOME}}       # desligada e quieta: só o lenço balança
    bate = "(math.mod(q.anim_time * 3, 1) < 0.4 ? 1 : 0.45)"
    ligada = {                                               # o volante roda, o núcleo bate no compasso, e ela inteira treme
        "tool": {"position": [onda(.15, 3100), onda(.2, 2700, 40), 0], "rotation": [0, 0, onda(.6, 2300)]}, "flywheel": {"rotation": [f"q.anim_time * {GIRO}", 0, 0]}, "core": {"scale": [bate, bate, 1]},
        "needle": {"rotation": [0, 0, onda(4, 900, 0, PRESSAO)]}, "trigger": {"rotation": [0, 0, APERTO]}, "rag": {"rotation": [onda(7, 800), 0, onda(5, 1100, 30)]},
        **{f"valve_{n}": {"position": [0, f"math.max(0, math.sin(q.anim_time * 1080 + {a})) * 0.8", 0]} for n, a in (("left", 0), ("right", 180))}}

    def engasga(t):
        """Dois trancos que não pegam, e no terceiro ele embala."""
        if t < 1.6:
            return 120 * (1 - (1 - min(1, max(0, (t - .45) / .3))) ** 2) + 240 * (1 - (1 - min(1, max(0, (t - 1.05) / .4))) ** 2)
        return 360 + GIRO * (min(t, 2.4) - 1.6) ** 2 / 1.6 + GIRO * max(0, t - 2.4)
    pulos = [(0, O), (.45, O), (.52, (0, .9, 0)), (.64, O), (1.05, O), (1.13, (0, 1.3, 0)), (1.27, O), (1.6, O), (1.7, (0, .7, 0)), (1.85, O), (DAR_PARTIDA, O)]
    dar_partida = {                                          # aperta o gatilho, o motor engasga duas vezes, e na terceira pega: o núcleo pisca cada vez mais depressa
        "trigger": {"rotation": retas((0, (0, 0, -APERTO)), (.14, (0, 0, -APERTO)), (.28, (0, 0, 2)), (.36, O), (DAR_PARTIDA, O))}, "flywheel": {"rotation": _volante(engasga, 2.4, DAR_PARTIDA - .2, DAR_PARTIDA)},
        "core": {"scale": _pisca(((.45, .62), (1.05, 1.34), (1.6, 1.74), (1.84, 1.94), (2.02, 2.09), (2.15, 2.2), (2.25, 2.29), (2.33, 2.36), (2.4, None)), DAR_PARTIDA)},
        "needle": {"rotation": chaves((0, (0, 0, -PRESSAO)), (.45, (0, 0, -PRESSAO)), (.6, (0, 0, 40 - PRESSAO)), (.95, (0, 0, 10 - PRESSAO)), (1.05, (0, 0, 10 - PRESSAO)), (1.25, (0, 0, 64 - PRESSAO)), (1.6, (0, 0, 30 - PRESSAO)), (2.4, (0, 0, 10)), (2.7, O), (DAR_PARTIDA, O))},
        "tool": {"position": retas(*pulos), "rotation": chaves((0, O), (.45, O), (.52, (0, 0, 2.5)), (.75, O), (1.05, O), (1.14, (0, 0, -4.5)), (1.34, (0, 0, -4)), (1.52, O), (1.6, O), (DAR_PARTIDA, O))}, "piston": {"position": retas(*_menos(pulos))},
        "rag": {"rotation": chaves((0, O), (.45, O), (.6, (-20, 0, 0)), (.85, (8, 0, 0)), (1.05, O), (1.2, (-32, 0, 4)), (1.5, (10, 0, 0)), (1.7, (-14, 0, 0)), (2, O), (DAR_PARTIDA, O))},
        "puff_left": _sopro(1, DAR_PARTIDA, ((.47, .5, ESCAPE, (5, 36, 5), .8), (1.07, .6, ESCAPE, (6.4, 38, 5.6), 1.25), (1.72, .7, ESCAPE, (4.4, 39, 6), 1.5)))}

    sobe = [k for t in BATIDAS for k in ((round(t, 2), O), (round(t + .06, 2), (0, 2.2, 0)))]
    corpo_ = [(0, O), (.22, (0, 1.2, 0)), *sobe, (2.31, O), (2.4, (0, .5, 0)), (2.52, O), (BRITAR, O)]
    ponta = [k for t in BATIDAS for k in ((round(t, 2), (0, .6, 0)), (round(t + .05, 2), (0, -.5, 0)))]
    britar = {                                               # ergue o corpo, e o pistão martela: a ponta soca o chão, a ferramenta pula no lugar e as lascas voam
        "tool": {"position": retas(*corpo_), "rotation": retas((0, O), (.22, (-3, 0, 0)), *[(round(t + .06, 2), (-3, 0, 1.6 if k % 2 else -1.6)) for k, t in enumerate(BATIDAS)], (2.4, O), (BRITAR, O))},
        "piston": {"position": retas(*_menos(corpo_))}, "bit": {"position": retas((0, O), (.22, O), *ponta, (2.31, (0, .3, 0)), (2.45, O), (BRITAR, O))},
        "core": {"scale": retas((0, UM), *[k for t in BATIDAS for k in ((round(t + .05, 2), (1.3, 1.3, 1)), (round(t + .12, 2), UM))], (BRITAR, UM))},
        "flywheel": {"rotation": retas((0, O), (.35, (30, 0, 0)), (2.3, (690, 0, 0)), (2.6, (720, 0, 0)), (2.61, O), (BRITAR, O))},
        "needle": {"rotation": chaves((0, O), (.3, (0, 0, 20)), *[(round(t + .05, 2), (0, 0, 34 if k % 2 else 22)) for k, t in enumerate(BATIDAS)], (2.5, (0, 0, 6)), (BRITAR, O))},
        "rag": {"rotation": chaves((0, O), (.22, (-10, 0, 0)), *[(round(t + .06, 2), (22 if k % 2 else -26, 0, 5 if k % 2 else -5)) for k, t in enumerate(BATIDAS)], (2.45, (-8, 0, 0)), (BRITAR, O))},
        "chip_0": _lasca(0, ((.4, -62, 13, 9), (1.1, 150, 12, 11), (1.8, -24, 15, 8))), "chip_1": _lasca(1, ((.54, 38, 14, 12), (1.24, -110, 12, 9), (1.94, 76, 13, 10))), "chip_2": _lasca(2, ((.82, 100, 12, 8), (1.52, 12, 14, 13))),
        "chip_3": _lasca(3, ((.68, -140, 11, 10), (1.38, 60, 15, 8), (2.08, -80, 12, 9))), "chip_4": _lasca(4, ((.47, 5, 12, 10), (1.17, -38, 14, 13), (1.87, 122, 13, 9))),
        **{f"puff_{n}": _sopro(s, BRITAR, [(round(t, 2), .5, (4.6, 1, -1), (9.6 + k, 3.6, -3), 1.2 + .2 * k) for k, t in enumerate(BATIDAS[(s < 0)::5])]) for n, s in LADOS}}

    treme = [.6 + .07 * k for k in range(28)]                # da hora em que a carcaça começa a sacudir até o alívio
    forca = lambda t: min(1, (t - .5) / 1.6)
    alivio = [(2.55, O), (2.63, (0, 1.4, 0)), (2.8, O), (2.88, (0, .4, 0)), (2.98, O)]
    superaquecer = {                                         # a pressão sobe até o fim do mostrador, a carcaça incha e sacode, e a gaiola solta o vapor
        "needle": {"rotation": chaves((0, O), (.5, (0, 0, 20)), (1.4, (0, 0, 74)), *[(round(1.5 + .1 * k, 2), (0, 0, 78 if k % 2 else 70)) for k in range(15)], (3, (0, 0, 60)), (3.25, (0, 0, -34)), (3.55, (0, 0, -8)), (SUPERAQUECER, O))},
        "motor": {"rotation": retas((0, O), (.5, O), *[(round(t, 2), (0, 0, 1.5 * forca(t) * (1 if k % 2 else -1))) for k, t in enumerate(treme)], (2.56, O), (SUPERAQUECER, O)),
                  "scale": chaves((0, UM), (.6, UM), (2.2, (1.01, 1.07, 1.06)), (2.5, (1.01, 1.09, 1.08)), (2.63, (.99, .96, .97)), (2.85, (1, 1.02, 1.01)), (3.1, UM), (SUPERAQUECER, UM))},
        "core": {"scale": retas((0, UM), (.6, UM), *[(round(t, 2), (1.1 + .15 * forca(t) + .08 * (k % 2), 1.1 + .15 * forca(t) + .08 * (k % 2), 1)) for k, t in enumerate(treme)], (2.63, (.7, .7, 1)), (3, UM), (SUPERAQUECER, UM))},
        "flywheel": {"rotation": retas((0, O), (.5, (60, 0, 0)), (2.5, (1380, 0, 0)), (2.9, (1440, 0, 0)), (SUPERAQUECER - .01, (1440, 0, 0)), (SUPERAQUECER, O))},
        "tool": {"position": retas((0, O), (1, O), *[(round(t, 2), (.28 * forca(t) * (1 if k % 2 else -1), 0, 0)) for k, t in enumerate(treme) if 1 < t < 2.5], *alivio, (SUPERAQUECER, O))}, "piston": {"position": retas((0, O), *_menos(alivio), (SUPERAQUECER, O))},
        "rag": {"rotation": chaves((0, O), (1, (-6, 0, 0)), (2.5, (-8, 0, 0)), (2.66, (-48, 0, -6)), (2.9, (-34, 0, 5)), (3.1, (-22, 0, -3)), (3.4, (6, 0, 0)), (SUPERAQUECER, O))},
        **{f"puff_{n}": _sopro(s, SUPERAQUECER, [(t, .3, (4.7, 9.8, -.8), (8.9, 10.2, -1.6), .55 if t < 2.2 else .8) for t in ((1.3, 1.9, 2.24, 2.58, 2.92, 3.26) if s > 0 else (1.6, 2, 2.34, 2.68, 3.02))], 3) for n, s in LADOS}}

    para = 1.6                                               # em quanto tempo o volante perde o giro
    morre = [(round(.05 * k, 2), (.15 * (1 - .05 * k / 1.4) * (1 if k % 2 else -1), .2 * (1 - .05 * k / 1.4) * (-1 if k % 3 else 1), 0)) for k in range(28)]
    tique = [(1.4, O), (1.8, O), (1.86, (0, .9, 0)), (1.96, (0, .9, 0)), (2.06, O)]
    fraca = ((0, .26, 1), (.42, .62, .85), (.8, .98, .68), (1.16, 1.32, .5), (1.5, 1.6, .34))                    # o núcleo pisca cada vez menor, até apagar com o motor: (acende, apaga, tamanho). O `parado` encolhe ele 20 vezes
    apaga = [k for a, b, g in fraca for k in (((a - .01, UM),) if a else ()) + ((a, (20 * g, 20 * g, 20)), (b, (20 * g, 20 * g, 20)), (b + .01, UM))]
    desligar = {                                             # solta o gatilho: a tremedeira morre, o volante perde o giro, e o pistão dá o último tique
        "core": {"scale": retas(*apaga, (DESLIGAR, UM))},
        "trigger": {"rotation": retas((0, (0, 0, APERTO)), (.1, (0, 0, APERTO)), (.2, (0, 0, -3)), (.3, O), (DESLIGAR, O))},
        "flywheel": {"rotation": retas(*[(round(.1 * k, 2), (GIRO * (.1 * k - (.1 * k) ** 2 / (2 * para)), 0, 0)) for k in range(17)], (1.8, (GIRO * para / 2, 0, 0)), (1.92, (350, 0, 0)), (2.08, (364, 0, 0)), (2.2, (360, 0, 0)), (2.21, O), (DESLIGAR, O))},
        "tool": {"position": retas(*morre, *tique, (DESLIGAR, O))}, "piston": {"position": retas(*_menos(morre), *_menos(tique), (DESLIGAR, O))},
        "needle": {"rotation": chaves((0, (0, 0, PRESSAO)), (.3, (0, 0, PRESSAO * .92)), (1.2, (0, 0, PRESSAO * .3)), (1.8, (0, 0, 6)), (1.9, (0, 0, 16)), (2.2, O), (DESLIGAR, O))},
        "rag": {"rotation": chaves((0, (7, 0, 4)), (.5, (-5, 0, -3)), (1.1, (3, 0, 2)), (1.8, O), (1.92, (-18, 0, 0)), (2.2, (6, 0, 0)), (DESLIGAR, O))},
        "puff_left": _sopro(1, DESLIGAR, ((1.78, .65, ESCAPE, (5, 38, 5), 1.1),))}
    return {"parado": sempre(parado), "andar": sempre(parado), "ligada": sempre(ligada), "dar_partida": gesto(DAR_PARTIDA, dar_partida), "britar": gesto(BRITAR, britar), "superaquecer": gesto(SUPERAQUECER, superaquecer), "desligar": gesto(DESLIGAR, desligar)}


MOB = Mob(
    nome="britadeira", titulo={"pt_BR": "Britadeira", "en_US": "Jackhammer"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("desligada", "ligada"), repouso={"ligada": "ligada"}, fixo=True,
    faz="Ferramenta feita de um bloco motor, um pistão e barras de ferro: quebra os blocos em 3x3. Aqui ela fica em pé, de vitrine.",
    no_estado={"dar_partida": "ligada", "britar": "ligada", "superaquecer": "ligada"},
    acoes={"dar_partida": (DAR_PARTIDA, "minecraft:redstone"), "britar": (BRITAR, "minecraft:iron_pickaxe"), "superaquecer": (SUPERAQUECER, "minecraft:blaze_powder"), "desligar": (DESLIGAR, "minecraft:lever")},
    melhor={"dar_partida": .415, "britar": .446, "superaquecer": .737, "desligar": .752}, ovo=("#34373F", "#CCA03C"), caixa=(.6, 1.9), limites=(4, 3.5, 1.2), vida=10)
