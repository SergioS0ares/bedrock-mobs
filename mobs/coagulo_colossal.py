"""Coágulo Colossal: o Coágulo que cresceu demais. A mesma carne, o mesmo osso quebrado e o mesmo bico franzido, com três blocos de largura.

O que é só dele: a barriga abriu numa bocarra em pé, com costelas no lugar dos dentes, e o fundo dela é aceso. São três bicos, um de cada tamanho, uma coroa
de ossos partidos, dois cipós de veia com um gancho de osso na ponta, e atrás três bolsas penduradas: em cada uma cresce um Coágulo pequeno, já com o bico.

Os lábios da bocarra são duas portas (`lip_left` e `lip_right`): abrem para os lados. As cusparadas (`glob_*`) descansam dentro do miolo, como no pequeno.
Usa um ponto de pintura por medida, como o Phantom Boss."""
import numpy as np

from .base import Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, retas, sempre, silhueta
from .coagulo import ACESO, CARNE, LABIO, LINHA, REMENDO, SANGUE, VEIA, batida
from .tinta import OSSO, cacos, campo, nada, onde

M = 46                                                       # a altura do meio da bola
LADOS = (("left", 1), ("right", -1))


# ---------- a pintura (o brutamonte usa a mesma) ----------

def carne(meio, escala, tom=0, vinco=False):
    """A pele do Coágulo em outro tamanho: rosa e esticada em cima, escura e molhada embaixo, com as veias passando de uma peça para a outra.
    `meio`: a altura onde o claro vira escuro. `vinco`: a beira escura de um caroço, que afunda na carne."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        x, y, z = x / escala, (y - meio) / escala, z / escala
        fino, largo = campo(x, y, z, 2.1, 3), campo(x, y, z, 5.5, 9)
        de_lado, alto = lado not in ("up", "down"), y + (largo - .5) * 6
        i = 2 + tom + (alto > -5.5) + (alto > -2.5) + (alto > 1) + (alto > 4.5) + (fino > .7) - (fino < .28) + (lado == "up") - (lado == "down")
        if de_lado:
            i = i - (t.y == t.h - 1) - ((campo(x, y * .12, z, 1.1, 50) > .7) & (alto < -1))
            if vinco:
                i = i - 2 * ((t.x == 0) | (t.x == t.w - 1) | (t.y == t.h - 1))
        t.tons(CARNE, i)
        t.tons(CARNE, 8, (largo > .68) & (alto > 3) & (fino > .45))      # o brilho da pele esticada
        t.tons(CARNE, i + 3, (alto < -4) & (campo(x, y, z, 1.1, 30) > .8))      # embaixo, molhado
        d, _ = cacos(x, y, z, 7)
        t.tons(VEIA, 1 + (alto > 1), (d < (.2 if escala > 2 else .22) - .06 * (lado == "up")) & (campo(x, y, z, 6, 17) > .45))
        if vinco and lado != "down" and min(t.w, t.h) > 5:
            t.cor(CARNE[8], t.caixa(2, 1, 3, 1) | t.caixa(2, 2, 1, 1))
    return pinta


pele, tumor = carne(M, 2.4), carne(M, 2.4, vinco=True)


def costurada(meio, escala, corte):
    """A mesma pele, com uma cicatriz costurada nas costas. `corte`: (a altura no meio, quanto sobe por medida, a metade do comprimento)."""
    base, (y0, sobe, longo) = carne(meio, escala), corte

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado == "south":
            x, y, _ = onde(t, lado, cubo)
            fora = y - (y0 + sobe * x)
            t.cor(LINHA, (abs(fora) < 2.2) & (np.floor(x) % 4 < 1) & (abs(x) < longo))
            t.cor(CARNE[0], (abs(fora) < .6) & (abs(x) < longo + 1))
    return pinta


def fratura(t, lado, cubo):
    """Osso quebrado: riscado ao comprido, com rachaduras e o pé sujo de sangue."""
    t.tons(OSSO, 4 + (t.ruido(1.2, 5) > .55) - (t.ruido(4) < .3) - (t.x == 0) + (lado == "up"))
    if lado in ("north", "south") and t.h > 8:
        t.cor(OSSO[1], (t.x == t.w // 2 + (t.y // 3) % 2) & (t.y < t.h * .6))


def fincada(t, lado, cubo):
    """A parte do osso que sai da carne: o mesmo osso, com o sangue subindo por ele."""
    fratura(t, lado, cubo)
    if lado not in ("up", "down"):
        suja = t.y > t.h - 2 - 3 * t.ruido(1.5)
        t.tons(SANGUE, (t.ruido(2) > .5).astype(int), suja)


def miolo(t, lado, cubo):
    """Onde o osso partiu: o miolo poroso, com a casca clara em volta."""
    t.tons(OSSO, (t.grao() > .5) + 3 * (t.beira() == 0))


def costela(t, lado, cubo):
    """Um dente da bocarra: claro na ponta e no lombo, sujo na raiz."""
    fora = onde(t, lado, cubo)[0]
    ponta = abs(fora - (cubo["origin"][0] + cubo["size"][0] / 2)) / cubo["size"][0]
    t.tons(OSSO, 4 + (t.ruido(2) > .5) + (lado in ("up", "north")) - (lado == "down") - (ponta > .42))


def labio(cx, cy):
    """O bico franzido com o meio em (cx, cy): as rugas correm ao comprido e, de frente, fecham em X no furo."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        if lado == "north":
            dx, dy = abs(x - cx), abs(y - cy)
            t.tons(LABIO, 3 - 2 * (abs(dx - dy) < .8))
            t.cor(LABIO[0], np.maximum(dx, dy) < 1.5)
        else:
            em_volta = x - cx if lado in ("up", "down") else y - cy
            t.tons(LABIO, 2 - (np.floor(em_volta) % 3 == 0) + (z < z.min() + .6) - (z > z.max() - .6) + (lado == "up") - (lado == "down"))
    return pinta


