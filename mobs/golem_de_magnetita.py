"""Golem de Magnetita: uma estátua pomposa que mantém a chunk carregada e segura o item que você der para ela. Ideia de um amigo do dono.

É o único que já faz no jogo o que promete, só com JSON: `minecraft:tick_world` carrega as chunks em volta, `mob.recebe` dá e tira o item como o Allay (que aparece
no osso `rightItem`), e `mob.poses` troca de pose com o jogador agachado, como um estande de armadura. A espada de diamante é só um exemplo para a prévia."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import campo, liso, onde

PEDRA = [(54, 56, 61), (86, 88, 93), (112, 114, 118), (136, 138, 141), (158, 160, 162), (182, 184, 185), (210, 211, 211)]
MADEIRA = [(44, 26, 14), (68, 42, 22), (94, 60, 32), (120, 80, 44), (146, 102, 60), (174, 128, 80), (204, 160, 108)]
OURO = [(128, 80, 16), (180, 122, 26), (224, 168, 46), (248, 210, 84), (255, 238, 156)]
VELUDO = [(70, 12, 26), (100, 18, 34), (134, 28, 44), (166, 44, 58)]
RENDA = [(150, 148, 152), (196, 194, 196), (226, 224, 224), (244, 243, 242), (255, 255, 254)]
BIGODE = [(104, 44, 14), (162, 76, 24), (206, 112, 40), (236, 156, 72)]
ARO = [(30, 104, 128), (60, 170, 190), (140, 230, 236), (226, 255, 255)]
GEMA = [(20, 104, 116), (52, 182, 186), (128, 236, 228), (222, 255, 250)]
NEGRO = (24, 22, 28)
LADOS = (("left", 1), ("right", -1))


def magnetita(moldura=True):
    """O bloco do jogo: pedra lavrada, com o quadro entalhado em volta e a rosa no meio."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, b = campo(x, y, z, 2.2), campo(x, y, z, .9, 5)
        t.tons(PEDRA, 3 + (a > .5) + (b > .7) - (b < .27) + (lado == "up") - (lado == "down"))
        t.moldura(PEDRA)
        if not moldura or min(t.w, t.h) < 14:
            return
        t.cor(PEDRA[1], t.beira() == 3)
        t.cor(PEDRA[6], (t.beira() == 4) & (t.y < t.h / 2) & (t.x < t.w - 4))
        p, q = abs(t.x - (t.w - 1) / 2), abs(t.y - (t.h - 1) / 2)
        rosa = (p + q < 4.2) | (p < 1.2) & (q < 5.4) | (q < 1.2) & (p < 5.4)
        t.cor(PEDRA[1], rosa)
        t.cor(PEDRA[0], (p + q < 2.6))
    return pinta


def madeira(tom=0, ouro=False):
    """Moldura de carvalho escuro: veio comprido, friso claro em cima, e pinos de ouro nas pontas quando pede."""
    def pinta(t, lado, cubo):
        deitada = t.w >= t.h
        r = t.ruido(7, 1.2) if deitada else t.ruido(1.2, 7)
        t.tons(MADEIRA, 2 + tom + (r > .4) + (r > .66) + (lado == "up") - (lado == "down"))
        if min(t.w, t.h) >= 3:
            t.cor(MADEIRA[0], t.beira() == 0)
            t.cor(MADEIRA[6], (t.y == 1 if deitada else t.x == 1) & (t.beira() > 0) & (r > .3))
        if ouro and max(t.w, t.h) >= 20 and min(t.w, t.h) >= 3:
            ponta = (np.minimum(t.x, t.w - 1 - t.x) if deitada else np.minimum(t.y, t.h - 1 - t.y))
            t.tons(OURO, 2 + (t.y < t.h / 2), (ponta < 3) & (t.beira() > 0))
    return pinta


