"""Urgrath: um colosso de basalto e cobre que anda apoiado nos punhos. Nasceu para outro addon, ficou de fora, e agora mora aqui.

Não tem olhos na cara: o único dele fica no meio do peito, entre duas pálpebras de pedra, e é por ali que se machuca."""
import math
import random

from .base import Mob, chaves, gesto, onda, osso, passo, sempre
from .tinta import LUZ

RUGIDO = 3.2

# cada material, do tom mais escuro ao mais claro
TONS = {
    "pedra": [(22, 24, 31), (33, 36, 45), (46, 50, 61), (63, 68, 80), (88, 94, 107)],
    "pele": [(15, 36, 41), (22, 51, 56), (32, 69, 72), (46, 90, 90), (70, 118, 113)],
    "cobre": [(70, 34, 24), (108, 53, 31), (150, 79, 43), (190, 112, 61), (230, 164, 100)],
    "osso": [(98, 80, 60), (142, 120, 88), (184, 162, 120), (214, 196, 156), (238, 226, 194)],
    "goela": [(40, 10, 14), (62, 16, 20), (88, 24, 26), (112, 36, 34), (140, 52, 44)],
}
AZINHAVRE = [(66, 128, 112), (98, 166, 146)]   # o verde do cobre velho
AMBAR = [(196, 92, 14), (240, 146, 28), (255, 198, 72), (255, 238, 170)]


def _c(tipo, de, tam, gira=None, pivo=None, **marca):
    """Um cubo: material, canto, tamanho, e o giro em volta do pivô (o centro, se não vier)."""
    cubo = {"tipo": tipo, "origin": de, "size": tam, **marca}
    if gira:
        cubo |= {"rotation": gira, "pivot": pivo or [a + b / 2 for a, b in zip(de, tam)]}
    return cubo


def _dos_dois(s, de, tam):
    """O canto do cubo no lado `s`: as medidas são escritas para o lado +x."""
    return [de[0] if s > 0 else -de[0] - tam[0], de[1], de[2]]


def _par(s, tipo, de, tam, gira=None, pivo=None, **marca):
    return _c(tipo, _dos_dois(s, de, tam), tam, gira and [gira[0], gira[1] * s, gira[2] * s], pivo and [pivo[0] * s, *pivo[1:]], **marca)


# o chifre: cada gomo sai da ponta do outro, menor e mais virado (grossura, comprimento, giro)
GOMOS = [(6.4, 6, (0, 0, -62)), (5.6, 6, (-16, 0, -34)), (4.8, 5.5, (-38, 10, -30)), (3.8, 5, (-46, 12, -18)), (2.6, 4.5, (-44, 10, 0))]
# as colunas de basalto das costas: x, z, alto, e quanto caem para trás
COLUNAS = [(0, 2.5, 17, -30), (-6.2, 1.5, 13, -26), (6.2, 2, 14, -27), (-3.2, 7.6, 11, -46), (3.4, 7.2, 12, -44), (-10.8, 3.6, 8, -30), (11, 3.2, 7, -30)]


def _chifre(s):
    nome, pai, lugar, sai = "ab"[s < 0], "cabeca", (5 * s, 66, -15), []
    for i, (grosso, longo, (x, y, z)) in enumerate(GOMOS):
        cubos = [_c("osso", [lugar[0] - grosso / 2, lugar[1] - .6, lugar[2] - grosso / 2], [grosso, longo + 1.2, grosso], gomo=i)]
        if i < 3:                                            # um anel de cobre na emenda
            g = grosso + .8
            cubos.append(_c("cobre", [lugar[0] - g / 2, lugar[1] + longo - 1.4, lugar[2] - g / 2], [g, 1.6, g], detalhe=True))
        sai.append(osso(f"chifre_{nome}{i}", pai, lugar, cubos, (x, y * s, z * -s)))
        pai, lugar = f"chifre_{nome}{i}", (lugar[0], lugar[1] + longo, lugar[2])
    return sai