def goela(t, lado, cubo): t.cor(LABIO[0], t.y >= 0)


def lume(t, lado, cubo):
    """A carne acesa no fundo de um bico."""
    t.tons(ACESO, 1 + (t.ruido(2) > .5) - (t.beira() == 0), luz=True)


def fornalha(t, lado, cubo):
    """O fundo da bocarra: carne acesa em gomos, com veias escuras, e um risco mais claro no meio."""
    x, y, _ = onde(t, lado, cubo)
    a = campo(x, y, x * 0, 3.2, 5)
    t.tons(ACESO, (a > .35).astype(int) + (abs(x + 2 * (a - .5)) < 2.4), luz=True)
    t.cor(CARNE[0], (abs(a - .5) < .06) | (t.beira() == 0))


def por_dentro(t, lado, cubo):
    """A carne de dentro dos lábios da bocarra: molhada, em dobras deitadas."""
    t.tons(LABIO, 1 + (t.y % 3 == 0) + (t.ruido(3) > .6))


def beico(t, lado, cubo):
    """O lábio da bocarra: a pele de fora, e na beira de dentro a carne roxa, com a gengiva onde as costelas nascem."""
    pele(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    if lado == "north":
        dentro = abs(x) < abs(cubo["origin"][0] + cubo["size"][0] / 2) - cubo["size"][0] / 2 + 3.2
        t.tons(LABIO, 2 + (np.floor(y) % 5 < 2) - (t.y == t.h - 1), dentro)


def coalho(t, lado, cubo):
    """Sangue coalhado, duro e escuro."""
    t.tons(CARNE, 1 + (t.ruido(2) > .5) + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 5:
        t.cor(CARNE[0], t.beira() == 0)
        t.cor(CARNE[5], t.caixa(1, 1, 2, 1))


def gota(t, lado, cubo):
    t.tons(SANGUE, 2 - (t.y == t.h - 1) - (t.x == t.w - 1) + (lado == "up") - (lado == "down"))
    if t.w >= 3 and lado not in ("up", "down"):
        t.cor(SANGUE[4], t.caixa(1, 1, 1, 1))


def veia(t, lado, cubo):
    """Uma veia grossa: roxa, com um fio claro subindo e anéis de aperto."""
    t.tons(VEIA, 1 + (abs(t.x - t.w // 2) < 1) - (t.ruido(2) < .3) - (t.y % 6 == 5) * (lado not in ("up", "down")))


def bolsa(t, lado, cubo):
    """A bolsa onde cresce um pequeno: pele fina, vermelha, com o vulto dele por dentro."""
    r = np.hypot((t.x - (t.w - 1) / 2) / t.w, (t.y - (t.h - 1) * .55) / t.h)
    t.tons(CARNE, 5 - (r < .36) - 2 * (r < .24) + (lado == "up") - (lado == "down") - (t.beira() == 0))
    t.tons(VEIA, 1, (abs(t.ruido(3) - .5) < .06) & (r > .2))


def remendo(t, lado, cubo):
    """Um remendo de pele morta, com os pontos da costura atravessando a beira."""
    t.tons(REMENDO, 2 + (t.ruido(3) > .5) - (t.ruido(2) < .25) + (lado == "up"))
    volta = np.where(t.beira() == np.minimum(t.x, t.w - 1 - t.x), t.y, t.x)
    t.cor(REMENDO[0], t.beira() == 0)
    t.cor(LINHA, (t.beira() < 2) & (volta % 3 == 1))


# ---------- o corpo ----------

BOLA = (                                                     # as caixas cruzadas da bola: x, y e z, de onde até onde, a partir do meio
    (-17, 21, -11, 16, -12, 11), (-22, 17, -13, 8, -13, 15), (-16, 12, -15, 20, -9, 12), (-13, 14, -18, 12, -15, 9), (-14, 16, -8, 13, -10, 20), (-9, 8, -22, -14, -8, 8.4))
TUMORES = {                                                  # canto, tamanho e giro
    "lump_shoulder": ([8, M + 5, -17], [16, 15, 15], (6, 14, -9)), "lump_rump": ([-23, M - 16, 6], [13, 12, 13], (-8, 0, 10)),
    "lump_crown": ([-17, M + 14, -3], [11, 7, 11], (0, 14, 8)), "lump_hip": ([13, M - 17, 1], [11, 10, 11], (-6, 0, 8))}
COROA = (                                                    # os ossos partidos: de onde saem (a partir do meio), o giro, a grossura e o comprimento
    ((-8, 17, 0), (-10, 0, -20), 5, 18), ((3, 18, 4), (6, 0, 6), 6, 21), ((14, 12, 3), (4, 0, 46), 5.5, 21), ((-17, 9, 6), (14, 0, -56), 5, 18), ((3, 10, 15), (46, 0, 8), 5, 17))
BICOS = {                                                    # o bico de cima e os dois dos lados: onde encosta na bola, o tamanho da base, o giro
    "top": ((-3, M + 11, -11), 12, (10, 6, 0)), "left": ((19, M - 1, -8), 9, (6, -52, 0)), "right": ((-20, M + 2, -7), 8, (12, 48, 0))}
VEIAS = ((5, -5, 13, -3, 2), (-7, 3, 10, -2, -1), (8, 6, 8, 2, 2), (-1, 10, 12, 1, 3))      # x, z, o comprimento, e para onde ela dobra
BOLSAS = ((-8, 17, 9), (3, 21, 12), (13, 15, 7))              # x, z, e quanto o cordão é comprido


def _lasca(i, onde_sai, gira, g, longo):
    """Um osso da coroa: o tronco, o pedaço que sobrou da quebra, e a farpa."""
    x, y, z = onde_sai[0], M + onde_sai[1], onde_sai[2]
    return osso(f"horn_{i}", "body", (x, y, z), [
        silhueta(c(fincada, [x - g / 2, y - 4, z - g / 2], [g, longo * .7 + 4, g], up=miolo)), silhueta(c(fratura, [x - g / 2, y + longo * .7, z - g / 2], [g * .55, longo * .2, g * .9], up=miolo)),
        detalhe(c(fratura, [x - g / 2, y + longo * .9, z - g / 4], [g * .3, longo * .14, g * .5]))], gira)


def _bico(nome, base, g, gira):
    """Um funil que sai da carne: a base, o tubo, e o lábio em quatro peças em volta do furo. `g`: a largura da base."""
    (x, y, z), p, h = base, labio(base[0], base[1]), g / 2
    m, f, k = g * .37, g * .13, g * .32                      # metade do tubo, metade do furo, metade do lábio
    fundo = z - g * .95
    return [
        osso(f"spout_{nome}", "flesh", base, [
            c(p, [x - h, y - h, z - g * .4], [g, g, g * .8]), c(p, [x - m, y - m, z - g * .75], [2 * m, 2 * m, g * .4]),
            c(p, [x - k, y + f, fundo], [2 * k, k - f, g * .22], down=goela), c(p, [x - k, y - k, fundo], [2 * k, k - f, g * .22], up=goela),
            c(p, [x + f, y - f, fundo], [k - f, 2 * f, g * .22], west=goela), c(p, [x - k, y - f, fundo], [k - f, 2 * f, g * .22], east=goela)], gira),
        osso(f"throat_{nome}", f"spout_{nome}", (x, y, fundo + g * .2), [detalhe(c(lume, [x - f * .9, y - f * .9, fundo + g * .17], [f * 1.8, f * 1.8, .4], south=nada))])]


def _porta(s):
    """Um lábio da bocarra, com as costelas dele. As de um lado caem no vão das do outro."""
    n, desce = "left" if s > 0 else "right", 0 if s > 0 else 2.6
    dentes = []
    for k in range(4 if s > 0 else 3):
        y, fim = M + 3.6 - 5.2 * k - desce, (-3.2, -4.4, -4, -2.6)[k]         # a do meio é a mais comprida: passa do meio da boca
        dentes += [silhueta(par(s, costela, [fim + 4, y, -24.2], [9, 2.3, 2.4], (0, 0, -6))), par(s, costela, [fim, y + .35, -23.2], [5, 1.6, 1.7], (0, -14, -6), (fim + 4, y + 1, -22.5))]
    return osso(f"lip_{n}", "flesh", (15 * s, M - 4, -12), [
        par(s, beico, [3.6, M - 17, -21], [12.5, 24, 9], west=por_dentro), par(s, beico, [6.5, M - 19, -18.5], [8, 3, 7]), *dentes])


def _cipo(s):
    """Um cipó de veia em três partes, com o gancho de osso na ponta. O esquerdo é mais comprido."""
    n, k = "left" if s > 0 else "right", 1 if s > 0 else .85
    a, b, e = 17 * k, 16 * k, 10 * k
    y = M - 9
    return [
        osso(f"whip_{n}", "body", (19 * s, y, -2), [par(s, carne(M, 2.4, 0, True), [15, y - 3.5, -6], [8, 7, 8]), silhueta(par(s, veia, [16.5, y - a, -4.5], [5, a, 5]))], (-14, 0, -52 * s)),
        osso(f"whip_mid_{n}", f"whip_{n}", (19 * s, y - a, -2), [silhueta(par(s, veia, [17.1, y - a - b, -3.9], [3.8, b + .8, 3.8]))], (-26, 0, 40 * s)),
        osso(f"whip_tip_{n}", f"whip_mid_{n}", (19 * s, y - a - b, -2), [
            silhueta(par(s, coalho, [16.6, y - a - b - 3.5, -4.4], [4.8, 4.5, 4.8])), silhueta(par(s, fincada, [17.8, y - a - b - e - 1.5, -3.4], [2.6, e, 2.8])),
            detalhe(par(s, fratura, [18.2, y - a - b - e - 5.5, -3], [1.8, 6, 2], (-46, 0, 0), (19, y - a - b - e - .5, -2)))], (-26, 0, 14 * s))]


def _veia(i, x, z, longo, dx, dz):
    """Uma veia fina pendurada na barriga, com a gota na ponta. A última, escondida atrás das outras, some inteira no corpo de longe."""
    fica = detalhe if i == len(VEIAS) - 1 else silhueta
    alto, cima = M - 21, longo * .5
    torto = float(np.hypot(cima, np.hypot(dx, dz)))
    gira = (float(np.degrees(np.arcsin(dz / torto))), 0, -float(np.degrees(np.arctan2(dx, cima))))
    ponta = alto - longo
    return [
        osso(f"vein_{i}", "flesh", (x, alto, z), [
            fica(c(veia, [x - 1, alto - torto, z - 1], [2, torto + 4, 2], gira, (x, alto, z), up=nada)), fica(c(veia, [x + dx - .8, ponta, z + dz - .8], [1.6, longo - cima + .5, 1.6]))]),
        osso(f"drop_{i}", f"vein_{i}", (x + dx, ponta + .4, z + dz), [fica(c(gota, [x + dx - 1.6, ponta - 4.2, z + dz - 1.6], [3.2, 4.2, 3.2]))])]


def _bolsa(i, x, z, longo):
    """Uma bolsa pendurada, com o bico do pequeno já furando a pele."""
    y = M - 11
    baixo = y - longo
    return osso(f"sac_{i}", "body", (x, y, z), [
        silhueta(c(veia, [x - .9, baixo - 1, z - .9], [1.8, longo + 3, 1.8])), silhueta(c(bolsa, [x - 5, baixo - 9.6, z - 5], [10, 9, 10])), detalhe(c(bolsa, [x - 3.5, baixo - 10.8, z - 3.5], [7, 1.3, 7])),
        detalhe(c(labio(x, baixo - 6), [x - 2, baixo - 8, z + 4.6], [4, 4, 2.6]))])


CUSPIDAS = {"top": (0, M + 4, 0), "left": (6, M - 1, 0), "right": (-7, M, 0)}


def corpo(estado="normal"):
    atras = costurada(M, 2.4, (M + 3, .4, 12))
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, M, 0)),
        osso("flesh", "body", (0, M, 0), [
            *[c(atras if i == 4 else pele, [x0, M + y0, z0], [x1 - x0, y1 - y0, z1 - z0]) for i, (x0, x1, y0, y1, z0, z1) in enumerate(BOLA)],
            c(fornalha, [-11, M - 16, -17.6], [22, 22, 4], south=nada),
            detalhe(c(remendo, [-22.4, M - 9, -13.4], [.4, 12, 12])), detalhe(c(remendo, [-22, M - 9, -13.4], [6, 12, .4]))]),
        *[osso(n, "flesh", [a + b / 2 for a, b in zip(de, tam)], [c(tumor, de, tam, gira)]) for n, (de, tam, gira) in TUMORES.items()],
        _porta(1), _porta(-1),
        *[b for n, (base, g, gira) in BICOS.items() for b in _bico(n, base, g, gira)],
        *[_lasca(i, *v) for i, v in enumerate(COROA)],
        *_cipo(1), *_cipo(-1),
        *[b for i, v in enumerate(VEIAS) for b in _veia(i, *v)],
        *[_bolsa(i, *v) for i, v in enumerate(BOLSAS)],
        osso("plumb", "root", (0, M, 0)),
        *[osso(f"glob_{n}", "plumb", p, [detalhe(c(coalho, [p[0] - 3, p[1] - 3, p[2] - 3], [6, 6, 6]))]) for n, p in CUSPIDAS.items()]]


# ---------- como se mexe ----------

BOCARRA, CUSPIR, CHICOTE, CRIAS, MORTE = 3.0, 2.6, 2.0, 3.4, 2.8
O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)


def _abre(quanto):
    """As duas portas da bocarra. `quanto`: os graus que cada uma abre para fora."""
    return {f"lip_{n}": [0, f"({quanto}) * {-s}", 0] for n, s in LADOS}


def _portas(*passos, fim):
    return {f"lip_{n}": {"rotation": chaves((0, O), *((t, (0, -g * s, 0)) for t, g in passos), (fim, O))} for n, s in LADOS}


def movimentos():
    boia, vira, sobe = onda(1.6, 55), "math.clamp(q.target_y_rotation, -40, 40) * 0.4", "q.target_x_rotation * 0.25"
    parado = {                                               # pesado: boia devagar, o coração bate, a bocarra respira e tudo que pende balança atrasado
        "body": {"position": [0, boia, 0], "rotation": [f"{onda(1.6, 41)} + {sobe}", vira, onda(2, 33, 40)]}, "plumb": {"position": [0, boia, 0], "rotation": [sobe, vira, 0]},
        "flesh": {"scale": [batida(.045, 0, 1)] * 3}, **{n: {"scale": [batida(.11, 50 + 25 * k, 1)] * 3} for k, n in enumerate(TUMORES)},
        **{n: {"rotation": r} for n, r in _abre(f"3 + math.sin(q.anim_time * 70) * 3 + {batida(6, 30)}").items()},
        **{f"spout_{n}": {"scale": [batida(-.08, 30 + 40 * k, 1), batida(-.08, 30 + 40 * k, 1), batida(.1, 30 + 40 * k, 1)]} for k, n in enumerate(BICOS)},
        **{f"whip_{n}": {"rotation": [onda(6, 60, 80 * s), 0, onda(4, 47, 50 * s)]} for n, s in LADOS}, **{f"whip_mid_{n}": {"rotation": [onda(9, 60, 80 * s - 50), 0, onda(5, 47, 50 * s - 40)]} for n, s in LADOS},
        **{f"whip_tip_{n}": {"rotation": [onda(12, 60, 80 * s - 100), 0, 0]} for n, s in LADOS},
        **{f"vein_{i}": {"rotation": [f"{onda(6, 75, 70 * i)} - {sobe}", 0, onda(5, 58, 50 * i)]} for i in range(len(VEIAS))},
        **{f"sac_{i}": {"rotation": [f"{onda(5, 66, 90 * i)} - {sobe}", 0, onda(5, 52, 60 * i)], "scale": [batida(.06, 90 + 40 * i, 1)] * 3} for i in range(len(BOLSAS))}}
    andar = {                                                # deita um pouco para a frente e arrasta tudo que pende
        "body": {"rotation": [10, 0, 0]}, **{f"whip_{n}": {"rotation": [22, 0, 0]} for n, _ in LADOS}, **{f"whip_mid_{n}": {"rotation": [20, 0, 0]} for n, _ in LADOS},
        **{f"vein_{i}": {"rotation": [18, 0, 0]} for i in range(len(VEIAS))}, **{f"sac_{i}": {"rotation": [14, 0, 0]} for i in range(len(BOLSAS))}}

    urra = [(.95 + .22 * k, 58 if k % 2 else 66) for k in range(6)]
    bocarra = {                                              # se fecha, incha, e escancara a barriga para os dois lados, com o fundo aceso
        "body": {"rotation": chaves((0, O), (.55, (12, 0, 0)), (.85, (-20, 0, 0)), (1.3, (-18, 3, 2)), (1.7, (-18, -3, -2)), (2.1, (-16, 0, 0)), (2.5, (3, 0, 0)), (BOCARRA, O)),
                 "position": chaves((0, O), (.55, (0, -3, 3)), (.85, (0, 3, -4)), (2.1, (0, 2, -3)), (BOCARRA, O))},
        "flesh": {"scale": chaves((0, UM), (.55, (.92, .92, .94)), (.85, (1.12, 1.1, 1.06)), (2.1, (1.08, 1.08, 1.05)), (2.5, (.97, .97, .98)), (BOCARRA, UM))},
        **_portas((.55, -4), (.85, 64), *urra, (2.3, 40), (2.6, -3), fim=BOCARRA),
        **{f"spout_{n}": {"scale": chaves((0, UM), (.55, (.8, .8, .9)), (.9, (1.2, 1.2, 1.1)), (2.1, (1.15, 1.15, 1.08)), (BOCARRA, UM))} for n in BICOS},
        **{f"whip_{n}": {"rotation": chaves((0, O), (.55, (10, 0, -6 * s)), (.95, (-26, 0, -30 * s)), (2.1, (-22, 0, -26 * s)), (BOCARRA, O))} for n, s in LADOS},
        **{f"whip_mid_{n}": {"rotation": chaves((0, O), (.55, (10, 0, 0)), (1.05, (-24, 0, -26 * s)), (2.1, (-20, 0, -20 * s)), (BOCARRA, O))} for n, s in LADOS},
        **{f"sac_{i}": {"rotation": chaves((0, O), (.55, (-10, 0, 0)), (.95, (24, 0, 0)), (1.3, (6, 0, 0)), (2.1, (12, 0, 0)), (BOCARRA, O))} for i in range(len(BOLSAS))}}

    hora = {"top": .6, "left": 1.0, "right": 1.4}            # um bico depois do outro
    rumo = {"top": (0, -4, -84), "left": (48, -10, -58), "right": (-44, -10, -60)}

    def voa(n):
        t0, (x, y, z), base = hora[n], rumo[n], CUSPIDAS[n]
        boca = [b - a for a, b in zip(base, BICOS[n][0])]
        sai = (boca[0] * 1.3, boca[1], boca[2] - 8)
        longe = [(t0 + .55 * k, tuple(a + (b - a) * k for a, b in zip(sai, (x, y, z)))) for k in (.34, .67, 1)]
        return {"position": retas((0, O), (t0, O), (t0 + .01, sai), *longe, (t0 + .6, longe[-1][1]), (t0 + .62, O), (CUSPIR, O)),
                "scale": retas((0, UM), (t0, UM), (t0 + .01, (.7, .7, 1)), (t0 + .12, (1.3, 1.3, 1.5)), (t0 + .55, (1.1, 1.1, 1.2)), (t0 + .6, SOME), (t0 + .7, SOME), (t0 + .8, UM), (CUSPIR, UM))}
    cuspir = {                                               # três cusparadas, uma de cada bico, e a bola leva o tranco de cada uma
        "body": {"rotation": chaves((0, O), (.5, (-10, 0, 0)), (.64, (9, 0, 0)), (.9, (0, -9, 0)), (1.04, (4, 8, -5)), (1.3, (0, 9, 0)), (1.44, (4, -8, 5)), (1.9, (-2, 0, 0)), (CUSPIR, O)),
                 "position": chaves((0, O), (.5, (0, 1, 3)), (.64, (0, 0, -2)), (1.04, (-3, 0, 1)), (1.44, (3, 0, 1)), (1.9, O), (CUSPIR, O))},
        "flesh": {"scale": chaves((0, UM), *[p for t in hora.values() for p in ((t - .1, (1.07, 1.07, 1.05)), (t + .05, (.93, .94, .97)))], (1.8, (1.02, 1.02, 1.01)), (CUSPIR, UM))},
        **{f"spout_{n}": {"scale": chaves((0, UM), (t - .15, (.76, .76, .84)), (t + .03, (1.42, 1.42, 1.4)), (t + .3, (1.1, 1.1, 1.1)), (t + .6, (.96, .96, 1)), (CUSPIR, UM))} for n, t in hora.items()},
        **{f"glob_{n}": voa(n) for n in BICOS}, **_portas((.5, -3), (.65, 14), (.9, 2), (1.05, 14), (1.3, 2), (1.45, 14), (1.9, 0), fim=CUSPIR),
        **{f"whip_{n}": {"rotation": chaves((0, O), (.5, (-14, 0, 0)), (.7, (16, 0, 0)), (1.5, (10, 0, -6 * s)), (CUSPIR, O))} for n, s in LADOS}}

    def estala(s, t0):
        """O cipó sobe para trás e desce estalando na frente dele: cada parte chega depois da de cima."""
        n = "left" if s > 0 else "right"
        return {f"whip_{n}": {"rotation": chaves((0, O), (t0 - .35, (40, 0, -56 * s)), (t0 - .1, (30, 0, -64 * s)), (t0 + .08, (-70, 0, 20 * s)), (t0 + .3, (-58, 0, 36 * s)), (t0 + .6, (-10, 0, 0)), (CHICOTE, O))},
                f"whip_mid_{n}": {"rotation": chaves((0, O), (t0 - .3, (44, 0, -10 * s)), (t0, (50, 0, 0)), (t0 + .12, (-8, 0, 0)), (t0 + .34, (18, 0, 0)), (t0 + .65, (4, 0, 0)), (CHICOTE, O))},
                f"whip_tip_{n}": {"rotation": chaves((0, O), (t0 - .25, (30, 0, 0)), (t0 + .04, (56, 0, 0)), (t0 + .15, (6, 0, 0)), (t0 + .36, (24, 0, 0)), (t0 + .7, O), (CHICOTE, O))}}
    chicotada = {                                            # um cipó e depois o outro, com o corpo jogando o peso junto
        "body": {"rotation": chaves((0, O), (.4, (-8, 16, 8)), (.62, (12, -14, -7)), (.85, (-2, -16, -6)), (1.1, (12, 14, 7)), (1.5, (0, 3, 0)), (CHICOTE, O)), "position": chaves((0, O), (.4, (0, 2, 3)), (.62, (0, -2, -5)), (.85, (0, 1, 0)), (1.1, (0, -2, -5)), (1.5, O), (CHICOTE, O))},
        **estala(1, .52), **estala(-1, 1.0), **_portas((.4, 2), (.62, 20), (.85, 6), (1.1, 20), (1.5, 0), fim=CHICOTE)}

    solta = (.8, 1.15, 1.5)
    soltar_crias = {                                         # se espreme, e as bolsas caem uma por uma; no lugar de cada uma, outra começa a crescer
        "body": {"rotation": chaves((0, O), (.5, (-12, 0, 0)), (.8, (-16, 0, 3)), (1.15, (-14, 0, -3)), (1.5, (-16, 0, 2)), (2.1, (3, 0, 0)), (CRIAS, O)), "position": chaves((0, O), (.5, (0, 3, 0)), (1.5, (0, 4, 0)), (2.1, (0, -1, 0)), (CRIAS, O))},
        "flesh": {"scale": chaves((0, UM), (.5, (1.05, .94, 1.05)), *[p for t in solta for p in ((t - .08, (.95, 1.05, .95)), (t + .1, (1.04, .97, 1.04)))], (2.1, (.99, 1.01, .99)), (CRIAS, UM))},
        **{f"sac_{i}": {"position": retas((0, O), (t, O), *[(t + .6 * u, (0, -21 * u * u, 0)) for u in (.25, .5, .75, 1)], (t + .64, (0, -21, 0)), (t + .66, O), (CRIAS, O)),
                        "scale": retas((0, UM), (t - .3, UM), (t, (1.12, 1.16, 1.12)), (t + .1, (.92, 1.1, .92)), (t + .6, (1, 1, 1)), (t + .64, SOME), (t + .9, SOME), (t + 1.6, (1.06, 1.06, 1.06)), (t + 1.75, UM), (CRIAS, UM))} for i, t in enumerate(solta)},
        **{f"whip_{n}": {"rotation": chaves((0, O), (.5, (-16, 0, -20 * s)), (1.5, (-14, 0, -24 * s)), (2.1, (6, 0, 0)), (CRIAS, O))} for n, s in LADOS}, **_portas((.5, 10), (.8, 24), (1.15, 14), (1.5, 24), (2.1, 0), fim=CRIAS)}

    chao = -(M - 6)
    morte = {                                                # incha até não caber mais, fura, despenca e se desmancha numa poça, com os ossos da coroa caídos por cima
        "body": {"position": chaves((0, O), (.3, (0, 3, 0)), (.6, (1, 4, 0)), (.9, (0, 0, 0)), (1.3, (0, chao, 0)), (1.45, (0, chao + 2, 0)), (1.7, (0, chao, 0)), (MORTE, (0, chao, 0))), "rotation": chaves((0, O), (.3, (-6, 0, 6)), (.6, (6, 0, -10)), (.9, (0, 0, 6)), (1.3, O), (MORTE, O))},
        "plumb": {"scale": retas((0, UM), (.1, SOME), (MORTE, SOME)), "position": retas((0, O), (.9, O), (1.3, (0, chao, 0)), (MORTE, (0, chao, 0)))},
        "flesh": {"scale": chaves((0, UM), (.3, (1.12, 1.12, 1.1)), (.6, (1.2, 1.2, 1.16)), (.75, (.86, .8, .88)), (1.3, (1.12, .34, 1.12)), (1.7, (1.32, .16, 1.32)), (2.2, (1.42, .1, 1.42)), (MORTE, (1.44, .09, 1.44)))},
        **_portas_fim((.6, 40), (.9, 20), (1.3, 0)),
        **{f"spout_{n}": {"scale": chaves((0, UM), (.6, (1.4, 1.4, 1.2)), (1.3, (.7, .5, .4)), (MORTE, (.5, .4, .15)))} for n in BICOS}, **{f"throat_{n}": {"scale": retas((0, UM), (.7, UM), (1, SOME), (MORTE, SOME))} for n in BICOS},
        **{f"horn_{i}": {"position": chaves((0, O), (.9, O), (1.35, (x * .9, -y + 1, z * .6)), (1.5, (x, -y + 3, z * .7)), (1.7, (x, -y - 3, z * .7)), (MORTE, (x, -y - 3, z * .7))), "rotation": chaves((0, O), (.9, O), (1.35, cai), (MORTE, cai))}
           for i, ((x, y, z), cai) in enumerate(zip((v[0] for v in COROA), ((80, 0, 20), (-84, 0, -6), (-4, 0, 40), (-14, 0, -30), (40, 0, -8))))},
        **{f"whip_{n}": {"rotation": chaves((0, O), (.6, (-20, 0, -40 * s)), (1.3, (14, 0, -44 * s)), (MORTE, (14, 0, -43 * s))), "position": chaves((0, O), (.9, O), (1.3, (0, 9, 0)), (MORTE, (0, 8, 0)))} for n, s in LADOS},
        **{f"whip_mid_{n}": {"rotation": chaves((0, O), (.6, (-20, 0, 0)), (1.3, (26, 0, -34 * s)), (MORTE, (26, 0, -34 * s)))} for n, s in LADOS}, **{f"whip_tip_{n}": {"rotation": chaves((0, O), (1.3, (26, 0, -14 * s)), (MORTE, (26, 0, -14 * s)))} for n, s in LADOS},
        **{f"vein_{i}": {"scale": retas((0, UM), (.7, UM), (1.1, SOME), (MORTE, SOME))} for i in range(len(VEIAS))}, **{f"sac_{i}": {"scale": retas((0, UM), (.6, (1.2, 1.2, 1.2)), (.8, SOME), (MORTE, SOME))} for i in range(len(BOLSAS))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "bocarra": gesto(BOCARRA, bocarra), "cuspir_triplo": gesto(CUSPIR, cuspir), "chicotada": gesto(CHICOTE, chicotada), "soltar_crias": gesto(CRIAS, soltar_crias),
            "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


def _portas_fim(*passos):
    """As portas na morte: não voltam para a pose parada, ficam onde a última chave deixou."""
    return {f"lip_{n}": {"rotation": chaves((0, O), *((t, (0, -g * s, 0)) for t, g in passos), (MORTE, (0, -passos[-1][1] * s, 0)))} for n, s in LADOS}


MOB = Mob(
    nome="coagulo_colossal", titulo={"pt_BR": "Coágulo Colossal", "en_US": "Colossal Clot"}, corpo=corpo, movimentos=movimentos, densidade=1,
    faz="Um chefe raro da Lua de Sangue: o Coágulo que cresceu demais. Cospe por três bicos, chicoteia com as veias, solta crias e abre a barriga numa bocarra de costelas.",
    acoes={"bocarra": (BOCARRA, "minecraft:bone"), "cuspir_triplo": (CUSPIR, "minecraft:rotten_flesh"), "chicotada": (CHICOTE, "minecraft:lead"), "soltar_crias": (CRIAS, "minecraft:beef"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"bocarra": .42, "cuspir_triplo": .32, "chicotada": .31, "soltar_crias": .38, "morte": .97}, ovo=("#8E1622", "#DCD9C0"), caixa=(3, 3.4), limites=(14, 9, 3), longe=40, vida=250, voa=True)
