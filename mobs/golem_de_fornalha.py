"""Golem de Fornalha (Steam Flyer): uma fornalha blindada que voa na hélice e leva alguém na almofada.

Tem dois estados, e cada um é uma textura no mesmo corpo: `aceso`, com fogo na grade e nos olhos, voando; e `apagado`, com cinza na grade e gelo por fora,
pousado no chão com a hélice recolhida. Os ossos do gelo só aparecem no apagado."""
import numpy as np

from .base import Mob, chaves, cubo as c, dois, gesto, onda, osso, sempre
from .tinta import CARVAO, COBRE, COURO, ESCURO, FERRO, FERRUGEM, FOGO, GELO, TIJOLO, aceso, chapa, escuro, furo, nada, viga

bronze = chapa(.2, "cantos", COBRE, gasto=FERRUGEM)          # os cantos da moldura: mais claros e quentes que as vigas
trave = viga(.34)


def tijolo(t, lado, cubo):
    """Pedra em fiadas de tijolo comprido, com a junta escura e a luz em cima de cada um."""
    alto, largo = 8, 15
    fila = t.y // alto
    x = t.x + (fila % 2) * 7 + 3
    a, qual = t.ruido(3), (fila * 5 + x // largo) % 3
    t.tons(TIJOLO, 2 + (a > .35) + (a > .7) + (qual == 1))
    t.cor(TIJOLO[6], ((t.y % alto == 1) & (a > .3)) | ((x % largo == 1) & (a > .5)))
    t.cor(TIJOLO[1], (t.y % alto == alto - 1))
    t.cor(TIJOLO[0], (t.y % alto == 0) | (x % largo == 0))


def frente(estado):
    """Os tijolos com os dois olhos fundos, e a boca da fornalha atrás da grade."""
    def pinta(t, lado, cubo):
        tijolo(t, lado, cubo)
        for x in (5, 26):                                    # as covas dos olhos
            t.cor(TIJOLO[0], t.caixa(x - 1, 6, 11, 9))
            t.cor((40, 18, 12) if estado == "aceso" else (22, 21, 22), t.caixa(x, 7, 9, 7))
        boca = t.caixa(4, 20, 32, 20)
        t.cor((26, 14, 12) if estado == "aceso" else (20, 19, 20), boca)
        if estado == "apagado":                              # carvão frio no fundo
            r = t.ruido(3)
            monte = boca & (t.y > 33 - 4 * r)
            t.tons(CARVAO, 1 + (r > .4) + (r > .7), monte)
    return pinta


def olho(estado):
    return aceso(FOGO, 3) if estado == "aceso" else lambda t, lado, cubo: t.cor((22, 21, 22), t.beira() >= 0)


def chama(estado):
    """Línguas de fogo atrás da grade: brancas embaixo e vermelhas na ponta. Apagado, some."""
    def pinta(t, lado, cubo):
        t.cor((26, 14, 12), t.beira() >= 0)
        if estado == "apagado":
            return
        alto = t.ruido(3.2, 99)[0] * .6 + .42 + .12 * np.sin(np.arange(t.w) * 1.4)
        v = (t.h - 1 - t.y) / (t.h * alto[None, :])          # 0 no chão do fogo, 1 na ponta da língua
        onde = v < 1
        t.tons(FOGO, 5 - (v * 5.6 + .5 * t.grao()).astype(int), onde, luz=True)
    return pinta


def porta(t, lado, cubo):
    """A chapa da portinha, com quatro rebites e a ferrugem atravessada."""
    chapa(.38, "cantos", COBRE, gasto=FERRUGEM)(t, lado, cubo)


def boca_do_lado(estado):
    """O que se vê quando a portinha abre: a brasa (ou a cinza) lá dentro."""
    def pinta(t, lado, cubo):
        tijolo(t, lado, cubo)
        vao = t.caixa(13, 24, 14, 13)
        t.cor(ESCURO, vao)
        r = t.ruido(2.4)
        brasa = vao & (t.y > 29 + 3 * r)
        t.tons(CARVAO, 1 + (r > .4) + (r > .7), brasa)
        if estado == "aceso":
            t.tons(FOGO, 1 + (r > .55) + (r > .7) + (r > .85), brasa & (r > .42), luz=True)
    return pinta


def almofada(t, lado, cubo):
    """Couro marrom, gasto na beira."""
    a = t.ruido(5)
    t.tons(COURO, 3 + (a > .6) - (a < .3) + (lado == "up") - (t.y > t.h * .7) * (lado != "up"))
    t.cor(COURO[2 if lado == "up" and t.w < 14 else 1], t.beira() == 0)
    if lado == "up" and min(t.w, t.h) >= 7:
        t.cor(COURO[5], (t.beira() == 1) & (a > .4))


def botao(t, lado, cubo):
    t.tons(COBRE, 4 + (t.x + t.y < 2))


def pa_da_helice(t, lado, cubo):
    """Metal gasto, claro na ponta e na beira que corta o ar."""
    a = t.ruido(5)
    t.tons(FERRO, 2 + (a > .4) + (a > .7) + (t.x > t.w - 7) * (lado in ("up", "down")))
    t.tons(FERRUGEM, 3 + (a > .5), (t.ruido(5) > .7) & (t.beira() > 0))
    if min(t.w, t.h) >= 4:
        t.cor(FERRO[0], t.beira() == 0)


def gelo(t, lado, cubo):
    """Uma ponta comprida e umas curtas em volta, descendo de uma faixa fina: o resto é furo."""
    if lado == "down":
        return
    if lado == "up":
        t.tons(GELO, 4)
        return
    faixa, longo, meio = max(1, t.h // 7), np.zeros(t.w), t.w * t.sorte.uniform(.35, .6)
    x = 0
    while x < t.w and t.w > 1:
        largo = t.sorte.choice((2, 3, 3, 4))
        grande = x <= meio < x + largo
        desce = (t.h - faixa) * (.96 if grande else t.sorte.uniform(.1, .45))
        for k in range(largo):
            if x + k < t.w:
                longo[x + k] = desce * (1 - abs(k - (largo - 1) / 2) / (largo / 2 + .2))
        x += largo
    fundo = np.round(faixa + longo)[None, :]
    onde = t.y < fundo
    t.tons(GELO, 4 - (t.y > faixa + 1) - (t.y > fundo * .6), onde)
    t.cor(GELO[1], onde & (t.y + 1 >= fundo) & (t.y > faixa))


def neve(t, lado, cubo):
    t.tons(GELO, 3 + (t.ruido(3) > .45))
    t.cor(GELO[1], (t.y == t.h - 1) & (t.h < 4))


def geada(t, lado, cubo):
    """Gelo no canto da almofada, desfeito para o meio."""
    if lado != "up":
        return
    dentro = t.x + (t.h - 1 - t.y) if cubo["origin"][0] < 0 else (t.w - 1 - t.x) + t.y
    r = t.ruido(3) * 5
    t.tons(GELO, 4 - (dentro + r > 7) - (dentro + r > 9), dentro + r < 11)


# ---------- o corpo ----------

def _espelhos(pinta, de, tam, **faces):
    """O mesmo cubo nos quatro cantos: as medidas são do canto de trás, à esquerda dele."""
    return [x for z in (de[2], -de[2] - tam[2]) for x in dois(pinta, [de[0], de[1], z], tam, **faces)]


def _helice():
    pas = [cb for k in range(4) for cb in (
        c(pa_da_helice, [2, 1.75, -1.25], [5.5, 1, 2.5], [14, 90 * k + 45, 0], [0, 2.25, 0]),
        c(pa_da_helice, [7, 1.5, -1.9], [7.25, 1, 3.75], [14, 90 * k + 45, 0], [0, 2, 0]))]
    return osso("propeller", "body", (0, 2.25, 0), [
        c(escuro(tom=2), [-1.25, 3, -1.25], [2.5, 3.25, 2.5]), c(chapa(.3, None, COBRE), [-2.5, 1.25, -2.5], [5, 2, 5]), c(escuro(tom=3), [-1.25, 0, -1.25], [2.5, 1.5, 2.5]), *pas])


def corpo(estado="aceso"):
    grade = chapa(.12, None, COBRE if estado == "aceso" else FERRO, tom=1)
    vao = boca_do_lado(estado)
    barra = chapa(0, None, COBRE if estado == "aceso" else FERRO, tom=2, contorno=False)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 18, 0), [
            c(tijolo, [-10, 8.5, -10], [20, 19.5, 20], north=frente(estado), east=vao, west=vao, down=escuro(), up=escuro()),
            *_espelhos(bronze, [7.5, 24.5, 7.5], [4, 4.5, 4]), *_espelhos(bronze, [8, 7.5, 8], [3.5, 3.5, 3.5]), *_espelhos(trave, [8.5, 10.75, 8.5], [2.5, 14, 2.5]),
            *[c(trave, [-8, 25.5, z], [16, 3, 2.5]) for z in (-11, 8.5)], *dois(trave, [8.5, 25.5, -8], [2.5, 3, 16]),
            c(trave, [-8.5, 7.75, 8.5], [17, 2.5, 2.5]), *dois(trave, [8.5, 7.75, -8.5], [2.5, 2.5, 17]),
            c(escuro(tom=1), [-7, 6.25, -7], [14, 2.5, 14], down=chapa(.1, "cantos", tom=-1)), c(chapa(.5, None, COBRE), [-3.75, 5.25, -3.75], [7.5, 1.25, 7.5])],
            seat=(0, 31, 0)),
        osso("face", "body", (0, 20, -10), [
            c(bronze, [-2.5, 18.5, -12.75], [5, 4.5, 3], north=furo(chapa(.2, None, COBRE), 3))]),
        osso("eyes", "face", (0, 22.25, -10), dois(olho(estado), [3, 21.25, -10.25], [2.5, 2.25, .5])),
        osso("fire", "body", (0, 9.5, -10.5), [c(chama(estado), [-6.5, 9.5, -10.4], [13, 7, .25], east=nada, west=nada, up=nada, down=nada, south=nada)]),
        osso("grate", "body", (0, 8, -11), [
            c(chapa(.12, "linha", COBRE if estado == "aceso" else FERRO, tom=1), [-8.25, 16, -11.25], [16.5, 1.75, 1.5]), c(chapa(.12, "linha", COBRE if estado == "aceso" else FERRO, tom=1), [-8.25, 8, -11.25], [16.5, 1.75, 1.5]),
            *dois(grade, [6.5, 9.5, -11.2], [1.7, 6.75, 1.4]), *[c(barra, [x - .5, 9.5, -11], [1, 6.75, .9]) for x in (-3.9, -1.3, 1.3, 3.9)]]),
        # as portinhas dos lados abrem para trás, para pôr o carvão
        osso("door_left", "body", (11, 12, 4.75), [c(porta, [10.75, 7.7, -4.75], [1.25, 8.5, 9.5])]),
        osso("door_right", "body", (-11, 12, 4.75), [c(porta, [-12, 7.7, -4.75], [1.25, 8.5, 9.5])]),
        osso("exhaust", "body", (4, 13.5, 11), [
            c(porta, [-5.25, 10.25, 10.5], [10.5, 8.25, 1.25]), c(chapa(.8, None, COBRE), [1.75, 11.5, 11.5], [4.5, 4.5, .75]),
            c(chapa(.15, None), [2.5, 12, 12], [3, 3, 4.25]), c(chapa(.3, None), [2.5, 14.75, 13.25], [3, 4, 3]),
            c(chapa(.7, None, COBRE, tom=1), [1.75, 18.25, 12.5], [4.5, 2.25, 4.5], up=furo(chapa(.3, None, COBRE)))], fumaca=(4, 21, 14.75)),
        osso("cushion", "body", (0, 28, 0), [
            c(almofada, [-8.5, 27.75, -8.5], [17, 2.75, 17]),
            *[c(almofada, [x, 30.25, z], [w, .75, d]) for x, w in ((-8, 4.75), (-2.75, 5.5), (3.25, 4.75)) for z, d in ((-8, 4.75), (-2.75, 5.5), (3.25, 4.75))],
            *[cb for z in (-3.5, 2.5) for cb in dois(botao, [2.5, 30.4, z], [1, .5, 1])]]),
        _helice(),
        osso("ice", "body", (0, 28, 0), [
            c(gelo, [-6.5, 22.5, -11.75], [7, 6.25, .5]), c(gelo, [11.25, 21.5, -4], [.5, 7.25, 7]), c(gelo, [-11.75, 23, -1], [.5, 5.75, 6]),
            *_espelhos(neve, [7.25, 28.75, 7.25], [4.5, .5, 4.5]),
            *[c(gelo, [x, 3.5, z], [3, 4.25, .5]) for x, z in ((-11.25, -11), (8.25, -11), (8.25, 10.5), (-11.25, 10.5))],
            *[c(gelo, [x, 3.75, z], [.5, 4, 3]) for x, z in ((-11, -11.25), (10.5, -11.25), (10.5, 8.25), (-11, 8.25))],
            c(geada, [-8.25, 30.75, -8.25], [6, .5, 6]), c(geada, [2.25, 30.75, 2.25], [6, .5, 6])])]