def ouro(t, lado, cubo):
    a = t.ruido(2)
    t.tons(OURO, 1 + (a > .35) + (a > .62) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 4:
        t.cor(OURO[0], t.beira() == 0)


def franja(t, lado, cubo):
    ouro(t, lado, cubo)
    if lado not in ("up", "down"):
        t.tons(OURO, 1 + 2 * (t.x % 2), t.y > 0)


def renda(t, lado, cubo):
    """A gola de renda, toda pregueada."""
    if lado in ("up", "down"):
        t.tons(RENDA, 1 + ((t.x + t.y) % 3 > 0) + (t.beira() == 0))
        return
    t.tons(RENDA, np.array([1, 3, 4, 3])[t.x % 4] - (t.y > t.h * .6))


def rosto(t, lado, cubo):
    """O retrato dentro da moldura: pálpebra a meio pau, olhando a gente de cima, e o monóculo."""
    x, y, z = onde(t, lado, cubo)
    a = campo(x, y, z, 1.6, 2)
    t.tons(PEDRA, 4 + (a > .45) + (y > 38) - (a < .25))
    p = abs(x)
    t.cor(PEDRA[2], (p > .7) & (p < 3.8) & (y > 35.6) & (y < 38.4))
    t.cor(PEDRA[1], (p > .9) & (p < 3.6) & (y > 37.2) & (y < 37.7))
    t.cor((246, 246, 240), (p > 1.1) & (p < 3.4) & (y > 36) & (y < 37.2))
    t.cor(NEGRO, (abs(p - 2.2) < .55) & (y > 36) & (y < 37.2))
    t.cor((90, 130, 190), (abs(x - 2.45) < .3) & (y > 36.4) & (y < 37) | (abs(x + 1.95) < .3) & (y > 36.4) & (y < 37))
    longe = np.hypot(x - 2.2, y - 36.8)
    t.tons(OURO, 2 + (y > 36.8), (longe > 1.75) & (longe < 2.35))
    t.tons(OURO, 2, (abs(x - 4.1) < .3) & (y < 36.2) & (t.y % 2 == 0))
    t.cor(PEDRA[1], (p < 1.4) & (abs(y - 33.4) < .3))


def veludo(t, lado, cubo):
    """A capa: veludo com a barra de ouro, e a gola de arminho em cima."""
    a = t.ruido(1.6, 9)
    t.tons(VELUDO, 1 + (a > .4) + (a > .7))
    if lado in ("north", "south"):
        t.tons(OURO, 2 + (t.x % 2), (t.x < 2) | (t.x >= t.w - 2) | (t.y >= t.h - 2))
        t.tons(RENDA, 2 + (t.ruido(1.5) > .5), t.y < 5)
        t.cor(NEGRO, (t.y < 5) & (t.x % 5 == 2) & (t.y % 3 == 1))


def bussola(t, lado, cubo):
    t.tons(RENDA, 3 + (t.beira() > 1))
    t.cor(OURO[0], t.beira() == 0)


def ponteiro(t, lado, cubo):
    t.cor((206, 40, 44), t.y < t.h / 2)
    t.cor((70, 74, 84), t.y >= t.h / 2)


def placa(t, lado, cubo):
    ouro(t, lado, cubo)
    if lado == "north":
        t.cor(OURO[0], (t.y == t.h // 2) & (t.x > 2) & (t.x < t.w - 3) & (t.x % 4 != 1))


def luz(t, lado, cubo): t.tons(ARO, 1 + (t.x % 2) + (t.y < t.h * .3), luz=True)


bigode, luva, lamina, meia = liso(BIGODE, 1, .55, 2), liso(RENDA, 3, .55, 2, contorno=True), liso(GEMA, 2, .5, 1.5), liso(RENDA, 2, .6, 2)


def corpo(estado="mordomo"):
    m, lisa, mad, mad_ouro = magnetita(), magnetita(False), madeira(), madeira(0, True)
    return [
        osso("root", None, (0, 0, 0)),
        osso("pedestal", "root", (0, 0, 0), [c(mad_ouro, [-11, 0, -10], [22, 3, 20]), c(m, [-9.4, 2.9, -8.4], [18.8, 2.2, 16.8]), detalhe(c(placa, [-4, .5, -10.6], [8, 2, .8]))]),
        osso("body", "root", (0, 13, 0), [c(mad_ouro, [-5.8, 12, -4.2], [11.6, 4.4, 8.4])]),
        *[osso(f"leg_{n}", "body", (3.2 * s, 13, 0), [par(s, meia, [1.3, 7.4, -1.9], [3.8, 5.6, 3.8]), silhueta(par(s, mad, [.95, 10.3, -2.25], [4.5, 1.2, 4.5])), par(s, madeira(-1), [.8, 5.05, -4.4], [4.8, 2.5, 6.8]), detalhe(par(s, ouro, [2, 6, -4.8], [2.4, 1.7, .6]))]) for n, s in LADOS],
        osso("torso", "body", (0, 16, 0), [
            c(m, [-7.4, 16, -5.4], [14.8, 13.4, 10.8]), c(lisa, [-5.6, 18.6, -7.2], [11.2, 8.8, 2]), *[c(mad_ouro, [-8.4, y, -6.4], [16.8, 1.9, 12.8]) for y in (15.7, 27.8)],
            *[p for z in (-6.1, 4.3) for p in dois(mad, [6.2, 17.5, z], [1.9, 10.4, 1.8])], silhueta(c(renda, [-6, 29.6, -6], [12, 1.9, 12]))]),
        osso("medal", "torso", (0, 23, -7.2), [
            *[detalhe(p) for p in dois(liso(VELUDO, 2), [.3, 23.6, -7.65], [1.6, 4.2, .4], (0, 0, -14), (0, 27.6, -7.4))], *[silhueta(c(ouro, [-2.1, 20.2, -8 - .1 * k], [4.2, 4.2, .9], [0, 0, 45 * k] if k else None, [0, 22.3, -7.6])) for k in (0, 1)], detalhe(c(bussola, [-1.5, 20.8, -8.4], [3, 3, .5]))]),
        osso("needle", "medal", (0, 22.3, -8.5), [detalhe(c(ponteiro, [-.35, 20.9, -8.7], [.7, 2.8, .4]))], (0, 0, 24)),
        osso("cape", "torso", (0, 28.6, 6), [c(veludo, [-7, 11.6, 6.3], [14, 17.4, 1])], (7, 0, 0)),
        osso("head", "torso", (0, 31, 0), [
            c(m, [-5, 31.3, -4.6], [10, 10.2, 9.8], north=rosto), *[c(mad_ouro, [-6.6, y, -6.2], [13.2, 2, 2.4]) for y in (31.4, 40.2)], *dois(mad, [4.6, 33.3, -6], [1.9, 7, 2.2]), c(mad, [-5.5, 40.6, -3.7], [11, 1.5, 9.4]),
            silhueta(c(madeira(1), [-3.6, 42, -5.9], [7.2, 1.8, 1.8])), silhueta(c(madeira(1), [-1.8, 43.7, -5.9], [3.6, 1.8, 1.8])), detalhe(c(ouro, [-1, 42.4, -6.4], [2, 2, .6])), detalhe(c(lisa, [-.8, 34.6, -5.8], [1.6, 2, 1.4]))]),
        *[osso(f"brow_{n}", "head", (2.2 * s, 38.8, -4.8), [detalhe(par(s, bigode, [.8, 38.4, -5.2], [2.9, .9, .7], (0, 0, -8)))]) for n, s in LADOS],
        *[osso(f"moustache_{n}", "head", (0, 34.2, -5.2), [silhueta(par(s, bigode, [.1, 33.6, -5.7], [4, 1.3, 1.2], (0, 0, 8), (0, 34.2, -5.2))), detalhe(par(s, bigode, [3.8, 34, -5.66], [1.1, 2, 1.1], (0, 0, 8), (0, 34.2, -5.2)))]) for n, s in LADOS],
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "torso", (10.2 * s, 27, 0), [par(s, mad_ouro, [7.7, 27.7, -3.7], [6.6, 1.8, 7.4]), silhueta(par(s, franja, [7.9, 26.2, -3.5], [6.6, 1.6, 7])), par(s, lisa, [8.4, 19.6, -2], [4, 7, 4])], (0, 0, -4 * s)),
            osso(f"forearm_{n}", f"arm_{n}", (10.4 * s, 20, 0), [par(s, lisa, [8.6, 14.4, -1.8], [3.6, 5.6, 3.6]), silhueta(par(s, mad, [7.9, 13.4, -2.5], [5, 1.9, 5]))]),
            osso(f"hand_{n}", f"forearm_{n}", (10.4 * s, 13.4, 0), [silhueta(par(s, luva, [8.6, 10, -1.8], [3.6, 3.5, 3.6]))]))],
        osso("rightItem", "hand_right", (-10.4, 12.4, 1)),
        osso("example", "hand_right", (-10.4, 11.6, 0), [silhueta(c(lamina, [-10.9, 10.5, -13.6], [1, 2.2, 9.8])), silhueta(c(liso(GEMA, 1), [-11.1, 9.2, -3.9], [1.4, 4.8, 1.3])), detalhe(c(mad, [-10.8, 11, -2.7], [.8, 1.2, 4.6]))]),
        *[osso(f"post_{i}", "root", (x, 22, z), [detalhe(c(luz, [x - .5, 18, z - .5], [1, 8, 1]))]) for i, (x, z) in enumerate(((3, -3), (3, 3), (-3, 3), (-3, -3)))]]


