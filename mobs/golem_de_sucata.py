"""Golem de Sucata: o caixote de ferro velho com uma pá num braço e uma garra no outro.

Conserta golens, planta flores e cavuca a terra. As medidas são as da folha "Geometria & Box Model": tronco 20x10x12, vigas 22x2x14, e os ossos têm os
nomes da hierarquia dela. Só entrou um osso a mais, `torso`, para ele dobrar a cintura sem tirar os pés do chão."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, sempre
from .tinta import CARVAO, ESCURO, FERRO, FERRUGEM, MADEIRA, chapa, escuro, furo, liso, nada, viga

cobre = chapa(.62, "cantos")                 # ombros, antebraços e joelhos: mais ferrugem que ferro
cinza = chapa(.14, "cantos")


# ---------- as faces que têm desenho ----------

def peito(t, lado, cubo):
    """As chapas remendadas da frente, a rachadura no meio e o furo de tiro."""
    chapa(.1, None, contorno=False)(t, lado, cubo)
    ferrugem = chapa(.86, None, contorno=False, brilho=False)
    velha = type(t)(t.w, t.h, t.sorte)
    ferrugem(velha, lado, cubo)
    for area in ([(0, 0), (10, 0), (10, 3), (7, 7), (7, 12), (0, 12)], [(10, 0), (19, 0), (18, 4), (11, 4)], [(37, 12), (34, 13), (31, 17), (27, 19), (27, 20), (40, 20), (40, 12)], [(0, 17), (5, 20), (0, 20)]):
        onde = t.forma(area)
        t.px[onde] = velha.px[onde]
    claro = FERRO[5]
    t.risco([(10, 0), (10, 3), (7, 7), (7, 12), (0, 12)])
    t.risco([(19, 0), (19, 11), (20, 12), (26, 12), (26, 20)])
    t.risco([(19, 8), (16, 8), (14, 10), (11, 13), (13, 16), (13, 20)], brilho=claro)
    t.cor(ESCURO, t.caixa(10, 12, 2, 3))
    t.risco([(37, 12), (34, 13), (31, 17), (27, 18)], (70, 46, 36))
    for ponta in ((34, 2), (27, 9), (29, 3), (33, 8)):       # o tiro: o furo e as trincas em volta
        t.risco([(31, 5), ponta])
    t.cor((20, 17, 17), t.caixa(30, 5, 3, 2))
    for x, y in ((21, 2), (21, 9), (23, 14), (23, 17), (4, 9)):
        t.rebite(x, y)


def lado_do_peito(t, lado, cubo):
    """Duas chapas em cima e duas de ferrugem embaixo."""
    chapa(.12, None, contorno=False, tom=-1)(t, lado, cubo)
    baixo = type(t)(t.w, t.h, t.sorte)
    chapa(.8, None, contorno=False, brilho=False)(baixo, lado, cubo)
    onde = t.y >= t.h * .56
    t.px[onde] = baixo.px[onde]
    t.risco([(0, int(t.h * .56)), (t.w, int(t.h * .56))])
    t.risco([(t.w // 2, 0), (t.w // 2, t.h)])
    for x, y in ((4, 8), (t.w - 6, 7), (t.w - 6, 13)):
        t.rebite(x, y)


def costas(t, lado, cubo):
    lado_do_peito(t, lado, cubo)
    t.risco([(14, 0), (14, t.h)])
    t.risco([(28, 8), (28, t.h)])
    for x, y in ((16, 9), (24, 17), (16, 17)):
        t.rebite(x, y)


def tampo(t, lado, cubo):
    """A moldura rebitada em volta e as chapas no meio."""
    viga(.12, rebites=None)(t, lado, cubo)
    dentro = t.beira() >= 5
    chapas = type(t)(t.w, t.h, t.sorte)
    chapa(.34, None, contorno=False)(chapas, lado, cubo)
    t.px[dentro] = chapas.px[dentro]
    t.cor(FERRO[0], t.beira() == 5)
    t.risco([(28, 6), (28, t.h - 6)], FERRO[1])
    t.risco([(28, 15), (t.w - 6, 15)], FERRO[1])
    for k in range(6):
        for y in (2, t.h - 4):
            t.rebite(2 + round((t.w - 6) * k / 5), y)
    for y in (10, 16):
        t.rebite(2, y)
        t.rebite(t.w - 4, y)


def rosto(t, lado, cubo):
    """A faixa de ferro em cima, a viseira escura com os olhos acesos, e as bochechas enferrujadas."""
    chapa(.2, None)(t, lado, cubo)
    baixo = type(t)(t.w, t.h, t.sorte)
    chapa(.7, None)(baixo, lado, cubo)
    t.px[t.y >= 5] = baixo.px[t.y >= 5]
    t.cor(FERRO[0], t.caixa(1, 4, 14, 1))
    t.cor((34, 22, 18), t.caixa(1, 5, 14, 5))
    t.cor((22, 15, 13), t.caixa(2, 5, 12, 4))
    for x in (3, 10):
        t.cor((196, 104, 34), t.caixa(x - (x < 8) * 0, 5, 3, 4), True)
        t.cor((255, 196, 84), t.caixa(x, 6, 3, 2), True)
        t.cor((255, 244, 190), t.caixa(x + 1, 6, 1, 2), True)
    t.rebite(2, 1)
    t.rebite(12, 1)


def rosto_de_lado(t, lado, cubo):
    """Uma chapa lisa com o remendo de ferrugem perto do rosto."""
    chapa(.16, "cantos")(t, lado, cubo)
    x = t.w - 8 if lado == "east" else 1                     # na direita dele, a frente fica à direita do desenho
    remendo = type(t)(7, 8, t.sorte)
    chapa(.9, None, brilho=False)(remendo, lado, cubo)
    t.px[5:13, x:x + 7] = remendo.px
    t.rebite(x + 2, 7, FERRUGEM)
    t.rebite(x + 2, 10, FERRUGEM)


def parafuso(t, lado, cubo):
    """A cabeça do parafuso, com a fenda."""
    chapa(0, None, tom=1)(t, lado, cubo)
    t.risco([(t.w - 2, 1), (1, t.h - 2)])


def aduelas(t, lado, cubo):
    """Madeira do cesto: tábuas em pé, com um vão entre elas."""
    fio = t.ruido(1.2, 6)
    t.tons(MADEIRA, 3 + (fio > .55) + (fio > .8) - (t.y > t.h * .72))
    t.cor(MADEIRA[0], (t.x % 5 == 4) | (t.beira() == 0))
    t.cor(MADEIRA[5], (t.x % 5 == 0) & (t.beira() > 0) & (t.y < t.h * .6))


def entulho(t, lado, cubo):
    """Os restos que ele junta: carvão, parafuso e lata."""
    r = t.ruido(2.4)
    t.tons(CARVAO, (r > .3).astype(int) + (r > .5) + (r > .68))
    t.tons(FERRUGEM, 2 + (r > .5), t.ruido(2) > .72)
    t.tons(FERRO, 4, t.grao() > .95)


def pa(t, lado, cubo):
    """A lâmina da pá: aço liso, gasto na beira que corta."""
    a = t.ruido(5)
    t.tons(FERRO, 2 + (a > .4) + (a > .68) + (t.y > t.h - 4))
    t.moldura(FERRO)
    t.cor(FERRO[6], (t.y == t.h - 2) & (t.beira() > 0))


def lado_da_pa(t, lado, cubo):
    """Os lados da pá afinam para baixo, como na vista lateral: os cantos de baixo são furos."""
    pa(t, lado, cubo)
    if lado in ("east", "west"):
        corte = np.minimum(t.x, t.w - 1 - t.x) + (t.h - 1 - t.y)
        t.px[corte < 3] = 0
        t.cor(FERRO[0], corte == 3)
    elif lado in ("north", "south"):
        t.px[t.h - 3:] = 0


def cabos(t, lado, cubo):
    """Os fios entre o braço e o antebraço."""
    t.tons(FERRO, 1 + 3 * (t.x % 3 == 1) - (t.y % 4 == 3))


def sola(t, lado, cubo):
    t.tons(FERRO, 1 + (t.y % 4 < 2))


# ---------- o corpo ----------

def _perna(s):
    n = "left" if s > 0 else "right"
    return [
        osso(f"leg_{n}", "body", (5.5 * s, 9, 0), [
            par(s, chapa(.35, "linha"), [3.5, 6, -2], [4, 4, 4]), par(s, cobre, [2.5, 2.5, -3], [6, 3.5, 6]),
            par(s, cinza, [3.75, 3.75, -3.5], [3.5, 2.75, 1])]),
        osso(f"foot_{n}", f"leg_{n}", (5.5 * s, 2.5, .5), [par(s, viga(.2), [2, 0, -4.5], [7, 2.5, 8.5], down=sola)])]


def _ombro(s):
    """O que os dois braços têm igual: o ombro com o parafuso, o braço e os fios."""
    return [par(s, escuro(), [10.5, 18.5, -1.5], [1.5, 3, 3]), par(s, cobre, [11.75, 17, -3.25], [5, 6.5, 6.5]),
            par(s, parafuso, [16.5, 19, -1.25], [1, 2.5, 2.5]), par(s, chapa(.3, "linha"), [12.5, 13.25, -1.75], [3.5, 4, 3.5])]


def _braco_da_pa():
    s = -1
    return [
        osso("arm_right", "torso", (-11.5, 20.25, 0), _ombro(s), (0, 0, 3)),
        osso("forearm_right", "arm_right", (-14.25, 12.75, 0), [
            par(s, cabos, [12.75, 11.5, -1.5], [1, 2.25, 3]), par(s, cabos, [14.75, 11.5, -1.5], [1, 2.25, 3]), par(s, cobre, [11.75, 6.5, -2.75], [5, 5.5, 5.5])], (-6, 0, -3)),
        osso("hand_right", "forearm_right", (-14.25, 6.5, 0), [
            par(s, cinza, [13.25, 4.5, -1.75], [2, 2.5, 2]),
            par(s, pa, [10.9, 4.75, -2.5], [6.7, 1.25, 4.5]), *[par(s, lado_da_pa, [x, .25, -2.75], [1, 5.25, 5.5], down=nada) for x in (10.65, 16.85)],
            par(s, pa, [11.25, .75, 1.5], [6, 4.5, 1])])]


def _dedo(s, nome):
    """Um dedo da garra: sai do meio, desce por fora e volta para dentro. `s`: para que lado do braço."""
    x = 14.25                                                # o meio do braço
    aco = chapa(0, None, tom=1)

    def em(de, tam):
        return c(aco, [x + (de[0] if s > 0 else -de[0] - tam[0]), *de[1:]], tam)
    return osso(nome, "hand_left", (x + .5 * s, 4.25, 0), [em([.25, 3.2, -1], [2.5, 1.25, 2]), em([1.5, 1, -1.05], [1.3, 2.5, 2.1]), em([.6, .1, -1], [1.5, 1.25, 2])])


def _braco_da_garra():
    s = 1
    return [
        osso("arm_left", "torso", (11.5, 20.25, 0), _ombro(s), (0, 0, -3)),
        osso("forearm_left", "arm_left", (14.25, 12.75, 0), [
            par(s, cabos, [12.75, 11.5, -1.5], [1, 2.25, 3]), par(s, cabos, [14.75, 11.5, -1.5], [1, 2.25, 3]), par(s, cobre, [11.75, 5.5, -2.75], [5, 6.5, 5.5]),
            par(s, liso(MADEIRA, 3, contorno=True), [16.5, 8, -1.75], [1.75, 2, 3.5]),                                              # a tira que segura as ferramentas
            par(s, chapa(0, None, tom=1), [16.9, 7, -1.25], [.75, 6.5, 1]), par(s, chapa(0, None, tom=2), [16.8, 13, -1.75], [1, 1.75, .75]),
            par(s, chapa(0, None, tom=2), [16.8, 13, -.5], [1, 1.75, .75]),                                                          # a chave de boca
            par(s, chapa(0, None, tom=1), [16.9, 9, .5], [.75, 4, .75]), par(s, liso(FERRUGEM, 4), [16.75, 5.75, .25], [1, 2.25, 1.25])], (-6, 0, 3)),   # e a de fenda
        osso("hand_left", "forearm_left", (14.25, 5.5, 0), [c(escuro(tom=2), [13.25, 3.9, -.9], [2, 2, 1.8])]),
        _dedo(-1, "claw_a"), _dedo(1, "claw_b")]


def corpo(estado=None):
    cano = chapa(.06, None, tom=0)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 9, 0), [c(chapa(.22, "linha", tom=-1), [-3.25, 7, -2.75], [6.5, 3.25, 5.5]), *dois(escuro(), [3, 7.5, -1.5], [1, 2, 3])]),
        *_perna(1), *_perna(-1),
        osso("torso", "body", (0, 10, 0), [
            c(lado_do_peito, [-10, 11.5, -6], [20, 11, 12], north=peito, south=costas),
            c(viga(), [-11, 10, -7], [22, 2, 14]), c(viga(), [-11, 22, -7], [22, 2, 14], up=tampo),
            *[cb for z in (-6.5, 4.5) for cb in dois(viga(.08), [8.5, 12, z], [2, 10, 2])],
            *[cb for z in (-6.25, 4.75) for cb in dois(escuro(tom=3), [8.75, 23.75, z], [1.5, .75, 1.5])]]),
        osso("head", "torso", (0, 24, 0), [
            c(chapa(.2, "cantos"), [-4, 24, -4], [8, 7, 8], north=rosto, east=rosto_de_lado, west=rosto_de_lado, south=chapa(.4, "cantos")),
            c(chapa(0, None, tom=1), [-1, 24.05, -5.25], [2, 2.95, 2])]),
        osso("chimney", "torso", (6.25, 14.5, 7), [
            c(chapa(.4, "cantos"), [4, 14.5, 5.5], [4.5, 6.5, 4.5]), c(cano, [5, 20.5, 6.5], [2.5, 6, 2.5]),
            c(cano, [4.75, 25.5, 6.25], [3, 3, 4.75], [-28, 0, 0], [6.25, 26.5, 7], south=furo(cano))], fumaca=(6.25, 29, 11)),
        osso("backpack", "torso", (-5.25, 13.5, 6), [
            c(aduelas, [-8.25, 13.5, 6.25], [6, 1, 5]), c(aduelas, [-8.25, 14.5, 10.25], [6, 6, 1]), c(aduelas, [-8.25, 14.5, 6.25], [6, 6, 1]),
            *[c(aduelas, [x, 14.5, 7.25], [1, 6, 3]) for x in (-8.25, -3.25)],
            c(entulho, [-7.25, 14.5, 7.25], [4, 5, 3]), c(entulho, [-6.75, 18.75, 7.75], [2, 2, 2], [12, 30, 0]), c(chapa(.5, None), [-5, 18.5, 8], [1, 3, 1], [-14, 0, -16]),
            c(liso(MADEIRA, 4, contorno=True), [-8.75, 16.25, 5.75], [7, 1.5, 6])]),
        *_braco_da_pa(), *_braco_da_garra()]


# ---------- como se mexe ----------

CAVUCAR, PLANTAR, CONSERTAR = 2.4, 3.0, 2.8
O = (0, 0, 0)


def movimentos():
    s = {"left": 1, "right": -1}
    parado = {
        "torso": {"rotation": [onda(.8, 80), 0, onda(.6, 40)]},
        "head": {"rotation": OLHAR},
        "chimney": {"rotation": [0, 0, onda(1.2, 900)]},                                        # a caldeira treme
        **{f"arm_{n}": {"rotation": [onda(2, 80, 40), 0, onda(-1 * k, 80)]} for n, k in s.items()},
        "hand_right": {"rotation": [onda(3, 80, 90), 0, 0]},
        **{f"claw_{n}": {"rotation": [0, 0, onda(4 * k, 120, 0, 2 * k)]} for n, k in (("a", -1), ("b", 1))}}
    andar = {                                                                                    # pesado: pisa, balança o caixote e sacode
        "body": {"position": [0, f"math.abs({passo(1)}) * 0.9", 0], "rotation": [0, 0, passo(2.4)]},
        "torso": {"rotation": [3, passo(5), 0]}, "head": {"rotation": [-2, passo(-4), passo(-1.5)]},
        **{f"leg_{n}": {"rotation": [passo(28 * k), 0, passo(-2.4)]} for n, k in s.items()},
        **{f"foot_{n}": {"rotation": [f"math.max(0, {passo(16 * k, 90)})", 0, 0]} for n, k in s.items()},
        **{f"arm_{n}": {"rotation": [passo(-20 * k), 0, 0]} for n, k in s.items()},
        **{f"forearm_{n}": {"rotation": [f"math.min(0, {passo(-14 * k)}) - 6", 0, 0]} for n, k in s.items()}}
    cavucar = {                                                                                  # ergue a pá, enfia na terra, arranca e joga para trás
        "body": {"position": chaves((0, O), (.5, (0, .4, 0)), (.85, (0, -.6, 0)), (1.4, (0, -.2, 0)), (CAVUCAR, O))},
        **{f"leg_{n}": {"position": chaves((0, O), (.5, (0, -.4, 0)), (.85, (0, .6, 0)), (1.4, (0, .2, 0)), (CAVUCAR, O))} for n in s},
        "torso": {"rotation": chaves((0, O), (.5, (-12, 14, 0)), (.85, (30, -10, 0)), (1.1, (32, -8, 0)), (1.5, (4, -26, 0)), (1.8, (2, -30, 0)), (CAVUCAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (6, -12, 0)), (.85, (-6, 8, 0)), (1.1, (-4, 8, 0)), (1.5, (0, 22, 0)), (CAVUCAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.5, (-112, 0, 8)), (.85, (-58, 0, -4)), (1.1, (-46, 0, -4)), (1.5, (-104, 0, 24)), (1.8, (-108, 0, 34)), (CAVUCAR, O))},
        "forearm_right": {"rotation": chaves((0, O), (.5, (-40, 0, 0)), (.85, (4, 0, 0)), (1.1, (-6, 0, 0)), (1.5, (-34, 0, 0)), (1.8, (-20, 0, 0)), (CAVUCAR, O))},
        "hand_right": {"rotation": chaves((0, O), (.5, (-20, 0, 0)), (.85, (18, 0, 0)), (1.1, (-34, 0, 0)), (1.5, (-46, 0, 0)), (1.7, (30, 0, 0)), (CAVUCAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.5, (24, 0, -10)), (.85, (-10, 0, -16)), (1.5, (16, 0, -12)), (CAVUCAR, O))}}
    plantar = {                                                                                  # agacha, põe a flor com a garra, dá dois tapinhas com a pá
        "body": {"position": chaves((0, O), (.7, (0, -1, 0)), (2.2, (0, -1, 0)), (PLANTAR, O))},
        **{f"leg_{n}": {"position": chaves((0, O), (.7, (0, 1, 0)), (2.2, (0, 1, 0)), (PLANTAR, O))} for n in s},
        "torso": {"rotation": chaves((0, O), (.7, (34, -8, 0)), (1.4, (36, -6, 0)), (2.2, (34, 6, 0)), (PLANTAR, O))},
        "head": {"rotation": chaves((0, O), (.7, (4, 4, 0)), (1.4, (8, 2, -8)), (2.2, (6, -4, 8)), (PLANTAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.7, (-62, 0, 14)), (1.1, (-52, 0, 14)), (1.5, (-66, 0, 8)), (2.2, (-50, 0, 0)), (PLANTAR, O))},
        "forearm_left": {"rotation": chaves((0, O), (.7, (14, 0, 0)), (1.1, (22, 0, 0)), (1.5, (6, 0, 0)), (PLANTAR, O))},
        **{f"claw_{n}": {"rotation": chaves((0, O), (.5, (0, 0, -12 * k)), (1.05, (0, 0, -12 * k)), (1.25, (0, 0, 26 * k)), (2, (0, 0, 14 * k)), (PLANTAR, O))} for n, k in (("a", -1), ("b", 1))},
        "arm_right": {"rotation": chaves((0, O), (.7, (-30, 0, -6)), (1.4, (-66, 0, -10)), (1.6, (-52, 0, -10)), (1.8, (-66, 0, -10)), (2, (-52, 0, -10)), (2.2, (-60, 0, -8)), (PLANTAR, O))},
        "hand_right": {"rotation": chaves((0, O), (1.4, (-40, 0, 0)), (2.2, (-40, 0, 0)), (PLANTAR, O))}}
    aperta = [(1 + .3 * k, (0, 0, (-14 if k % 2 else 20))) for k in range(5)]
    consertar = {                                                                                # ergue a garra na altura do peito do outro golem e aperta parafusos
        "torso": {"rotation": chaves((0, O), (.6, (6, 12, 0)), (2.2, (6, 12, 0)), (CONSERTAR, O))},
        "head": {"rotation": chaves((0, O), (.6, (-8, -6, 6)), (1.4, (-6, -2, -6)), (2.2, (-8, -6, 6)), (CONSERTAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.6, (-98, 0, 10)), (1.4, (-104, 0, 14)), (2.2, (-98, 0, 10)), (CONSERTAR, O))},
        "forearm_left": {"rotation": chaves((0, O), (.6, (-14, 0, 0)), (2.2, (-14, 0, 0)), (CONSERTAR, O))},
        "hand_left": {"rotation": chaves((0, O), (.8, (0, 0, 0)), (1.2, (0, 70, 0)), (1.6, (0, 0, 0)), (2, (0, 70, 0)), (2.3, O), (CONSERTAR, O))},
        **{f"claw_{n}": {"rotation": chaves((0, O), (.6, (0, 0, 22 * k)), *[(t, (0, 0, v[2] * k)) for t, v in aperta], (CONSERTAR, O))} for n, k in (("a", -1), ("b", 1))},
        "arm_right": {"rotation": chaves((0, O), (.6, (-24, 0, 6)), (2.2, (-24, 0, 6)), (CONSERTAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "cavucar": gesto(CAVUCAR, cavucar), "plantar": gesto(PLANTAR, plantar), "consertar": gesto(CONSERTAR, consertar)}


MOB = Mob(
    nome="golem_de_sucata", titulo={"pt_BR": "Golem de Sucata", "en_US": "Scrap Golem"}, corpo=corpo, movimentos=movimentos,
    faz="Conserta golens feridos, planta flores e cavuca a terra atrás de sucata.",
    acoes={"cavucar": (CAVUCAR, "minecraft:iron_shovel"), "plantar": (PLANTAR, "minecraft:poppy"), "consertar": (CONSERTAR, "minecraft:iron_ingot")},
    melhor={"cavucar": .37, "plantar": .36, "consertar": .5}, ovo=("#75746F", "#9E6A4A"), caixa=(1.5, 2.0), limites=(3.4, 2.5, 1.02), vida=60)