# ---------- como se mexe ----------

ABASTECER, APAGAR, BUFAR = 2.6, 1.6, 1.4
O = (0, 0, 0)
GIRO = 1080                                                  # graus por segundo da hélice, parado no ar
POUSO = -7.4                                                 # quanto ele desce apagado: a moldura encosta no chão e a hélice some dentro dela


def movimentos():
    parado = {                                               # paira, com a hélice girando
        "body": {"position": [0, onda(1.2, 140), 0], "rotation": [onda(1.5, 90), 0, onda(1.5, 70, 40)]},
        "propeller": {"rotation": [0, f"q.anim_time * {GIRO}", 0]},
        "fire": {"scale": [1, f"1 + math.sin(q.anim_time * 1100) * 0.10 + math.sin(q.anim_time * 730) * 0.12", 1]},
        "eyes": {"scale": [1, "math.mod(q.anim_time, 4.2) > 4.06 ? 0.15 : 1", 1]},
        "exhaust": {"rotation": [onda(.6, 1400), 0, 0]},
        "cushion": {"scale": [1, onda(.02, 140, 0, 1), 1]}}
    andar = {                                                # voando para a frente: inclina, e a hélice dobra
        "body": {"rotation": [14, 0, 0], "position": [0, onda(.5, 420), 0]},
        "propeller": {"rotation": [0, f"q.anim_time * {GIRO}", 0]}}
    pousado = {
        "body": {"position": [0, POUSO, 0]}, "propeller": {"position": [0, 7.5, 0], "scale": [.6, .6, .6]}}
    abastecer = {                                            # a portinha da esquerda abre, ele engole o carvão, estufa e solta fogo
        "door_left": {"rotation": chaves((0, O), (.35, (0, -105, 0)), (1.3, (0, -110, 0)), (1.55, O), (ABASTECER, O))},
        "body": {"scale": chaves((0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.7, (1.07, .93, 1.07)), (1.9, (.95, 1.07, .95)), (2.15, (1.02, .98, 1.02)), (ABASTECER, (1, 1, 1))),
                 "rotation": chaves((0, O), (.4, (0, 0, -5)), (1.3, (0, 0, -5)), (1.6, O), (ABASTECER, O))},
        "fire": {"scale": chaves((0, (1, 1, 1)), (1.6, (1, .8, 1)), (1.85, (1, 1.5, 1)), (2.2, (1, 1.2, 1)), (ABASTECER, (1, 1, 1)))}}
    apagar = {                                               # leva a bola de neve: treme, a hélice engasga e ele cai sentado
        "body": {"position": chaves((0, (0, -POUSO, 0)), (.25, (0, -POUSO + 1.5, 0)), (.8, (0, .4, 0)), (.95, (0, 1.8, 0)), (1.15, O), (APAGAR, O)),
                 "rotation": chaves((0, O), (.1, (0, 0, 9)), (.2, (0, 0, -9)), (.35, (0, 0, 7)), (.8, (4, 0, -4)), (1.15, O), (APAGAR, O)),
                 "scale": chaves((0, (1, 1, 1)), (.75, (1, 1, 1)), (.85, (1.09, .88, 1.09)), (1, (.97, 1.04, .97)), (APAGAR, (1, 1, 1)))},
        "propeller": {"rotation": chaves((0, (0, 0, 0)), (.3, (0, 260, 0)), (.8, (0, 420, 0)), (APAGAR, (0, 450, 0)))}}
    bufar = {                                                # um solavanco para a frente e uma nuvem pela traseira
        "body": {"rotation": chaves((0, O), (.25, (-14, 0, 0)), (.45, (22, 0, 0)), (.9, (10, 0, 0)), (BUFAR, O)),
                 "position": chaves((0, O), (.25, (0, 0, 2.5)), (.45, (0, .5, -4)), (.9, (0, 0, -1.5)), (BUFAR, O))},
        "exhaust": {"scale": chaves((0, (1, 1, 1)), (.25, (.88, .88, .88)), (.42, (1.22, 1.22, 1.22)), (.7, (.98, .98, .98)), (BUFAR, (1, 1, 1)))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "pousado": sempre(pousado), "abastecer": gesto(ABASTECER, abastecer), "apagar": gesto(APAGAR, apagar), "bufar": gesto(BUFAR, bufar)}


MOB = Mob(
    nome="golem_de_fornalha", titulo={"pt_BR": "Golem de Fornalha", "en_US": "Furnace Golem"}, corpo=corpo, movimentos=movimentos, estados=("aceso", "apagado"),
    faz="Montaria voadora a carvão, mais rápida que o Ghast. Bola de neve apaga; carvão acende de novo.",
    esconde={"aceso": ("ice",), "apagado": ("fire",)}, repouso={"apagado": "pousado"}, no_estado={"apagar": "apagado"}, acoes={"abastecer": (ABASTECER, "minecraft:coal"), "apagar": (APAGAR, "minecraft:snowball"), "bufar": (BUFAR, "minecraft:stick")},
    melhor={"abastecer": .3, "apagar": .22, "bufar": .32}, ovo=("#6D6F6C", "#F7A028"), caixa=(1.45, 1.9), limites=(3, 3.4, 1.2), vida=40, voa=True,
    # senta em cima da almofada, para conferir o lugar (o ponto `seat` do modelo). O voo é com o seu mod
    componentes={"minecraft:rideable": {"seat_count": 1, "family_types": ["player"], "interact_text": "action.interact.ride.horse", "seats": [{"position": [0, 1.72, 0]}]}})
