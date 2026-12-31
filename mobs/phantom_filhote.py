"""Phantom Filhote: o Phantom bonzinho. Cabe no colo, tem a cabeça maior que o corpo, dois olhões verdes e um dentinho torto.

As cores são as do Phantom Boss, um tom mais claras. No estado `roupinha` ele veste couro: o gorro de aviador com os óculos na testa, a jaqueta com gola de
lã e mochila, as munhequeiras nas asas e as botinhas. É tudo peça de verdade, em ossos próprios (`cap`, `vest`, `cuff_*`, `boot_*`), que somem quando ele está sem roupa."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, gesto, onda, osso, par, dois, retas, sempre, silhueta
from .tinta import OSSO, nada, onde

PELE = [(31, 37, 63), (45, 55, 92), (59, 73, 124), (74, 92, 152), (92, 113, 180), (116, 138, 204), (148, 168, 224)]
CREME = [(126, 98, 123), (170, 136, 146), (204, 174, 168), (228, 204, 188), (244, 228, 208)]
OLHO = [(18, 58, 40), (40, 122, 62), (80, 186, 76), (150, 236, 124), (226, 255, 204)]
COURO = [(66, 36, 22), (98, 56, 32), (130, 78, 45), (160, 101, 64), (188, 126, 84), (214, 156, 110)]      # o couro da armadura do jogo
LA = [(170, 150, 122), (206, 188, 158), (232, 218, 192), (250, 242, 224)]
LATAO = [(110, 72, 24), (170, 118, 38), (220, 170, 66), (250, 220, 130)]
VIDRO = [(36, 92, 110), (72, 152, 170), (134, 208, 214), (228, 252, 250)]
ROSA, ESCURO = (222, 128, 146), (24, 26, 44)
LADOS = (("left", 1), ("right", -1))


# ---------- a pintura ----------

def pele(t, lado, cubo):
    """Pelo curto e macio: poucas manchas, claro em cima."""
    a, b = t.ruido(3, 5), t.ruido(6)
    i = 3 + (a > .62) - (a < .3) + (b > .7) + (lado == "up") - (lado == "down")
    if lado not in ("up", "down"):
        i = i + (t.y < 2) - (t.y > t.h * .75)
    t.tons(PELE, i)


def dorso(t, lado, cubo):
    """As costas, com a listra de osso do Phantom virada em pintinhas."""
    pele(t, lado, cubo)
    meio = abs(t.x - (t.w - 1) / 2)
    t.tons(PELE, 1, (meio < 3.5) & (t.y % 6 < 2))
    t.tons(OSSO, 5, (meio < 1.5) & (t.y % 6 < 2))


def barriga(t, lado, cubo):
    a = t.ruido(3)
    t.tons(CREME, 3 + (a > .55) - (lado == "down") - (t.y > t.h * .8) * (lado not in ("up", "down")))
    if lado == "down":
        t.tons(CREME, 1, t.y % 5 == 0)


def rosto(t, lado, cubo):
    """A cara: a máscara creme em volta dos olhos e do focinho, e as bochechas rosadas."""
    pele(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    p = abs(x)
    t.tons(CREME, 3 + (t.ruido(3) > .6), (np.hypot((p - 4) / 1.05, (y - 13.4) / 1.25) < 2.9) | (p < 3.4) & (y < 13.6))
    t.cor(ROSA, (p > 4.2) & (p < 6) & (y > 10.3) & (y < 11.4))


def olho(t, lado, cubo):
    """Um olhão: a borda escura, o verde aceso que clareia embaixo, a pupila redonda e dois brilhos do mesmo lado."""
    if lado != "north":
        t.cor(ESCURO, t.y >= 0)
        return
    t.cor(ESCURO, t.y >= 0)
    quina = ((t.x == 0) | (t.x == t.w - 1)) & ((t.y == 0) | (t.y == t.h - 1))
    dentro = (t.beira() >= 1) | ~quina & (t.x > 0) & (t.x < t.w - 1) & (t.y == t.h - 1)
    t.tons(OLHO, 2 + (t.y > t.h * .5) + (t.y > t.h * .75), dentro, luz=True)
    dx, dy = t.x - (t.w - 1) / 2, t.y - (t.h - 1) * .5
    t.cor(ESCURO, (abs(dx) < 1.6) & (abs(dy) < 2.1) | (abs(dx) < 1.1) & (abs(dy) < 2.6))
    t.cor((255, 255, 255), t.caixa(2, 2, 2, 2) | t.caixa(t.w - 3, t.h - 4, 1, 1))


def olho_fechado(t, lado, cubo):
    """O olho fechado de quem está gostando: um arco."""
    x = t.x - (t.w - 1) / 2
    t.cor(ESCURO, (t.y == np.round(abs(x) * .45)) | (t.y == np.round(abs(x) * .45) + 1))


def focinho(t, lado, cubo):
    """O focinho creme, com duas narinas e o sorriso."""
    t.tons(CREME, 4 - (lado == "down") - (t.ruido(3) < .3))
    if lado == "north":
        x = t.x - (t.w - 1) / 2
        t.cor(CREME[0], (t.y == 1) & (abs(abs(x) - 1.5) < .6))
        t.cor(ESCURO, (t.y == t.h - 2) & (abs(x) < t.w / 2 - 2) | (t.y == t.h - 3) & (abs(abs(x) - t.w / 2 + 1.5) < .6))


def osso_claro(t, lado, cubo):
    t.tons(OSSO, 5 + (t.ruido(2) > .5) - (lado == "down") - (t.y == t.h - 1) * (lado not in ("up", "down")))


def orelha(t, lado, cubo):
    if lado == "north" and min(t.w, t.h) > 3:
        t.tons(PELE, 2 + (t.ruido(3) > .6))
        t.tons(CREME, 2 + (t.y > t.h * .5), (t.beira() >= 1) & (t.y > 1))
    else:
        pele(t, lado, cubo)


def pele_da_asa(dedos, afina=1.0):
    """A asa: a beira de trás em ondas, uma entre cada dedo, e os dedos marcados por baixo. `afina`: quanto sobra do comprimento na ponta."""
    def pinta(t, lado, cubo):
        if lado not in ("up", "down"):
            return
        fora = np.abs(onde(t, lado, cubo)[0])
        u = (fora - fora.min()) / max(1e-6, fora.max() - fora.min())                      # 0 no corpo, 1 na ponta
        v = t.h - 1 - t.y if lado == "up" else t.y                                        # 0 na frente
        longo = (t.h - .5) * (1 - (1 - afina) * u) * (1 - .24 * np.sin(np.pi * ((u * dedos) % 1)))
        tem, tira = v < longo, (u * dedos) % 1
        t.tons(PELE, (4 if lado == "up" else 3) - (v > longo * .55) - (v > longo * .82) + (abs(tira - .5) < .18), tem)
        t.tons(PELE, 1, tem & ((tira < .07) | (v > longo - 1.5)))
    return pinta


def couro(costura=True, tom=3):
    """Couro macio: manchado, com a costura clara a um ponto da beira."""
    def pinta(t, lado, cubo):
        a = t.ruido(4)
        t.tons(COURO, tom + (a > .62) - (a < .3) + (lado == "up") - (lado == "down"))
        if min(t.w, t.h) >= 6:
            t.cor(COURO[1], t.beira() == 0)
            if costura:
                t.cor(COURO[5], (t.beira() == 1) & ((t.x + t.y) % 3 < 2))
    return pinta


def jaqueta(t, lado, cubo):
    """O corpo da jaqueta: na barriga, o fecho com duas fivelas; dos lados, um bolso."""
    couro()(t, lado, cubo)
    x = t.x - (t.w - 1) / 2
    if lado == "down":
        t.cor(COURO[0], abs(x) < 1)
        for k in (.3, .7):
            aqui = abs(t.y - t.h * k) < 1.6
            t.cor(COURO[1], aqui & (abs(x) < 5))
            t.tons(LATAO, 2 + (t.x % 2), aqui & (abs(x) < 2.1))
    elif lado in ("east", "west"):
        bolso = t.caixa(4, t.h - 9, t.w - 8, 6)
        t.tons(COURO, 2, bolso)
        t.cor(COURO[0], t.caixa(4, t.h - 9, t.w - 8, 1) | t.caixa(4, t.h - 4, t.w - 8, 1))
        t.tons(LATAO, 3, t.caixa(t.w // 2 - 1, t.h - 7, 2, 2))


def la(t, lado, cubo):
    """Lã de carneiro: tufos claros."""
    a = t.ruido(1.6)
    t.tons(LA, 1 + (a > .35) + (a > .66) - (lado == "down"))


def aba(t, lado, cubo):
    """A aba do gorro, que cobre a bochecha: couro por fora, com a lã aparecendo na beira de baixo."""
    couro()(t, lado, cubo)
    if lado not in ("up", "down"):
        la_px = t.y >= t.h - 2
        t.tons(LA, 2 + (t.ruido(1.5) > .5), la_px)


def oculos(t, lado, cubo):
    """Uma lente dos óculos de aviador: o aro de latão e o vidro com o reflexo atravessado."""
    t.tons(LATAO, 1 + (lado == "up") + (t.ruido(2) > .5))
    if lado == "north":
        t.tons(LATAO, 2 + (t.y == 0), t.beira() == 0)
        t.tons(VIDRO, 1 + (t.y < t.h * .5), t.beira() >= 1)
        t.cor(VIDRO[3], (t.beira() >= 1) & ((t.x + t.y) == t.h - 2))


def tira(t, lado, cubo):
    t.tons(COURO, 1 + (t.ruido(2) > .5) + (lado == "up"))


def mochila(t, lado, cubo):
    couro(tom=4)(t, lado, cubo)
    if lado == "south":
        t.cor(COURO[1], t.y == t.h // 2)
        t.tons(LATAO, 2 + (t.y % 2), t.caixa(t.w // 2 - 1, t.h // 2 - 1, 2, 3))


# ---------- o corpo ----------

def corpo(estado="normal"):
    sai = [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 12.5, 0), [
            c(pele, [-4.5, 9, -4.6], [9, 6.5, 10.6], up=dorso, down=barriga), c(barriga, [-3.6, 8.1, -4], [7.2, 1.5, 8.6])]),
        osso("tail_0", "body", (0, 12.6, 5.6), [c(pele, [-3, 10.4, 5], [6, 4.2, 6.4], up=dorso, down=barriga)], (6, 0, 0)),
        osso("tail_1", "tail_0", (0, 12.8, 11), [c(pele, [-2, 11.3, 10.4], [4, 2.9, 6.2], up=dorso, down=barriga)], (8, 0, 0)),
        osso("tail_2", "tail_1", (0, 12.8, 16.2), [
            c(pele, [-1.2, 12, 15.8], [2.4, 1.6, 2.6]), *[silhueta(par(s, pele_da_asa(2, .5), [.4, 12.6 + .1 * s, 16.6], [6.6, .4, 5.4], (0, -24, 0), (.4, 12.7, 16.6))) for _, s in LADOS]], (6, 0, 0))]
    for n, s in LADOS:
        sai += [
            osso(f"wing_{n}", "body", (4.2 * s, 13.8, -1.4), [
                par(s, osso_claro, [3.8, 13.1, -3.4], [9.6, 1.7, 1.9]), par(s, pele, [3.9, 12.7, -3.8], [3.6, 2.5, 2.8]), par(s, pele_da_asa(2), [4, 13.7, -1.6], [9.2, .4, 9])], (0, 6 * s, -12 * s)),
            osso(f"wingtip_{n}", f"wing_{n}", (13.2 * s, 13.9, -2.4), [
                par(s, osso_claro, [12.8, 13.2, -3.2], [8.8, 1.4, 1.5]), par(s, osso_claro, [12.4, 12.9, -3.7], [1.9, 2, 2.3]), detalhe(par(s, osso_claro, [12.8, 13.3, -5.2], [1, 1.1, 1.8])),
                par(s, pele_da_asa(2, .45), [13, 13.8, -1.8], [8.6, .4, 8.6])], (0, -10 * s, 14 * s)),
            osso(f"cuff_{n}", f"wing_{n}", (9.6 * s, 14, -2.4), [par(s, couro(False), [8.2, 12.7, -3.8], [3, 2.5, 2.7]), detalhe(par(s, tira, [9.2, 12.5, -4], [1, 2.9, 3.1]))]),
            osso(f"leg_{n}", "body", (2.4 * s, 9.2, 2.6), [par(s, pele, [1.3, 7, 1.6], [2.2, 2.8, 2.3]), par(s, osso_claro, [1.1, 6.1, .4], [2.6, 1.2, 3.4])], (12, 0, 0)),
            osso(f"boot_{n}", f"leg_{n}", (2.4 * s, 7.4, 2), [par(s, couro(False), [.85, 5.8, .1], [3.1, 1.9, 4]), par(s, couro(False), [1, 7.5, 1.3], [2.8, 1.4, 2.9]), detalhe(par(s, la, [.8, 8.7, 1.1], [3.2, .8, 3.3]))])]
    sai += [
        osso("vest", "body", (0, 12.5, 0), [
            c(jaqueta, [-4.95, 7.6, -3.1], [9.9, 8.9, 7.4]), c(la, [-5.5, 8.5, -4.95], [11, 8.4, 2.1]), detalhe(c(la, [-5.2, 7.3, 4], [10.4, 9.4, .9])),
            c(mochila, [-3, 16.2, -.6], [6, 2.9, 4.4]), detalhe(c(tira, [-3.2, 18.8, .2], [6.4, .6, 1.2]))]),
        osso("head", "body", (0, 13, -4.6), [
            c(pele, [-6.5, 9.2, -14.2], [13, 10, 10.2], north=rosto), detalhe(c(osso_claro, [1.2, 8.6, -15.25], [1, 1.3, .8])),      # o dentinho torto
            c(focinho, [-2.4, 9.6, -15.5], [4.8, 2.9, 1.6])]),
        osso("eyes", "head", (0, 14.4, -14.3), dois(olho, [2.3, 12.2, -14.55], [3.6, 4.5, .8])),
        osso("eyes_shut", "head", (0, 14.2, -13), [detalhe(c_) for c_ in dois(olho_fechado, [2.2, 13.2, -13.3], [3.8, 2.2, .3])])]       # espera dentro da cabeça, e só sai quando os olhos fecham
    for n, s in LADOS:
        sai += [osso(f"ear_{n}", "head", (5 * s, 18.6, -8), [silhueta(par(s, orelha, [3.8, 18, -8.8], [3, 4.8, 1.4])), silhueta(par(s, orelha, [4.4, 22.8, -8.7], [1.8, 1.4, 1.2]))], (-16, -14 * s, -28 * s))]
    sai += [
        osso("cap", "head", (0, 17, -9), [
            c(couro(), [-6.95, 16, -13.4], [13.9, 3.75, 9.9]), c(couro(), [-6.9, 10.6, -6.9], [13.8, 5.4, 3.3]), *dois(aba, [6.55, 9.8, -11.6], [.95, 6.3, 4.8]),
            c(tira, [-7.15, 17, -13.6], [14.3, 1.5, 10.3]), *[silhueta(p) for p in dois(oculos, [.7, 16.6, -15], [4, 2.8, 1.7])], detalhe(c(tira, [-.8, 17.4, -14.3], [1.6, .9, .9]))])]
    return sai


# ---------- como se mexe ----------

CARINHO, PIRUETA, COCHILO, VESTIR = 2.4, 1.6, 4.0, 1.4
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
ROUPA = ("cap", "vest", "cuff_left", "cuff_right", "boot_left", "boot_right")
FECHADO = (1, .04, 1)


BATE = 380                                                   # as asinhas: pouco mais de uma batida por segundo. Contam pelo tempo de vida, para o cochilo poder desfazer a conta


def _bate(quanto, atraso=0): return f"math.sin(q.life_time * {BATE} + {atraso}) * {quanto}"


def _olhos(fecha, abre, dura):
    """Fecha os olhos entre dois instantes: o olhão achata, e o arco sai de dentro da cabeça."""
    return {"eyes": {"scale": retas((0, UM), (fecha, UM), (fecha + .08, FECHADO), (abre, FECHADO), (abre + .1, UM), (dura, UM)), "position": retas((0, O), (fecha, O), (fecha + .08, (0, 0, 1.4)), (abre, (0, 0, 1.4)), (abre + .1, O), (dura, O))},
            "eyes_shut": {"position": retas((0, O), (fecha, O), (fecha + .08, (0, 0, -1.2)), (abre, (0, 0, -1.2)), (abre + .1, O), (dura, O))}}


def _asas(asa, ponta, dura):
    """Os dois lados juntos: cada passo é (tempo, x, y, z), escrito para a esquerda."""
    return {f"{parte}_{n}": {"rotation": chaves((0, O), *((t, (x, y * s, z * s)) for t, x, y, z in passos), (dura, O))} for parte, passos in (("wing", asa), ("wingtip", ponta)) for n, s in LADOS}


def movimentos():
    bate, pisca = BATE, "math.mod(q.anim_time, 4.2) > 4.05"
    parado = {                                               # bate as asinhas depressa, balança o rabo e pisca
        "body": {"position": [0, _bate(.7, 200), 0], "rotation": [onda(2, bate, 120, -3), 0, onda(2, 70)]},
        "head": {"rotation": [f"{onda(2, bate, 60, 2)} + q.target_x_rotation * 0.5", "math.clamp(q.target_y_rotation, -50, 50) * 0.6", onda(5, 58, 40)]},
        **{f"wing_{n}": {"rotation": [0, 0, _bate(-26 * s)]} for n, s in LADOS}, **{f"wingtip_{n}": {"rotation": [0, 0, _bate(-24 * s, -60)]} for n, s in LADOS},
        **{f"tail_{i}": {"rotation": [onda(4 + 2 * i, bate, -50 * i), onda(7 + 4 * i, 110, -45 * i), 0]} for i in range(3)},
        **{f"ear_{n}": {"rotation": [onda(4, bate, 90), 0, f"{onda(3 * s, 70, 40 * s)} + (math.mod(q.anim_time + {1.3 * s + 2}, 5) > 4.8 ? {-14 * s} : 0)"]} for n, s in LADOS},
        **{f"leg_{n}": {"rotation": [onda(7, bate, 70 * s), 0, 0]} for n, s in LADOS}, "eyes": {"scale": [1, f"{pisca} ? 0.1 : 1", 1]}}
    andar = {                                                # deita para a frente, com as patinhas e as orelhas para trás
        "body": {"rotation": [14, 0, 0]}, "head": {"rotation": [-10, 0, 0]}, **{f"leg_{n}": {"rotation": [38, 0, 0]} for n, _ in LADOS}, **{f"ear_{n}": {"rotation": [-26, 0, 0]} for n, _ in LADOS}, "tail_0": {"rotation": [-8, 0, 0]}}
    carinho = {                                              # fecha os olhos, empurra a cabeça na mão e abana o rabo
        "body": {"position": chaves((0, O), (.4, (0, 1.4, -1)), (.9, (0, .4, 0)), (1.4, (0, 1.4, 0)), (1.9, (0, .4, 0)), (CARINHO, O)), "rotation": chaves((0, O), (.4, (-10, 0, 6)), (.9, (-8, 0, -7)), (1.4, (-10, 0, 7)), (1.9, (-6, 0, -4)), (CARINHO, O))},
        "head": {"rotation": chaves((0, O), (.4, (-14, 0, 16)), (.9, (-10, 8, -16)), (1.4, (-14, -8, 16)), (1.9, (-8, 0, -8)), (CARINHO, O))},
        **{f"tail_{i}": {"rotation": chaves((0, O), *[(.2 + .2 * k + .04 * i, (0, (18 + 5 * i) * (1 - 2 * (k % 2)), 0)) for k in range(10)], (CARINHO, O))} for i in range(3)},
        **{f"ear_{n}": {"rotation": chaves((0, O), (.4, (-10, 0, -24 * s)), (1.9, (-8, 0, -20 * s)), (CARINHO, O))} for n, s in LADOS}, **_olhos(.25, 2.0, CARINHO)}
    pirueta = {                                              # encolhe, dá uma volta inteira de lado e abre as asas no fim. Começa em -360 para acabar em zero: voltar de 360 a zero piscaria
        "body": {"rotation": retas((0, (0, 0, -360)), (.3, (-14, 0, -378)), (.55, (0, 0, -270)), (.75, (0, 0, -160)), (.95, (0, 0, -50)), (1.1, (0, 0, 8)), (1.25, O), (PIRUETA, O)),
                 "position": chaves((0, O), (.3, (0, -2, 1)), (.75, (0, 5, -2)), (1.1, (0, 2, 0)), (PIRUETA, O))},
        **_asas([(.3, 0, 10, 24), (.5, 0, -46, 12), (.95, 0, -46, 12), (1.15, 0, 8, -20)], [(.3, 0, 10, 10), (.5, 0, -16, 20), (.95, 0, -16, 20), (1.15, 0, 4, -14)], PIRUETA),
        "head": {"rotation": chaves((0, O), (.3, (10, 0, 0)), (.75, (-6, 0, 0)), (1.2, (-14, 0, 0)), (PIRUETA, O))}, **{f"leg_{n}": {"rotation": chaves((0, O), (.5, (50, 0, 0)), (.95, (50, 0, 0)), (PIRUETA, O))} for n, _ in LADOS}, **_olhos(1.12, 1.4, PIRUETA)}
    ressona = [(1 + .5 * k, k % 2) for k in range(5)]
    cochilo = {                                              # desce até o chão, se cobre com as próprias asas e ressona; acorda se espreguiçando
        "body": {"position": chaves((0, O), *[(t, (0, f"{-5 + .5 * k} - {_bate(.7, 200)}", 0)) for t, k in [(.7, 0), *ressona]], (3.4, (0, 1, 0)), (COCHILO, O)), "rotation": chaves((0, O), (.7, (6, 0, 4)), (3, (6, 0, 4)), (3.4, (-16, 0, 0)), (COCHILO, O))},
        "head": {"rotation": chaves((0, O), (.7, (16, 0, 12)), *[(t, (15 + 3 * k, 0, 12)) for t, k in ressona], (3.4, (-20, 0, 0)), (COCHILO, O))},
        **{f"{parte}_{n}": {"rotation": chaves((0, O), *((t, (0, y * s, f"{z * s} - ({_bate(q * s, a)})")) for t in (.7, 1.8, 3)), (3.4, (0, 12 * s, -30 * s)), (COCHILO, O))}
           for parte, y, z, q, a in (("wing", -58, 13, -26, 0), ("wingtip", -14, 22, -24, -60)) for n, s in LADOS},      # dobradas em cima das costas, feito coberta, e paradas
        **{f"tail_{i}": {"rotation": chaves((0, O), (.8, (0, 34, 0)), (3, (0, 36, 0)), (3.4, (10, 0, 0)), (COCHILO, O))} for i in range(3)}, **{f"leg_{n}": {"rotation": chaves((0, O), (.7, (-40, 0, 0)), (3, (-40, 0, 0)), (3.4, (20, 0, 0)), (COCHILO, O))} for n, _ in LADOS},
        **{f"ear_{n}": {"rotation": chaves((0, O), (.7, (-12, 0, -34 * s)), (3, (-12, 0, -34 * s)), (3.4, (0, 0, 8 * s)), (COCHILO, O))} for n, s in LADOS}, **_olhos(.6, 3.2, COCHILO)}
    veste = {o: {"scale": retas((0, SOME), (.35 + .08 * k, SOME), (.55 + .08 * k, (1.14, 1.14, 1.14)), (.68 + .08 * k, UM), (VESTIR, UM))} for k, o in enumerate(("vest", "boot_left", "boot_right", "cuff_left", "cuff_right", "cap"))}
    vestir = {                                               # dá um giro em pé e as peças aparecem nele, da jaqueta até o gorro
        "body": {"rotation": retas((0, (0, -360, 0)), (.2, (0, -380, 0)), (.95, (0, 10, 0)), (1.08, O), (VESTIR, O)), "position": chaves((0, O), (.2, (0, -1.5, 0)), (.6, (0, 4, 0)), (1.05, (0, 0, 0)), (VESTIR, O))},
        "head": {"rotation": chaves((0, O), (.2, (8, 0, 0)), (1, (-12, 0, 0)), (1.2, (-10, 0, 8)), (VESTIR, O))}, **veste, **_olhos(.95, 1.25, VESTIR)}
    return {"parado": sempre(parado), "andar": sempre(andar), "carinho": gesto(CARINHO, carinho), "vestir": gesto(VESTIR, vestir), "pirueta": gesto(PIRUETA, pirueta), "cochilo": gesto(COCHILO, cochilo)}


MOB = Mob(
    nome="phantom_filhote", titulo={"pt_BR": "Phantom Filhote", "en_US": "Baby Phantom"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("normal", "roupinha"), esconde={"normal": ROUPA},
    faz="O Phantom bonzinho que o Phantom Boss deixa quando é vencido. Gosta de carinho e usa uma roupinha de couro de aviador.", no_estado={"vestir": "roupinha", "pirueta": "roupinha"},
    acoes={"carinho": (CARINHO, "minecraft:phantom_membrane"), "vestir": (VESTIR, "minecraft:leather"), "pirueta": (PIRUETA, "minecraft:feather"), "cochilo": (COCHILO, "minecraft:poppy")},
    melhor={"carinho": .4, "vestir": .92, "pirueta": .42, "cochilo": .5}, ovo=("#5C71B4", "#A06540"), caixa=(.8, .8), limites=(5, 3, .8), vida=20, voa=True)