def _perna(s):
    n = "ab"[s < 0]
    return [
        osso(f"coxa_{n}", "quadril", (8 * s, 25, 1), [
            _par(s, "pele", [2.6, 12, -5.5], [11, 15, 12.5]), _par(s, "cobre", [3.4, 15, -7], [9.4, 9, 2.4], [8, 0, 0])], (-10, -6 * s, 5 * s)),
        osso(f"canela_{n}", f"coxa_{n}", (8 * s, 13, 1), [
            _par(s, "pedra", [3.4, 2, -3.6], [9.6, 12, 9.6]), _par(s, "cobre", [4.6, 10.2, -6.1], [7.2, 5, 3], [-10, 0, 0], detalhe=True)], (10, 0, -5 * s)),
        osso(f"pe_{n}", f"canela_{n}", (8 * s, 3, 1), [
            _par(s, "pedra", [2.2, 0, -7.4], [12, 4.6, 14.6]),
            *[_par(s, "osso", [2.5 + 4 * k, .25, -11], [3.3, 3.2, 4.6], detalhe=True) for k in range(3)]], (0, 6 * s, 0))]


def _braco(s):
    n = "ab"[s < 0]
    return [
        osso(f"braco_{n}", "tronco", (17 * s, 56, -4), [
            _par(s, "pele", [15.4, 38, -8.4], [9.4, 18, 9.4]),
            _par(s, "cobre", [13.6, 50, -11.4], [15, 10.6, 15.4], [0, 0, -14]), _par(s, "cobre", [15, 57.6, -9.6], [10.6, 4.4, 11.8], [0, 0, -14]),
            *[_par(s, "osso", [24.4, 57, z], [3, 6.4, 3], [0, 0, -38], detalhe=True) for z in (-9.4, -2.4)]], (-10, 0, 10 * s)),
        osso(f"antebraco_{n}", f"braco_{n}", (20 * s, 39, -4), [
            _par(s, "pedra", [14, 20.6, -10.6], [12.6, 19, 13.2]),
            _par(s, "cobre", [13, 31, -11.8], [14.6, 6, 15.6]), _par(s, "cobre", [13.4, 22, -11.2], [13.8, 4, 14.4], detalhe=True),
            _par(s, "runa", [26.1, 23, -8.4], [1.4, 15, 8.8]),
            _par(s, "pedra", [15.6, 37.2, 2], [9.4, 7, 4.4], [-24, 0, 0])], (-24, 0, -9 * s)),
        osso(f"punho_{n}", f"antebraco_{n}", (20 * s, 21, -4), [
            _par(s, "pedra", [12.2, 5, -12], [16, 16.4, 16]),
            *[_par(s, "cobre", [12.5 + 3.9 * k, 3.8, -13.4], [3.5, 6.8, 4.4], detalhe=True) for k in range(4)],
            *[_par(s, "luz", [13.2 + 3.9 * k, 10.2, -12.8], [2.1, 2.1, 1.4], detalhe=True) for k in range(4)],
            _par(s, "pedra", [10, 8, -10], [4, 6.4, 8.4], [0, -10, 0], detalhe=True)], (26, 0, 0))]


def _colunas():
    """Prismas de pedra, com a brasa aparecendo entre eles e no topo."""
    sai = []
    for i, (x, z, alto, cai) in enumerate(COLUNAS):
        g, pivo = 5.4 - .25 * (i % 3), [x, 56, z]
        sai += [_c("pedra", [x - g / 2, 54, z - g / 2], [g, alto, g], [cai, 45 * (i % 2), -x * 1.6], pivo, coluna=1),
                _c("luz", [x - g / 2 + 1, 54 + alto - .6, z - g / 2 + 1], [g - 2, 1.1, g - 2], [cai, 45 * (i % 2), -x * 1.6], pivo, detalhe=i > 2)]
    return sai


