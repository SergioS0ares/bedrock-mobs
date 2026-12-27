"""Mariposa-Lanterna: a cauda dela é uma lanterna de ferro, e a chama lá dentro nunca apaga.

Voa em volta de quem ela gosta e ilumina o caminho. Quando um monstro chega perto, a luz e as manchas das asas ficam vermelhas: é a outra pintura."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, sempre
from .tinta import FERRO, FOGO, aceso, chapa, onde, pelo

ASA = [(38, 24, 34), (58, 38, 50), (82, 54, 66), (110, 74, 82), (142, 100, 98), (184, 142, 122), (226, 196, 160)]
LA = [(112, 82, 66), (150, 114, 88), (188, 152, 116), (218, 188, 148), (240, 220, 184), (252, 242, 218)]
BRASA = [(82, 8, 16), (142, 16, 24), (206, 34, 34), (244, 74, 52), (255, 142, 96), (255, 218, 188)]
la = pelo(LA, 2)


def asa(luz):
    """O desenho da asa corre pelas peças todas: faixas claras seguindo a curva da ponta, e um olho aceso em cada uma."""
    def pinta(t, lado, cubo):
        x, _, z = onde(t, lado, cubo)
        x, frente = abs(x), cubo["origin"][2] < 2            # as da frente e as de trás têm desenhos diferentes
        raio = np.hypot(x - 2, (z - (-1 if frente else 3)) * 1.25)
        fio = t.ruido(1.3, 4)
        faixa = (raio % 5.2) / 5.2
        t.tons(ASA, 2 + (fio > .5) + (faixa > .62) + 2 * (faixa > .84) - (raio > (15 if frente else 11)))
        t.tons(ASA, 5 + (fio > .5), (faixa > .78) & (faixa < .9))
        cx, cz = (12.5, -2.5) if frente else (8.4, 6.8)
        d = np.hypot(x - cx, z - cz)
        t.cor(ASA[0], d < 2.7)
        t.cor(ASA[6], (d < 2.2) & (d > 1.5))
        t.tons(luz, 3 + (d < .9), d <= 1.5, luz=True)
        if lado == "down":
            escura = t.px[..., 3] == 255
            t.px[escura, :3] = (t.px[escura, :3] * .8).astype(np.uint8)
    return pinta


def olho(t, lado, cubo):
    t.tons([(16, 10, 18), (34, 20, 36), (64, 38, 60)], (t.x + t.y) % 2 + (t.y < 2))
    t.cor((236, 226, 240), t.caixa(1, 1, 1, 1))


def pena(t, lado, cubo):
    """A antena é um pente de pelos."""
    t.tons(LA, 1 + 2 * (t.y % 2) + (t.x == t.w // 2))


def vidro(luz):
    """O fogo dentro da lanterna: branco no meio, mais fundo nas beiras."""
    def pinta(t, lado, cubo):
        longe = np.hypot((t.x - (t.w - 1) / 2) / t.w, (t.y - t.h * .62) / t.h * .8)
        t.tons(luz, 5 - (longe > .12) - (longe > .26) - (longe > .42) - (t.ruido(2.5) > .7), luz=True)
    return pinta


def corpo(estado="calma"):
    luz = FOGO if estado == "calma" else BRASA
    ferro, asas, chama = chapa(.12, None, FERRO), asa(luz), vidro(luz)
    lados = (("left", 1), ("right", -1))
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 12, 0), [
            c(la, [-3.5, 8.75, -3.5], [7, 6.5, 7]), c(pelo(LA, 3), [-4.25, 9.5, -4.75], [8.5, 6.5, 3]),                                     # o peito e a gola
            c(pelo(ASA, 3), [-2.5, 8.25, 3], [5, 5, 4.5])]),
        osso("head", "body", (0, 12, -4.5), [c(pelo(LA, 1), [-2.5, 9.25, -8.25], [5, 4.75, 4]), *dois(olho, [1.35, 9.75, -8.75], [2, 3, 3])]),
        *[osso(f"antenna_{n}", "head", (1.25 * s, 14, -7.5), [par(s, pena, [.9, 14, -7.65], [2.25, 6.5, .3])], (24, 0, 26 * s)) for n, s in lados],
        *[osso(f"wing_{n}", "body", (3 * s, 14.5, -1), [par(s, asas, [3, 14.6, -4.5], [3.5, .3, 7]), par(s, asas, [6.5, 14.6, -8], [9.5, .3, 12]), par(s, asas, [16, 14.6, -7], [4, .3, 7.5])], (0, 8 * s, 14 * s)) for n, s in lados],
        *[osso(f"hindwing_{n}", "body", (3 * s, 13.5, 2), [par(s, asas, [3, 13.6, 2.5], [9.5, .3, 8.5]), par(s, asas, [7, 13.6, 11], [4, .3, 5.5])], (0, -6 * s, 4 * s)) for n, s in lados],
        *[osso(f"legs_{n}", "body", (2 * s, 9, -1.5), [par(s, pelo(ASA, 1), [1.75, 5.25, z], [.75, 4, .75], [a, 0, 14]) for z, a in ((-3, 18), (-.5, -4), (2, -26))]) for n, s in lados],
        osso("lantern", "body", (0, 10, 7), [
            c(ferro, [-1, 7, 6], [2, 3.25, 2]), c(ferro, [-1.75, 6, 5.25], [3.5, 1.25, 3.5]), c(ferro, [-3, 4.9, 4], [6, 1.25, 6]),
            c(chama, [-2.25, .5, 4.75], [4.5, 4.5, 4.5]), *[c(ferro, [x, .4, z], [1, 4.75, 1]) for x in (-2.75, 1.75) for z in (4.25, 8.75)], c(ferro, [-3, -.7, 4], [6, 1.25, 6])], light=(0, 2.5, 7))]


ILUMINAR, AVISAR, RODEAR = 2.4, 2.0, 2.8
O, UM = (0, 0, 0), (1, 1, 1)
LADOS = (("left", 1), ("right", -1))


def movimentos():
    def bate(forca, volta):
        return {**{f"wing_{n}": {"rotation": [0, onda(6 * s, volta, 90), onda(-forca * s, volta)]} for n, s in LADOS}, **{f"hindwing_{n}": {"rotation": [0, 0, onda(-forca * .8 * s, volta, -40)]} for n, s in LADOS}}
    parado = {
        **bate(44, 1100), "body": {"position": [0, f"{onda(1.4, 110)} + math.sin(q.anim_time * 1100 + 60) * -0.4", 0], "rotation": [onda(3, 110, 60), 0, onda(3, 70)]},
        "head": {"rotation": ["q.target_x_rotation * 0.4", "math.clamp(q.target_y_rotation, -45, 45) * 0.6", 0]}, "lantern": {"rotation": [onda(9, 150), 0, onda(6, 105, 50)]},
        **{f"antenna_{n}": {"rotation": [onda(7, 190, 70 * s), 0, 0]} for n, s in LADOS}, **{f"legs_{n}": {"rotation": [onda(8, 160, 50 * s), 0, 0]} for n, s in LADOS}}
    andar = {"body": {"rotation": [16, 0, 0]}, "lantern": {"rotation": [14, 0, 0]}, "head": {"rotation": [-12, 0, 0]}}
    iluminar = {                                             # sobe, joga a lanterna para a frente e a chama cresce
        "body": {"position": chaves((0, O), (.5, (0, 5, 1)), (1.7, (0, 6, 1)), (ILUMINAR, O)), "rotation": chaves((0, O), (.5, (-34, 0, 0)), (1.7, (-36, 0, 0)), (ILUMINAR, O))},
        "head": {"rotation": chaves((0, O), (.5, (26, 0, 0)), (1.7, (28, 0, 0)), (ILUMINAR, O))},
        "lantern": {"rotation": chaves((0, O), (.5, (-30, 0, 0)), (1.7, (-34, 0, 0)), (ILUMINAR, O)), "scale": chaves((0, UM), (.4, (.9, .9, .9)), (.7, (1.45, 1.45, 1.45)), (1.1, (1.3, 1.3, 1.3)), (1.5, (1.45, 1.45, 1.45)), (ILUMINAR, UM))}}
    avisar = {                                               # viu um monstro: treme de um lado para o outro e balança a luz
        "body": {"position": chaves((0, O), (.2, (0, 4, 2)), *((.35 + .15 * k, (2.5 if k % 2 else -2.5, 4, 2)) for k in range(9)), (AVISAR, O)), "rotation": chaves((0, O), (.2, (-20, 0, 0)), *((.35 + .15 * k, (-16, 0, 14 if k % 2 else -14)) for k in range(9)), (AVISAR, O))},
        "lantern": {"rotation": chaves((0, O), *((.3 + .15 * k, (0, 0, -34 if k % 2 else 34)) for k in range(10)), (AVISAR, O)), "scale": chaves((0, UM), (.3, (1.3, 1.3, 1.3)), (1.6, (1.3, 1.3, 1.3)), (AVISAR, UM))},
        **{f"antenna_{n}": {"rotation": chaves((0, O), (.2, (-34, 0, 0)), (1.6, (-34, 0, 0)), (AVISAR, O))} for n, _ in LADOS}}
    volta = [(.35 + .3 * k, k * 51.4) for k in range(8)]
    rodear = {                                               # dá uma volta inteira, inclinada para dentro da curva
        "body": {"position": chaves((0, O), *((t, (16 * np.sin(np.radians(a)), 2, 16 * np.cos(np.radians(a)) - 16)) for t, a in volta), (RODEAR, O)), "rotation": chaves((0, O), (.5, (10, 0, 26)), (2.3, (10, 0, 26)), (RODEAR, O))},
        "lantern": {"rotation": chaves((0, O), (.5, (10, 0, -30)), (2.3, (10, 0, -30)), (RODEAR, O))}}
    rodear["body"]["position"] = {t: {**v, "post": [round(float(x), 2) for x in v["post"]]} for t, v in rodear["body"]["position"].items()}
    return {"parado": sempre(parado), "andar": sempre(andar), "iluminar": gesto(ILUMINAR, iluminar), "avisar": gesto(AVISAR, avisar), "rodear": gesto(RODEAR, rodear)}


MOB = Mob(
    nome="mariposa_lanterna", titulo={"pt_BR": "Mariposa-Lanterna", "en_US": "Lantern Moth"}, corpo=corpo, movimentos=movimentos, estados=("calma", "alerta"),
    faz="Voa em volta de você à noite e ilumina o caminho. Se um monstro chega perto, a luz fica vermelha.", no_estado={"avisar": "alerta"},
    acoes={"iluminar": (ILUMINAR, "minecraft:glowstone_dust"), "avisar": (AVISAR, "minecraft:bone"), "rodear": (RODEAR, "minecraft:feather")},
    melhor={"iluminar": .4, "avisar": .3, "rodear": .35}, ovo=("#523642", "#F79C28"), caixa=(.8, .9), limites=(4, 3, .9), vida=12, voa=True)
