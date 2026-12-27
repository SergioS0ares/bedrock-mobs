"""Espantalho Vigia: de dia fica fincado na plantação, de braços abertos; de noite a abóbora acende e ele sai pulando numa perna só, com a foice.

São dois estados: `noite`, acordado, e `dia`, na estaca, com o rosto apagado. O corvo no ombro é amigo dele."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, retas, sempre
from .tinta import FERRO, FOGO, MADEIRA, chapa, liso

PALHA = [(104, 74, 28), (148, 110, 42), (188, 146, 60), (218, 180, 84), (240, 210, 120), (252, 232, 164)]
ABOBORA = [(104, 44, 14), (152, 70, 18), (196, 98, 24), (224, 128, 34), (240, 158, 56), (250, 190, 92)]
PANO = [(30, 44, 50), (42, 62, 70), (56, 82, 90), (74, 104, 112), (98, 130, 134), (132, 162, 160)]
SACO = [(92, 72, 50), (124, 98, 68), (152, 124, 88), (178, 150, 110), (202, 176, 136)]
PRETO = [(14, 14, 20), (24, 24, 34), (36, 36, 50), (54, 56, 76), (80, 86, 110)]


def palha(t, lado, cubo):
    """Feixe de palha: fios em pé, uns mais claros."""
    fio = t.ruido(1.1, 7)
    t.tons(PALHA, 1 + (fio > .3) + (fio > .5) + (fio > .72) - (t.y == t.h - 1) * (lado not in ("up", "down")))


def abobora(rosto=None):
    """Gomos da abóbora; na frente, o rosto entalhado, aceso ou apagado."""
    def pinta(t, lado, cubo):
        gomo, a = t.x % 6, t.ruido(4)
        t.tons(ABOBORA, 3 + (gomo == 2) - (gomo == 5) - 2 * (gomo == 0) + (a > .7) - (t.y > t.h * .8))
        if not rosto:
            return
        x, y = np.minimum(t.x, t.w - 1 - t.x), t.y           # metade do rosto, espelhada
        olho = (y >= 4) & (y <= 7) & (x >= 2 + (7 - y) * .5) & (x <= 7 - (7 - y) * .3)
        boca = (y >= 10) & (y <= 13) & (x >= 2 + (y > 12)) & ~((x % 4 == 0) & (y < 12)) & ~((x % 4 == 2) & (y > 11))
        nariz = (y >= 8) & (y <= 9) & (x >= 8 - (y > 8))
        corte = olho | boca | nariz
        fora = np.zeros_like(corte)
        fora[1:] |= corte[:-1]; fora[:-1] |= corte[1:]; fora[:, 1:] |= corte[:, :-1]; fora[:, :-1] |= corte[:, 1:]
        t.cor(ABOBORA[0], fora & ~corte)
        if rosto == "noite":
            t.tons(FOGO, 4 + (olho & (y < 7) & (x > 3)) - boca * (y > 12), corte, luz=True)
        else:
            t.cor((34, 16, 12), corte)
    return pinta


def camisa(t, lado, cubo):
    """Xadrez desbotado, com um remendo de saco e os pontos da costura."""
    a = t.ruido(5)
    t.tons(PANO, 2 + (t.x % 6 < 2) + (t.y % 6 < 2) + (a > .7) - (a < .2))
    if lado in ("north", "south") and min(t.w, t.h) >= 14:
        x, y = (3, 9) if lado == "north" else (9, 4)
        t.tons(SACO, 2 + (t.ruido(2) > .5), t.caixa(x, y, 6, 6))
        t.cor(SACO[0], t.caixa(x - 1, y - 1, 8, 8) & ~t.caixa(x, y, 6, 6) & ((t.x + t.y) % 2 == 0))
    if min(t.w, t.h) >= 5:
        t.cor(PANO[0], (t.y == t.h - 1) | (t.beira() == 0) & (a > .6))


def corda(t, lado, cubo): t.tons(SACO, 1 + ((t.x + t.y) % 3))


def chapeu(t, lado, cubo):
    """Palha trançada, com a fita escura na copa."""
    a = t.ruido(4)
    t.tons(PALHA, 1 + ((t.x // 2 + t.y // 2) % 2) + (a > .45) + (lado == "up") - (lado == "down"))
    if lado not in ("up", "down") and t.h >= 6 and t.w > 12:
        t.tons(PANO, 1 + (a > .5), t.y >= t.h - 3)
    if min(t.w, t.h) > 20:                                   # a aba, desfiada na beira
        t.tons(PALHA, 0, (t.beira() == 0) & (t.ruido(2) > .4))


def tronco(t, lado, cubo):
    fio = t.ruido(1.3, 7)
    t.tons(MADEIRA, 1 + (fio > .3) + (fio > .55) + (fio > .8) + (lado == "up"))
    t.cor(MADEIRA[0], fio < .1)


def pena(t, lado, cubo):
    a = t.ruido(2)
    t.tons(PRETO, 1 + (a > .4) + (a > .7) + (lado == "up"))


def cara_do_corvo(t, lado, cubo):
    pena(t, lado, cubo)
    if lado in ("east", "west"):
        t.cor((240, 210, 90), t.caixa(1 if lado == "west" else t.w - 2, 1, 1, 1))


aco = chapa(.12, None, FERRO, tom=2, contorno=False)
LADOS = (("left", 1), ("right", -1))
CAI = 62                                                     # quanto os braços caem, a partir da cruz
ABRE = 4 - CAI                                               # e quanto eles sobem de volta, na estaca


def corpo(estado="noite"):
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 1, 0), [c(tronco, [-1.25, 0, -1.25], [2.5, 14, 2.5])]),
        osso("torso", "body", (0, 13, 0), [
            c(palha, [-4, 11.5, -2], [8, 3, 4]), c(camisa, [-4.5, 14, -2.5], [9, 10, 5]), c(corda, [-4.75, 15.25, -2.75], [9.5, 1.25, 5.5])]),
        *[osso(f"coat_{n}", "torso", (0, 14.5, z), [par(k, camisa, [.25, a, z - .25], [4.25, 15 - a, .5]) for k, a in ((1, 7.5), (-1, 8.75))], (gira, 0, 0)) for n, z, gira in (("front", -2.75, 7), ("back", 2.75, -7))],
        osso("head", "torso", (0, 24, 0), [c(palha, [-3.25, 23.25, -2.9], [6.5, 1.75, 5.8]), c(abobora(), [-4.5, 24.75, -4.5], [9, 8, 9], north=abobora(estado))]),
        osso("hat", "head", (0, 32.5, 0), [c(chapeu, [-7.25, 32, -7.25], [14.5, 1, 14.5]), c(chapeu, [-4, 32.9, -4], [8, 3.5, 8]), c(chapeu, [-2.25, 36, -1.75], [4.5, 3.5, 4.5], [-16, 0, 8])], (-3, 0, 2)),
        osso("crow", "torso", (6.5, 24, 0), [
            c(pena, [5.25, 24, -1.75], [2.5, 2.75, 4.25]), c(cara_do_corvo, [5.4, 26, -3], [2.2, 2.2, 2.25]), c(liso([(60, 52, 48), (96, 84, 76), (140, 126, 112)], 1), [6.1, 26.4, -4.75], [.8, .9, 1.9]), c(pena, [5.75, 24.75, 2.25], [1.5, .75, 3], [-16, 0, 0])]),
        *[osso(f"arm_{n}", "torso", (4.25 * s, 22, 0), [
            par(s, camisa, [4, 20.25, -2], [8.25, 3.5, 4]), par(s, palha, [12, 20.75, -1.5], [2.75, 2.5, 3]), *[par(s, tronco, [14.5, 21.6 + a, z], [3, .75, .75], [0, 0, a * 14]) for z, a in ((-1.25, .3), (0, -.6), (.9, .3))]], (0, 0, CAI * s)) for n, s in LADOS],
        osso("scythe", "arm_right", (-13.25, 22, 0), [
            c(tronco, [-14, 7, -.75], [1.5, 25, 1.5]), c(aco, [-13.75, 30, -7.5], [1, 3, 8.15]), c(aco, [-13.65, 30.2, -12], [.8, 2.6, 5], [-20, 0, 0], [-13.25, 31.5, -7.5]), c(aco, [-13.55, 29, -15.4], [.6, 1.9, 4.2], [-46, 0, 0], [-13.25, 29.96, -11.7]), c(corda, [-14.25, 29.5, -1], [2, 1, 2])], (-4, 0, CAI))]


ACORDAR, FINCAR, CEIFAR, ESPANTAR = 2.4, 1.8, 1.8, 2.4
O = (0, 0, 0)
FUNDO = -3                                                   # quanto a estaca entra na terra


def movimentos():
    salto = "math.abs(math.sin(q.modified_distance_moved * 70))"
    parado = {                                               # equilibrado numa perna só
        "body": {"rotation": [onda(1.6, 90), 0, onda(2.2, 65)]}, "torso": {"rotation": [0, onda(4, 50), onda(-1.5, 65, 30)]},
        "head": {"rotation": [f"{onda(2, 75)} + q.target_x_rotation * 0.4", "math.clamp(q.target_y_rotation, -60, 60) * 0.7", onda(3, 48)]},
        **{f"arm_{n}": {"rotation": [onda(4, 80, 60 * s), 0, onda(3 * s, 65)]} for n, s in LADOS}, "coat_front": {"rotation": [onda(3, 95), 0, 0]}, "coat_back": {"rotation": [onda(-3, 95, 50), 0, 0]},
        "crow": {"rotation": [0, "math.sin(q.anim_time * 40) > 0.4 ? 40 : -10", 0]}}
    andar = {                                                # pula, e o corpo chega atrasado
        "root": {"position": [0, f"{salto} * 5", 0]}, "body": {"rotation": [f"{salto} * -10 + 12", 0, 0]}, "hat": {"position": [0, f"{salto} * 0.9", 0]},
        **{f"arm_{n}": {"rotation": [0, 0, f"{salto} * {-16 * s}"]} for n, s in LADOS}, "coat_front": {"rotation": [f"{salto} * 16", 0, 0]}, "coat_back": {"rotation": [f"{salto} * -20", 0, 0]}}
    fincado = {                                              # a cruz: braços abertos, cabeça caída
        "root": {"position": [0, FUNDO, 0]}, "head": {"rotation": [16, 0, onda(2, 30, 0, 5)]}, **{f"arm_{n}": {"rotation": [0, 0, ABRE * s]} for n, s in LADOS}, "scythe": {"rotation": [0, 0, ABRE]},
        "coat_front": {"rotation": [onda(4, 60), 0, 0]}, "coat_back": {"rotation": [onda(-4, 60, 40), 0, 0]}, "crow": {"rotation": [0, "math.sin(q.anim_time * 40) > 0.4 ? 40 : -10", 0]}}
    acordar = {                                              # treme na estaca, levanta a cabeça acesa e se arranca do chão
        "root": {"position": chaves((0, (0, FUNDO, 0)), (1.2, (0, FUNDO, 0)), (1.5, (0, 7, 0)), (1.75, O), (ACORDAR, O))},
        "body": {"rotation": chaves((0, O), *((.4 + .1 * k, (0, 0, 5 if k % 2 else -5)) for k in range(8)), (1.3, O), (1.75, (10, 0, 0)), (ACORDAR, O))},
        "head": {"rotation": chaves((0, (16, 0, 5)), (.4, (16, 0, 5)), (.7, (-14, 0, 0)), (1.2, (-10, 0, 0)), (1.75, (12, 0, 0)), (ACORDAR, O))},
        **{f"arm_{n}": {"rotation": chaves((0, (0, 0, ABRE * s)), (1.2, (0, 0, ABRE * s)), (1.5, (0, 0, (ABRE - 24) * s)), (1.8, (0, 0, 8 * s)), (ACORDAR, O))} for n, s in LADOS},
        "scythe": {"rotation": chaves((0, (0, 0, ABRE)), (1.2, (0, 0, ABRE)), (1.8, O), (ACORDAR, O))}, "hat": {"position": chaves((0, O), (1.4, O), (1.6, (0, 2.5, 0)), (1.85, O), (ACORDAR, O))},
        "crow": {"position": chaves((0, O), (1.3, O), (1.6, (4, 9, 4)), (2, (3, 6, 2)), (ACORDAR, O))}}
    fincar = {                                               # pula alto e desce de estaca na terra; parte da pose da noite, por isso começa com os braços caídos
        "root": {"position": chaves((0, (0, -FUNDO, 0)), (.2, (0, -FUNDO - 1, 0)), (.55, (0, 15, 0)), (.8, (0, -.6, 0)), (.95, (0, .5, 0)), (1.1, O), (FINCAR, O))},
        "head": {"rotation": chaves((0, (-16, 0, -5)), (.55, (-30, 0, -5)), (.85, (10, 0, 0)), (1.2, (-6, 0, 0)), (FINCAR, O))},
        **{f"arm_{n}": {"rotation": chaves((0, (0, 0, -ABRE * s)), (.2, (0, 0, (6 - ABRE) * s)), (.55, (0, 0, -22 * s)), (.85, (0, 0, 10 * s)), (1.1, O), (FINCAR, O))} for n, s in LADOS},
        "scythe": {"rotation": chaves((0, (0, 0, -ABRE)), (.55, O), (FINCAR, O))}, "hat": {"position": chaves((0, O), (.65, (0, 3, 0)), (.95, O), (FINCAR, O))},
        "crow": {"position": chaves((0, O), (.3, (3, 8, 3)), (1.1, (4, 11, 4)), (1.6, O), (FINCAR, O))}}
    ceifar = {                                               # puxa a foice para trás e varre a frente inteira
        "body": {"rotation": chaves((0, O), (.45, (-6, 0, 0)), (.7, (14, 0, 0)), (1.1, (10, 0, 0)), (CEIFAR, O))},
        "torso": {"rotation": chaves((0, O), (.45, (0, 52, 0)), (.72, (8, -50, 0)), (1.1, (6, -60, 0)), (CEIFAR, O))}, "head": {"rotation": chaves((0, O), (.45, (0, -44, 0)), (.72, (0, 36, 0)), (1.1, (0, 44, 0)), (CEIFAR, O))},
        "arm_right": {"rotation": chaves((0, O), (.45, (-34, -20, 24)), (.72, (-66, 0, 30)), (1.1, (-58, 10, 26)), (CEIFAR, O))}, "scythe": {"rotation": chaves((0, O), (.45, (-19, 54, -88)), (.72, (-152, 41, -119)), (1.1, (-105, 35, -126)), (CEIFAR, O))},
        "arm_left": {"rotation": chaves((0, O), (.45, (-40, 0, -20)), (.72, (30, 0, -34)), (1.1, (26, 0, -30)), (CEIFAR, O))}}
    espantar = {                                             # abana os braços no alto e pula, e o corvo sai voando em volta
        "root": {"position": chaves((0, O), *[x for k in range(3) for x in ((.3 + .5 * k, O), (.55 + .5 * k, (0, 5, 0)))], (1.8, O), (ESPANTAR, O))},
        **{f"arm_{n}": {"rotation": chaves((0, O), *((.3 + .25 * k, (0, 0, (-112 if k % 2 else -58) * s)) for k in range(6)), (ESPANTAR, O))} for n, s in LADOS}, "scythe": {"rotation": chaves((0, O), (.4, (0, 0, -70)), (1.7, (0, 0, -70)), (ESPANTAR, O))},
        "head": {"rotation": chaves((0, O), (.4, (-10, 0, 14)), (.9, (-10, 0, -14)), (1.4, (-10, 0, 14)), (ESPANTAR, O))},
        "crow": {"position": chaves((0, O), (.4, (4, 9, 0)), (.8, (-2, 17, 9)), (1.2, (-15, 17, 0)), (1.6, (-2, 16, -9)), (2, (3, 8, 0)), (ESPANTAR, O)), "rotation": retas((0, O), (.4, (0, 60, 0)), (.8, (0, -30, 0)), (1.2, (0, -120, 0)), (1.6, (0, -210, 0)), (2, (0, -330, 0)), (2.2, (0, -360, 0)), (2.21, O), (ESPANTAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "fincado": sempre(fincado), "ceifar": gesto(CEIFAR, ceifar), "espantar": gesto(ESPANTAR, espantar), "fincar": gesto(FINCAR, fincar), "acordar": gesto(ACORDAR, acordar)}


MOB = Mob(
    nome="espantalho_vigia", titulo={"pt_BR": "Espantalho Vigia", "en_US": "Watchful Scarecrow"}, corpo=corpo, movimentos=movimentos, estados=("noite", "dia"),
    faz="De dia afasta quem pisa na plantação. De noite sai da estaca e corre atrás dos zumbis com a foice.", repouso={"dia": "fincado"}, no_estado={"fincar": "dia"},
    acoes={"ceifar": (CEIFAR, "minecraft:iron_hoe"), "espantar": (ESPANTAR, "minecraft:feather"), "fincar": (FINCAR, "minecraft:wheat"), "acordar": (ACORDAR, "minecraft:torch")},
    melhor={"ceifar": .42, "espantar": .42, "fincar": .32, "acordar": .62}, ovo=("#E08022", "#38525A"), caixa=(.9, 2.3), limites=(4, 4, 1.4), vida=40)