RECEBER, CARREGAR = 2.4, 3.4
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)


def _dois(osso_, x, y=0, z=0):
    """O mesmo giro nos dois lados; y e z são escritos para o esquerdo."""
    return {f"{osso_}_{n}": (x, y * s, z * s) for n, s in LADOS}


# cada pose é só giro. No braço: x negativo leva a mão para a frente; z negativo abre o esquerdo, e z positivo abre o direito
POSES = {
    "mordomo": {"torso": (-4, 0, 0), "head": (-9, 12, 0), "arm_right": (-10, 0, 6), "forearm_right": (-82, 0, 0), "arm_left": (24, 0, 2), "forearm_left": (2, 0, 50), "cape": (9, 0, 0)},
    "heroi": {"torso": (-9, 0, 0), "head": (-7, -26, 0), **_dois("arm", 6, 0, -42), **_dois("forearm", 0, 0, 84), **_dois("leg", 0, 0, -9), "cape": (24, 0, 8)},
    "campeao": {"torso": (-6, 10, 0), "head": (-24, 4, 0), "arm_right": (-172, 0, 10), "hand_right": (82, 0, 0), "arm_left": (6, 0, -42), "forearm_left": (0, 0, 84), "leg_left": (-14, 0, 0), "leg_right": (10, 0, 0), "cape": (16, 0, 0)},
    "reverencia": {"torso": (34, 0, 0), "head": (10, 0, 0), "arm_right": (-34, 0, -10), "forearm_right": (-46, 0, -62), "arm_left": (44, 0, -34), "leg_left": (18, 0, 0), "leg_right": (-6, 0, 0), "cape": (-26, 0, 0)},
    "apontar": {"torso": (-4, -14, 0), "head": (-6, -28, 0), "arm_left": (-92, -34, 0), "forearm_left": (-4, 0, 0), "arm_right": (10, 0, 40), "forearm_right": (0, 0, -82), "leg_left": (-10, 0, 0), "leg_right": (8, 0, 0), "cape": (12, 0, -6)},
    "pensador": {"torso": (10, 0, 0), "head": (14, 10, 5), "arm_left": (-52, 0, 12), "forearm_left": (-112, 0, 22), "arm_right": (-24, 0, -4), "forearm_right": (-62, 0, -58)},
    "bailarina": {"torso": (-6, 0, 0), "head": (-10, 14, 8), **_dois("arm", 0, 0, -146), **_dois("forearm", 0, 0, -48), "leg_left": (0, 0, -52), "leg_right": (0, 0, -4), "cape": (10, 0, 12)},
    "continencia": {"torso": (-7, 0, 0), "head": (-10, 0, 0), "arm_left": (-57, -49, -75), "forearm_left": (-80, -13, -21), "arm_right": (-10, 0, 6), "forearm_right": (-82, 0, 0)}}