def _ossos():
    return [
        osso("root", None, (0, 0, 0)),
        osso("quadril", "root", (0, 26, 2), [
            _c("pele", [-9.5, 21, -5], [19, 10, 13]), _c("cobre", [-10.5, 27.4, -6.2], [21, 4, 15.4]), _c("osso", [-3, 26.8, -7.6], [6, 5.4, 2.4], detalhe=True),
            _c("cobre", [-4.6, 13, -7.2], [9.2, 14.4, 1.6], [-7, 0, 0], [0, 27, -6]), _c("cobre", [-6, 15, 7.6], [12, 12.6, 1.6], [9, 0, 0], [0, 27, 8])]),
        *_perna(1), *_perna(-1),
        osso("tronco", "quadril", (0, 30, 2), [
            _c("pele", [-10, 29, -5.4], [20, 11, 13.4]), _c("pedra", [-6.6, 30, -6.8], [13.2, 9, 2.4]),              # a barriga
            _c("pele", [-16, 38, -9.6], [32, 19, 19]), _c("pele", [-13, 54, -8], [26, 7, 17]),                         # o peito e o alto das costas
            _par(1, "pedra", [6.4, 40, -12], [9.6, 15, 4.4], [0, -10, 0]), _par(-1, "pedra", [6.4, 40, -12], [9.6, 15, 4.4], [0, -10, 0]),
            _c("goela", [-6.7, 40.6, -10.6], [13.4, 13.6, 1.6]),                                                           # o fundo da órbita
            _c("cobre", [-8, 54.3, -13], [16, 3, 5]), _c("cobre", [-8, 37.6, -13], [16, 3, 5]),
            *_colunas()], (17, 0, 0)),
        osso("olho", "tronco", (0, 47.4, -9), [_c("olho", [-5.6, 42.6, -12.2], [11.2, 9.8, 3.4])]),
        osso("palpebra_cima", "tronco", (0, 54, -11), [_c("pedra", [-7, 50.6, -12.75], [14, 4, 3]), _c("cobre", [-6, 50, -13.6], [12, 1.2, 2.6], detalhe=True)]),
        osso("palpebra_baixo", "tronco", (0, 41, -11), [_c("pedra", [-7, 40, -12.75], [14, 3.6, 3]), _c("cobre", [-6, 43.2, -13.6], [12, 1.1, 2.6], detalhe=True)]),
        osso("cabeca", "tronco", (0, 60, -8), [
            _c("pele", [-5.4, 55.6, -12], [10.8, 9, 8]), _c("pedra", [-6, 58, -21], [12, 10, 12]),                     # o pescoço, e a cara: uma laje sem olhos
            _c("cobre", [-6.8, 64.4, -22], [13.6, 4.4, 9]), _c("cobre", [-1.7, 57.4, -22.4], [3.4, 9, 2.4], detalhe=True),            # o elmo e a crista dele
            _c("goela", [-4.6, 56.8, -20], [9.2, 1.6, 9])], (-14, 0, 0)),
        osso("queixo", "cabeca", (0, 57.6, -11), [
            _c("pedra", [-6.6, 52.6, -22.4], [13.2, 4.4, 12]), _c("cobre", [-3, 51.8, -23], [6, 4, 3], detalhe=True),
            _par(1, "osso", [4, 55.6, -22.6], [2.4, 6.2, 2.4], [-6, 0, -10]), _par(-1, "osso", [4, 55.6, -22.6], [2.4, 6.2, 2.4], [-6, 0, -10]),
            *[_c("osso", [x, 56.6, -21.8], [1.5, 1.9, 1.4]) for x in (-2.9, -.75, 1.4)]]),
        *_chifre(1), *_chifre(-1), *_braco(1), *_braco(-1)]


# ---------- a pintura: um ponto por medida do modelo, poucos tons e borda dura ----------

