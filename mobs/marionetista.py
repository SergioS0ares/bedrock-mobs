"""Marionetista: o chefe que flutua no alto e move duas armaduras vazias por fios. Ele também é um boneco: a cruzeta de cima, que ninguém segura, é a dele.

A armadura A é a do Cavaleiro Vazio e a B, a da Sentinela Real, com as mesmas tintas. Cada peça pende de um fio: `string_*` é o fio, `hang_*` é o pêndulo (o pivô fica na
cruzeta) e a peça vai na ponta dele. Os dois são filhos de `cross_*`; a madeira é `wood_*`, para ele poder sacudir a cruzeta vazia sem mexer no que caiu. Uma armadura
derrubada fica guardada dentro do peito dele, encolhida: é o repouso dos estados `um` e `nenhum` que guarda, e por isso as ações que derrubam ou erguem começam no avesso
dele. Tudo o que é de uma armadura é neto do `body`: enquanto houver peça no chão ou guardada, quem balança é o `torso`.
Os três fios dele (`own_string_*`) saem da cruzeta de cima e prendem nos cotovelos e na cartola: nas ações as chaves deles saem da conta (`_estica`), pose por pose.

As ações contam a luta nesta ordem, e cada uma supõe o estado da anterior: `golpe` com as duas armaduras (`dois`), `cortar` (de `dois` para `um`), `cair` (de `um` para
`nenhum`), e do chão `erguer` (volta a `dois`) ou `morte`. No addon de teste dá para tocar fora da ordem, e aí a armadura some ou aparece de uma vez: é a troca de estado."""
import math
from functools import lru_cache

import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .pose import espelha, osso as lugar
from .cavaleiro_vazio import ACO, ALMA, LATAO, aco, alma, lamina, latao, oco, pano
from .sentinela_real import lamina as lamina_real, manopla, oco as oco_real, pano as pano_real, peito as peito_real, placa, tabardo, viseira as viseira_real
from .tinta import COURO, MADEIRA, liso, nada, onde

VELUDO = [(46, 8, 18), (78, 14, 26), (112, 22, 34), (148, 34, 42), (184, 54, 56), (214, 88, 80)]
PORCELANA = [(92, 80, 92), (148, 138, 144), (196, 188, 186), (228, 222, 214), (250, 248, 240)]
PRETO = [(14, 12, 20), (26, 23, 34), (40, 36, 50), (58, 53, 70)]
FIO = [(84, 74, 70), (136, 124, 110), (240, 236, 222)]
NEGRO = (10, 8, 16)
LADOS = (("left", 1), ("right", -1))
XA, XB = -14, 14                                             # onde fica cada armadura: a do Cavaleiro na mão direita dele, a da Sentinela na esquerda
CRUZ = 64.8                                                  # a altura em que os fios saem das cruzetas
PECAS = ("helmet", "chest", "gauntlet_left", "gauntlet_right")
MAO = {"a": 8.25, "b": 7.45}                                 # a que distância do meio da armadura pendem as manoplas
PONTA = {"a": (41, 26.4, 18, 18), "b": (40.6, 27.6, 20, 19.4)}  # a altura em que o fio de cada peça chega nela
PRESO = {"left": ("forearm_left", (9.5, 83, 0)), "right": ("forearm_right", (-9.5, 83, 0)), "head": ("head", (.4, 129.6, 0))}  # onde cada fio dele prende, nas medidas do osso: os cotovelos, e o miolo da copa torta da cartola
O, UM, SOME, CHEIO = (0, 0, 0), (1, 1, 1), (.05, .05, .05), (20, 20, 20)
VIRA, MIRA = "math.clamp(q.target_y_rotation, -55, 55)", "math.clamp(q.target_x_rotation, -25, 25)"   # para onde a cabeça dele olha. Para cima e para baixo vai pouco: a cartola está presa num fio curto
OLHA = [f"{MIRA} * 0.6", OLHAR[1], 0]
ESPIA = f"{VIRA} * 0.5"                                      # o elmo pendurado vira para quem o chefe olha
DENTRO = {"a": "gauntlet_left", "b": "gauntlet_right"}       # a manopla do lado da outra armadura: de longe o fio dela some, que de lado é o mesmo risco do fio da de fora


