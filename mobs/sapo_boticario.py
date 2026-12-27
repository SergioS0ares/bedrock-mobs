"""Sapo-Boticário: engole os ingredientes, balança a barriga e cospe a poção pronta.

O frasco vive nas costas dele, e a cor mostra o que está fazendo: são três estados, um para cada poção. As verrugas acendem na mesma cor."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, retas, sempre
from .tinta import COURO, MADEIRA, liso

VERDE = [(34, 52, 30), (48, 74, 38), (66, 98, 46), (88, 124, 54), (114, 150, 66), (146, 178, 86), (184, 206, 122)]
CREME = [(142, 122, 82), (180, 160, 112), (210, 194, 144), (232, 220, 176), (246, 238, 206)]
BOCA = [(88, 26, 40), (132, 44, 58), (178, 72, 80), (214, 108, 108)]
VIDRO = [(120, 150, 150), (164, 194, 192), (206, 228, 224), (238, 250, 248)]
POCOES = {"cura": [(92, 12, 38), (156, 24, 58), (220, 48, 84), (250, 104, 128), (255, 176, 186), (255, 232, 232)],
          "visao": [(24, 28, 96), (42, 58, 160), (70, 104, 218), (112, 160, 248), (170, 208, 255), (230, 244, 255)],
          "salto": [(34, 84, 14), (64, 138, 22), (108, 196, 40), (160, 236, 78), (208, 252, 140), (242, 255, 214)]}
creme, boca, couro = liso(CREME, 3, .6, 3), liso(BOCA, 1, .55, 3), liso(COURO, 3, contorno=True)
almofada, rolha = liso(VERDE, 4, .6, 2), liso(MADEIRA, 5, .6, 2)


def pele(cor):
    """Verde de brejo com manchas escuras, barriga creme embaixo, e verrugas acesas da cor da poção."""
    def pinta(t, lado, cubo):
        a, m = t.ruido(5), t.ruido(3.4)
        if lado == "down":
            creme(t, lado, cubo)
            return
        t.tons(VERDE, 3 + (a > .55) + (lado == "up") - (t.y > t.h * .7) * (lado != "up"))
        t.tons(VERDE, 1 + (a > .5), m > .68)
        if min(t.w, t.h) >= 8:
            for _ in range(max(1, t.w * t.h // 130)):
                x, y = t.sorte.randrange(1, t.w - 3), t.sorte.randrange(1, max(2, int(t.h * .7) - 2))
                t.cor(VERDE[0], t.caixa(x - 1, y - 1, 4, 4))
                t.cor(cor[2], t.caixa(x, y, 2, 2), True)
                t.cor(cor[4], t.caixa(x, y, 1, 1), True)
    return pinta


def testa(cor):
    """O focinho largo: as narinas, e o beiço claro onde a boca abre."""
    def pinta(t, lado, cubo):
        pele(cor)(t, lado, cubo)
        if lado == "north":
            t.cor(VERDE[0], (t.y == 3) & ((abs(t.x - t.w / 2 + .5) > 1.6) & (abs(t.x - t.w / 2 + .5) < 3)))
        if lado not in ("up", "down"):
            t.tons(CREME, 1 + (t.x % 5 == 0), t.y == t.h - 1)
    return pinta


def queixo(t, lado, cubo):
    creme(t, lado, cubo)
    if lado not in ("up", "down"):
        t.tons(VERDE, 3 + (t.ruido(3) > .5), t.y == 0)
        t.cor(BOCA[0], t.y == 1) if lado == "north" else None


def olho(t, lado, cubo):
    """Dourado, com a pupila deitada."""
    if lado in ("up", "down", "south"):
        t.tons(VERDE, 3 + (t.ruido(2) > .5) + (lado == "up"))
        return
    t.tons([(150, 96, 16), (208, 150, 30), (246, 202, 72), (255, 236, 150)], 1 + (t.beira() > 0) + ((t.y < 3) & (t.beira() > 0)))
    t.cor((22, 16, 12), (t.y >= 3) & (t.y <= 4) & (t.x >= 1) & (t.x <= t.w - 2))
    t.cor(VERDE[3], t.y == 0)


def frasco(cor):
    """Vidro cheio de poção acesa, com bolhas e o brilho do vidro num canto."""
    def pinta(t, lado, cubo):
        a, v = t.ruido(2.6), t.y / t.h
        t.tons(cor, 2 + (a > .5) + (v > .5) - (t.beira() == 0), luz=True)
        for _ in range(3 + t.w // 3):
            t.cor(cor[4], t.caixa(t.sorte.randrange(1, max(2, t.w - 1)), t.sorte.randrange(1, max(2, t.h - 1)), 1, 1), True)
        if lado not in ("up", "down"):
            t.tons(VIDRO, 2 + (t.x == 1), (t.x >= 1) & (t.x <= 2) & (t.y >= 1) & (t.y <= t.h // 2))
            t.tons(VIDRO, 0, t.y == 0)
    return pinta


vidro = liso(VIDRO, 1, .6, 2)
LADOS = (("left", 1), ("right", -1))


def corpo(estado="cura"):
    cor = POCOES[estado]
    p, f = pele(cor), frasco(cor)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 3, 2), [c(p, [-6, 1.75, -4], [12, 7.5, 11.5]), c(queixo, [-6.5, 4, -9], [13, 4, 9], up=boca), c(couro, [-6.25, 1.5, 1.25], [12.5, 8, 1.5])]),
        osso("sac", "body", (0, 5, -7), [c(creme, [-3.5, 2.25, -9.25], [7, 3.75, 6])]),
        osso("head", "body", (0, 8.5, 0), [c(testa(cor), [-6.75, 8.25, -9.25], [13.5, 3.75, 9.75], down=boca), c(p, [-4.5, 11.75, -5.75], [9, 1.25, 5.5])]),
        *[osso(f"eye_{n}", "head", (4.5 * s, 12, -5.5), [par(s, olho, [2.95, 11.25, -8.1], [4, 4, 4])]) for n, s in LADOS],
        osso("tongue", "body", (0, 8, 0), [c(liso(BOCA, 3, .6, 2), [-1.5, 7.9, -7.5], [3, .7, 7]), c(liso(BOCA, 3, .6, 2), [-2, 7.8, -8.5], [4, .9, 1.5])]),
        osso("flask", "body", (0, 9, 4.5), [
            c(f, [-2.75, 8.75, 2.85], [5.5, 5, 4.5]), c(vidro, [-1.25, 13.5, 3.75], [2.5, 1.75, 2.5]), c(rolha, [-.9, 14.75, 4.1], [1.8, 1.75, 1.8])]),
        *[osso(f"vial_{n}", "body", (4.25 * s, 9, 4.5), [par(s, f, [3.25, 8.75, 3.5], [2, 3, 2]), par(s, rolha, [3.7, 11.5, 3.95], [1.1, 1.25, 1.1])], (-6, 0, 12 * s)) for n, s in LADOS],
        *[osso(f"arm_{n}", "body", (5.5 * s, 4, -5), [par(s, p, [4.75, .75, -6.5], [2.75, 4.25, 3]), par(s, almofada, [4, 0, -9], [4.25, 1, 4.5])], (0, -12 * s, 0)) for n, s in LADOS],
        *[osso(f"leg_{n}", "root", (6 * s, 3.5, 5), [par(s, p, [5, 1, 1], [3.75, 5.25, 7])], (0, -8 * s, 0)) for n, s in LADOS],
        *[osso(f"foot_{n}", f"leg_{n}", (7 * s, .75, 6), [par(s, almofada, [5, 0, -2.75], [4.75, 1.1, 9])]) for n, s in LADOS]]


ENGOLIR, MISTURAR, CUSPIR = 2.0, 2.8, 2.0
O, UM = (0, 0, 0), (1, 1, 1)


def movimentos():
    pulo = "math.max(0, math.sin(q.modified_distance_moved * 55))"
    parado = {
        "sac": {"scale": [onda(.07, 170, 0, 1.03), onda(.09, 170, 0, 1.03), onda(.12, 170, 0, 1.05)]}, "body": {"scale": [1, onda(.015, 85, 0, 1), 1]},
        "head": {"rotation": ["q.target_x_rotation * 0.15", "math.clamp(q.target_y_rotation, -20, 20) * 0.25", 0]}, "flask": {"rotation": [onda(2, 100), 0, onda(3, 70)]},
        **{f"eye_{n}": {"position": [0, "math.mod(q.anim_time, 3.7) > 3.52 ? -2.2 : 0", 0]} for n, _ in LADOS}}
    andar = {                                                # pula: as pernas de trás esticam e o corpo empina
        "root": {"position": [0, f"{pulo} * 6", 0], "rotation": [f"{pulo} * -14", 0, 0]}, **{f"leg_{n}": {"rotation": [f"{pulo} * 58", 0, 0]} for n, _ in LADOS}, **{f"foot_{n}": {"rotation": [f"{pulo} * 30", 0, 0]} for n, _ in LADOS},
        **{f"arm_{n}": {"rotation": [f"{pulo} * -34", 0, 0]} for n, _ in LADOS}}
    engolir = {                                              # a língua busca o ingrediente, a boca fecha e ele engole com os olhos
        "head": {"rotation": chaves((0, O), (.25, (-34, 0, 0)), (.75, (-36, 0, 0)), (.9, (4, 0, 0)), (1.05, O), (ENGOLIR, O))},
        "tongue": {"position": retas((0, O), (.25, (0, 0, -1)), (.42, (0, 0, -13)), (.52, (0, 0, -13)), (.72, O), (ENGOLIR, O)), "rotation": chaves((0, O), (.3, (-6, 0, 0)), (.7, O), (ENGOLIR, O))},
        "body": {"position": chaves((0, O), (.3, (0, 0, -1)), (.8, (0, 0, .6)), (1.2, (0, .6, 0)), (ENGOLIR, O)), "scale": chaves((0, UM), (1, UM), (1.25, (1.07, .94, 1.05)), (1.5, (.98, 1.03, .98)), (ENGOLIR, UM))},
        **{f"eye_{n}": {"position": chaves((0, O), (.85, O), (1.05, (0, -2.6, 0)), (1.35, (0, -2.6, 0)), (1.6, O), (ENGOLIR, O))} for n, _ in LADOS}}
    misturar = {                                             # sacode a barriga: o frasco pula nas costas e o papo enche
        "body": {"rotation": chaves((0, O), *((.25 + .15 * k, (0, 0, 7 if k % 2 else -7)) for k in range(13)), (2.4, O), (MISTURAR, O)), "position": chaves((0, O), *((.25 + .15 * k, (0, 1.2 if k % 2 else -.4, 0)) for k in range(13)), (2.4, O), (MISTURAR, O))},
        "flask": {"rotation": chaves((0, O), *((.3 + .15 * k, (0, 0, -16 if k % 2 else 16)) for k in range(13)), (2.45, O), (MISTURAR, O)), "scale": chaves((0, UM), (.4, (1.1, 1.1, 1.1)), (1.2, (1.24, 1.24, 1.24)), (1.6, (1.12, 1.12, 1.12)), (2.1, (1.3, 1.3, 1.3)), (MISTURAR, UM))},
        "sac": {"scale": chaves((0, UM), (.8, (1.4, 1.6, 1.7)), (1.3, (1.1, 1.1, 1.2)), (2, (1.5, 1.7, 1.9)), (MISTURAR, UM))},
        **{f"vial_{n}": {"rotation": chaves((0, O), *((.3 + .15 * k, (0, 0, (12 if k % 2 else -12) * s)) for k in range(13)), (2.45, O), (MISTURAR, O))} for n, s in LADOS}}
    cuspir = {                                               # enche o papo, joga o corpo para a frente e a poção sai
        "body": {"rotation": chaves((0, O), (.55, (-14, 0, 0)), (.75, (9, 0, 0)), (1.2, (6, 0, 0)), (CUSPIR, O)), "position": chaves((0, O), (.55, (0, 0, 2)), (.75, (0, .5, -3)), (1.2, (0, 0, -2)), (CUSPIR, O))},
        "sac": {"scale": chaves((0, UM), (.55, (1.5, 1.7, 1.8)), (.75, (.9, .9, .9)), (CUSPIR, UM))},
        "head": {"rotation": chaves((0, O), (.55, (3, 0, 0)), (.75, (-40, 0, 0)), (1.1, (-34, 0, 0)), (1.35, (2, 0, 0)), (CUSPIR, O))},
        "tongue": {"position": retas((0, O), (.6, O), (.78, (0, 0, -6)), (1.05, (0, 0, -5)), (1.25, O), (CUSPIR, O))}, "flask": {"scale": chaves((0, UM), (.6, (1.05, 1.05, 1.05)), (.85, (.86, .86, .86)), (CUSPIR, UM))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "engolir": gesto(ENGOLIR, engolir), "misturar": gesto(MISTURAR, misturar), "cuspir": gesto(CUSPIR, cuspir)}


MOB = Mob(
    nome="sapo_boticario", titulo={"pt_BR": "Sapo-Boticário", "en_US": "Apothecary Toad"}, corpo=corpo, movimentos=movimentos, estados=("cura", "visao", "salto"),
    faz="Engole ingredientes e cospe uma poção pronta. A cor do frasco nas costas mostra qual está fazendo.", no_estado={"misturar": "visao", "cuspir": "salto"},
    acoes={"engolir": (ENGOLIR, "minecraft:nether_wart"), "misturar": (MISTURAR, "minecraft:glowstone_dust"), "cuspir": (CUSPIR, "minecraft:glass_bottle")},
    melhor={"engolir": .23, "misturar": .45, "cuspir": .42}, ovo=("#587C36", "#DC3054"), caixa=(1, 1), limites=(3, 2.8, .8), vida=26)