def movimentos():
    def pose(nome):
        """Parado de verdade, como estátua. Só o peito enche um pouco, e o bigode treme de vez em quando."""
        sai = {o: {"rotation": g} for o, g in POSES[nome].items()}
        sai["torso"]["scale"] = [1, onda(.006, 60, 0, 1), onda(.01, 60, 0, 1)]
        return sai | {f"moustache_{n}": {"rotation": [0, 0, f"math.sin(q.anim_time * 41) > 0.94 ? math.sin(q.anim_time * 1700) * {5 * s} : 0"]} for n, s in LADOS} | {"needle": {"rotation": [0, 0, onda(9, 50)]}, "brow_left": {"position": [0, onda(.25, 33, 0, .25), 0]}}
    andar = {"body": {"rotation": [0, 0, passo(3, 0, 40)]}}       # quem empurra a estátua só faz ela balançar
    receber = {                                              # examina o que ganhou, ergue a sobrancelha, e aprova com a cabeça
        "head": {"rotation": chaves((0, O), (.35, (24, -16, 0)), (1, (26, -18, 0)), (1.3, (-8, 0, 0)), (1.5, (6, 0, 0)), (1.7, (-8, 0, 0)), (1.9, (4, 0, 0)), (RECEBER, O))}, "torso": {"rotation": chaves((0, O), (.35, (4, -6, 0)), (1, (4, -6, 0)), (1.35, (-5, 0, 0)), (1.9, (-4, 0, 0)), (RECEBER, O))},
        "brow_left": {"position": chaves((0, O), (.45, O), (.7, (0, 1, 0)), (1.1, (0, 1, 0)), (1.4, O), (RECEBER, O))}, "brow_right": {"position": chaves((0, O), (.45, O), (.7, (0, -.3, 0)), (1.1, (0, -.3, 0)), (1.4, O), (RECEBER, O))},
        **{f"moustache_{n}": {"rotation": chaves((0, O), (1.2, O), *[(1.3 + .1 * k, (0, 0, (9 if k % 2 else -3) * s)) for k in range(6)], (2.1, O), (RECEBER, O))} for n, s in LADOS}, "hand_right": {"rotation": chaves((0, O), (.3, (-10, 0, 0)), (.7, (0, 0, 14)), (1.1, (0, 0, -10)), (1.5, O), (RECEBER, O))},
        "cape": {"rotation": chaves((0, O), (1.3, O), (1.5, (12, 0, 0)), (1.9, (-2, 0, 0)), (RECEBER, O))}}

    def marco(x, z):
        """Um marco de luz: sai do pedestal, corre até a quina, cresce, e volta."""
        dx, dz = 24 * np.sign(x) - x, 24 * np.sign(z) - z
        chao, longe = (0, -14, 0), (float(dx), -14, float(dz))
        return {"position": retas((0, O), (.5, O), (.51, chao), (1.0, longe), (1.3, (longe[0], -4, longe[2])), (2.6, (longe[0], -4, longe[2])), (2.95, chao), (2.96, O), (CARREGAR, O)),
                "scale": retas((0, UM), (.5, UM), (.51, (1.4, .3, 1.4)), (1.0, (1.4, .3, 1.4)), (1.3, (1.6, 2.2, 1.6)), (2.6, (1.6, 2.2, 1.6)), (2.95, (1.4, .1, 1.4)), (2.96, UM), (CARREGAR, UM))}
    carregar = {                                             # estufa o peito, a bússola enlouquece, e quatro marcos de luz cercam a chunk
        "torso": {"rotation": chaves((0, O), (.35, (6, 0, 0)), (.7, (-8, 0, 0)), (2.6, (-7, 0, 0)), (CARREGAR, O)), "scale": chaves((0, UM), (.35, (.98, .97, .98)), (.7, (1.05, 1.03, 1.08)), (2.6, (1.04, 1.02, 1.06)), (CARREGAR, UM))}, "head": {"rotation": chaves((0, O), (.35, (8, 0, 0)), (.7, (-12, 0, 0)), (2.6, (-10, 0, 0)), (CARREGAR, O))},
        "needle": {"rotation": retas((0, O), (.4, O), (2.7, (0, 0, 2160)), (2.71, O), (CARREGAR, O))}, "medal": {"scale": chaves((0, UM), (.7, (1.35, 1.35, 1.2)), *[(1 + .2 * k, (1.2, 1.2, 1.1) if k % 2 else (1.35, 1.35, 1.2)) for k in range(8)], (2.8, UM), (CARREGAR, UM))},
        **{f"moustache_{n}": {"rotation": chaves((0, O), (.7, (0, 0, 14 * s)), (2.6, (0, 0, 12 * s)), (CARREGAR, O))} for n, s in LADOS}, **{f"brow_{n}": {"position": chaves((0, O), (.7, (0, .8, 0)), (2.6, (0, .8, 0)), (CARREGAR, O))} for n, _ in LADOS}, "cape": {"rotation": chaves((0, O), (.7, (20, 0, 0)), (1.2, (10, 0, 4)), (1.8, (18, 0, -4)), (2.4, (10, 0, 2)), (CARREGAR, O))},
        **{f"post_{i}": marco(x, z) for i, (x, z) in enumerate(((3, -3), (3, 3), (-3, 3), (-3, -3)))}}
    return {"parado": sempre(pose("mordomo")), "andar": sempre(andar), **{p: sempre(pose(p)) for p in list(POSES)[1:]}, "receber": gesto(RECEBER, receber), "carregar": gesto(CARREGAR, carregar)}


MOB = Mob(
    nome="golem_de_magnetita", titulo={"pt_BR": "Golem de Magnetita", "en_US": "Lodestone Golem"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=tuple(POSES), repouso={p: p for p in list(POSES)[1:]}, poses=True, recebe="receber", exemplo=("example",), fixo=True,
    faz="Estátua pomposa que mantém a chunk carregada. Segura o item que você der, e troca de pose quando você toca nela agachado.",
    acoes={"receber": (RECEBER, None), "carregar": (CARREGAR, "minecraft:compass")}, melhor={"receber": .3, "carregar": .55}, ovo=("#A0A2A4", "#78502C"), caixa=(1.4, 2.8), limites=(5, 5.5, 1.9), vida=60,
    componentes={"minecraft:tick_world": {"radius": 2, "never_despawn": True}})
