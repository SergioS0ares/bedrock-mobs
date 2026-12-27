"""Verme das Areias: chefe do deserto. Sai do chão em arco e abre a boca em quatro pétalas de dentes.

O corpo é uma pilha de gomos: placas de arenito por fora e carne escura nas juntas. Ele não anda; some na areia e aparece embaixo de quem está parado.
Como o Phantom Boss, usa um ponto de pintura por medida."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, sempre
from .tinta import FOGO

AREIA = [(112, 84, 54), (148, 116, 76), (178, 146, 98), (202, 172, 122), (220, 194, 146), (234, 212, 168), (246, 230, 196)]
PLACA = [(72, 46, 34), (104, 68, 46), (138, 94, 62), (168, 120, 80), (194, 146, 100), (216, 172, 124), (234, 198, 152)]
GOELA = [(48, 14, 22), (84, 24, 32), (126, 40, 42), (166, 62, 54), (200, 92, 72)]
DENTE = [(150, 122, 88), (196, 170, 130), (226, 206, 168), (248, 236, 208)]


def placa(t, lado, cubo):
    """Arenito em camadas, com a beira quebrada e umas rachaduras."""
    camada, a = t.ruido(12, 2.2), t.ruido(4)
    i = 3 + (camada > .35) - (camada > .72) + (a > .75) - (a < .2)
    if lado not in ("up", "down"):
        i = i + (t.y < 2) - (t.y > t.h - 3)
    t.tons(PLACA, i + (lado == "up") - 2 * (lado == "down"))
    t.cor(PLACA[0], (abs(t.ruido(5) - .5) < .02) | (t.beira() == 0) & (a > .35))


def junta(t, lado, cubo):
    """A carne entre os gomos, com pregas."""
    prega = t.y % 3
    t.tons(GOELA, 1 + (prega == 1) + (t.ruido(4) > .6) - (prega == 2))


def areia(t, lado, cubo):
    """Um monte de areia: a beira de baixo se desfaz no chão."""
    a, g = t.ruido(5), t.grao()
    t.tons(AREIA, 3 + (a > .4) + (g > .85) - (g < .12) - (lado not in ("up", "down")))
    if lado == "up":
        t.px[(t.beira() < 2) & (t.ruido(3) > .55)] = 0


def espinho(t, lado, cubo):
    v = t.y / max(1, t.h - 1)
    t.tons(PLACA, 5 - (v > .3) - (v > .6) - (v > .85) - 2 * (t.x == t.w - 1))


def dente(t, lado, cubo):
    v = t.y / max(1, t.h - 1) if t.h >= t.w else np.zeros((t.h, t.w))
    t.tons(DENTE, 3 - (v > .4) - (v > .75) - (t.x == 0) * (t.w > 1))


def por_dentro(t, lado, cubo):
    """A carne de dentro da pétala: escura na beira e viva no meio, com veias."""
    a, longe = t.ruido(3), abs(t.x - (t.w - 1) / 2) / t.w
    t.tons(GOELA, 3 + (a > .6) - (longe > .3) - (longe > .42))
    t.cor(GOELA[0], (abs(t.ruido(4) - .5) < .04) | (t.beira() == 0))


def fundo(t, lado, cubo):
    """O fundo da garganta, em brasa."""
    longe = np.maximum(abs(t.x - (t.w - 1) / 2), abs(t.y - (t.h - 1) / 2)) / (t.w / 2)
    a = t.ruido(3)
    t.tons(GOELA, 1 + (a > .5))
    t.tons(FOGO, 4 - (longe * 4.4 + a * .8).astype(int), longe < .82, luz=True)


# ---------- o corpo ----------

GOMO = 14
# cada gomo: largura e quanto dobra para a frente em cima do de baixo. Sai do chão para trás, sobe, e volta com a boca para quem está na frente
GOMOS = [(27, -22), (26, 4), (25, 10), (23, 16), (21, 22), (19, 26)]


def _gomos():
    pai, y, sai = "root", 0, []
    for k, (w, dobra) in enumerate(GOMOS):
        m, g = w / 2, 3.25                                   # o meio, e a grossura das placas
        cubos = [c(junta, [-m + 2, y - 2, -m + 2], [w - 4, GOMO + 3, w - 4]),
                 c(placa, [-m + 1.55, y + 1, -m - .5], [w - 3.1, GOMO - 3.5, g]), c(placa, [-m + .75, y + .5, m - g + 1], [w - 1.5, GOMO - 1.5, g + .5]),
                 *dois(placa, [m - g + .5, y + .75, -m + 1.25], [g, GOMO - 2.75, w - 2.5]),
                 c(espinho, [-1.75, y + 5, m + .5], [3.5, 8, 3.5], [32, 0, 0]), *dois(espinho, [m - .5, y + 5.5, 2], [2.5, 6.5, 2.75], [0, 0, -34]), *dois(espinho, [m * .5, y + 6, m], [2.25, 6, 2.5], [28, 0, -16])]
        if k == 0:                                           # o resto dele, debaixo da areia: aparece quando ele salta
            cubos.append(c(junta, [-m + 2.5, -22, -m + 2.5], [w - 5, 21, w - 5]))
        sai.append(osso(f"seg{k}", pai, (0, y, 0), cubos, (dobra, 0, 0)))
        pai, y = f"seg{k}", y + GOMO
    return sai, pai, y


def _petala(nome, y, giro):
    """Uma das quatro partes da boca, desenhada na frente e virada para o lado dela. Fora é placa, dentro é carne com três fileiras de dentes."""
    dentes = [cb for alto, x, longo in ((4, 5.5, 4.5), (9.5, 4.5, 4), (15, 3, 3.5)) for cb in dois(dente, [x - .75, y + alto, -7.25], [1.75, 1.75, longo], [-18, 0, 0])]
    # o osso de fora gira a pétala para o lado dela; o de dentro é o que abre
    return [osso(f"turn_{nome}", "head", (0, y, 0), [], (0, giro, 0)),
            osso(f"petal_{nome}", f"turn_{nome}", (0, y + 1, -8.5), [
                c(placa, [-7.5, y, -10.5], [15, 12, 3.25], south=por_dentro), c(placa, [-5.5, y + 11.5, -10.25], [11, 7, 2.75], south=por_dentro), c(espinho, [-2.5, y + 18, -10], [5, 5.5, 2.25]),
                c(placa, [-2, y + 2, -12], [4, 9, 2]), *dentes], (24, 0, 0))]


def corpo(estado=None):
    gomos, pai, y = _gomos()
    anel = [(x, z) for x in (-6, -2, 2, 6) for z in (-6.5, 6.5)] + [(x, z) for x in (-6.5, 6.5) for z in (-3, 1)]
    return [
        osso("root", None, (0, 0, 0)),
        osso("mound", None, (0, 0, 0), [c(areia, [-22, -1, -20], [44, 3.5, 42]), c(areia, [-18, 1, -17], [36, 3.5, 36]), c(areia, [-12, -1.1, -26], [25, 2.6, 8]), c(areia, [16, -1.2, 6], [10, 4.2, 12], [0, 24, 0]), c(areia, [-26, -1.3, -8], [9, 3.3, 13], [0, -14, 0])]),
        *gomos,
        osso("head", pai, (0, y, 0), [c(junta, [-7.45, y - 1, -7.45], [14.9, 4, 14.9], up=fundo), *[c(dente, [x - .75, y + 2.5, z - .75], [1.5, 4, 1.5], [z * 2.4, 0, -x * 2.4]) for x, z in anel]], (20, 0, 0), spit=(0, y + 10, 0)),
        *[b for nome, giro in (("front", 0), ("left", 90), ("back", 180), ("right", -90)) for b in _petala(nome, y, giro)]]


# ---------- como se mexe ----------

EMERGIR, BOTE, CUSPIR, ENTERRAR = 2.6, 2.0, 2.8, 2.2
O = (0, 0, 0)
PETALAS = ("front", "left", "back", "right")
N = len(GOMOS)
FUNDO = -120                                                 # quanto ele desce para sumir inteiro


def _boca(*passos):
    """A abertura das quatro pétalas juntas: positivo fecha, negativo abre."""
    return {f"petal_{p}": {"rotation": chaves(*((t, (-v, 0, 0)) for t, v in passos))} for p in PETALAS}


def movimentos():
    parado = {
        **{f"seg{k}": {"rotation": [onda(1.6 + .3 * k, 70, -38 * k), onda(2.2, 46, -30 * k), onda(2.4, 58, -42 * k)]} for k in range(N)},
        "head": {"rotation": ["q.target_x_rotation * 0.4", "math.clamp(q.target_y_rotation, -40, 40) * 0.4", 0]},
        **{f"petal_{p}": {"rotation": [onda(7, 110, 40 * k), 0, 0]} for k, p in enumerate(PETALAS)}}
    andar = {f"seg{k}": {"rotation": [f"math.sin(q.modified_distance_moved * 60 - {50 * k}) * 6", 0, f"math.sin(q.modified_distance_moved * 60 - {50 * k}) * 5"]} for k in range(N)}
    emergir = {                                              # rompe o chão reto, passa do ponto, e se curva para a frente
        "root": {"position": chaves((0, (0, FUNDO, 0)), (.3, (0, FUNDO, 0)), (1, (0, 10, 0)), (1.3, (0, -3, 0)), (1.6, O), (EMERGIR, O))},
        **{f"seg{k}": {"rotation": chaves((0, (-d * .9, 0, 0)), (.9, (-d * .9, 0, 0)), (1.5, (d * .2, 0, 0)), (2, (-3, 0, 0)), (EMERGIR, O))} for k, (_, d) in enumerate(GOMOS)},
        "mound": {"scale": chaves((0, (.3, .2, .3)), (.3, (.6, 1.4, .6)), (.6, (1.12, 1.5, 1.12)), (1.2, (1, 1, 1)), (EMERGIR, (1, 1, 1)))},
        **_boca((0, 22), (.9, 22), (1.35, -62), (1.9, -50), (EMERGIR, 0))}
    bote = {                                                 # encolhe para trás e cai em cima, de boca aberta
        **{f"seg{k}": {"rotation": chaves((0, O), (.6, (-9 - k, 0, 0)), (.75, (-10 - k, 0, 0)), (1, (12 - k, 0, 0)), (1.25, (11 - k, 0, 0)), (BOTE, O))} for k in range(N)},
        "head": {"rotation": chaves((0, O), (.6, (22, 0, 0)), (1, (-16, 0, 0)), (1.25, (-12, 0, 0)), (BOTE, O))}, **_boca((0, 0), (.5, 8), (.85, -58), (.98, -54), (1.06, 22), (1.4, 20), (BOTE, 0))}
    cuspir = {                                               # engole, a onda sobe pelos gomos, e a boca joga areia
        **{f"seg{k}": {"scale": chaves((0, (1, 1, 1)), (.3 + .16 * k, (1, 1, 1)), (.45 + .16 * k, (1.16, 1, 1.16)), (.62 + .16 * k, (1, 1, 1)), (CUSPIR, (1, 1, 1))),
                       "rotation": chaves((0, O), (1.2, (-7, 0, 0)), (1.5, (6, 0, 0)), (2.1, (5, 0, 0)), (CUSPIR, O))} for k in range(N)},
        "head": {"rotation": chaves((0, O), (1.2, (26, 0, 0)), (1.5, (-20, 0, 0)), (2.1, (-16, 0, 0)), (CUSPIR, O))}, **_boca((0, 0), (1.2, 22), (1.45, -44), (1.7, -36), (1.9, -44), (2.1, -36), (CUSPIR, 0))}
    enterrar = {                                             # fica reto e some na areia
        "root": {"position": chaves((0, O), (.5, (0, 6, 0)), (1.5, (0, FUNDO, 0)), (ENTERRAR, (0, FUNDO, 0)))},
        **{f"seg{k}": {"rotation": chaves((0, O), (.5, (-d * .5, 0, 0)), (.9, (-d * .9, 0, 0)), (ENTERRAR, (-d * .9, 0, 0)))} for k, (_, d) in enumerate(GOMOS)},
        "mound": {"scale": chaves((0, (1, 1, 1)), (1.2, (1.15, 1.3, 1.15)), (1.7, (.9, .5, .9)), (ENTERRAR, (.3, .1, .3)))}, **_boca((0, 0), (.5, 22), (ENTERRAR, 22))}
    return {"parado": sempre(parado), "andar": sempre(andar), "emergir": gesto(EMERGIR, emergir), "bote": gesto(BOTE, bote), "cuspir": gesto(CUSPIR, cuspir), "enterrar": gesto(ENTERRAR, enterrar, loop="hold_on_last_frame")}


MOB = Mob(
    nome="verme_das_areias", titulo={"pt_BR": "Verme das Areias", "en_US": "Sand Worm"}, corpo=corpo, movimentos=movimentos, densidade=1,
    faz="Chefe do deserto: sente seus passos, some na areia e sai embaixo de você. Quem anda agachado não é sentido.",
    acoes={"emergir": (EMERGIR, "minecraft:sand"), "bote": (BOTE, "minecraft:stick"), "cuspir": (CUSPIR, "minecraft:sandstone"), "enterrar": (ENTERRAR, "minecraft:iron_shovel")},
    melhor={"emergir": .36, "bote": .52, "cuspir": .56, "enterrar": .45}, ovo=("#C29264", "#A63E36"), caixa=(2.2, 4.6), limites=(8, 9, 3), vida=250, fixo=True)