def veludo(franja=False, tom=0):
    """Cortina de teatro: dobras em pé que continuam de uma peça para a outra, e a franja dourada na barra."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        dobra = np.sin((x + z) * 1.5)
        if lado in ("up", "down"):
            t.tons(VELUDO, 2 + tom + (lado == "up") + (t.ruido(3) > .6))
        else:
            t.tons(VELUDO, 2 + tom + (dobra > .3) + (dobra > .85) - (dobra < -.5) - (t.y > t.h * .8) + (t.y < 2))
        if min(t.w, t.h) >= 4:
            t.cor(VELUDO[0], t.beira() == 0)
        if franja and lado not in ("up", "down"):
            t.tons(LATAO, 2 + 2 * (t.x % 2), t.y >= t.h - 2)
            t.cor(LATAO[0], t.y == t.h - 3)
    return pinta


def boca(t, lado, cubo):
    """A frente dele é a boca de cena: a cortina abre da gola para baixo, cada pano preso de lado por um cordão de latão, e dentro é o mesmo vazio das armaduras."""
    veludo()(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    p, abre = abs(x), 4.3 * np.clip((96.6 - y) / 16, 0, 1) ** 1.6 - .5 * np.clip((80 - y) / 7, 0, 1)
    t.tons(VELUDO, 5, p < abre + .7)
    t.cor(NEGRO, p < abre)
    for lx, ly in ((-1.3, 84.3), (1.7, 79), (-.4, 75.7)):
        t.tons(ALMA, 4, (abs(x - lx) < .34) & (abs(y - ly) < .34), luz=True)
    t.tons(LATAO, 4 - (y < 80), (abs(y - 80) < .7) & (p > abre + .7) & (p < abre + 2.8))
    t.cor(LATAO[0], (abs(y - 78.95) < .34) & (p > abre + .7) & (p < abre + 2.8))


def gola(t, lado, cubo):
    """A gola da cortina, fechada na frente por um broche igual ao do peitoral do Cavaleiro: o losango de latão com a alma dentro."""
    veludo(True)(t, lado, cubo)
    if lado == "north":
        longe = abs(t.x - (t.w - 1) / 2) + abs(t.y - 2)
        t.tons(LATAO, 3 + (t.y < 2), longe < 2.6)
        t.tons(ALMA, 3 + (longe < .6), longe < 1.6, luz=True)


def costas(t, lado, cubo):
    """As costas da cortina: a costura no meio, amarrada com cordão de latão em xis, e um remendo."""
    veludo()(t, lado, cubo)
    x, y, _ = onde(t, lado, cubo)
    t.cor(VELUDO[0], abs(x) < .34)
    t.tons(LATAO, 3 + (np.floor(y * 1.5) % 4 == 0), (abs(abs(x) - (np.floor(y * 1.5) % 4) * .67) < .34) & (abs(x) < 2.2) & (np.floor(y * 1.5) % 4 < 3) & (y > 75.5) & (y < 95.5))
    remendo = (abs(x - 4.6) < 1.7) & (abs(y - 77.6) < 1.7)
    t.tons(COURO, 4 + (t.ruido(2) > .5), remendo)
    t.cor(FIO[2], remendo & ((abs(abs(x - 4.6) - 1.36) < .34) | (abs(abs(y - 77.6) - 1.36) < .34)) & ((t.x + t.y) % 2 == 0))


ROSTO = ("...kkkkkkkkkkkkkk...", "..kWWWWWWWWWWWOOOk..", ".kWWOOOOOOOOOOOOOok.", "kWWOOOOOOOOOOOOOOOok", "kWOOnnnnOOOnnnOOOOok", "kWOnVVVVnOOnVVnnOOok", "kWOnVnnVnOOOnvVVnOok", "kOOnnOOnnOOOOnnvVnok",
         "kOOOOOOOOOOOOOOnnnok", "kORROOOOOsOOOOOOtOok", "kORROOOOOsOOOOOOtOok", "kOOnnOOOosoOOOOOtOok", "kOOrrnnOOOOOOOOOvOok", "koOOOrrnnnnnnOOOOOok", "koOOOOOrrrrrrnnOOOsk", ".koOOOOOOOOOOrrnnsk.",
         ".ksoOOOOOOOOOOOrrsk.", "..kssoooooooooossk..", "...kkkkkkkkkkkkkk...")


def mascara(t, lado, cubo):
    """Porcelana: o lado esquerdo de quem olha ri, de olho em arco e boca subindo, e o direito chora, como as duas máscaras do teatro. O desenho é ponto por ponto."""
    if lado != "north":
        t.tons(PORCELANA, 2 + (lado == "up") - (lado == "down"))
        t.cor(PORCELANA[0], t.beira() == 0)
        return
    ponto = np.array([list(linha) for linha in ROSTO])[t.y * len(ROSTO) // t.h, t.x * len(ROSTO[0]) // t.w]
    for letra, cor in {".": PRETO[0], "k": PORCELANA[0], "s": PORCELANA[1], "o": PORCELANA[2], "O": PORCELANA[3], "W": PORCELANA[4], "n": NEGRO, "r": VELUDO[3], "R": VELUDO[5]}.items():
        t.cor(cor, ponto == letra)
    for letra, tom in {"t": 2, "v": 3, "V": 5}.items():
        t.cor(ALMA[tom], ponto == letra, True)


def capuz(t, lado, cubo):
    """A cabeça por baixo da máscara: pano preto, e na frente o mesmo vazio aceso das armaduras."""
    t.tons(PRETO, 1 + (t.ruido(3) > .5) + (lado == "up"))
    t.cor(PRETO[0], t.beira() == 0)
    if lado == "north":
        t.cor(NEGRO, t.beira() >= 1)
        t.tons(ALMA, 1 + (t.ruido(2) > .5), (t.beira() >= 3) & (t.ruido(2.5) > .35), luz=True)


def cartola(fita=False):
    """Feltro preto com o brilho em pé; `fita`: a faixa de veludo na base da copa, com a fivela na frente e o laço atrás."""
    def pinta(t, lado, cubo):
        u = (t.x + .5) / t.w
        t.tons(PRETO, 1 + (abs(u - .3) < .14) + (lado == "up") + (t.ruido(4) > .7))
        if min(t.w, t.h) >= 4:
            t.cor(PRETO[0], t.beira() == 0)
        if fita and lado not in ("up", "down"):
            t.tons(VELUDO, 3 + (abs(u - .3) < .14), (t.y >= t.h - 4) & (t.y < t.h - 1))
            if lado == "north":
                t.tons(LATAO, 4, (abs(u - .5) < .16) & (t.y >= t.h - 4) & (t.y < t.h - 1))
            if lado == "south":                              # as duas asas do laço, o nó no meio e as pontas caindo
                meio, alto = abs(t.x - (t.w - 1) / 2), t.y - (t.h - 2.5)
                t.tons(VELUDO, 4 + (alto < 0), ((meio > 1) & (meio < 5) & (abs(alto) < meio * .7 + .4)) | ((abs(meio - 1.5) < 1) & (alto > 0)))
                t.cor(VELUDO[1], (meio < 1) & (abs(alto) < 1.6))
    return pinta


def manga(t, lado, cubo):
    """A manga de veludo, que acaba na junta de latão do cotovelo."""
    veludo()(t, lado, cubo)
    junta = t.y >= t.h - 4
    if lado == "down":
        t.tons(LATAO, 2)
    elif lado != "up":
        t.tons(LATAO, 4 - (t.x >= t.w - 2) - (t.y >= t.h - 2), junta)
        t.cor(LATAO[0], t.y == t.h - 5)


def boneco(t, lado, cubo):
    """O antebraço dele é de boneco: porcelana torneada em gomos, com um anel escuro em cada emenda."""
    t.tons(PORCELANA, 3 + (t.x == 0) - (t.x >= t.w - 1) - (lado == "down"))
    if lado not in ("up", "down"):
        t.tons(PORCELANA, 1, t.y % 9 == 7)
        t.cor(PORCELANA[0], t.y % 9 == 8)


def pau(t, lado, cubo):
    """A madeira das cruzetas: o veio ao comprido e um anel escuro de tempos em tempos."""
    ao_longo = t.y if t.h >= t.w else t.x
    t.tons(MADEIRA, 4 + (t.ruido(1.5, 5) > .55) - (ao_longo % 6 == 5) * 2 + (lado == "up") - (lado == "down"))
    if min(t.w, t.h) >= 4:
        t.cor(MADEIRA[1], t.beira() == 0)


def luva(t, lado, cubo):
    """Luva branca de punho de latão, com os dedos riscados embaixo."""
    t.tons(PORCELANA, 3 + (t.y < 4) - (lado == "down"))
    if lado == "up":
        t.tons(LATAO, 2)
    elif lado != "down":
        t.tons(PORCELANA, 1, (t.y > t.h * .55) & (t.x % 2 == 1))
        t.cor(PORCELANA[0], t.y == t.h - 1)
        t.tons(LATAO, 4 - (t.x % 3 == 2), t.y < 2)


def fio(t, lado, cubo):
    """Barbante sem falha: um fio claro, para aparecer no escuro, torcido com um pardo, para aparecer contra o céu, e um nó em cada ponta."""
    t.tons(FIO, 2 - (t.x > 0) - (t.y % 4 == 3) * (t.x == 0))
    t.cor(FIO[0], (t.y == 0) | (t.y == t.h - 1))


def viseira(t, lado, cubo):
    """A fresta do Cavaleiro Vazio com as duas luzes, e os furos de respirar embaixo."""
    aco(None)(t, lado, cubo)
    meio, fresta = abs(t.x - (t.w - 1) / 2), (t.y >= t.h * .34) & (t.y < t.h * .34 + 3)
    t.cor(NEGRO, fresta & (meio < t.w * .42))
    t.tons(ALMA, 3 + (t.y == int(t.h * .34) + 1), fresta & (meio > 1.4) & (meio < t.w * .32), luz=True)
    t.tons(LATAO, 3 + (t.y % 3 == 0), meio < 1)
    t.cor(NEGRO, (t.y >= t.h * .64) & (t.y < t.h * .64 + 2) & (meio > 1.4) & (meio < t.w * .36) & ((t.x + t.y) % 2 == 0))


def brasao(t, lado, cubo):
    """O peitoral do Cavaleiro Vazio: a quilha no meio e o losango de latão com a alma dentro."""
    aco(None)(t, lado, cubo)
    meio, alto = abs(t.x - (t.w - 1) / 2), abs(t.y - t.h * .4)
    t.cor(ACO[5], (meio < 1) & (t.y > 0) & (t.y < t.h - 4))
    t.tons(LATAO, 3 + (t.y < t.h * .4), meio + alto < 3.6)
    t.tons(ALMA, 2 + (meio + alto < 1.2), meio + alto < 2.1, luz=True)
    for x in (2, t.w - 4):
        t.rebite(x, 2, ACO)


def de_frente(pinta):
    """A lâmina virada de chapa para a frente: o pintor dela pensa que está de lado."""
    return lambda t, lado, cubo: pinta(t, {"north": "east", "south": "west", "east": "north", "west": "south"}.get(lado, lado), cubo)


def no_meio(pinta, x):
    """Um pintor das peças da Sentinela, que mede a distância até o meio do corpo: a armadura daqui está em `x`."""
    return lambda t, lado, cubo: pinta(t, lado, {**cubo, "origin": [cubo["origin"][0] - x, *cubo["origin"][1:]]})


couro, ouro = liso(COURO, 2, .5, 2), liso(LATAO, 3)


def _fio(x, y, z, topo=CRUZ, some=False):
    """Um fio a prumo. De longe quase todos ficam: são eles que fazem disto um boneco. `some`: este não fica."""
    return (detalhe if some else silhueta)(c(fio, [x - .4, y, z - .4], [.8, topo - y, .8], up=nada, down=nada))


def _onde(ossos, nome, mexe={}):
    """O lugar de um osso de {nome: osso} no espaço de verdade (pose.py), com o corpo na pose `mexe` = {osso: {canal: valor}}."""
    b, m = ossos[nome], mexe.get(nome, {})
    aqui = lugar(espelha(b["pivot"]), [x + y for x, y in zip(b.get("rotation", O), m.get("rotation", O))], m.get("position", O), m.get("scale", UM))
    return _onde(ossos, b["parent"], mexe) @ aqui if "parent" in b else aqui


def _poe(ossos, dx):
    """Os mesmos ossos, mais para o lado."""
    def anda(p): return [p[0] + dx, p[1], p[2]]
    return [{**b, "pivot": anda(b["pivot"]), "cubes": [{**k, "origin": anda(k["origin"]), **({"pivot": anda(k["pivot"])} if "pivot" in k else {})} for k in b["cubes"]]} for b in ossos]


def _pendura(k, peca, pivo, cubos, ombros=0):
    """Uma peça pendurada: o fio, o pêndulo, e a peça na ponta dele. `ombros`: são dois fios, um em cada ombro, a essa distância do meio."""
    x, z = {"gauntlet_left": (MAO[k], -5), "gauntlet_right": (-MAO[k], -5)}.get(peca, (0, 0))
    fios = [_fio(x + s * ombros, PONTA[k][PECAS.index(peca)], z, some=peca == DENTRO[k]) for s in ((1, -1) if ombros else (1,))]
    return [osso(f"string_{peca}_{k}", f"cross_{k}", (x, CRUZ, z), fios), osso(f"hang_{peca}_{k}", f"cross_{k}", (x, CRUZ, z)), osso(f"{peca}_{k}", f"hang_{peca}_{k}", pivo, cubos)]


def _cruzeta(k):
    """A cruzeta de avião: a espinha ao comprido, a barra dos ombros e a barra das mãos."""
    return [osso(f"cross_{k}", "body", (0, CRUZ, 0)),
            osso(f"wood_{k}", f"cross_{k}", (0, CRUZ, 0), [c(pau, [-.8, 64, -7.6], [1.6, 1.6, 11.6]), c(pau, [-9.2, 64.05, -.8], [18.4, 1.5, 1.6]), detalhe(c(pau, [-9.2, 64.05, -5.8], [18.4, 1.5, 1.6]))])]


def _cavaleiro(k="a"):
    """A armadura do Cavaleiro Vazio, com as medidas dele, em menos peças."""
    return [
        *_cruzeta(k),
        *_pendura(k, "helmet", (0, 33, 0), [
            c(aco(None), [-4.1, 28.75, -4.25], [8.2, 8.5, 8.5], north=viseira, down=oco), detalhe(c(latao, [-4.4, 35, -4.6], [8.8, 1, 9.2])),
            silhueta(c(pano, [-.9, 37.25, -2.75], [1.8, 4, 7.25])), c(pano, [-.8, 31, 4.25], [1.6, 9, 2.4])]),
        *_pendura(k, "chest", (0, 22, 0), ombros=8.3, cubos=[
            c(aco(None), [-5.5, 18, -3.25], [11, 8.5, 6.5], north=brasao, down=oco, up=oco), detalhe(c(alma, [-1.75, 26.5, -1.75], [3.5, 2.5, 3.5])), c(alma, [-2.75, 13.4, -1.5], [5.5, 4.8, 3]),
            *dois(aco(), [5.9, 21.75, -3.25], [4.75, 5, 6.5], down=oco, up=latao),
            detalhe(c(aco(None, False), [-4.25, 13.5, -2.75], [8.5, 2, 5.5])), *[detalhe(k2) for k2 in dois(aco("linha"), [.35, 9.25, -3.3], [3.8, 4.5, 1])],
            c(pano, [-5.25, 6.5, 3.3], [10.5, 19.5, .3], [7, 0, 0], [0, 26, 3.3])]),
        *[osso(f"leg_{n}_{k}", f"chest_{k}", (2.75 * s, 13, 0), [
            par(s, alma, [1.75, 8.75, -1], [2, 4.5, 2]), par(s, aco("linha"), [.85, 2.75, -2.1], [3.9, 6, 4.2], up=oco), detalhe(par(s, latao, [1.1, 7.75, -2.9], [3.4, 2.5, 1.5])), par(s, aco(None, False), [.6, 0, -4.25], [4.4, 3, 6.6])]) for n, s in LADOS],
        *_pendura(k, "gauntlet_left", (8.25, 17, -5), [
            silhueta(c(aco("linha"), [6.35, 11.75, -7], [3.8, 5.5, 4])), detalhe(c(latao, [6, 16.5, -7.4], [4.5, 1.5, 4.8], up=oco)), c(aco(None, False), [6.6, 9, -6.75], [3.4, 3, 3.5])]),
        *_pendura(k, "gauntlet_right", (-8.25, 17, -5), [
            silhueta(c(aco("linha"), [-10.15, 11.75, -7], [3.8, 5.5, 4])), detalhe(c(latao, [-10.5, 16.5, -7.4], [4.5, 1.5, 4.8], up=oco)), silhueta(c(aco(None, False), [-10, 9, -6.75], [3.4, 3, 3.5])),
            *[{**k2, "rotation": [108, 0, 0], "pivot": [-8.25, 10.5, -5]} for k2 in (
                c(couro, [-8.95, 6.5, -5.7], [1.4, 7, 1.4]), silhueta(c(latao, [-9.1, 13.25, -9], [1.7, 1.5, 8])), c(lamina, [-8.7, 14.5, -7.25], [.9, 21, 4.5]), detalhe(c(lamina, [-8.6, 35.25, -6.5], [.7, 3, 3])))]])]


def _sentinela(k="b"):
    """A armadura da Sentinela Real: o elmo de bico e o peitoral de quilha são os dela; o resto junta as lâminas em peças maiores."""
    p, f, s_, vis, pei = placa(), placa(True), placa(sombra=True), no_meio(viseira_real, XB), no_meio(peito_real, XB)
    gume = de_frente(lamina_real)
    return [
        *_cruzeta(k),
        *_pendura(k, "helmet", (0, 33, 0), [
            c(p, [-3.4, 30.5, -3.1], [6.8, 6.5, 7], down=oco_real),
            *[par(s, vis, [-.05, 31.1 - .03 * (s < 0), -5.3], [3.9, 5 + .06 * (s < 0), 2.4], [0, -24, 0], [0, 33, -5.3]) for _, s in LADOS],
            silhueta(c(pano_real, [-.85, 36.9, -1.8], [1.7, 4, 5.8], [-10, 0, 0])), c(pano_real, [-.65, 30.3, 4.5], [1.3, 8.6, 2.1], [-7, 0, 0])]),
        *_pendura(k, "chest", (0, 24, 0), ombros=7, cubos=[
            c(p, [-5, 20.6, -2.6], [10, 7.5, 5.8], down=oco_real), *[detalhe(par(s, pei, [-.1, 20.2 - .03 * (s < 0), -4.7], [5.5, 7.4 + .06 * (s < 0), 2.4], [0, -15, 0], [0, 24, -4.7])) for _, s in LADOS],
            c(s_, [-3.9, 17.3, -2.4], [7.8, 3.7, 4.9]),
            *[detalhe(k2) for k2 in dois(f, [4.3, 25.5, -3], [5, 2.4, 6], down=oco_real)], *dois(f, [5.6, 23.3, -3.3], [4.6, 2.4, 6.6], down=oco_real),
            detalhe(c(p, [-4.5, 15.1, -3], [9, 2.4, 6.1])), c(f, [-5.3, 12.4, -3.6], [10.6, 2.9, 7.3], down=oco_real), c(tabardo, [-1.6, 4.6, -4.1], [3.2, 8.6, .3]), *[detalhe(k2) for k2 in dois(f, [1.75, 9.3, -3.95], [3.35, 3.3, 1])],
            c(pano_real, [-4.7, 5.5, 3.5], [9.4, 22, .3], [8, 0, 0], [0, 27.4, 3.5])]),
        *[osso(f"leg_{n}_{k}", f"chest_{k}", (2.8 * s, 14, 0), [
            par(s, p, [.72, 9.6, -2], [3.92, 4.6, 4.1]), detalhe(par(s, placa(True, 1), [.85, 8.2, -3], [3.9, 3, 2])), par(s, s_, [.9, 1.9, -1.8], [3.8, 7.2, 4]),
            silhueta(par(s, f, [.95, 0, -4.4], [3.7, 2.1, 6.7]))]) for n, s in LADOS],
        *_pendura(k, "gauntlet_left", (7.45, 17, -5), [
            silhueta(c(placa(tom=1), [5.7, 15.6, -6.75], [3.5, 4.5, 3.5], up=oco_real)), c(f, [5.35, 14, -7.1], [4.2, 2, 4.2]), c(manopla, [5.9, 11.3, -6.65], [3.1, 3, 3.3])]),
        *_pendura(k, "gauntlet_right", (-7.45, 17, -5), [
            silhueta(c(placa(tom=1), [-9.2, 15.6, -8.2], [3.5, 3.9, 5])), c(f, [-9.55, 15.25, -9.8], [4.2, 4.6, 2]), c(manopla, [-9, 15.9, -12.6], [3.1, 3.3, 3]),
            c(couro, [-8, 12.6, -11.7], [1.1, 8.6, 1.1]), silhueta(c(ouro, [-11.15, 21.2, -11.85], [7.4, 1.1, 1.4])),
            c(gume, [-9.2, 22.3, -11.55], [3.5, 21, .8]), detalhe(c(gume, [-8.9, 43.3, -11.5], [2.9, 3, .7]))])]


def corpo(estado=None):
    cortina, barra, feltro = veludo(), veludo(True), cartola()
    ele = [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 87, 0)),
        osso("torso", "body", (0, 87, 0), [c(cortina, [-8.5, 87, -5], [17, 13.6, 10], north=boca, south=costas), c(gola, [-11.5, 96.2, -5.8], [23, 4.6, 11.6])]),
        osso("skirt", "torso", (0, 87, 0), [
            c(cortina, [-7, 73, -5.5], [14, 14.2, 11], north=boca, south=costas), *[c(barra, [x, y, z], [w, 73.3 - y, -2 * z]) for x, y, z, w in ((-6.5, 66.5, -4.6, 4.3), (-2.2, 62.5, -5, 4.4), (2.2, 68, -4.4, 4.2))]]),
        osso("head", "torso", (0, 100.8, 0), [
            c(capuz, [-5, 100.8, -5], [10, 12.8, 10]), c(feltro, [-8, 113.6, -8], [16, 1.3, 16]), c(cartola(True), [-5.5, 114.9, -5.5], [11, 8, 11]), c(feltro, [-5, 122.4, -5], [10, 9, 10], [0, 0, -12], [-5, 122.4, 0])], (6, 0, 0)),
        osso("mask", "head", (0, 107.7, -6), [c(mascara, [-6.6, 101.4, -6.4], [13.2, 12.6, 1.4])]),
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "torso", (9.5 * s, 99, 0), [par(s, manga, [7.85, 83, -1.65], [3.3, 17, 3.3])], (0, 0, -120 * s)),
            osso(f"forearm_{n}", f"arm_{n}", (9.5 * s, 83, 0), [par(s, boneco, [7.9, 46, -1.6], [3.2, 37.8, 3.2]), silhueta(par(s, luva, [7.2, 41, -2.3], [4.6, 5.2, 4.6]))], (0, 0, 133.7 * s)))],
        osso("top_cross", "root", (0, 143, 0), [c(pau, [-24.6, 142, -1], [49.2, 2, 2]), c(pau, [-1, 142.05, -9], [2, 1.9, 18])])]
    nomes = {b["name"]: b for b in ele}
    pontas = {n: espelha(_onde(nomes, alvo)(espelha(ponto))) for n, (alvo, ponto) in PRESO.items()}   # os fios dele descem a prumo até onde prendem, e a ponta de cima entra na madeira
    return [*ele, *[osso(f"own_string_{n}", "top_cross", (x, 143, z), [_fio(x, y, z, 143.4)]) for n, (x, y, z) in pontas.items()], *_poe(_cavaleiro(), XA), *_poe(_sentinela(), XB)]


MEIO = {"a": XA, "b": XB}
GOLPE, CORTAR, CAIR, ERGUER, MORTE = 1.8, 3.2, 3.6, 5.0, 4.2
OSSOS = {b["name"]: b for b in corpo()}


def _estica(mexe, n, ate=None):
    """{rotation, scale} do fio `n` dele para ir da cruzeta até onde prende, com o corpo na pose `mexe`. `ate`: cortado, a ponta fica neste ponto do espaço de verdade."""
    fio_, cruz = OSSOS[f"own_string_{n}"], _onde(OSSOS, "top_cross", mexe)
    d = np.linalg.solve(np.array(cruz.r), np.subtract(ate or _onde(OSSOS, PRESO[n][0], mexe)(espelha(PRESO[n][1])), cruz(espelha(fio_["pivot"]))))
    longo = float(np.linalg.norm(d))
    return {"rotation": (round(math.degrees(math.asin(d[2] / longo)), 2) + 0, 0, round(math.degrees(math.atan2(d[0], -d[1])), 2) + 0), "scale": (1, round(longo / (fio_["pivot"][1] - fio_["cubes"][0]["origin"][1]), 3), 1)}


def _mao(poses, n, t, chao=True):
    """Quanto a mão `n` dele saiu do lugar no instante `t` das `poses` de um gesto, para a cruzeta que ela segura ir junto. `chao`: para baixo a cruzeta não vai, que a armadura já tem as botas no chão."""
    ponto = espelha((9.5 * (1 if n == "left" else -1), 41, 0))
    mexe = {o: {canal: _na_hora(passos, t, False) for canal, passos in canais.items()} for o, canais in poses.items()}
    x, y, z = (round(float(v), 2) for v in espelha(np.subtract(_onde(OSSOS, f"forearm_{n}", mexe)(ponto), _onde(OSSOS, f"forearm_{n}")(ponto))))
    return x, max(y, 0) if chao else y, z


# o repouso do estado `um`: o braço esquerdo solto a prumo, com a cruzeta vazia pendendo da mão
UM_SO = {"forearm_left": {"rotation": (0, 0, -12)}, "wood_b": {"position": (8.7, -1.18, 0), "rotation": (14, 20, 58)}}   # a cruzeta fica onde `_mao` diz que a mão está
# o repouso do estado `nenhum`: caído para a frente num monte de pano, a cabeça tombada no ombro, os braços compridos largados no chão com as cruzetas vazias, e a cruzeta dele caída de través nas costas
CAIDO = {"body": {"position": (0, -78, 0)}, "torso": {"rotation": (38, 0, -8)}, "skirt": {"rotation": (-38, 0, 8), "scale": (1.25, .32, 1.25)}, "head": {"rotation": (12, 8, 52), "position": (0, 0, -1.2)},   # a cabeça vem um fio para a frente, para o canto da máscara tombada não entrar na gola
         "arm_left": {"rotation": (-42, 0, 126)}, "forearm_left": {"rotation": (-60, -18, -186)}, "arm_right": {"rotation": (-60, 0, -85)}, "forearm_right": {"rotation": (84, -41, 146)},
         "top_cross": {"position": (-21.7, -131.2, 16.2), "rotation": (0, 47, -40)}, "wood_a": {"position": (-26, 15.2, -8), "rotation": (0, 40, 0)}, "wood_b": {"position": (12, 15.2, -30), "rotation": (0, -30, 0)}}
# os fios dele, cortados, ficam curtos e largados: um pende da ponta alta da cruzeta por cima do ombro e os outros deitam no chão. Cada ponta, no espaço de verdade
CAIDO |= {f"own_string_{n}": _estica(CAIDO, n, ponta) for n, ponta in (("left", (15, 7, -11)), ("right", (22, .6, 22)), ("head", (27, .6, 6)))}
# o monte de cada armadura: quanto cada peça anda do lugar em que pendia até o chão, e como fica deitada
MONTE = {"a": {"helmet": ((-8, -28.6, -10), (6, 30, -84)), "chest": ((0, -15.6, 5), (-88, -10, 0)), "gauntlet_left": ((3, -14.4, 0), (80, 0, -20)), "gauntlet_right": ((-2, -8.4, 2), (-18, 12, 0))},
         "b": {"helmet": ((8, -28.2, -10), (6, -30, 84)), "chest": ((0, -16.6, 6), (-88, 10, 0)), "gauntlet_left": ((3, -14.7, 1), (80, 0, -15)), "gauntlet_right": ((-2, -10.3, 4), (90, -14, 0))}}


def _guarda(k, dobra=O):
    """{osso: quanto ele anda até o esconderijo dentro do peito}. Encolhido, cada fio e cada pêndulo ocupa uns 3 de altura abaixo do pivô: fica logo acima da cintura.
    `dobra`: o giro do peito no repouso. Os guardados são netos do `body` e não giram com o peito: é o esconderijo que vai para onde o peito foi."""
    s, gira = -1 if k == "a" else 1, lugar((0, 87, 0), dobra)
    saida = {"gauntlet_left": (MAO[k], -5), "gauntlet_right": (-MAO[k], -5)}
    def anda(i, p):
        x, y, z = espelha(gira(espelha((s * (1.6 + 1.3 * i), 92.5, .6 * (p == "gauntlet_right")))))
        return round(x - MEIO[k] - saida.get(p, O)[0], 2), round(y - CRUZ, 2), round(z - saida.get(p, O)[1], 2)
    return {f"{q}_{p}_{k}": anda(i, p) for i, p in enumerate(PECAS) for q in ("string", "hang")}


def _guardada(k, dobra=O):
    return {o: {"position": onde_, "scale": SOME} for o, onde_ in _guarda(k, dobra).items()}


def _acompanha(k, dobra, passos):
    """{osso: [(tempo, posição)]} que leva o esconderijo da armadura `k` junto com o peito, por cima de um repouso com o peito girado de `dobra`. `passos`: [(tempo, quanto o peito já endireitou, de 0 a 1)]."""
    return {o: [(t, tuple(round(u * (a - b), 2) for a, b in zip(em_pe, _guarda(k, dobra)[o]))) for t, u in passos] for o, em_pe in _guarda(k).items()}


def _viva(k, f):
    """A armadura `k` pendurada: a cruzeta inclina devagar e sobe uma manopla enquanto desce a outra, e cada peça balança e vira no seu tempo. `f` é o atraso dela.
    Quem inclina é só a madeira: `cross_*` fica quieto, para a cruzeta caída no chão (no `erguer`) não escorregar com o balanço de quem está pendurado."""
    sai = {f"wood_{k}": {"rotation": [0, 0, onda(4, 50, f)]}, **{f"leg_{n}_{k}": {"rotation": [onda(3, 62, f + 90 * s), 0, 0]} for n, s in LADOS}}
    for i, p in enumerate(PECAS):
        prumo = {"rotation": [onda(1.4, 70, f + 80 * i), 0, onda(1.2, 58, f + 60 * i)], **({"position": [0, onda(.58 * (1 if p == "gauntlet_right" else -1), 50, f), 0]} if "gauntlet" in p else {})}
        vira = [0, f"{ESPIA} + {onda(6, 31, f)}", 0] if p == "helmet" else [0, onda(2 if p == "chest" else 9, 24 + 5 * i, f + 70 * i), 0]
        sai |= {f"string_{p}_{k}": prumo, f"hang_{p}_{k}": prumo, f"{p}_{k}": {"rotation": vira}}
    return sai


def _marcha(k, f):
    """A armadura `k` marchando: a cruzeta sobe e inclina a cada passo, as pernas vão e vêm, e as manoplas balançam como braços."""
    sai = {f"cross_{k}": {"position": [0, f"math.abs({passo(1.1, f)})", 0], "rotation": [0, 0, passo(5, f)]}, **{f"leg_{n}_{k}": {"rotation": [passo(28 * s, f), 0, 0]} for n, s in LADOS}, f"helmet_{k}": {"rotation": [passo(4, f + 90, 80), 0, 0]}}
    for p in PECAS:
        prumo = [passo({"gauntlet_left": 12, "gauntlet_right": -5}.get(p, 0), f), 0, passo(-5, f)]
        sai |= {f"string_{p}_{k}": {"rotation": prumo}, f"hang_{p}_{k}": {"rotation": prumo}}
    return sai


def _com_onda(pose, osso_, canal, *ondas):
    """O canal de uma pose com um vai e vem somado nos eixos que pedirem: (quanto, volta, atraso) ou None."""
    return {osso_: {**pose[osso_], canal: [onda(*o, base=v) if o else v for v, o in zip(pose[osso_][canal], ondas)]}}


def _na_hora(passos, t, reta):
    """O valor de [(tempo, valor)] no instante `t`, pela conta do jogo: em linha reta, ou pela curva macia das `chaves`."""
    i = max((k for k, (hora, _) in enumerate(passos) if hora <= t), default=0)
    if i >= len(passos) - 1:
        return passos[-1][1]
    k = (t - passos[i][0]) / (passos[i + 1][0] - passos[i][0])
    antes, de, ate, depois = (passos[min(max(j, 0), len(passos) - 1)][1] for j in (i - 1, i, i + 1, i + 2))
    if reta:
        return tuple(a + (b - a) * k for a, b in zip(de, ate))
    return tuple(.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3) for a, b, c, d in zip(antes, de, ate, depois))


def _enxuga(passos, folga):
    """Tira de [(tempo, valor)] as chaves que a linha reta entre as vizinhas já dá, com erro menor que `folga`."""
    sai, i = [passos[0]], 0
    for j in range(2, len(passos)):
        (t0, a), (t2, b) = passos[i], passos[j]
        if any(abs(x + (y - x) * (t - t0) / (t2 - t0) - z) > folga for t, v in passos[i + 1:j] for x, y, z in zip(a, b, v)):
            sai, i = [*sai, passos[j - 1]], j - 1
    return [*sai, passos[-1]]


def _por_cima(repouso, dura, poses, retos=(), segura=False, presos=()):
    """Um gesto escrito em poses inteiras, {osso: {canal: [(tempo, valor)]}}, para tocar por cima de um repouso que já tem pose: desconta ela de cada chave.
    Quem não tem chave no fim termina na pose do repouso, ou fica na última se `segura`. O tamanho e os ossos de `retos` vão em linha reta.
    `presos`: os trechos (de, até) em que os três fios dele estão esticados. Neles as chaves dos fios saem da conta, de 0,05 em 0,05 s, com o corpo na pose de cada instante; fora deles valem as escritas."""
    def base(o, canal): return repouso.get(o, {}).get(canal, UM if canal == "scale" else O)
    def reto(o, canal): return canal == "scale" or o in retos or o.startswith("own_string")
    def inteiro(o, canal, passos): return [*passos, (dura, passos[-1][1] if segura else base(o, canal))] if passos[-1][0] < dura else passos
    poses = {o: {canal: inteiro(o, canal, passos) for canal, passos in canais.items()} for o, canais in poses.items()}
    for n in PRESO if presos else ():
        horas = [round(float(t), 2) for de, ate in presos for t in np.arange(de, ate + .001, .05)]
        medidas = [_estica({o: {**repouso.get(o, {}), **{canal: _na_hora(passos, t, reto(o, canal)) for canal, passos in poses.get(o, {}).items()}} for o in {*repouso, *poses} if not o.startswith("own_string")}, n) for t in horas]
        for canal, folga in (("rotation", .4), ("scale", .008)):
            escritas = [(t, v) for t, v in poses.get(f"own_string_{n}", {}).get(canal, []) if not any(de <= t <= ate for de, ate in presos)]
            juntas = sorted([*escritas, *[(t, m[canal]) for t, m in zip(horas, medidas)]])
            poses.setdefault(f"own_string_{n}", {})[canal] = inteiro(f"own_string_{n}", canal, _enxuga(juntas, folga))
    sai = {}
    for o, canais in poses.items():
        for canal, passos in canais.items():
            sai.setdefault(o, {})[canal] = (retas if reto(o, canal) else chaves)(*[(t, tuple(a / b if canal == "scale" else a - b for a, b in zip(v, base(o, canal)))) for t, v in passos])
    return sai


def _no_chao(k, deitado):
    """As chaves de posição que deixam a cruzeta `k` parada no chão, onde caiu, enquanto o `body` (de quem ela é neta) sobe ou tomba. `deitado`: [(tempo, a pose do body)]."""
    pivo = OSSOS[f"wood_{k}"]["pivot"]
    caida = _onde(OSSOS, "body", CAIDO)(espelha([a + b for a, b in zip(pivo, CAIDO[f"wood_{k}"]["position"])]))
    def volta(pose):
        b = _onde(OSSOS, "body", {"body": pose})
        return tuple(round(float(v) - a, 2) for v, a in zip(espelha(np.linalg.solve(np.array(b.r), np.subtract(caida, b.t))), pivo))
    return [(t, volta(pose)) for t, pose in deitado]


def _cai(k, corta, some, fim, dobra=O, peito=((0, 0),)):
    """Cortam os fios da armadura `k` em `corta`: eles chicoteiam para cima e somem, as peças caem, quicam e ficam no monte, esfarelam em `some`, e o que sobra vai para o esconderijo.
    Toca por cima de um repouso que já guarda a armadura (com o peito girado de `dobra`): por isso começa no avesso dele, com ela pendurada. `peito`: os passos do `_acompanha` depois de guardada."""
    sai, s = {}, -1 if k == "a" else 1
    for i, (p, (monte, deita)) in enumerate(MONTE[k].items()):
        volta, t = tuple(-v for v in _guarda(k, dobra)[f"hang_{p}_{k}"]), corta + .05 * i
        segue = [*_acompanha(k, dobra, peito)[f"hang_{p}_{k}"], (fim, O)]
        chao = t + .42
        sai[f"string_{p}_{k}"] = {"position": retas((0, volta), (t + .3, volta), (t + .31, segue[0][1]), *segue[1:]), "scale": retas((0, CHEIO), (t, CHEIO), (t + .24, (20, 2, 20)), (t + .3, UM), (fim, UM)),
                                  "rotation": retas((0, O), (t, O), (t + .12, (30 - 60 * (i % 2), 0, 50 * s)), (t + .24, (-20 + 40 * (i % 2), 0, -30 * s)), (t + .3, O), (fim, O))}
        sai[f"hang_{p}_{k}"] = {"position": retas((0, volta), (some + .45, volta), (some + .46, segue[0][1]), *segue[1:]), "scale": retas((0, CHEIO), (some + .45, CHEIO), (some + .46, UM), (fim, UM))}
        queda = (.35, .65, .85)                              # a peça deita mais depressa do que cai, para a ponta de baixo não entrar no chão
        olha = (0, ESPIA, 0) if p == "helmet" else O         # até o fio cortar, o elmo continua virado para onde estava: o repouso de antes virava ele, e o de agora não
        sai[f"{p}_{k}"] = {
            "position": retas((0, O), (t, O), *[(t + .42 * u, tuple(v * u * u for v in monte)) for u in queda], (chao, monte), (chao + .1, (monte[0] * 1.06, monte[1] + 3, monte[2] * 1.06)), (chao + .2, monte), (some, monte), (some + .4, (monte[0], monte[1] - 1.5, monte[2])), (some + .5, monte), (some + .6, O), (fim, O)),
            "rotation": retas((0, olha), (t, olha), *[(t + .42 * u, tuple(v * (u - .03) for v in deita)) for u in queda], (chao, deita), (some + .5, deita), (some + .6, O), (fim, O)), "scale": retas((0, UM), (some, UM), (some + .4, SOME), (some + .5, SOME), (some + .6, UM), (fim, UM))}
    for n, lado in LADOS:                                    # as pernas balançam soltas na queda e abrem no chão
        aberta = (6 * lado, 0, -9 * lado)
        sai[f"leg_{n}_{k}"] = {"rotation": retas((0, O), (corta, O), (corta + .3, (-24 - 8 * lado, 0, 0)), (corta + .5, (-10 + 6 * lado, 0, -12 * lado)), (corta + .7, aberta), (some + .5, aberta), (some + .6, O), (fim, O))}
    return sai


def _ergue(k, joga, puxa, fim, dobra, endireita):
    """Toca por cima do `parado`, com a armadura `k` guardada. Em `joga` os fios novos descem das cruzetas até as peças, que aparecem no chão; de `puxa` em diante elas sobem uma por uma, cada uma na ponta do seu fio.
    O esconderijo começa onde o peito caído (`dobra`) está e vai com ele enquanto endireita, entre os dois instantes de `endireita`."""
    sai = {}
    for i, (p, (monte, deita)) in enumerate(MONTE[k].items()):
        guarda, t, fio_ = _guarda(k)[f"hang_{p}_{k}"], puxa + .3 * i, CRUZ - PONTA[k][i]
        some = [(0, _guarda(k, dobra)[f"hang_{p}_{k}"]), (endireita[0], _guarda(k, dobra)[f"hang_{p}_{k}"]), (endireita[1], guarda)]
        estica = (1, math.hypot(fio_ - monte[1], monte[0], monte[2]) / fio_, 1)
        pende = (math.degrees(math.atan2(monte[2], fio_ - monte[1])), 0, -math.degrees(math.atan2(monte[0], fio_ - monte[1])))
        sai[f"string_{p}_{k}"] = {"position": retas(*some, (joga, guarda), (joga + .01, O), (fim, O)), "scale": retas((0, SOME), (joga + .01, SOME), (joga + .3, estica), (t, estica), (t + .45, UM), (fim, UM)),
                                  "rotation": retas((0, pende), (t, pende), (t + .45, O), (fim, O))}
        sai[f"hang_{p}_{k}"] = {"position": retas(*some, (t - .31, guarda), (t - .3, O), (fim, O)), "scale": retas((0, SOME), (t - .31, SOME), (t - .3, UM), (fim, UM))}
        sai[f"{p}_{k}"] = {"position": retas((0, monte), (t, monte), (t + .2, tuple(v * .3 for v in monte)), (t + .45, (0, 1.2, 0)), (t + .58, (0, -.6, 0)), (t + .7, O), (fim, O)),
                           "rotation": retas((0, deita), (t, deita), (t + .2, tuple(v * .62 for v in deita)), (t + .45, O), (fim, O)),
                           "scale": retas((0, SOME), (t - .3, SOME), (t - .05, UM), (fim, UM))}
    t = puxa + .3
    for n, lado in LADOS:
        aberta = (6 * lado, 0, -9 * lado)
        sai[f"leg_{n}_{k}"] = {"rotation": retas((0, aberta), (t, aberta), (t + .45, (20 * lado, 0, 0)), (t + .7, (-12 * lado, 0, 0)), (t + .95, O), (fim, O))}
    return sai


@lru_cache(maxsize=None)                                     # a prévia e os testes pedem os movimentos a cada pose, e as contas dos fios dele demoram: faz uma vez só
def movimentos():
    ele = {                                                  # balança pendurado na cruzeta dele, a saia atrasada como um sino, e as mãos trabalham. O `body` fica quieto: o que caiu no chão é filho dele
        "top_cross": {"position": [0, onda(.4, 60), 0], "rotation": [0, 0, onda(1.2, 35)]}, **{f"own_string_{n}": {"rotation": [0, 0, onda(-1.2, 35)]} for n in ("left", "right")},
        # o fio da cartola vai atrás dela quando a cabeça olha para o jogador: as contas são os polinômios que mais chegam perto do que `_estica` mede, com o termo cruzado de olhar para o lado e para baixo ao mesmo tempo
        "own_string_head": {"rotation": [f"{MIRA} * (-1.13 + {MIRA} * 0.0025 + {VIRA} * {VIRA} * 0.000084) + {VIRA} * {VIRA} * 0.0009", 0, f"{VIRA} * (0.13 + {MIRA} * 0.0132) + {onda(-1.2, 35)} + {onda(-6.3, 40)}"],
                            "scale": [1, f"1 + {MIRA} * 0.0024 + {MIRA} * {MIRA} * 0.00033 + {VIRA} * {VIRA} * 0.000004", 1]},
        "torso": {"position": [0, onda(.4, 60), 0], "rotation": [onda(1, 45, 30), 0, onda(1.2, 35, -20)]}, "skirt": {"rotation": [onda(1.6, 45, -30), 0, onda(2, 35, -70)]}, "head": {"rotation": [*OLHA[:2], onda(3, 40)]},
        **{f"forearm_{n}": {"rotation": [onda(1.2, 50, 90 * s), 0, onda(.8, 70, 40 * s)]} for n, s in LADOS}}
    voa = {                                                  # inclinado para a frente, com a saia ficando para trás; os antebraços avançam para as mãos continuarem em cima das cruzetas, e a cruzeta dele vai junto
        "torso": {"rotation": (10, 0, 0)}, "skirt": {"rotation": (14, 0, 0)}, "head": {"rotation": (-6, 0, 0)}, "top_cross": {"position": (0, -.8, -5)}, **{f"forearm_{n}": {"rotation": (-7, 0, 0)} for n, _ in LADOS}}
    pulo = f"math.abs({passo(1.1)})"                         # ele sobe a cada passo o mesmo que as cruzetas das armaduras, para as mãos não largarem delas
    voa |= {f"own_string_{n}": _estica(voa, n) for n in PRESO} | {"torso": {"position": [0, pulo, 0], "rotation": [10, 0, passo(2)]}, "top_cross": {"position": [0, f"{pulo} - 0.8", -5]}}
    solto = _com_onda(UM_SO, "forearm_left", "rotation", (2, 50), None, (3, 45)) | _com_onda(UM_SO, "wood_b", "rotation", None, None, (5, 45, -50))
    mole = _com_onda(CAIDO, "forearm_left", "rotation", None, (2, 70), None)   # caído só o antebraço treme: a `morte` fica neste repouso, e um morto não pode ficar balançando a cabeça

    ca, u, dobra = CAIDO, UM_SO, CAIDO["torso"]["rotation"]
    # do chão até sentado (o peito em pé, os cotovelos no alto, puxados pelos fios, e as mãos ainda arrastando longe) ele passa por três poses, medidas para os antebraços compridos não atravessarem o chão
    passagem = {"torso": ((30, 0, -6), (22, 0, -4), (14, 0, -2), (6, 0, 0)), "skirt": ((-30, 0, 6), (-22, 0, 4), (-14, 0, 2), (-6, 0, 0)),
                "arm_left": ((-9, 0, 105), (21, 0, 85), (36, 0, 33), O), "forearm_left": ((-60, -32, -180), (-69, -27, -163), (-64, 0, -99), (0, 0, -64)),
                "arm_right": ((-59, 0, -56), (-51, 0, -27), (-31, 0, -8), O), "forearm_right": ((85, -11, 122), (62, 10, 93), (29, 6, 71), (0, 0, 64))}
    def levanta(de, ate): return {o: {"rotation": [(0, ca[o]["rotation"]), (de, ca[o]["rotation"]), *[(round(de + (ate - de) * i / 4, 2), v) for i, v in enumerate(poses, 1)]]} for o, poses in passagem.items()}
    def solta(quando, pousa): return {f"own_string_{n}": {"rotation": [(quando + .12, (0, 0, 30 * s)), (quando + .25, (0, 0, -12 * s)), (pousa, ca[f"own_string_{n}"]["rotation"])],
                                                          "scale": [(quando + .12, (1, .6, 1)), (quando + .25, (1, .4, 1)), (pousa, ca[f"own_string_{n}"]["scale"])]} for n, s in (*LADOS, ("head", .5))}
    cair = _por_cima(CAIDO, CAIR, {                           # o último fio estala, ele olha para cima, os fios dele arrebentam e ele despenca para a frente, num monte; a cruzeta dele cai por último, de través nas costas
        "body": {"position": [(0, O), (2.05, O), (2.2, (0, -7, 0)), (2.35, (0, -28, 0)), (2.5, (0, -64, 0)), (2.56, (0, -79, 0)), (2.66, (0, -75, 0)), (2.78, ca["body"]["position"])]},
        "top_cross": {"position": [(0, O), (1.9, O), (2, (0, 3, 0)), (2.05, (0, 2, 0)), (2.2, (0, -6, 0)), (2.35, (0, -27, 0)), (2.5, (0, -63, 1)), (2.62, (-4, -84, 5)), (2.85, (-14, -116, 12)), (3, ca["top_cross"]["position"]), (3.1, (-21.7, -128.6, 16.2)), (3.2, ca["top_cross"]["position"])],
                      "rotation": [(0, O), (1.9, (0, 0, -5)), (2.05, (0, 0, 7)), (2.5, (0, 8, -18)), (2.85, (0, 34, -30)), (3, ca["top_cross"]["rotation"])]},
        "torso": {"rotation": [(0, O), (.6, (5, 10, 4)), (1.5, (3, 8, 3)), (2, (-10, 0, 0)), (2.3, (-14, 0, 4)), *[(2.56 + .1 * i, pose) for i, pose in enumerate(passagem["torso"][::-1])], (2.96, ca["torso"]["rotation"])]},
        "skirt": {"rotation": [(0, O), (2.05, O), (2.35, (14, 0, 0)), *[(2.56 + .1 * i, pose) for i, pose in enumerate(passagem["skirt"][::-1])], (2.96, ca["skirt"]["rotation"])], "scale": [(0, UM), (2.4, UM), (2.56, (1.3, .27, 1.3)), (2.75, ca["skirt"]["scale"])]},
        "head": {"rotation": [(0, O), (.55, (14, 32, 0)), (1.4, (16, 30, 0)), (1.9, (-30, 0, 0)), (2.3, (-36, 0, 8)), (2.56, (30, 6, 10)), (2.8, (-4, 8, 30)), (3.05, (16, 8, 60)), (3.25, ca["head"]["rotation"])], "position": [(0, O), (2.56, O), (2.96, ca["head"]["position"])]},
        **{o: {"rotation": [(0, u.get(o, {}).get("rotation", O)), (2.05, u.get(o, {}).get("rotation", O)), (2.3, (0, 0, v)), *[(2.56 + .1 * i, pose) for i, pose in enumerate(passagem[o][::-1])], (2.96, ca[o]["rotation"])]}
           for o, v in (("arm_left", -26), ("arm_right", 26), ("forearm_left", -36), ("forearm_right", 36))},
        "wood_a": {"position": [(0, O), (2.05, O), (2.56, ca["wood_a"]["position"])], "rotation": [(0, O), (2.05, O), (2.3, (40, 10, 60)), (2.56, ca["wood_a"]["rotation"])]},
        "wood_b": {"position": [(0, u["wood_b"]["position"]), (2.05, u["wood_b"]["position"]), (2.56, ca["wood_b"]["position"])], "rotation": [(0, u["wood_b"]["rotation"]), (2.05, u["wood_b"]["rotation"]), (2.3, (-30, 0, -40)), (2.56, ca["wood_b"]["rotation"])]},
        **solta(2.05, 3)}, retos=("body", "top_cross", "wood_a", "wood_b"), presos=[(0, 2.05)])
    cair["head"]["rotation"]["0.00"]["post"] = [f"{v} + {olha}" for v, olha in zip(cair["head"]["rotation"]["0.00"]["post"], OLHA)]   # começa olhando para onde olhava: o repouso `caido` não segue o jogador
    em_pe = [(0, 1), (2.56, 1), (2.96, 0), (CAIR, 0)]        # o esconderijo das armaduras fica no lugar do peito em pé até ele dobrar no chão
    cair |= _cai("a", .2, 1.5, CAIR, dobra, em_pe) | {o: {"position": retas(*passos)} for o, passos in _acompanha("b", dobra, em_pe).items()}
    tempos, tomba = (.3, .48, .66, .8, 1.2), (26, 34, 6, 3, 0)
    def ritmo(*vs): return [(0, O), *zip(tempos, vs), (GOLPE, O)]
    puxa = {                                                 # ele dá um tranco para cima, o cotovelo para trás e a mão para a frente, e despenca com o braço esticado. A cruzeta dele sobe e desce com ele
        "torso": {"position": ritmo((0, 2.5, 0), (0, 5, 0), (0, -2, 0), (0, -1.5, 0), O), "rotation": ritmo((-4, 6, 3), (-8, 10, 5), (10, -8, -6), (8, -6, -4), (2, 0, 0))},
        "skirt": {"rotation": ritmo((4, 0, -3), (9, 0, -5), (-12, 0, 6), (-7, 0, 4), (-2, 0, 0))}, "head": {"rotation": ritmo((-2, 12, 0), (-6, 16, 0), (14, 18, 0), (10, 14, 0), (2, 4, 0))},
        "top_cross": {"position": ritmo((0, 2.5, 0), (0, 5, 0), (0, -2, 0), (0, -1.5, 0), O), "rotation": ritmo((0, 6, 0), (0, 10, 0), (0, -8, 0), (0, -6, 0), O)},
        "arm_right": {"rotation": ritmo((16, 0, 16), (30, 0, 30), (-28, 0, -6), (-22, 0, -4), (-4, 0, 0))}, "forearm_right": {"rotation": ritmo((0, 0, -10), (0, 0, -20), (-16, 0, 14), (-12, 0, 9), (-2, 0, 0))}}
    golpe = _por_cima({}, GOLPE, puxa | {                    # a cruzeta A vai com a mão dele e tomba: a armadura levanta a espada e desce o golpe, um passo adiante, e o resto dela chega atrasado, como tudo que pende
        "cross_a": {"position": ritmo(*[_mao(puxa, "right", t) for t in tempos]), "rotation": ritmo(*[(0, 0, v) for v in tomba])}, "cross_b": {"position": ritmo(*[_mao(puxa, "left", t) for t in tempos])},
        "chest_a": {"rotation": ritmo((-4, 0, 0), (-8, 0, 0), (16, 0, 0), (10, 0, 0), (2, 0, 0))}, "helmet_a": {"rotation": ritmo((-8, 0, 0), (-14, 0, 0), (18, 0, 0), (10, 0, 0), (2, 0, 0))},
        "gauntlet_right_a": {"rotation": [(0, O), (.3, (-80, 0, 0)), (.48, (-118, 0, 0)), (.58, (-70, 0, 0)), (.66, (-12, 0, 0)), (.8, (10, 0, 0)), (1.2, (-5, 0, 0)), (GOLPE, O)]}, "gauntlet_left_a": {"rotation": ritmo((10, 0, 0), (16, 0, 0), (-24, 0, 0), (-14, 0, 0), (-3, 0, 0))},
        "leg_left_a": {"rotation": ritmo((4, 0, 0), (10, 0, 0), (-34, 0, 0), (-26, 0, 0), (-6, 0, 0))}, "leg_right_a": {"rotation": ritmo((-2, 0, 0), (-6, 0, 0), (20, 0, 0), (14, 0, 0), (3, 0, 0))},
        **{f"{q}_{p}_a": {"rotation": ritmo(*[(x * (1 + .2 * i), 0, -v) for x, v in zip((0, -3, 10, -8, 3), tomba)])} for i, p in enumerate(PECAS) for q in ("string", "hang")}},
        retos=("gauntlet_right_a",), presos=[(0, GOLPE)])

    treme = [(.72 + .12 * i, i % 2) for i in range(10)]
    raiva = {                                                # os fios da armadura B estalam: ele ergue a cruzeta vazia na altura da máscara, com o braço estendido, e sacode ela sem acreditar; depois olha o monte no chão e larga o braço
        "arm_left": {"rotation": [(0, O), (.3, O), (.6, (55, 0, -52)), (1.8, (55, 0, -52)), (2.3, O)]},
        "forearm_left": {"rotation": [(0, O), (.3, O), (.6, (-34, 0, 12)), *[(t, ((-25, 0, 3), (-34, 0, 12))[i]) for t, i in treme], (2.3, (0, 0, -18)), (2.7, (0, 0, -8)), (3, u["forearm_left"]["rotation"]), (CORTAR, u["forearm_left"]["rotation"])]},
        "head": {"rotation": [(0, O), (.3, O), (.5, (-8, -20, 0)), (.7, (-2, -34, -8)), *[(t, ((-5, -31, -5), (-2, -35, -9))[i]) for t, i in treme], (2.1, (26, -30, 0)), (2.7, (24, -26, 0)), (3, (6, -6, 0))]},
        "skirt": {"rotation": [(0, O), (.3, O), (.5, (0, 0, 8)), (.8, (0, 0, -5)), (1.2, (0, 0, 2)), (1.6, O)]}}
    horas = (0, .3, .4, .5, .6, *[t for t, _ in treme], 2.3, 2.7, 3, CORTAR)
    cortar = _por_cima(UM_SO, CORTAR, raiva | {"wood_b": {    # a cruzeta vazia vai pendurada na mão, e balança para um lado e para o outro
        "position": [(t, _mao(raiva, "left", t, False)) for t in horas],
        "rotation": [(0, O), (.3, O), (.6, (-20, 20, 30)), *[(t, ((-20, 20, 84), (-20, 20, 30))[i]) for t, i in treme], (2.3, (10, 14, 40))]}},
        presos=[(0, CORTAR)]) | _cai("b", .3, 2.1, CORTAR)

    sobe = [(t, {"position": (0, y, 0)}) for t, y in ((0, -78), (1, -78), (1.15, -70), (1.3, -45), (1.45, -15), (1.58, 3), (1.7, -1), (1.8, 0))]
    estica = [(0, ca["top_cross"]["position"]), (.2, ca["top_cross"]["position"]), (.6, (0, -98, -3)), (1, (0, -79, 0))]
    bracos = {"torso": {"rotation": [*levanta(.55, 1)["torso"]["rotation"], (1.3, (-5, 0, 0)), (1.6, (3, 0, 0)), (1.9, O)]}, **{f"arm_{n}": levanta(.55, 1)[f"arm_{n}"] for n, _ in LADOS},
              **{f"forearm_{n}": {"rotation": [*levanta(.55, 1)[f"forearm_{n}"]["rotation"], (1.15, (0, 0, -44 * s)), (1.24, (0, 0, -12 * s)), (1.75, (0, 0, -12 * s)), (1.9, (-10, 0, -6 * s)), (2.05, O)]} for n, s in LADOS}}
    def na_mao(k, n):
        """As chaves de posição da cruzeta `k` no `erguer`: caído, a mão `n` não largou dela. Vai arrastada no chão com a mão, que se ajeita em cima dela, e sobe embaixo da palma."""
        caida, chao = ca[f"wood_{k}"]["position"], ca[f"wood_{k}"]["position"][1] + ca["body"]["position"][1]
        fora = [a - b for a, b in zip(caida, _mao(bracos, n, 0, False))]
        def em(t):
            x, y, z = (a + b * min(max((1.15 - t) / .6, 0), 1) for a, b in zip(_mao(bracos, n, t, False), fora))
            return round(x, 2) + 0, round(max(y, chao - _na_hora([(h, b["position"]) for h, b in sobe], t, True)[1]), 2) + 0, round(z, 2) + 0
        return _enxuga([(t, em(t)) for t in (round(.05 * i, 2) for i in range(42))], .3)
    erguer = _por_cima({}, ERGUER, bracos | {                 # a cruzeta dele sobe das costas, os fios esticam até os cotovelos e a cartola, levantam os braços e o peito, e só então tiram ele do chão, com uma cruzeta em cada mão; os fios novos descem e as peças sobem uma por uma
        "body": {"position": [(t, b["position"]) for t, b in sobe]}, "top_cross": {"position": [*estica, *[(t, b["position"]) for t, b in sobe[2:]]], "rotation": [(0, ca["top_cross"]["rotation"]), (.2, ca["top_cross"]["rotation"]), (.6, (0, 8, -6)), (1, O)]},
        **{f"own_string_{n}": {canal: [(0, v), (.3, v)] for canal, v in ca[f"own_string_{n}"].items()} for n in PRESO},
        "skirt": {"rotation": [*levanta(.55, 1)["skirt"]["rotation"], (1.3, (8, 0, 0)), (1.6, (-4, 0, 0)), (1.9, O)], "scale": [(0, ca["skirt"]["scale"]), (1.05, ca["skirt"]["scale"]), (1.25, (1.1, .8, 1.1)), (1.45, (.95, 1.12, .95)), (1.65, UM)]},
        "head": {"rotation": [(0, ca["head"]["rotation"]), (.55, ca["head"]["rotation"]), (.8, (22, 4, 16)), (1, (28, 0, 0)), (1.3, (36, 0, -6)), (1.7, (30, 0, 0)), (1.85, (-12, 0, 0)), (2.05, O), (2.2, (10, 0, 0)), (2.5, O)], "position": [(0, ca["head"]["position"]), (.55, ca["head"]["position"]), (1, O)]},
        **{f"wood_{k}": {"position": na_mao(k, n), "rotation": [(0, ca[f"wood_{k}"]["rotation"]), (.55, ca[f"wood_{k}"]["rotation"]), (1.15, O), (2.05, O), (2.2, (-14, 0, 0)), (2.35, (6, 0, 0)), (2.5, O)]} for k, n in (("a", "right"), ("b", "left"))}},
        retos=("body", "top_cross", "wood_a", "wood_b"), presos=[(.6, ERGUER)]) | _ergue("a", 2.2, 2.7, ERGUER, dobra, (.55, 1)) | _ergue("b", 2.2, 2.85, ERGUER, dobra, (.55, 1))
    tomba = [(0, ca["body"]), (.95, ca["body"]), (1.1, {"position": (0, -70, 0)}), (1.25, {"position": (0, -68, 0)}), (1.45, {"position": (0, -70, -2), "rotation": (-14, 0, 0)}), (1.65, {"position": (0, -74, -6), "rotation": (-48, 0, 0)}),
             *[(t, {"position": (0, y, -10), "rotation": (-90, 0, 0)}) for t, y in ((1.82, -81.4), (1.9, -79.4), (1.98, -81.4))]]
    morte = _por_cima(CAIDO, MORTE, {                         # a cruzeta dele sobe mais uma vez, estica os fios e começa a levantar ele, mas os fios arrebentam: ele tomba de costas, a máscara salta e mostra o capuz vazio, e a cruzeta cai atravessada no peito
        "body": {"position": [(t, b["position"]) for t, b in tomba], "rotation": [(t, b.get("rotation", O)) for t, b in tomba]},
        "top_cross": {"position": [(0, ca["top_cross"]["position"]), (.2, ca["top_cross"]["position"]), (.6, (0, -98, -3)), (.95, (0, -79, 0)), (1.1, (0, -70, 0)), (1.25, (0, -68, 0)), (1.4, (0, -58, 0)), (1.6, (0, -80, -1)), (1.8, (0, -112, -2)), (1.95, (0, -130.5, -3)), (2.1, (0, -126, -3)), (2.25, (0, -130.5, -3))],
                      "rotation": [(0, ca["top_cross"]["rotation"]), (.2, ca["top_cross"]["rotation"]), (.6, (0, 8, -6)), (.95, (0, 6, 3)), (1.25, (0, 6, -2)), (1.4, (0, 10, -10)), (1.95, (0, 18, 8)), (2.1, (0, 22, 5)), (2.25, (0, 20, 10))]},
        **{f"own_string_{n}": {"rotation": [(0, ca[f"own_string_{n}"]["rotation"]), (.3, ca[f"own_string_{n}"]["rotation"]), (1.31, (0, 0, 40 * s)), (1.37, (0, 0, -30 * s)), (1.43, O)],
                               "scale": [(0, ca[f"own_string_{n}"]["scale"]), (.3, ca[f"own_string_{n}"]["scale"]), (1.31, (1, .5, 1)), (1.43, (1, .01, 1))]} for n, s in (*LADOS, ("head", .5))},
        "torso": {"rotation": [*levanta(.55, .95)["torso"]["rotation"], (1.25, (4, 0, -2)), (1.5, (-12, 0, 0)), (1.82, (2, 0, -4)), (2.05, (3, 0, -6))]},
        "skirt": {"rotation": [*levanta(.55, .95)["skirt"]["rotation"], (1.25, (-4, 0, 2)), (1.5, (-10, 0, 0)), (1.82, (-4, 0, 3)), (2, (0, 0, 4))], "position": [(0, O), (1.25, O), (1.82, (0, 0, 3.4))],
                  "scale": [(0, ca["skirt"]["scale"]), (.95, ca["skirt"]["scale"]), (1.25, (1.1, .7, 1.1)), (1.65, (1.08, .72, .75)), (1.75, (1.1, .8, .5)), (1.82, (1.15, 1, .3))]},
        "head": {"rotation": [(0, ca["head"]["rotation"]), (.55, ca["head"]["rotation"]), (.8, (22, 4, 16)), (1.05, (14, 0, 4)), (1.25, (-14, 0, 0)), (1.5, (20, 0, 0)), (1.82, (30, 0, 0)), (1.92, (14, 0, 10)), (2.05, (10, 0, 30)), (2.2, (8, 0, 35))]},
        "mask": {"position": [(0, O), (1.82, O), (1.95, (5, 4, -4)), (2.12, (14, -5.5, 10)), (2.2, (14.5, -5, 8.8)), (2.3, (14, -5.5, 10))], "rotation": [(0, O), (1.82, O), (1.95, (-50, 0, 20)), (2.12, (-18, 0, -32))]},
        "arm_left": {"rotation": [*levanta(.55, .95)["arm_left"]["rotation"], (1.25, O), (1.38, (0, 0, -40)), (1.5, (0, 0, -60)), (1.68, (0, 0, -50)), (1.82, (0, 0, 26)), (1.95, (0, 0, 20))]},
        "arm_right": {"rotation": [*levanta(.55, .95)["arm_right"]["rotation"], (1.25, O), (1.38, (0, 0, 40)), (1.5, (0, 0, 60)), (1.68, (0, 0, 50)), (1.82, (0, 0, -76)), (1.95, (0, 0, -70))]},
        "forearm_left": {"rotation": [*levanta(.55, .95)["forearm_left"]["rotation"], (1.1, (0, 0, -46)), (1.25, (0, 0, -42)), (1.38, (-10, 0, -20)), (1.5, (0, 0, -60)), (1.68, (0, 0, -70)), (1.82, (0, 0, -48)), (1.95, (2, 0, -42)), (2.7, (2, 0, -42)), (2.95, (-12, 0, -34)), (3.2, (-10, 0, -36)), (3.32, (2, 0, -42))]},
        "forearm_right": {"rotation": [*levanta(.55, .95)["forearm_right"]["rotation"], (1.1, (0, 0, 52)), (1.25, (0, 0, 46)), (1.38, (-14, 0, 20)), (1.5, (0, 0, 60)), (1.68, (0, 0, 70)), (1.82, (0, 0, 66)), (1.95, (2, 0, 60))]},
        **{f"wood_{k}": {"position": _no_chao(k, tomba), "rotation": [(0, ca[f"wood_{k}"]["rotation"]), (1.25, ca[f"wood_{k}"]["rotation"]), (1.82, (90, 0, ca[f"wood_{k}"]["rotation"][1]))]} for k in "ab"}},
        retos=("body", "top_cross", "wood_a", "wood_b"), segura=True, presos=[(.6, 1.25)])
    morte |= {o: {"position": retas(*passos)} for k in "ab" for o, passos in _acompanha(k, dobra, [(0, 0), (.55, 0), (.95, 1), (MORTE, 1)]).items()}
    return {"parado": sempre(ele | _viva("a", 0) | _viva("b", 140)), "andar": sempre(voa | _marcha("a", 0) | _marcha("b", 180)),
            "parado_um": sempre(ele | _viva("a", 0) | _guardada("b") | solto), "andar_um": sempre(voa | _marcha("a", 0) | {"wood_b": {"position": [0, pulo, 0]}}), "caido": sempre(CAIDO | _guardada("a", dobra) | _guardada("b", dobra) | mole),
            "golpe": gesto(GOLPE, golpe), "cortar": gesto(CORTAR, cortar), "cair": gesto(CAIR, cair), "erguer": gesto(ERGUER, erguer), "morte": gesto(MORTE, morte, loop="hold_on_last_frame")}


MOB = Mob(
    nome="marionetista", titulo={"pt_BR": "Marionetista", "en_US": "Puppeteer"}, corpo=corpo, movimentos=movimentos, densidade=1.5, estados=("dois", "um", "nenhum"), repouso={"um": "parado_um", "nenhum": "caido"}, passeio={"um": "andar_um"},
    faz="Chefe que flutua no alto e move duas armaduras vazias por fios. Corte os fios para derrubar cada uma, e depois ele.", no_estado={"cortar": "um", "cair": "nenhum", "morte": "nenhum"},
    acoes={"golpe": (GOLPE, "minecraft:iron_sword"), "cortar": (CORTAR, "minecraft:shears"), "cair": (CAIR, "minecraft:flint"), "erguer": (ERGUER, "minecraft:string"), "morte": (MORTE, "minecraft:wither_rose")},
    melhor={"golpe": .27, "cortar": .26, "cair": .64, "erguer": .6, "morte": .6}, ovo=("#8E1A26", "#B264F6"), caixa=(3, 2.6), limites=(8, 10, 4.6), longe=40, vida=260)