def _manchas(w, h, sorte, grao):
    """Manchas quadradas de `grao` pontos, de 0 a 1, com as linhas desencontradas."""
    valor = {}
    return lambda x, y: valor.setdefault(((x + (y // grao) % 2 * (grao // 2)) // grao, y // grao), sorte.random())


def _pinta(cubo, lado, w, h, sorte):
    tipo = cubo["tipo"]
    mancha, fina = _manchas(w, h, sorte, 4), _manchas(w, h, sorte, 2)
    racha = {}
    if tipo == "pedra" and not cubo.get("coluna") and min(w, h) >= 9 and lado in ("north", "south", "east", "west"):   # uma rachadura com brasa dentro
        x = sorte.randrange(2, w - 2)
        for y in range(sorte.randrange(1, 4), h - 1):
            racha[x, y] = 1
            if sorte.random() < .45:
                x = min(w - 2, max(1, x + sorte.choice((-1, 1))))
                racha[x, y] = 1

    def ponto(x, y):
        beira = min(x, w - 1 - x, y, h - 1 - y)
        if tipo == "luz":
            return (*AMBAR[3 if beira and min(w, h) > 2 else 2], LUZ)
        if tipo == "olho":
            if lado != "north":
                return (*AMBAR[0], LUZ)
            dx, dy = abs(x - (w - 1) / 2), abs(y - (h - 1) / 2)
            if dx < 1 and dy < 4:
                return (26, 10, 8, 255)                      # a pupila em fenda
            longe = math.hypot(dx / (w / 2), dy / (h / 2))
            return (*AMBAR[3 if longe < .42 else 2 if longe < .72 else 1 if longe < 1 else 0], LUZ)
        if tipo == "runa":
            if beira == 0:
                return (*TONS["cobre"][1], 255)
            traco = x in (w // 2, w // 2 - 1) or (y % 5 == 2 and 1 < x < w - 2) or (y % 5 == 4 and x in (2, w - 3))
            return (*AMBAR[2 if x in (w // 2, w // 2 - 1) else 1], LUZ) if traco and 1 < y < h - 2 else (*TONS["pedra"][0], 255)
        if (x, y) in racha:
            return (*AMBAR[1 if fina(x, y) < .6 else 0], LUZ)
        tons = TONS[tipo]
        tom = 1 + (mancha(x, y) > .36) + (mancha(x, y) > .8)
        if tipo == "pele":
            tom += (fina(x, y) > .82) - (fina(x, y) < .16)
            tom -= y > h * .72
        elif tipo == "pedra":                                # lajes: a junta escura e um fio de luz por baixo dela
            junta = x % 6 == 5 if cubo.get("coluna") else (y % 7 == 6 or (x + (y // 7) % 2 * 4) % 9 == 8)
            tom = 0 if junta and min(w, h) > 5 else tom + (y % 7 == 0 and min(w, h) > 5 and not cubo.get("coluna"))
        elif tipo == "cobre":
            tom = 4 if beira == 0 and (y == 0 or x == 0) and min(w, h) > 2 else 1 if beira == 0 and min(w, h) > 2 else tom + 1
            if min(w, h) >= 7 and x in (2, w - 3) and y in (2, h - 3):
                return (*tons[4], 255)                       # os rebites
            if min(w, h) > 3 and beira and mancha(x, y) < .3 and y > h * .35:
                return (*AZINHAVRE[fina(x, y) > .55], 255)
        elif tipo == "osso":
            tom = 1 + (y * 3 // max(1, h) < 2) + (y * 3 // max(1, h) < 1) + (x == 0) - (y % 3 == 2 and "gomo" in cubo)
        elif tipo == "goela":
            tom = 0 if beira < 2 else 1
        if lado == "down":
            tom -= 1
        if lado == "up" and tipo in ("pedra", "pele"):
            tom += 1
        return (*tons[max(0, min(4, tom))], 255)
    return ponto


def corpo(estado="normal"):
    """Os ossos, com o pintor de cada cubo. O sorteio das manchas é por cubo e por lado."""
    def pintor(o, i, tipo, coluna, gomo):
        marcas = {"tipo": tipo, **({"coluna": 1} if coluna else {}), **({"gomo": gomo} if gomo is not None else {})}

        def pinta(t, lado, _):
            ponto = _pinta(marcas, lado, t.w, t.h, random.Random(f"{o} {i} {lado}"))
            for y in range(t.h):
                for x in range(t.w):
                    t.px[y, x] = (*ponto(x, y), 255)[:4]
        return pinta
    ossos = _ossos()
    for o, b in enumerate(ossos):
        b["cubes"] = [{**{k: v for k, v in c.items() if k not in ("tipo", "coluna", "gomo")}, "faces": {}, "pinta": pintor(o, i, c["tipo"], c.get("coluna"), c.get("gomo"))} for i, c in enumerate(b["cubes"])]
    return ossos


def movimentos():
    def anda(quanto, lado=1, atraso=0): return passo(quanto, atraso + (0 if lado > 0 else 180), 34)

    pisca = "math.mod(q.anim_time, 4) > 3.75 ? 1 : 0"        # as duas pálpebras se encontram por um instante
    parado = {
        "tronco": {"rotation": [onda(1.6, 90), 0, onda(.8, 45)]}, "cabeca": {"rotation": [f"{onda(2, 90, 60)} + q.target_x_rotation * 0.4", "math.clamp(q.target_y_rotation, -40, 40) * 0.6", 0]},
        "queixo": {"rotation": [onda(3, 90, 90, 3), 0, 0]}, "olho": {"position": ["math.clamp(q.target_y_rotation, -40, 40) * -0.03", 0, 0]},
        "palpebra_cima": {"position": [0, f"({pisca}) * -3.4", 0]}, "palpebra_baixo": {"position": [0, f"({pisca}) * 3", 0]},
        **{f"braco_{n}": {"rotation": [onda(1.8, 90, 40), 0, onda(1.4 * s, 90)]} for n, s in (("a", 1), ("b", -1))}}
    andar = {
        "root": {"position": [0, f"math.abs({anda(.4)})", 0], "rotation": [0, 0, anda(2.5)]},
        "tronco": {"rotation": [6, anda(6), 0]},
        **{f"coxa_{n}": {"rotation": [anda(22, s), 0, 0]} for n, s in (("a", 1), ("b", -1))},
        **{f"canela_{n}": {"rotation": [f"math.max(0, {anda(24, s, 90)})", 0, 0]} for n, s in (("a", 1), ("b", -1))},
        **{f"pe_{n}": {"rotation": [f"{anda(-22, s)} - math.max(0, {anda(24, s, 90)})", 0, 0]} for n, s in (("a", 1), ("b", -1))},   # a sola fica deitada
        **{f"braco_{n}": {"rotation": [f"{anda(-20, s)} - 6", 0, 0]} for n, s in (("a", 1), ("b", -1))},
        **{f"antebraco_{n}": {"rotation": [f"math.min(0, {anda(-16, s, 90)})", 0, 0]} for n, s in (("a", 1), ("b", -1))}}

    zero = (0, 0, 0)
    ruge = {                                                 # encolhe, abre os braços e ruge de peito aberto, e volta aos punhos
        "tronco": {"rotation": chaves((0, zero), (.5, (16, 0, 0)), (1.05, (-34, 0, 0)), (1.6, (-30, 3, 0)), (2.2, (-33, -3, 0)), (RUGIDO, zero))},
        "cabeca": {"rotation": chaves((0, zero), (.5, (14, 0, 0)), (1.05, (-12, 0, 0)), (1.6, (-8, 9, 0)), (2.2, (-12, -9, 0)), (RUGIDO, zero))},
        "queixo": {"rotation": chaves((0, zero), (.6, zero), (1.05, (34, 0, 0)), (2.2, (30, 0, 0)), (RUGIDO - .3, zero), (RUGIDO, zero))},
        "quadril": {"position": chaves((0, zero), (.5, (0, -2.5, 0)), (1.05, (0, 1, 0)), (2.2, (0, 1, 0)), (RUGIDO, zero))},
        "palpebra_cima": {"position": chaves((0, zero), (.3, (0, -3.4, 0)), (.6, (0, -3.4, 0)), (1, (0, 1.4, 0)), (2.3, (0, 1.4, 0)), (RUGIDO, zero))},
        "palpebra_baixo": {"position": chaves((0, zero), (.3, (0, 3, 0)), (.6, (0, 3, 0)), (1, (0, -1.2, 0)), (2.3, (0, -1.2, 0)), (RUGIDO, zero))},
        **{f"braco_{n}": {"rotation": chaves((0, zero), (.5, (-14, 0, 8 * s)), (1.05, (30, 0, -74 * s)), (1.6, (26, 0, -66 * s)), (2.2, (30, 0, -74 * s)), (RUGIDO, zero))} for n, s in (("a", 1), ("b", -1))},
        **{f"antebraco_{n}": {"rotation": chaves((0, zero), (.5, (-10, 0, 0)), (1.05, (4, 0, -26 * s)), (2.2, (8, 0, -22 * s)), (RUGIDO, zero))} for n, s in (("a", 1), ("b", -1))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "rugido": gesto(RUGIDO, ruge)}


MOB = Mob(
    nome="urgrath", titulo={"pt_BR": "Urgrath", "en_US": "Urgrath"}, corpo=corpo, movimentos=movimentos, densidade=1,
    faz="Um colosso de basalto e cobre que anda apoiado nos punhos. Não tem olhos na cara: o único fica no meio do peito, e é ali que ele se machuca.",
    acoes={"rugido": (RUGIDO, "minecraft:goat_horn")}, melhor={"rugido": .45}, ovo=("#2E323D", "#F0921C"), caixa=(2.6, 4.4), limites=(8, 8, 3), longe=40, vida=300)
