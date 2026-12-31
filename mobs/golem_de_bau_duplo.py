"""Golem de Baú Duplo: o Golem de Baú depois de adulto. Um baú duplo inteiro, com quatro perninhas e uma tampa só, larga.

É a mesma madeira, os mesmos olhos e o mesmo fecho no lugar do nariz, mas com cara de gente grande: sobrancelhas grossas e um bigodão embaixo do fecho. As
sobrancelhas são da tampa, e descem quando ele pisca. Em cima da tampa vai a carga amarrada: um barril, a coberta azul e um bauzinho filhote,
que imita tudo o que ele faz. Do lado leva a lanterna e uma frigideira, e nas costas um bolso de couro. No estado `sentado` ele recolhe as pernas e encosta no
chão: parece um baú duplo de verdade, com sono. As três coisas que ele engole descansam escondidas lá dentro."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, passo, prisma, retas, sempre, silhueta
from .golem_de_bau import CARVALHO, CINTA, COVA, FOLHA, OLHO, OURO, _hera, _olho, boca as boca_do_bau, braco_de_ferro, cabo, diamante, guarda, lamina, lanterna, luva, maca, pao, parafuso, por_dentro, ripa, sapato, sola, tabuas, vara
from .tinta import COURO, FERRO, escuro, liso, onde

AZUL = [(28, 42, 92), (42, 66, 138), (62, 96, 182), (218, 214, 190)]
BIGODE = [(26, 18, 16), (46, 32, 26), (66, 48, 38), (88, 66, 52), (142, 128, 114)]
GRAMA = [(58, 98, 40), (84, 134, 54), (112, 166, 70)]
TERRA = [(74, 52, 36), (98, 70, 48), (122, 90, 62)]
LADOS = (("left", 1), ("right", -1))
PATAS = [(f"leg_{p}_{n}", s, f) for p, f in (("front", 1), ("back", -1)) for n, s in LADOS]     # (nome, lado, 1 na frente e -1 atrás)


# ---------- a pintura ----------

def rosto(estado):
    """Os dois olhos acesos, encostados na tampa, com a olheira de quem trabalha demais."""
    def pinta(t, lado, cubo):
        tabuas(topo=False)(t, lado, cubo)
        for x in (12, t.w - 19):
            _olho(t, x, 0, estado == "sentado")
            t.cor(CINTA[1], t.caixa(x + 1, 9, 5, 1))
    return pinta


def _dobradicas(t, lado, cubo):
    x, y, _ = onde(t, lado, cubo)
    t.tons(FERRO, 3 + (y > 11) - (abs(y - 11) < .5) * 2, (abs(abs(x) - 8.75) < .75) & (abs(y - 11) < 2))


def costas(t, lado, cubo):
    tabuas()(t, lado, cubo)
    _dobradicas(t, lado, cubo)
    _hera(t, [(1, 14), (3, 11), (7, 9), (10, 5), (9, 2), (11, 0)], ((0, 11), (3, 8), (6, 10), (8, 5), (11, 4), (7, 1)))


def tras_da_tampa(t, lado, cubo):
    tabuas()(t, lado, cubo)
    _dobradicas(t, lado, cubo)
    _hera(t, [(12, 7), (13, 4), (17, 3), (19, 1)], ((10, 4), (13, 1), (17, 3)))


def testa(t, lado, cubo):
    """A frente da tampa, com duas rachaduras de tanto bater."""
    tabuas()(t, lado, cubo)
    t.risco([(5, 2), (7, 2), (7, 4), (11, 4), (11, 3), (14, 3)], CINTA[0], CARVALHO[5])
    t.risco([(t.w - 16, 5), (t.w - 13, 5), (t.w - 13, 3), (t.w - 9, 3)], CINTA[0], CARVALHO[5])


def alto(t, lado, cubo):
    """As cordas que prendem a carga: quatro voltas de couro no alto da tampa."""
    tabuas()(t, lado, cubo)
    x, _, z = onde(t, lado, cubo)
    if lado not in ("east", "west"):
        t.tons(COURO, 2 + (lado == "up"), (abs(abs(x) - 4.25) < .5) | (abs(abs(x) - 10.25) < .5))


def pelos(t, lado, cubo):
    """O bigode e as sobrancelhas: fios castanhos, com um ou outro já grisalho."""
    fio = t.ruido(1.2, 5)
    t.tons(BIGODE, 1 + (fio > .5) + (lado == "up"))
    t.cor(BIGODE[4], (t.ruido(.7, 9) > .86) & (t.y > 0))
    t.cor(BIGODE[0], (t.y == t.h - 1) | (lado == "down"))


def pontas(t, lado, cubo):
    """As pontas do bigode: o mesmo castanho, lisas, sem fio grisalho nem contorno que corte a curva."""
    t.tons(BIGODE, 0 if lado == "down" else 1 + (t.ruido(1.2, 5) > .5) + (lado == "up"))


ROLO = (6, 17.6, 2.2)


def coberta(t, lado, cubo):
    """A coberta azul enrolada: o caracol nas pontas, a barra clara e as tiras de couro."""
    if lado in ("east", "west"):
        _, y, z = onde(t, lado, cubo)
        volta = np.hypot(y - ROLO[1], z - ROLO[2])
        t.tons(AZUL, np.select([volta < .6, volta < 1.2], [0, 2], 1))
        return
    t.tons(AZUL, 1 + (t.ruido(4, 2) > .5))
    t.cor(AZUL[3], (t.x == 1) | (t.x == t.w - 2))
    t.cor(AZUL[0], (t.x == 0) | (t.x == t.w - 1))
    t.tons(COURO, 2 + (lado == "up"), (abs(t.x - 4.5) < 1) | (abs(t.x - t.w + 5.5) < 1))


def aduela(t, lado, cubo):
    """As tábuas em pé do barril, com dois aros de ferro."""
    t.tons(CARVALHO, 2 + (t.ruido(1.5, 8) > .5))
    t.cor(CINTA[0], (t.x == 0) | (t.x == t.w - 1))
    t.tons(FERRO, 2 + (t.x > t.w // 3), (t.y == 2) | (t.y == t.h - 3))


def tampo(t, lado, cubo):
    """O tampo do barril: tábuas claras, a rolha no meio e a beira escura."""
    t.tons(CARVALHO, 4 + (t.ruido(6, 1.5) > .55) - (t.y % 3 == 2) * 2)
    t.cor(CINTA[1], t.beira() == 0)
    t.cor(CINTA[0], t.caixa(t.w // 2 - 1, t.h // 2 - 1, 2, 2))


def carinha(t, lado, cubo):
    """O filhote: dois olhinhos de dois pontos, iguais aos do grande."""
    tabuas(1, cinta=False)(t, lado, cubo)
    for x in (2, t.w - 4):
        t.cor(COVA, t.caixa(x - 1, 0, 4, 4))
        t.cor(OLHO[2], t.caixa(x, 0, 2, 3), True)
        t.cor(OLHO[3], t.caixa(x, 0, 1, 1), True)


def bolso(t, lado, cubo):
    """O bolso de couro das costas: a aba com a costura clara e a fivela."""
    t.tons(COURO, 3 + (t.ruido(4) > .55) + (lado == "up") - (lado == "down") * 2)
    t.cor(COURO[0], t.beira() == 0)
    if lado == "south":
        t.cor(COURO[0], t.y == 5)
        t.tons(COURO, 6, (t.y == 4) & (t.x % 2 == 0) & (t.beira() > 0))
        t.tons(FERRO, 5, t.caixa(t.w // 2 - 1, 4, 3, 3))
        t.cor(COURO[0], t.caixa(t.w // 2, 5, 1, 1))


def narigao(t, lado, cubo):
    """O fecho, maior que o do pequeno, com o buraco da chave no meio."""
    t.tons(FERRO, 5 + (t.y < 2) - (t.y > t.h - 3) - (lado == "down"))
    t.cor(FERRO[2], t.beira() == 0)
    if lado == "north":
        t.cor(COVA, t.caixa(2, 4, 2, 2) | t.caixa(2, 6, 2, 1) & (t.x == 2))


def frigideira(t, lado, cubo):
    """Ferro preto, com o fundo mais claro de tanto uso."""
    t.tons(FERRO, 1 + (t.beira() > 0) + (t.beira() > 1))
    t.cor((34, 32, 34), t.beira() == 0)


def bloco(t, lado, cubo):
    """Um bloquinho de grama."""
    r = t.grao()
    t.tons(TERRA, 1 + (r > .6) - (r < .2))
    if lado == "up":
        t.tons(GRAMA, 1 + (r > .5) - (r < .15))
    elif lado != "down":
        t.tons(GRAMA, 1 + (r > .5), t.y < 1 + (t.x % 3 == 0))


esmeralda, ouro = liso([(20, 96, 44), (36, 160, 76), (120, 226, 146)], 1), liso(OURO, 3, .6, 2)
livro, cenoura, rama = liso([(74, 30, 88), (112, 48, 128), (158, 84, 170)], 1), liso([(166, 82, 18), (222, 120, 30), (246, 158, 60)], 1), liso(FOLHA, 2)


# ---------- o corpo ----------

def corpo(estado="de_pe"):
    madeira, miuda = tabuas(), tabuas(1, cinta=False)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 4.25, 0), [
            c(madeira, [-13, 3.5, -5.5], [26, 7.5, 11], north=rosto(estado), south=costas, up=boca_do_bau, down=tabuas(-2)),
            # o que ele leva, que só aparece com a tampa aberta
            detalhe(c(pao, [-10.75, 11, -2.75], [4, 1.25, 2], [0, 20, 0])), detalhe(c(maca, [-8.5, 11, .75], [1.75, 1.75, 1.75])), detalhe(c(livro, [-5.25, 11, -1.5], [2.5, 1, 3.25], [0, -16, 0])),
            detalhe(c(ouro, [2, 11, -3.25], [3, 1, 1.5], [0, -24, 0])), detalhe(c(diamante, [6.75, 11, -.25], [2, 1.75, 2], [0, 40, 0])), detalhe(c(esmeralda, [3.25, 11, .75], [1.5, 2, 1.5], [0, 18, 0])), detalhe(c(ouro, [8.25, 11, -3], [3, 1, 1.5], [0, 30, 0])),
            c(vara, [13.65, 5.5, 3.75], [1, 14, 1]), silhueta(c(vara, [14.65, 18.5, 3.75], [3.5, 1, 1])), *[detalhe(c(braco_de_ferro, [13, y, 3.5], [1.9, 1, 1.5])) for y in (6.5, 9.25)],
            c(bolso, [-5, 4.25, 5.5], [10, 5.5, 2.25]), detalhe(c(braco_de_ferro, [-14.25, 9.5, 3], [1.25, .75, .75]))]),
        osso("lid", "body", (0, 11, 5.5), [
            c(madeira, [-13.5, 11, -6], [27, 4, 12], north=testa, south=tras_da_tampa, down=por_dentro), c(alto, [-12.5, 15, -5], [25, 1.25, 10]), silhueta(c(narigao, [-1.5, 8.5, -7.25], [3, 4.5, 1.25])),
            *[silhueta(par(s, pelos, [2.9, 11.6, -6.9], [5, 1.4, 1.1], [0, 0, 8])) for s in (1, -1)]]),
        osso("barrel", "lid", (-7.25, 16.25, .25), prisma(aduela, (-7.25, 19.5, .25), 3.4, 6.5, tampa=tampo)),
        osso("bedroll", "lid", (6, 16.25, 2.2), [c(coberta, [k * .06 + .75, ROLO[1] - 1.6, ROLO[2] - .92], [10.5 - k * .12, 3.2, 1.84], k and [60 * k, 0, 0], ROLO) for k in (0, 1, 2)]),
        osso("baby", "lid", (6, 16.25, -2), [silhueta(c(miuda, [3.75, 16.25, -4], [4.5, 2.5, 3.5], north=carinha, up=boca_do_bau))]),
        osso("baby_lid", "baby", (6, 18.75, -.5), [silhueta(c(miuda, [3.5, 18.75, -4.25], [5, 1.5, 4], down=por_dentro)), detalhe(c(ouro, [5.5, 18.25, -4.75], [1, 1.25, .5]))]),
        osso("lantern", "body", (17.15, 18.5, 4.25), [
            silhueta(c(escuro(), [16.9, 17.25, 4], [.5, 1.25, .5])), c(braco_de_ferro, [16.15, 16.5, 3.25], [2, .75, 2]), c(lanterna, [15.9, 13.25, 3], [2.5, 3.25, 2.5])]),
        osso("pan", "body", (-13.9, 9.9, 3.4), [detalhe(c(vara, [-14.15, 6.9, 3.15], [.5, 3.25, .5])), silhueta(c(frigideira, [-14.25, 3.9, 1.9], [.75, 3, 3]))]),
        # o bigode: cada lado sai de baixo do nariz, cai, e a ponta vira para cima
        *[osso(f"mustache_{n}", "body", (.5 * s, 7.4, -5.6), [
            silhueta(par(s, pelos, [-.1, 5.6, -6.8 - .02 * s], [4.8, 2.4, 1.4], [0, 0, 12])),
            silhueta(par(s, pontas, [3.48, 5.55, -6.6], [2.95, 1.7, 1.2], [0, 0, -14])), silhueta(par(s, pontas, [5.62, 6.66, -6.45], [2.25, 1.1, 1], [0, 0, -52]))]) for n, s in LADOS],
        osso("item_0", "body", (0, 7.25, 0), [
            detalhe(c(lamina, [-1.25, 6.5, -.3], [6.5, 1.5, .6])), detalhe(c(guarda, [-2.25, 5.5, -.5], [1, 3.5, 1])), detalhe(c(cabo, [-5.25, 6.75, -.3], [3, 1, .6]))]),
        osso("item_1", "body", (-7, 7.25, 0), [detalhe(c(bloco, [-8.75, 5.5, -1.75], [3.5, 3.5, 3.5]))]),
        osso("item_2", "body", (7, 7.25, 0), [detalhe(c(cenoura, [4.5, 6.7, -.75], [4, 1.5, 1.5])), detalhe(c(rama, [8.5, 6.25, -1], [2, 2, 2]))]),
        *[osso(f"arm_{n}", "body", (13.5 * s, 8.25, -1.5), [
            par(s, ripa, [13.5, 4.75, -3], [2, 4.5, 3]), par(s, luva, [13.4, 3, -3.25], [2.5, 2, 3.5]), silhueta(par(s, parafuso, [12.7, 7.5, -2.25], [3.2, 1.5, 1.5]))], (0, 0, -5 * s)) for n, s in LADOS],
        *[osso(n, "root", (8.75 * s, 4.25, -3 * f), [par(s, ripa, [7.5, 1.5, -4.4 if f > 0 else 1.6], [2.5, 3.25, 2.8]), par(s, sapato, [7, 0, -5.25 if f > 0 else .5], [3.5, 1.75, 4.25], down=sola)]) for n, s, f in PATAS]]


# ---------- como se mexe ----------

SENTAR, LEVANTAR, MOSTRAR, GUARDAR = 1.6, 1.5, 3.0, 3.2
O, UM = (0, 0, 0), (1, 1, 1)
PASSO = 95
BAIXO = -3.4                                                 # sentado, o baú encosta no chão e engole as pernas
OLHA = ["q.target_x_rotation * 0.3", "math.clamp(q.target_y_rotation, -40, 40) * 0.3", 0]     # largo assim, ele vira pouco: as pernas ficam onde estão


def _balanco(dura, *batidas, forca=1):
    """O que está pendurado e o que está amarrado em cima, depois de cada batida no chão."""
    def solto(eixo, quanto, atraso):
        passos = []
        for t in batidas:
            passos += [(t + atraso, quanto), (t + atraso + .2, -.6 * quanto), (t + atraso + .4, .25 * quanto)]
        return chaves((0, O), *[(t, tuple(v * forca * (e == eixo) for e in "xyz")) for t, v in passos], (max(t for t, _ in passos) + .15, O), (dura, O))
    pulo = lambda alto: chaves((0, O), *[p for t in batidas for p in ((t, O), (t + .1, (0, alto * forca, 0)), (t + .22, O))], (dura, O))
    return {"lantern": {"rotation": solto("x", 18, .08)}, "pan": {"rotation": solto("x", -22, .1)}, **{f"mustache_{n}": {"rotation": solto("z", 14 * s, .05)} for n, s in LADOS}, "barrel": {"position": pulo(.7)}, "bedroll": {"position": pulo(.4)}, "baby": {"position": pulo(1.1)}}


def movimentos():
    pisca = "math.max(0, math.sin(q.anim_time * 85) - 0.965)"
    parado = {                                               # pesado: arfa devagar, pisca descendo a tampa, e o filhote pisca logo depois
        "body": {"rotation": OLHA, "position": [0, onda(.2, 110, 0, .2), 0]}, "lid": {"rotation": [f"{pisca} * 445", 0, 0]},
        "baby": {"rotation": [0, onda(5, 55), 0]}, "baby_lid": {"rotation": ["math.max(0, math.sin(q.anim_time * 85 - 40) - 0.965) * -700", 0, 0]},
        **{f"arm_{n}": {"rotation": [onda(3, 110, 40), 0, onda(-2 * s, 110, 0, -2 * s)]} for n, s in LADOS},
        "lantern": {"rotation": [onda(4, 95, 30), 0, onda(5, 130)]}, "pan": {"rotation": [onda(4, 105, 90), 0, 0]}, **{f"mustache_{n}": {"rotation": [0, 0, f"math.max(0, math.sin(q.anim_time * 62) - 0.8) * math.sin(q.anim_time * 1400) * {45 * s}"]} for n, s in LADOS}}
    andar = {                                                # trote curto de burrinho: a pata da frente de um lado com a de trás do outro, e a carga sacudindo
        "body": {"position": [0, f"math.abs({passo(.6, 0, PASSO)})", 0], "rotation": [passo(2, 40, PASSO * 2), passo(2.5, 0, PASSO), passo(2.5, 0, PASSO)]},
        **{n: {"rotation": [passo(30 * s * f, 0, PASSO), 0, 0], "position": [0, f"math.max(0, {passo(1.1 * s * f, -90, PASSO)})", 0]} for n, s, f in PATAS},
        **{f"arm_{n}": {"rotation": [passo(-20 * s, 0, PASSO), 0, 0]} for n, s in LADOS},
        "lid": {"rotation": [f"math.min(0, {passo(4, 30, PASSO * 2)})", 0, 0]}, "barrel": {"rotation": [0, 0, passo(2.5, 40, PASSO)]}, "bedroll": {"position": [0, f"math.abs({passo(.15, 40, PASSO)})", 0]},
        "baby": {"position": [0, f"math.abs({passo(.6, 60, PASSO)})", 0]}, "lantern": {"rotation": [passo(10, 60, PASSO), 0, passo(5, 20, PASSO)]}, "pan": {"rotation": [passo(12, 90, PASSO), 0, 0]},
        **{f"mustache_{n}": {"rotation": [0, 0, passo(6 * s, 60, PASSO * 2)]} for n, s in LADOS}}
    sentado = {                                              # um baú duplo com sono: só respira
        "body": {"position": [0, BAIXO, 0], "rotation": [0, 0, 0]}, "lid": {"rotation": [onda(.6, 50, 180, 1.5), 0, 0]}, **{n: {"position": [0, .7, 0]} for n, *_ in PATAS},
        **{f"arm_{n}": {"rotation": [-22, 0, onda(-1 * s, 50, 0, 3 * s)]} for n, s in LADOS}, "baby": {"rotation": [0, 0, onda(1.5, 50)]}, "baby_lid": {"rotation": [onda(-3, 50, 40, -3), 0, 0]},
        "lantern": {"rotation": [onda(2, 70), 0, onda(3, 95)]}, "pan": {"rotation": [onda(2, 60), 0, 0]}, **{f"mustache_{n}": {"rotation": [0, 0, onda(4 * s, 50, 180)]} for n, s in LADOS}}

    def patas(*passos):
        """As quatro patas, espelhadas: (tempo, giro, lugar), com o giro escrito para a da frente do lado esquerdo."""
        return {n: {"rotation": chaves(*[(t, (g[0] * f, g[1] * s, g[2] * s)) for t, g, _ in passos]), "position": chaves(*[(t, a) for t, _, a in passos])} for n, s, f in PATAS}

    def bracos(*passos):
        return {f"arm_{n}": {"rotation": chaves(*[(t, (g[0], g[1] * s, g[2] * s)) for t, g in passos])} for n, s in LADOS}
    # `sentar` toca por cima da pose sentada: cada número é o quanto falta para ela
    sentar = {                                               # um pulinho de patas abertas, e despenca: a tampa bate e a carga toda sobe
        "body": {"position": chaves((0, (0, -BAIXO, 0)), (.2, (0, -BAIXO + 2, 0)), (.42, (0, 1.2, 0)), (.52, O), (.66, (0, .5, 0)), (.78, O), (SENTAR, O)), "rotation": chaves((0, O), (.2, (-5, 0, 0)), (.42, (3, 0, 0)), (.56, O), (SENTAR, O)),
                 "scale": chaves((0, UM), (.44, UM), (.54, (1.03, .93, 1.05)), (.68, (.99, 1.03, .99)), (.82, UM), (SENTAR, UM))},
        **patas((0, O, (0, -.7, 0)), (.2, (-24, 0, 14), (0, 1, 0)), (.42, (-10, 0, 6), (0, -.2, 0)), (.55, O, O), (SENTAR, O, O)),
        **bracos((0, (22, 0, -3)), (.2, (6, 0, -52)), (.42, (0, 0, -60)), (.6, (18, 0, -10)), (.85, O), (SENTAR, O)),
        "lid": {"rotation": chaves((0, (-1.5, 0, 0)), (.2, (-4, 0, 0)), (.44, (-3, 0, 0)), (.58, (-16, 0, 0)), (.72, (3, 0, 0)), (.86, (-3, 0, 0)), (1, O), (SENTAR, O))},
        "baby_lid": {"rotation": chaves((0, (3, 0, 0)), (.55, O), (.66, (-34, 0, 0)), (.84, (3, 0, 0)), (1, O), (SENTAR, O))}, **_balanco(SENTAR, .52)}
    ficar_de_pe = {                                          # treme, faz força, e as quatro patas empurram ele para cima de uma vez
        "body": {"position": chaves((0, (0, BAIXO, 0)), (.3, (0, BAIXO, 0)), (.42, (0, BAIXO, 0)), (.62, (0, 1.6, 0)), (.8, (0, -.5, 0)), (.95, O), (LEVANTAR, O)), "rotation": chaves((0, O), (.1, (0, 0, 1.2)), (.2, (0, 0, -1.2)), (.3, (0, 0, 1.2)), (.42, O), (.62, (-4, 0, 0)), (.8, (2, 0, 0)), (.95, O), (LEVANTAR, O))},
        **patas((0, O, (0, .7, 0)), (.42, O, (0, .7, 0)), (.62, O, (0, .6, 0)), (.76, O, O), (LEVANTAR, O, O)),
        **bracos((0, (-22, 0, 3)), (.42, (-34, 0, 6)), (.62, (-10, 0, -48)), (.85, (0, 0, -8)), (1.05, O), (LEVANTAR, O)),
        "lid": {"rotation": chaves((0, (1.5, 0, 0)), (.42, (3, 0, 0)), (.64, (-9, 0, 0)), (.8, (4, 0, 0)), (.95, O), (LEVANTAR, O))}, "baby_lid": {"rotation": chaves((0, (-3, 0, 0)), (.42, (2, 0, 0)), (.66, (-28, 0, 0)), (.84, (2, 0, 0)), (1, O), (LEVANTAR, O))}, **_balanco(LEVANTAR, .78)}
    mostrar = {                                              # se inclina para você e escancara a tampa; o filhote abre a dele também
        "body": {"rotation": chaves((0, O), (.28, (-5, 0, 0)), (.7, (15, 0, 0)), (.9, (12, 0, 0)), (1.95, (13, 0, 0)), (2.2, (-3, 0, 0)), (2.45, (1, 0, 0)), (2.65, O), (MOSTRAR, O)), "position": chaves((0, O), (.28, (0, -.4, .4)), (.7, (0, .5, -.8)), (1.95, (0, .5, -.8)), (2.2, (0, .4, 0)), (2.4, O), (MOSTRAR, O))},
        "lid": {"rotation": chaves((0, O), (.28, (3, 0, 0)), (.74, (-102, 0, 0)), (.94, (-92, 0, 0)), (1.9, (-95, 0, 0)), (2.15, (-55, 0, 0)), (2.32, (5, 0, 0)), (2.46, (-6, 0, 0)), (2.6, O), (MOSTRAR, O))},
        "baby": {"rotation": chaves((0, O), (.9, (0, 0, 0)), (1.1, (0, 0, 8)), (1.3, (0, 0, -8)), (1.5, O), (MOSTRAR, O))}, "baby_lid": {"rotation": chaves((0, O), (.9, O), (1.15, (-62, 0, 0)), (1.8, (-58, 0, 0)), (2, O), (MOSTRAR, O))},
        **bracos((0, O), (.28, (10, 0, 4)), (.7, (-20, 0, -72)), (.9, (-20, 0, -60)), (1.9, (-20, 0, -64)), (2.2, (0, 0, -20)), (2.45, O), (MOSTRAR, O)),
        "lantern": {"rotation": chaves((0, O), (.28, (6, 0, 0)), (.7, (-24, 0, 0)), (.95, (-8, 0, 0)), (1.3, (-15, 0, 0)), (1.95, (-13, 0, 0)), (2.2, (10, 0, 4)), (2.45, (-6, 0, -3)), (2.7, O), (MOSTRAR, O))},
        "pan": {"rotation": chaves((0, O), (.7, (-26, 0, 0)), (.95, (-6, 0, 0)), (1.3, (-16, 0, 0)), (1.95, (-13, 0, 0)), (2.25, (10, 0, 0)), (2.5, (-5, 0, 0)), (2.7, O), (MOSTRAR, O))},
**{f"mustache_{n}": {"rotation": chaves((0, O), (.7, (0, 0, -16 * s)), (.95, (0, 0, 14 * s)), (1.95, (0, 0, 12 * s)), (2.35, (0, 0, -10 * s)), (2.65, O), (MOSTRAR, O))} for n, s in LADOS}}

    entra = (.75, 1.1, 1.45)                                 # quando cada coisa cai lá dentro

    def voo(k, lado):
        """Vem de longe, passa por cima da beira e entra encolhendo, para caber quando a tampa fecha."""
        t = entra[k]
        giro = (0, 0, -720) if k == 0 else (-540, 0, 0) if k == 1 else (0, 540, 0)
        lugar = [(t - .5, (lado * .5, 7, -34)), (t - .38, (lado * .35, 14, -24)), (t - .26, (lado * .2, 17, -15)), (t - .13, (lado * .1, 13, -6)), (t - .04, (0, 7.5, -1)), (t + .06, O)]
        return {"position": retas((0, O), (t - .51, O), *lugar, (GUARDAR, O)), "rotation": retas((0, O), (t - .5, tuple(-v for v in giro)), (t + .06, O), (GUARDAR, O)),
                "scale": retas((0, UM), (t - .51, UM), (t - .5, (.3, .3, .3)), (t - .36, UM), (t - .04, UM), (t + .05, (.3, .3, .3)), (t + .06, UM), (GUARDAR, UM))}
    solavanco = [p for t in entra for p in ((t - .06, O), (t + .06, (0, -.7, .4)), (t + .18, O))]
    guardar_tudo = {                                         # abre o bocão e as coisas entram uma atrás da outra; fecha, mastiga, incha e solta um arroto
        "body": {"rotation": chaves((0, O), (.14, (3, 0, 0)), (.4, (-9, 0, 0)), (1.5, (-9, 0, 0)), (1.64, (5, 0, 0)), (1.8, O), (2.45, (3, 0, 0)), (2.6, (-6, 0, 0)), (2.85, O), (GUARDAR, O)), "position": chaves((0, O), *solavanco, (1.64, (0, -.6, .6)), (1.8, O), (GUARDAR, O)),
                 "scale": chaves((0, UM), (1.7, UM), (1.85, (1.05, .92, 1.06)), (2, (.97, 1.06, .96)), (2.15, (1.04, .95, 1.05)), (2.3, (.98, 1.03, .98)), (2.42, UM), (GUARDAR, UM))},
        "lid": {"rotation": chaves((0, O), (.14, (3, 0, 0)), (.42, (-66, 0, 0)), (.75, (-70, 0, 0)), (1.1, (-64, 0, 0)), (1.5, (-70, 0, 0)), (1.6, (5, 0, 0)), (1.72, O), (1.85, (3, 0, 0)), (2, (-6, 0, 0)), (2.15, (3, 0, 0)), (2.3, (-3, 0, 0)), (2.45, (2, 0, 0)), (2.6, (-18, 0, 0)), (2.78, (3, 0, 0)), (2.92, O), (GUARDAR, O))},
        "baby_lid": {"rotation": chaves((0, O), (1.75, O), (1.9, (-24, 0, 0)), (2.05, O), (2.7, O), (2.82, (-36, 0, 0)), (3, O), (GUARDAR, O))},
        "item_0": voo(0, 0), "item_1": voo(1, 24), "item_2": voo(2, -24),
        **bracos((0, O), (.4, (-40, 0, -40)), (1.5, (-46, 0, -46)), (1.66, (12, 0, -8)), (1.9, (-24, 0, 8)), (2.05, (-20, 0, -30)), (2.2, (-24, 0, 8)), (2.45, (-10, 0, -10)), (2.75, O), (GUARDAR, O)),
        **{o: v for o, v in _balanco(GUARDAR, 1.62, forca=.8).items() if o != "baby" and "mustache" not in o},
        **{f"mustache_{n}": {"rotation": chaves((0, O), (.42, (0, 0, 16 * s)), (1.5, (0, 0, 16 * s)), *[(1.7 + .15 * k, (0, 0, 13 * s * (-1) ** k)) for k in range(6)], (2.6, (0, 0, 22 * s)), (2.9, O), (GUARDAR, O))} for n, s in LADOS}}
    return {"parado": sempre(parado), "andar": sempre(andar), "sentado": sempre(sentado), "sentar": gesto(SENTAR, sentar), "ficar_de_pe": gesto(LEVANTAR, ficar_de_pe), "mostrar": gesto(MOSTRAR, mostrar), "guardar_tudo": gesto(GUARDAR, guardar_tudo)}


MOB = Mob(
    nome="golem_de_bau_duplo", titulo={"pt_BR": "Golem de Baú Duplo", "en_US": "Double Chest Golem"}, corpo=corpo, movimentos=movimentos, estados=("de_pe", "sentado"), repouso={"sentado": "sentado"},
    faz="O Golem de Baú depois de adulto, de bigode e tudo: quatro patas e espaço de baú duplo. Leva até um bauzinho filhote em cima. Sentado, parece um baú duplo de verdade.", no_estado={"sentar": "sentado"},
    acoes={"sentar": (SENTAR, "minecraft:stick"), "ficar_de_pe": (LEVANTAR, "minecraft:lead"), "mostrar": (MOSTRAR, "minecraft:chest"), "guardar_tudo": (GUARDAR, "minecraft:hopper")},
    melhor={"sentar": .13, "ficar_de_pe": .42, "mostrar": .5, "guardar_tudo": .26},
    componentes={"minecraft:inventory": {"container_type": "container", "inventory_size": 54}},     # 54 espaços, como o baú duplo: sem item de ação na mão, tocar nele abre
    ovo=("#9A7742", "#2A428A"), caixa=(1.6, 1.1), limites=(5, 3.4, 1.4), vida=50)
