"""Golem de Baú: um baú de carvalho com duas perninhas, que anda atrás de você levando as suas coisas.

A tampa é o alto da cabeça e abre como boca, o fecho é o nariz, e os olhos ficam logo embaixo dela: quando ele pisca, é a tampa que desce. Leva a coberta
enrolada em cima da tampa, a lanterna numa vara e a chave num cordão. No estado `sentado` fica quietinho no chão, de pernas esticadas e olhos meio fechados:
`POSE` é essa pose, e sentar e ficar de pé saem dela. A espada que ele engole descansa escondida dentro do baú."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import COURO, FERRO, FOGO, MADEIRA, chapa, escuro, liso, onde

CARVALHO = [(70, 50, 28), (98, 72, 40), (128, 96, 52), (154, 119, 66), (176, 140, 82), (196, 162, 102), (216, 186, 128)]
CINTA = [(30, 21, 16), (52, 36, 24), (76, 53, 32), (102, 74, 44)]
OLHO = [(14, 58, 72), (34, 148, 164), (92, 224, 224), (222, 255, 250)]
COBERTA = [(92, 28, 34), (138, 42, 44), (182, 64, 54), (232, 214, 178)]
OURO = [(112, 68, 16), (168, 108, 24), (214, 152, 40), (244, 196, 66), (254, 226, 118)]
FOLHA = [(28, 64, 30), (46, 98, 42), (76, 136, 54), (116, 174, 76)]
COVA = (22, 16, 15)
REMENDO = [(176, 150, 104), (214, 194, 150), (236, 222, 184)]              # uma tábua de bétula, mais nova que o resto
LADOS = (("left", 1), ("right", -1))


def _moldura(t, topo=True):
    """A cinta escura em volta de cada face do baú, com um prego em cada canto."""
    b = t.beira()
    dentro = (b == 1) & (topo | (t.y > 1))
    t.cor(CINTA[2], dentro)
    t.cor(CINTA[3], dentro & (t.y == 1))
    for x in (1, t.w - 2):
        for y in (1,) * topo + (t.h - 2,):
            t.cor(FERRO[5], t.caixa(x, y, 1, 1))
    t.cor(CINTA[0], b == 0)


def tabuas(tom=0, cinta=True, topo=True):
    """Tábuas de carvalho deitadas, com a fresta entre elas e uma emenda aqui e ali."""
    def pinta(t, lado, cubo):
        fio = t.ruido(8, 1.3)
        i = 3 + tom + (fio > .6) - (fio < .28) + (lado == "up") - (lado == "down")
        t.tons(CARVALHO, i)
        t.tons(CARVALHO, i + 1, (t.y % 5 == 0) & (fio > .45))                  # a quina de cada tábua pega luz
        t.tons(CARVALHO, 1 + tom, (t.y % 5 == 4) | ((t.x + 9 * (t.y // 5)) % 17 == 8))
        if cinta and min(t.w, t.h) >= 8:
            _moldura(t, topo)
        elif min(t.w, t.h) >= 3:
            t.cor(CINTA[0], t.beira() == 0)
    return pinta


def _olho(t, x, y, sono):
    """Uma cova redonda com a luz dentro e o brilho no canto. Com sono, a pálpebra de madeira desce até o meio."""
    def redondo(x, y, n): return t.caixa(x, y, n, n) & ~(((t.x == x) | (t.x == x + n - 1)) & ((t.y == y) | (t.y == y + n - 1)))
    t.cor(COVA, redondo(x, y, 7))
    t.tons(CARVALHO, 5, t.caixa(x + 1, y + 7, 5, 1))                           # a beira de baixo da cova pega luz
    luz = redondo(x + 1, y + 1, 5)
    if sono:
        t.tons(CARVALHO, 2, luz & (t.y < y + 3))
        luz &= t.y > y + 3
    t.tons(OLHO, 2 - (t.y == y + 5), luz, luz=True)
    if not sono:
        t.cor(OLHO[3], t.caixa(x + 2, y + 1, 2, 2), True)


def rosto(estado):
    """A frente do baú: só os dois olhos acesos, encostados na tampa. O nariz é o fecho, que é da tampa."""
    def pinta(t, lado, cubo):
        tabuas(topo=False)(t, lado, cubo)
        for x in (3, 16):
            _olho(t, x, 0, estado == "sentado")
    return pinta


def testa(t, lado, cubo):
    """A tampa pela frente e pelo lado da lanterna: a rachadura sai do meio, passa por baixo do remendo e vira a quina."""
    tabuas()(t, lado, cubo)
    t.risco([(5, 2), (7, 2), (7, 3), (10, 3), (10, 4), (11, 4), (11, 2), (14, 2), (14, 3), (27, 3)] if lado == "north" else
            [(0, 3), (2, 3), (2, 4), (5, 4), (5, 2), (8, 2), (8, 3), (11, 3)], CINTA[0], CARVALHO[5])


def remendo(t, lado, cubo):
    """Uma tábua mais nova que o resto, com um prego de ferro em cada ponta."""
    t.tons(REMENDO, 1 + (t.y == 1) - (t.y == 3))
    t.cor(CINTA[0], t.beira() == 0)
    if lado == "north":
        for x in (2, t.w - 3):
            t.cor(FERRO[1], t.caixa(x, 2, 1, 1))
            t.cor(FERRO[6], t.caixa(x, 1, 1, 1))


def _hera(t, caule, folhas):
    """Um ramo de hera, como o do golem de ferro: o caule escuro e as folhas de três pontos, com a luz em cima."""
    t.cor(FOLHA[0], t.forma(caule, True))
    for x, y in folhas:
        t.cor(FOLHA[1], t.caixa(x, y, 3, 3) & ~t.caixa(x, y + 2, 1, 1))
        t.cor(FOLHA[2], t.caixa(x, y, 3, 2) & ~t.caixa(x + 2, y + 1, 1, 1))
        t.cor(FOLHA[3], t.caixa(x, y, 2, 1))


def _dobradica(t, lado, cubo):
    """As duas dobradiças de ferro, que passam da tampa para o baú."""
    x, y, _ = onde(t, lado, cubo)
    ferro = (abs(abs(x) - 3.75) < .75) & (abs(y - 11) < 2)
    t.tons(FERRO, 3 + (y > 11) - (abs(y - 11) < .5) * 2, ferro)


def costas(t, lado, cubo):
    """A hera nasce no canto de baixo, sobe entre as dobradiças e continua na tampa."""
    tabuas()(t, lado, cubo)
    _dobradica(t, lado, cubo)
    _hera(t, [(1, 14), (3, 11), (8, 10), (12, 6), (11, 3), (13, 0)], ((0, 11), (3, 8), (7, 11), (9, 6), (13, 6), (9, 2)))


def tras_da_tampa(t, lado, cubo):
    tabuas()(t, lado, cubo)
    _dobradica(t, lado, cubo)
    _hera(t, [(14, 7), (15, 4), (18, 3), (19, 0)], ((12, 4), (15, 1), (18, 3)))


def alto_da_tampa(t, lado, cubo):
    """As duas tiras de couro que prendem a coberta: dão a volta no alto da tampa, com a fivela de ferro na frente."""
    tabuas()(t, lado, cubo)
    x, _, z = onde(t, lado, cubo)
    if lado not in ("east", "west"):
        t.tons(COURO, 2 + (lado == "up"), abs(abs(x) - 2.25) < .5)
    if lado == "up":
        fivela = (abs(abs(x) - 2.25) < 1) & (abs(z + 2.75) < 1)
        t.tons(FERRO, 5 - (z > -2.5), fivela)
        t.cor(COURO[1], fivela & (abs(abs(x) - 2.25) < .5) & (abs(z + 2.75) < .5))


def por_dentro(t, lado, cubo):
    """O forro da tampa: madeira escura, que só aparece com ela aberta."""
    tabuas(-2)(t, lado, cubo)
    t.tons(CARVALHO, 0, t.beira() == 2)


def boca(t, lado, cubo):
    """O baú aberto visto de cima: a beira de madeira, a parede do fundo e o escuro lá dentro, com o brilho de umas moedas."""
    tabuas(1)(t, lado, cubo)
    dentro = t.beira() >= 2
    t.cor(COVA, dentro)
    t.tons(CARVALHO, (t.y == 2).astype(int), dentro & (t.y < 5))
    t.tons(OURO, 2 + (t.grao() > .5), dentro & (t.beira() > 3) & (t.y > 6) & (t.ruido(1.5) > .8))


def fecho(t, lado, cubo):
    """O fecho de ferro com o buraco da chave: o nariz dele."""
    t.tons(FERRO, 5 + (t.y < 2) - (t.y > t.h - 3) - (lado == "down"))
    t.cor(FERRO[2], t.beira() == 0)
    if lado == "north":
        t.cor(COVA, t.caixa(1, 3, 2, 2))


ROLO = (0, 17.6, 2.2)                                         # o miolo da coberta: as três caixas do rolo giram em volta dele


def coberta(t, lado, cubo):
    """A coberta enrolada: o caracol nas pontas, a barra clara e as duas tiras de couro."""
    if lado in ("east", "west"):
        _, y, z = onde(t, lado, cubo)
        volta = np.hypot(y - ROLO[1], z - ROLO[2])
        t.tons(COBERTA, np.select([volta < .6, volta < 1.2], [0, 2], 1))
        return
    t.tons(COBERTA, 1 + (t.ruido(4, 2) > .5))
    t.cor(COBERTA[3], (t.x == 1) | (t.x == t.w - 2))
    t.cor(COBERTA[0], (t.x == 0) | (t.x == t.w - 1))
    t.tons(COURO, 2 + (lado == "up"), (abs(t.x - 4.5) < 1) | (abs(t.x - t.w + 5.5) < 1))


def lanterna(t, lado, cubo):
    """A grade de ferro e a chama acesa atrás do vidro."""
    if lado in ("up", "down"):
        t.tons(FERRO, 1 + (lado == "up"))
        return
    t.tons(FOGO, 3 + (abs(t.x - (t.w - 1) / 2) < 1) + (t.y > 2) - (t.y > 4), luz=True)
    t.cor(FERRO[1], t.beira() == 0)


def argola(t, lado, cubo):
    """A cabeça da chave: o furo é pintado, da cor da sombra na madeira."""
    t.tons(OURO, 3 - (t.y > t.h - 2))
    if lado == "north":
        t.cor(CARVALHO[1], (t.beira() >= 1) & (t.y < 3))


def ripa(t, lado, cubo):
    """Uma ripa de carvalho dos braços e das pernas, com o fio em pé e a braçadeira de ferro rebitada em cima."""
    fio = t.ruido(1.4, 7)
    t.tons(CARVALHO, 3 + (fio > .55) - (fio < .25) + (lado == "up") - (lado == "down"))
    if lado not in ("up", "down"):
        t.tons(FERRO, 4 - (t.y == 2), t.y < 3)
        t.cor(FERRO[6], t.caixa(t.w // 2, 1, 1, 1))
    t.cor(CINTA[0], t.beira() == 0)


def sola(t, lado, cubo):
    """A sola do sapato, com os cravos: aparece quando ele senta."""
    t.tons(FERRO, 1 + (t.ruido(3) > .5))
    t.cor(FERRO[5], (t.x % 3 == 1) & (t.y % 3 == 1) & (t.beira() > 0))
    t.cor(FERRO[0], t.beira() == 0)


def parafuso(t, lado, cubo):
    t.tons(FERRO, 4 + (t.y < 1) - (t.beira() > 0) * 3)


sapato, luva, braco_de_ferro = chapa(.16, "linha"), chapa(.08, None, tom=1), chapa(0, None, tom=1)
vara, cordao, chave = liso(MADEIRA, 3, .6, 3), liso(COURO, 4), liso(OURO, 3, .6, 2)
lamina, guarda, cabo = liso(FERRO, 5, .62, 2), escuro(tom=2), liso(COURO, 3)
pao, maca, diamante = liso([(120, 76, 30), (168, 112, 44), (206, 150, 70)], 1), liso([(120, 18, 22), (176, 30, 32), (222, 54, 46)], 1), liso([(26, 120, 132), (60, 190, 196), (150, 240, 236)], 1)


# ---------- o corpo ----------

def corpo(estado="de_pe"):
    madeira = tabuas()
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 4.25, 0), [
            c(madeira, [-6.5, 3.5, -5.5], [13, 7.5, 11], north=rosto(estado), south=costas, up=boca, down=tabuas(-2)),
            # o que ele leva, que só aparece com a tampa aberta
            detalhe(c(pao, [-4.75, 11, -2.5], [4, 1.25, 2], [0, 20, 0])), detalhe(c(chave, [.75, 11, -3.5], [3, 1, 1.5], [0, -24, 0])),
            detalhe(c(diamante, [1.75, 11, .25], [2, 1.75, 2], [0, 40, 0])), detalhe(c(maca, [-2.5, 11, .75], [1.75, 1.75, 1.75])),
            # a vara da lanterna, presa do lado para a tampa abrir sem bater nela
            c(vara, [7.15, 5.5, 3.75], [1, 14, 1]), silhueta(c(vara, [8.15, 18.5, 3.75], [3.5, 1, 1])),
            *[detalhe(c(braco_de_ferro, [6.5, y, 3.5], [1.9, 1, 1.5])) for y in (6.5, 9.25)]]),
        osso("lid", "body", (0, 11, 5.5), [
            c(madeira, [-7, 11, -6], [14, 4, 12], north=testa, west=testa, south=tras_da_tampa, down=por_dentro), c(alto_da_tampa, [-6, 15, -5], [12, 1.25, 10]),
            c(remendo, [1.75, 11.9, -6.4], [5, 2.25, .6], [0, 0, 18]), silhueta(c(fecho, [-1, 9.75, -7], [2, 3, 1]))]),
        osso("bedroll", "lid", (0, 16.25, 2), [
            c(coberta, [k * .06 - 4.75, ROLO[1] - 1.6, ROLO[2] - .92], [9.5 - k * .12, 3.2, 1.84], k and [60 * k, 0, 0], ROLO) for k in (0, 1, 2)]),
        osso("lantern", "body", (10.65, 18.5, 4.25), [
            silhueta(c(escuro(), [10.4, 17.25, 4], [.5, 1.25, .5])), c(braco_de_ferro, [9.65, 16.5, 3.25], [2, .75, 2]), c(lanterna, [9.4, 13.25, 3], [2.5, 3.25, 2.5])]),
        # a chave começa abaixo de onde o fecho chega quando ele pisca
        osso("key", "body", (0, 9, -5.75), [
            detalhe(c(cordao, [-.25, 6.4, -5.85], [.5, 3, .25])), silhueta(c(argola, [-1.25, 4.4, -5.95], [2.5, 2, .4])),
            silhueta(c(chave, [-.5, 2.9, -5.95], [1, 1.5, .4])), detalhe(c(chave, [.5, 2.9, -5.9], [1, 1, .3]))]),
        osso("item", "body", (0, 7.25, 0), [
            detalhe(c(lamina, [-1.25, 6.5, -.3], [6.5, 1.5, .6])), detalhe(c(guarda, [-2.25, 5.5, -.5], [1, 3.5, 1])), detalhe(c(cabo, [-5.25, 6.75, -.3], [3, 1, .6]))]),
        # o pino de ferro do ombro atravessa o braço e entra no baú
        *[osso(f"arm_{n}", "body", (7 * s, 8.25, -.5), [
            par(s, ripa, [7, 4.75, -2], [2, 4.5, 3]), par(s, luva, [6.9, 3, -2.25], [2.5, 2, 3.5]), silhueta(par(s, parafuso, [6.2, 7.5, -1.25], [3.2, 1.5, 1.5]))], (0, 0, -5 * s)) for n, s in LADOS],
        *[osso(f"leg_{n}", "root", (3.25 * s, 4.25, 0), [par(s, ripa, [2, 1.5, -1.5], [2.5, 3.25, 3]), par(s, sapato, [1.5, 0, -2.75], [3.5, 1.75, 4.75], down=sola)]) for n, s in LADOS]]


# ---------- como se mexe ----------

SENTAR, LEVANTAR, MOSTRAR, GUARDAR = 1.6, 1.6, 2.8, 2.8
O, UM = (0, 0, 0), (1, 1, 1)
TAPAS = (1.5, 1.8, 2.1)                                       # quando as duas mãos batem dos lados da barriga, em guardar_item
PASSO = 95
# sentado no chão: o baú apoiado, um pouco tombado para trás, as pernas esticadas para a frente e as mãos no colo
POSE = {"body": {"position": (0, -3.2, 0), "rotation": (-5, 0, 0)}, "lid": {"rotation": (3, 0, 0)},
        **{f"leg_{n}": {"rotation": (-84, -20 * s, 0), "position": (1.4 * s, -1.85, -4.5)} for n, s in LADOS},
        **{f"arm_{n}": {"rotation": (-26, 0, -6 * s)} for n, s in LADOS}, "lantern": {"rotation": (5, 0, 0)}}       # a lanterna continua a prumo


def _sobre(pose, *passos):
    """As chaves de um osso numa ação que toca por cima da pose sentada: cada passo diz onde ele está de verdade, e sai o quanto falta para a pose."""
    return chaves(*[(t, tuple(a - b for a, b in zip(v, pose))) for t, v in passos])


def movimentos():
    parado = {                                               # quica de leve nas pernas, olha para você, e pisca descendo a tampa
        "body": {"rotation": OLHAR, "position": [0, "math.abs(math.sin(q.anim_time * 120)) * 0.45", 0]},
        "lid": {"rotation": ["math.max(0, math.sin(q.anim_time * 85) - 0.965) * 445", 0, 0]},
        **{f"arm_{n}": {"rotation": [onda(3, 120, 40), 0, onda(-3 * s, 240, 0, -2 * s)]} for n, s in LADOS},
        "lantern": {"rotation": [onda(4, 95, 30), 0, onda(6, 130)]}, "key": {"rotation": [0, 0, onda(6, 120, 60)]}}
    andar = {                                                # passinhos curtos e rápidos: o baú gingando, a tampa batendo e a carga pulando
        "body": {"position": [0, f"math.abs({passo(.6, 0, PASSO)})", 0], "rotation": [3, passo(5, 0, PASSO), passo(5, 0, PASSO)]},
        **{f"leg_{n}": {"rotation": [passo(32 * s, 0, PASSO), 0, 0], "position": [0, f"math.max(0, {passo(1.1 * s, -90, PASSO)})", 0]} for n, s in LADOS},
        **{f"arm_{n}": {"rotation": [passo(-24 * s, 0, PASSO), 0, 0]} for n, s in LADOS},
        "lid": {"rotation": [f"math.min(0, {passo(6, 30, PASSO * 2)})", 0, 0]}, "bedroll": {"position": [0, f"math.abs({passo(.15, 40, PASSO)})", 0]},
        "lantern": {"rotation": [passo(10, 60, PASSO), 0, passo(7, 20, PASSO)]}, "key": {"rotation": [f"math.min(-3, {passo(16, 110, PASSO * 2)})", 0, passo(10, 60, PASSO)]}}
    P = POSE
    sentado = {                                              # quietinho: só respira, e acompanha você com o canto do olho
        **{o: dict(canais) for o, canais in P.items()},
        "body": {"position": [0, onda(.1, 50, 0, P["body"]["position"][1]), 0], "rotation": [onda(.5, 50, 90, P["body"]["rotation"][0]), "math.clamp(q.target_y_rotation, -40, 40) * 0.2", 0]},
        "lid": {"rotation": [onda(.7, 50, 180, P["lid"]["rotation"][0]), 0, 0]},
        "lantern": {"rotation": [onda(2, 70, 0, P["lantern"]["rotation"][0]), 0, onda(3, 95)]}, "key": {"rotation": [0, 0, onda(2.5, 85, 60)]}}

    def perna(s, gira=O, anda=O): return (gira[0], gira[1] * s, gira[2] * s), (anda[0] * s, *anda[1:])
    deitada, no_colo = tuple(P["leg_left"].values()), P["arm_left"]["rotation"]

    def pernas(base, *passos):
        """As duas pernas, espelhadas: cada passo é (tempo, giro, lugar) escrito para a esquerda."""
        return {f"leg_{n}": {canal: (_sobre(P[f"leg_{n}"][canal], *lista) if base else chaves(*lista)) for canal, lista in
                             (("rotation", [(t, perna(s, g, a)[0]) for t, g, a in passos]), ("position", [(t, perna(s, g, a)[1]) for t, g, a in passos]))} for n, s in LADOS}

    def bracos(base, *passos):
        """Os dois braços, espelhados: cada passo é (tempo, giro)."""
        return {f"arm_{n}": {"rotation": (_sobre(P[f"arm_{n}"]["rotation"], *lista) if base else chaves(*lista))} for n, s in LADOS for lista in ([(t, (g[0], g[1] * s, g[2] * s)) for t, g in passos],)}

    sentar = {                                               # dá um pulinho, joga as pernas para a frente e cai sentado: a tampa bate e ele se ajeita
        "body": {"position": _sobre(P["body"]["position"], (0, O), (.18, (0, 1.1, 0)), (.5, (0, -2.1, 0)), (.64, (0, -2.6, 0)), (.8, (0, -3.2, 0)), (SENTAR, (0, -3.2, 0))),
                 "rotation": _sobre(P["body"]["rotation"], (0, O), (.18, (6, 0, 0)), (.5, (-13, 0, 0)), (.72, (-1, 0, 0)), (1, (-6, 0, 0)), (1.25, (-5, 0, 0)), (SENTAR, (-5, 0, 0))),
                 "scale": chaves((0, UM), (.44, UM), (.52, (1.06, .9, 1.06)), (.66, (.97, 1.04, .97)), (.82, UM), (SENTAR, UM))},
        **pernas(True, (0, O, O), (.18, (-16, 0, 0), (0, .7, 0)), (.5, (-98, -20, 0), deitada[1]), (.7, (-80, -20, 0), (1.4, -1.3, -4.5)), (.9, *deitada), (SENTAR, *deitada)),
        **bracos(True, (0, O), (.18, (-20, 0, -46)), (.5, (-70, 0, -34)), (.72, (-22, 0, -8)), (1, no_colo), (SENTAR, no_colo)),
        "lid": {"rotation": _sobre(P["lid"]["rotation"], (0, O), (.18, (-3, 0, 0)), (.5, (4, 0, 0)), (.6, (-13, 0, 0)), (.74, (6, 0, 0)), (.95, (3, 0, 0)), (SENTAR, (3, 0, 0)))},
        "bedroll": {"position": chaves((0, O), (.5, O), (.62, (0, .2, 0)), (.78, O), (SENTAR, O))},
        "lantern": {"rotation": _sobre(P["lantern"]["rotation"], (0, O), (.2, (-8, 0, 0)), (.55, (26, 0, 14)), (.8, (-8, 0, -8)), (1.1, (11, 0, 4)), (1.35, (3, 0, -2)), (SENTAR, (5, 0, 0)))},
        "key": {"rotation": chaves((0, O), (.2, (-10, 0, 4)), (.5, (-2, 0, -6)), (.66, (-26, 0, 9)), (.9, (-2, 0, -8)), (1.15, (-2, 0, 5)), (1.4, (0, 0, -2)), (SENTAR, O))}}
    ficar_de_pe = {                                          # balança para trás, finca os pés, empurra o baú para o alto e só então recolhe as pernas embaixo dele
        "body": {"position": chaves((0, P["body"]["position"]), (.28, (0, -2.1, .6)), (.44, (0, -1.6, -.6)), (.62, (0, 1.3, -.8)), (.84, (0, 1.6, 0)), (1.02, (0, -.4, 0)), (1.2, O), (LEVANTAR, O)),
                 "rotation": chaves((0, P["body"]["rotation"]), (.28, (-15, 0, 0)), (.44, (3, 0, 0)), (.62, (7, 0, 0)), (.84, (4, 0, 0)), (1.02, (-2, 0, 0)), (1.2, O), (LEVANTAR, O))},
        **pernas(False, (0, *deitada), (.28, (-88, -20, 0), (1.4, -.73, -3.17)), (.44, (-76, -16, 0), (1.4, -1.46, -4.61)), (.62, (-32, -8, 0), (.8, .57, -3.83)), (.84, (6, 0, 0), (0, 1.65, 0)), (1.02, O, O), (LEVANTAR, O, O)),
        **bracos(False, (0, no_colo), (.28, (14, 0, -24)), (.44, (-8, 0, -12)), (.62, (-34, 0, -16)), (.84, (-20, 0, -44)), (1.02, (0, 0, -10)), (1.2, O), (LEVANTAR, O)),
        "lid": {"rotation": chaves((0, P["lid"]["rotation"]), (.28, (2, 0, 0)), (.62, (-1, 0, 0)), (.84, (-12, 0, 0)), (1, (5, 0, 0)), (1.14, O), (LEVANTAR, O))},
        "bedroll": {"position": chaves((0, O), (.9, O), (1.04, (0, .2, 0)), (1.2, O), (LEVANTAR, O))},
        "lantern": {"rotation": chaves((0, P["lantern"]["rotation"]), (.28, (15, 0, 0)), (.5, (-12, 0, 6)), (.84, (-14, 0, -10)), (1.05, (12, 0, 8)), (1.3, (-5, 0, -3)), (LEVANTAR, O))},
        "key": {"rotation": chaves((0, O), (.28, (-1, 0, 5)), (.5, (-14, 0, -5)), (.84, (-12, 0, 9)), (1.05, (-3, 0, -8)), (1.3, (-1, 0, 4)), (LEVANTAR, O))}}
    mostrar = {                                              # inclina para a frente de tampa escancarada e braços abertos, e fecha com um pulinho
        "body": {"rotation": chaves((0, O), (.25, (-7, 0, 0)), (.6, (23, 0, 0)), (.8, (19, 0, 0)), (1.75, (20, 0, 0)), (2, (-5, 0, 0)), (2.26, (3, 0, 0)), (2.5, O), (MOSTRAR, O)),
                 "position": chaves((0, O), (.25, (0, -.4, .5)), (.6, (0, .1, -1)), (1.75, (0, .1, -1)), (1.9, (0, -.9, 0)), (2.08, (0, 2.4, 0)), (2.26, (0, -.4, 0)), (2.45, O), (MOSTRAR, O))},
        **pernas(False, (0, O, O), (1.9, O, O), (2.08, (-12, 0, 0), (0, 1.8, 0)), (2.24, O, O), (MOSTRAR, O, O)),
        "lid": {"rotation": chaves((0, O), (.25, (4, 0, 0)), (.6, (-104, 0, 0)), (.78, (-94, 0, 0)), (1.7, (-97, 0, 0)), (1.95, (-60, 0, 0)), (2.1, (6, 0, 0)), (2.22, (-5, 0, 0)), (2.34, O), (MOSTRAR, O))},
        **bracos(False, (0, O), (.25, (10, 0, 4)), (.6, (-20, 0, -72)), (.8, (-20, 0, -62)), (1.7, (-20, 0, -64)), (2.05, (0, 0, -22)), (2.3, O), (MOSTRAR, O)),
        "bedroll": {"position": chaves((0, O), (2.1, O), (2.2, (0, .2, 0)), (2.34, O), (MOSTRAR, O))},
        "lantern": {"rotation": chaves((0, O), (.25, (7, 0, 0)), (.6, (-30, 0, 0)), (.85, (-14, 0, 0)), (1.2, (-22, 0, 0)), (1.75, (-20, 0, 0)), (2.05, (12, 0, 8)), (2.3, (-8, 0, -5)), (2.55, (3, 0, 2)), (MOSTRAR, O))},
        "key": {"rotation": chaves((0, O), (.25, (-1, 0, 0)), (.6, (-32, 0, 6)), (.85, (-16, 0, -6)), (1.2, (-22, 0, 4)), (1.75, (-20, 0, 0)), (2.05, (-3, 0, 8)), (2.2, (-12, 0, -6)), (2.45, (-1, 0, 3)), (MOSTRAR, O))}}
    voo = [(.21, (0, 9, -30)), (.32, (0, 13, -22)), (.43, (0, 14, -14)), (.54, (0, 11, -7)), (.62, (0, 6.5, -2.5)), (.7, O)]
    guardar_item = {                                         # olha para cima, abocanha a espada no ar com a tampa, engole, dá três tapas contentes na barriga e solta um arroto
        "body": {"rotation": chaves((0, O), (.14, (5, 0, 0)), (.32, (-12, 0, 0)), (.62, (-14, 0, 0)), (.72, (9, 0, 0)), (.9, O), (1.02, (-3, 0, 0)), (1.25, O), (2.2, (4, 0, 0)), (2.36, (-9, 0, 0)), (2.6, O), (GUARDAR, O)),
                 "position": chaves((0, O), (.32, (0, .4, 0)), (.62, (0, .6, 0)), (.72, (0, -.6, .9)), (.9, O), (GUARDAR, O)),
                 "scale": chaves((0, UM), (.8, UM), (.95, (1.07, .9, 1.07)), (1.1, (.95, 1.08, .95)), (1.26, UM), *[(t + d, v) for t in TAPAS for d, v in ((-.08, UM), (0, (.94, 1.05, .98)), (.1, UM))], (GUARDAR, UM))},
        "lid": {"rotation": chaves((0, O), (.14, (3, 0, 0)), (.42, (-62, 0, 0)), (.62, (-68, 0, 0)), (.7, (6, 0, 0)), (.82, O), (.95, (5, 0, 0)), (1.1, (-10, 0, 0)), (1.3, O), (2.22, (3, 0, 0)), (2.36, (-20, 0, 0)), (2.52, (3, 0, 0)), (2.64, O), (GUARDAR, O))},
        "item": {"position": retas((0, O), (.2, O), *voo, (GUARDAR, O)), "rotation": retas((0, O), (.2, O), (.62, (0, 0, -630)), (.7, (0, 0, -720)), (.71, O), (GUARDAR, O)),
                 "scale": retas((0, UM), (.2, UM), (.21, (.3, .3, .3)), (.34, UM), (.62, UM), (.7, (.3, .3, .3)), (.71, UM), (GUARDAR, UM))},     # entra de ponta e encolhe na boca, para caber quando a tampa fecha
        **bracos(False, (0, O), (.32, (-44, 0, -34)), (.62, (-50, 0, -40)), (.74, (12, 0, -8)), (1, O), *[(t + d, (-28, 0, z)) for t in TAPAS for d, z in ((-.15, -44), (0, 10))], (2.25, (-28, 0, -44)), (2.4, (-24, 0, -40)), (2.65, O), (GUARDAR, O)),
        "lantern": {"rotation": chaves((0, O), (.32, (12, 0, 0)), (.62, (14, 0, 0)), (.74, (-16, 0, 6)), (1, (8, 0, -4)), (1.3, (-4, 0, 2)), (1.6, O), (GUARDAR, O))},
        "key": {"rotation": chaves((0, O), (.32, (-1, 0, 6)), (.62, (-2, 0, -5)), (.76, (-22, 0, 8)), (1, (-2, 0, -7)), (1.3, (-1, 0, 5)), *[(1.55 + .3 * k, (-1, 0, 6 - 12 * (k % 2))) for k in range(3)], (2.5, O), (GUARDAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "sentado": sempre(sentado), "sentar": gesto(SENTAR, sentar), "ficar_de_pe": gesto(LEVANTAR, ficar_de_pe), "mostrar": gesto(MOSTRAR, mostrar),
            "guardar_item": gesto(GUARDAR, guardar_item)}


MOB = Mob(
    nome="golem_de_bau", titulo={"pt_BR": "Golem de Baú", "en_US": "Chest Golem"}, corpo=corpo, movimentos=movimentos, estados=("de_pe", "sentado"), repouso={"sentado": "sentado"},
    faz="Um baú com pernas que segue você carregando os seus itens. Mande sentar e ele fica quietinho no chão, esperando.", no_estado={"sentar": "sentado"},
    acoes={"sentar": (SENTAR, "minecraft:stick"), "ficar_de_pe": (LEVANTAR, "minecraft:lead"), "mostrar": (MOSTRAR, "minecraft:chest"), "guardar_item": (GUARDAR, "minecraft:hopper")},
    melhor={"sentar": .3, "ficar_de_pe": .4, "mostrar": .4, "guardar_item": .22},
    ovo=("#9A7742", "#2C2220"), caixa=(.9, 1.1), limites=(4, 2.8, 1.1), vida=30)
