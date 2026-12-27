"""Golenzinho Corrompido (Sculk Shrieker Servant): um golem de pedra de um bloco de altura, tomado pelo sculk. Na cabeça vai um emissor de sculk inteiro, com o
buraco de verdade e os quatro chifres; o braço direito caiu, e do buraco escorre sculk.

A pedra, as rachaduras e as manchas são desenhadas pelo lugar no corpo, e não face por face: por isso continuam de um lado para o outro da quina."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import onde

PEDRA = [(52, 54, 57), (82, 83, 83), (113, 113, 111), (128, 128, 125), (141, 141, 137), (156, 156, 151), (174, 173, 166)]
SCULK = [(4, 17, 25), (6, 31, 43), (9, 47, 60), (15, 68, 82), (24, 98, 112), (36, 142, 154)]
BRILHO = [(24, 98, 112), (36, 168, 180), (64, 226, 232), (150, 250, 250), (232, 255, 255)]
CHIFRE = [(88, 80, 62), (140, 130, 104), (180, 170, 140), (208, 199, 170), (228, 221, 197), (242, 238, 220)]
NEGRO = (3, 8, 13)
MEIO = (0, -.75)                                             # o centro do buraco da cabeça, em x e z

_NUVEM = np.random.default_rng(11).random((24, 24, 24))
_sorte = np.random.default_rng(5)
_CELULAS = np.array([(x, y, z) for x in np.arange(-8, 9, 2.7) for y in np.arange(-1, 18, 2.7) for z in np.arange(-6, 7, 2.7)]) + _sorte.uniform(-1.1, 1.1, (7 * 8 * 5, 3))[: len(np.arange(-8, 9, 2.7)) * len(np.arange(-1, 18, 2.7)) * len(np.arange(-6, 7, 2.7))]


def campo(x, y, z, celula, desvio=0):
    """Manchas macias de 0 a 1 no espaço do corpo, que não quebram na quina."""
    p = [v / celula + 40 + desvio for v in (x, y, z)]
    i = [np.floor(v).astype(int) for v in p]
    f = [(v - k) ** 2 * (3 - 2 * (v - k)) for v, k in zip(p, i)]
    sai = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1):
                peso = (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if d else 1 - f[2])
                sai = sai + peso * _NUVEM[(i[0] + a) % 24, (i[1] + b) % 24, (i[2] + d) % 24]
    return sai


def rachado(x, y, z):
    """As rachaduras: as divisas entre pedaços de pedra, com falhas."""
    d = np.sort(np.sqrt(((np.stack([x, y, z], -1)[..., None, :] - _CELULAS) ** 2).sum(-1)), -1)
    return (d[..., 1] - d[..., 0] < .17) & (campo(x, y, z, 2.2, 3.3) > .4)


# onde o sculk pegou: (x, y, z, raio). O +x é a esquerda dele, a do braço inteiro
MANCHAS = ((-3.4, 9.1, 2.4, 1.5), (-4.1, 3.9, -2.2, 2), (3.9, 3.9, 2.8, 2), (-3.9, 8.2, 3, 1.5), (1.9, 6, -3.1, .5), (6.2, 8, -.8, 1.9), (6.6, 3.7, -.8, 1.15), (6.4, 4.6, 1.7, 1), (-5.9, 5.6, 0, 2.3))


def sculk(x, y, z):
    """Quanto de sculk tem em cada ponto: acima de zero, é sculk."""
    n = campo(x, y, z, 1.05) * 2 - 1
    sai = np.full(x.shape, -9.)
    for a, b, d, r in MANCHAS:
        sai = np.maximum(sai, r + .8 * n - np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - d) ** 2))
    desce = 12 - .8 * np.clip((z + 3.5) / 3, 0, 1) - 1.3 * n + 3 * ((x < -1.6) & (z < -2.1) & (y < 13.45))      # o canto da testa ficou limpo
    return np.where(y > 9.9, np.maximum(sai, y - desce), sai)


def pinta_sculk(t, quanto, x, y, z, estado, pontos=.955):
    dentro, a = quanto > 0, campo(x, y, z, .8, 9)
    t.tons(SCULK, 1 + (a > .4) + (a > .62), dentro)
    t.tons(SCULK, 3 + (a > .5), dentro & (quanto < .28))
    t.tons(BRILHO, 1 + (t.grao() > .5) + (estado == "alerta"), dentro & (quanto > .3) & (t.grao() > pontos - .03 * (estado == "alerta")), luz=True)


def pedra(estado, caixa=None):
    """Pedra manchada, rachada e com sculk. `caixa`: os cantos do bloco inteiro (de, até), quando ele é feito de várias peças: o contorno segue ele."""
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a = campo(x, y, z, 1.4, 6)
        t.tons(PEDRA, 3 + (a > .58) - (a < .36) + (t.grao() > .93) + (lado == "up") - (lado == "down"))
        t.tons(PEDRA, 1, rachado(x, y, z))
        de, ate = caixa or (cubo["origin"], [o + s for o, s in zip(cubo["origin"], cubo["size"])])
        longe = [np.minimum(v - i, f - v) for v, i, f in zip((x, y, z), de, ate)]
        plano = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}[lado]
        beira = np.minimum(longe[plano[0]], longe[plano[1]])
        if lado not in ("up", "down"):
            t.tons(PEDRA, 6, (beira > .25) & (ate[1] - y > .25) & (ate[1] - y < .5))
        quanto = sculk(x, y, z)
        pinta_sculk(t, quanto, x, y, z, estado)
        t.cor(PEDRA[0], (beira < .25) & (quanto <= 0))
        t.cor(SCULK[1], (beira < .25) & (quanto > 0))
    return pinta


CABECA = ((-3.5, 7.25, -4.25), (3.5, 13.5, 2.5))


def cabeca(estado):
    """As costas e os lados da cabeça, com o anel do sculk; em cima, a boca do emissor."""
    base = pedra(estado, CABECA)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        x, y, z = onde(t, lado, cubo)
        if lado == "up":
            longe = np.maximum(abs(x - MEIO[0]), abs(z - MEIO[1]))
            pinta_sculk(t, np.full(x.shape, 1.), x, y, z, estado, .93)
            t.tons(BRILHO, 1 + (estado == "alerta"), (longe < 1.6) & (campo(x, y, z, .7, 4) > .34), luz=True)
        elif lado in ("east", "west", "south"):
            d = np.hypot((x + .25) if lado == "south" else (z + .75), y - 12.1)
            t.tons(SCULK, 2, d < 1.25)
            t.tons(BRILHO, 1 + (estado == "alerta"), (abs(d - .85) < .15) | (d < .2), luz=True)
    return pinta


def testa(estado):
    """A frente: a testa mais clara, o vão escuro e os dois olhos acesos."""
    base = cabeca(estado)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        x, y, _ = onde(t, lado, cubo)
        x = abs(x)
        t.tons(PEDRA, 4 + (y > 11) + (campo(x, y, x, 1, 2) > .5), (y > 10.5) & (y < 11.25) & (x < 3.25))
        t.tons(PEDRA, 1, (y > 11.25) & (y < 11.5) & (x < 1.9))
        t.cor(PEDRA[0], (y > 9.25) & (y < 10.5) & (x < 2.75))
        t.cor((38, 40, 44), (y > 10.25) & (y < 10.5) & (x < 2.75))
        olho = (y > 9.25) & (y < 10.25) & (x > .95) & (x < 2.5)
        t.tons(BRILHO, 2 + (abs(x - 1.75) < .5) + (estado == "alerta"), olho, luz=True)
    return pinta


def parede(t, lado, cubo):
    """O lado de dentro do buraco: o brilho morre no fundo."""
    fundo = (t.y + .5) / t.h
    t.tons(SCULK, 3 - (fundo > .3) - (fundo > .6))


def abismo(t, lado, cubo):
    x, _, z = onde(t, lado, cubo)
    t.cor(NEGRO, t.x >= 0)
    t.tons(SCULK, 0 + (np.maximum(abs(x - MEIO[0]), abs(z - MEIO[1])) > .9))


def chifre(t, lado, cubo):
    """Osso claro, mais escuro na raiz."""
    x, y, z = onde(t, lado, cubo)
    t.tons(CHIFRE, 2 + (y > 14.1) + (y > 15) + (campo(x, y, z, .6, 2) > .6) - (lado in ("east", "west")) + (lado == "up"))
    t.cor(CHIFRE[1], t.grao() > .94)


def ferida(t, lado, cubo):
    """O fundo do buraco do braço."""
    t.cor(NEGRO, t.x >= 0)
    t.tons(SCULK, 1, t.beira() < 1)
    t.tons(SCULK, 2, (t.y < 2) & (t.ruido(2) > .5))


def escorre(t, lado, cubo):
    """Um fio de sculk, aceso na ponta."""
    t.tons(SCULK, 2 + (t.ruido(1.5, 3) > .5) + (t.y > t.h * .5))
    t.tons(BRILHO, 1 + (t.y >= t.h - 2), t.y >= t.h - 4, luz=True)


def nucleo(t, lado, cubo):
    """A alma do emissor, que sobe quando ele grita."""
    a = t.ruido(1.6)
    t.tons(BRILHO, 1 + (a > .3) + (a > .55) + (t.beira() > 1), luz=True)


def onda_de_som(t, lado, cubo):
    t.tons(BRILHO, 2 + (t.grao() > .6), luz=True)


def pe(estado):
    def pinta(t, lado, cubo):
        pedra(estado)(t, lado, cubo)
        if lado == "north":
            t.cor(PEDRA[0], (t.x % 4 == 3) | (t.y == 0))
    return pinta


def braco(estado):
    """O braço que sobrou, com a mão fechada riscada na ponta de baixo."""
    def pinta(t, lado, cubo):
        pedra(estado)(t, lado, cubo)
        x, y, _ = onde(t, lado, cubo)
        if lado in ("north", "south"):
            t.cor(PEDRA[0], (abs(y - 2.6) < .13) & (x > 4.5) & (x < 5.5) | (abs(x - 5.6) < .13) & (y > 2.1) & (y < 2.75) | (abs(y - 2.1) < .13) & (x > 5) & (x < 5.7) | (abs(x - 5.1) < .13) & (y < 2.2))
            t.cor(PEDRA[2], (y < 2.45) & (x < 5) & (y > 1.75) & (x > 4.5))
    return pinta


LADOS = (("left", 1), ("right", -1))
CANTOS = tuple((f"horn_{'front' if z < 0 else 'back'}_{'left' if x > 0 else 'right'}", x, z) for x in (1, -1) for z in (-1, 1))


def _chifre(nome, sx, sz):
    """Um chifre no canto: raiz larga, haste na quina de fora, e a ponta virada para dentro."""
    def bloco(largo, y, alto, dentro=0.):
        x0, z0 = 3.4 - dentro - largo, (3.25 if sz > 0 else 3.4) - dentro - largo
        z = z0 - .75 if sz > 0 else -(z0 + largo) - .75
        return c(chifre, [x0 if sx > 0 else -x0 - largo, y, z], [largo, alto, largo])
    return osso(nome, "head", (2.8 * sx, 13.5, 2.4 * sz - .75), [bloco(1.75, 13.45, .55, .05), bloco(1.35, 13.95, .5, .03), silhueta(bloco(1, 13.5, 2.25)), bloco(1, 15.6, .5, .4)])


def corpo(estado="calmo"):
    p, topo = pedra(estado), cabeca(estado)
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 2.5, 0), [c(p, [-3.6, 2.4, -2.6], [7.25, 1.85, 5.25])]),
        osso("chest", "body", (0, 4.25, 0), [c(p, [-4.1, 4.2, -3.15], [8.25, 4.25, 6.25])]),
        osso("head", "chest", (0, 7.5, -.5), [
            c(topo, [-3.5, 7.25, -4.25], [7, 5.25, 6.75], north=testa(estado), up=abismo), c(p, [-1, 7, -5.1], [2, 2.5, 1]),
            c(topo, [-3.5, 12.5, -4.25], [7, 1, 2.25], south=parede), c(topo, [-3.5, 12.5, .5], [7, 1, 2], north=parede),
            *dois(topo, [1.25, 12.5, -2], [2.25, 1, 2.5], east=parede)]),
        osso("core", "head", (0, 11.5, -.75), [c(nucleo, [-.9, 11, -1.65], [1.8, 1.2, 1.8])]),
        *[osso(f"wave_{n}", "root", (0, 11, -.75), [c(onda_de_som, [-1.2, y, z], [2.4, .2, .2]) for z in (-1.95, .25)] + [c(onda_de_som, [x, y, -1.75], [.2, .2, 2]) for x in (-1.2, 1)]) for n, y in (("a", 10.9), ("b", 10.4))],
        *[_chifre(*k) for k in CANTOS],
        osso("arm_left", "chest", (5.3, 7.5, 0), [c(braco(estado), [4.2, 1.5, -1.7], [2.4, 6.5, 3.25])], (0, 0, -2)),
        osso("stump", "chest", (-4.1, 6.25, 0), [
            c(p, [-5.5, 4.5, -1.6], [1.5, 3.5, 3.2], east=ferida), c(p, [-6.2, 7.3, -1.6], [.75, .7, 3.2], down=parede), c(p, [-6.2, 4.5, -1.6], [.75, .5, 3.2]),
            c(p, [-6.2, 4.95, -1.55], [.75, 2.4, .5]), c(p, [-6.2, 4.95, 1.05], [.75, 2.4, .5])]),
        osso("drips", "stump", (-5.9, 4.75, 0), [c(escorre, [x, 4.8 - a, z], [.4, a, .4]) for x, z, a in ((-6.4, -.8, 2.5), (-6.35, .45, 1.7), (-5.6, -1.75, 1.6), (-5.2, 1.3, 1.4))]),
        *[osso(f"leg_{n}", "body", (1.95 * s, 2.6, -.25), [par(s, p, [.65, 0, -1.8], [2.6, 2.6, 3.1]), par(s, pe(estado), [.6, .03, -2.1], [2.7, .85, .5])]) for n, s in LADOS]]


GRITAR, ESCUTAR, TAPA = 3.0, 2.8, 1.5
O, UM = (0, 0, 0), (1, 1, 1)
VOLTA = 110                                                  # as pernas têm dois pixels e meio: passo curto e rápido


def movimentos():
    parado = {                                               # respira torto, e de vez em quando o sculk dá um puxão nele
        "chest": {"rotation": [onda(1.4, 90), 0, onda(1.2, 45)]}, "head": {"rotation": [OLHAR[0], OLHAR[1], "math.sin(q.anim_time * 47) > 0.93 ? math.sin(q.anim_time * 2600) * 5 : math.sin(q.anim_time * 45) * 2"]},
        "arm_left": {"rotation": [onda(4, 80, 30), 0, onda(-1.5, 90)]}, "drips": {"rotation": [onda(5, 110), 0, onda(3, 80)], "scale": [1, onda(.12, 60, 0, 1), 1]}, "core": {"rotation": [0, "q.anim_time * 60", 0]}}
    andar = {                                                # vaga gingando, puxado para o lado do braço que sobrou
        "body": {"position": [0, f"math.abs({passo(.5, 0, VOLTA)})", 0], "rotation": [0, passo(6, 0, VOLTA), passo(6, 0, VOLTA)]}, "chest": {"rotation": [5, passo(-9, 0, VOLTA), -3]}, "head": {"rotation": [4, passo(5, 0, VOLTA), passo(-5, 40, VOLTA)]},
        **{f"leg_{n}": {"rotation": [passo(38 * s, 0, VOLTA), 0, 0], "position": [0, f"math.max(0, {passo(.7 * s, -90, VOLTA)})", 0]} for n, s in LADOS}, "arm_left": {"rotation": [passo(-42, 0, VOLTA), 0, -4]}, "drips": {"rotation": [passo(18, 60, VOLTA), 0, -6]}}
    treme = [(.75 + .08 * k, (-24, 3 if k % 2 else -3, 2 if k % 4 < 2 else -2)) for k in range(17)]

    def anel(t0):
        """Uma onda que sai do buraco, abre em volta da cabeça e some."""
        return {"position": retas((0, O), (t0, O), (t0 + .06, (0, 3, 1)), (t0 + .7, (0, 4, 1)), (t0 + .74, O), (GRITAR, O)), "scale": retas((0, UM), (t0 + .06, UM), (t0 + .68, (7.5, 2, 7.5)), (t0 + .7, (.05, .05, .05)), (t0 + .76, (.05, .05, .05)), (t0 + .8, UM), (GRITAR, UM))}
    gritar = {                                               # firma os pés, joga a cabeça para trás, os chifres abrem, e o grito sai
        "body": {"position": chaves((0, O), (.45, (0, -.5, 0)), (.7, (0, .2, 0)), (2.1, (0, .1, 0)), (GRITAR, O))}, "chest": {"rotation": chaves((0, O), (.45, (16, 0, 0)), (.7, (-12, 0, 0)), (2.1, (-12, 0, 0)), (GRITAR, O))},
        "head": {"rotation": chaves((0, O), (.45, (14, 0, 0)), *treme, (2.3, (-10, 0, 0)), (GRITAR, O))}, "core": {"position": retas((0, O), (.55, O), (.8, (0, 2.6, 0)), (1.4, (0, 3.2, 0)), (2.1, (0, 2.6, 0)), (2.45, O), (GRITAR, O)), "scale": retas((0, UM), (.55, UM), (.85, (1.15, 1.4, 1.15)), (1.2, (.95, 1.6, .95)), (1.6, (1.15, 1.35, 1.15)), (2.1, UM), (GRITAR, UM))},
        **{n: {"rotation": chaves((0, O), (.45, (-8 * z, 0, -8 * x)), (.75, (-24 * z, 0, 24 * x)), (2.1, (-20 * z, 0, 20 * x)), (2.5, O), (GRITAR, O))} for n, x, z in CANTOS},
        "arm_left": {"rotation": chaves((0, O), (.45, (20, 0, 0)), (.75, (30, 0, -44)), (2.1, (26, 0, -40)), (GRITAR, O))}, "drips": {"rotation": chaves((0, O), (.45, (-10, 0, 0)), (.8, (34, 0, 20)), (2.1, (26, 0, 16)), (GRITAR, O))},
        **{f"leg_{n}": {"rotation": chaves((0, O), (.7, (0, 0, -7 * s)), (2.1, (0, 0, -7 * s)), (GRITAR, O)), "position": chaves((0, O), (.45, (0, .5, 0)), (.7, (0, -.1, 0)), (GRITAR, O))} for n, s in LADOS}, "wave_a": anel(.75), "wave_b": anel(1.3)}
    escutar = {                                              # congela, vira a cabeça para um lado, para o outro, e se inclina para o som
        "head": {"rotation": chaves((0, O), (.25, (0, 0, 0)), (.5, (4, 44, 14)), (1.1, (4, 46, 16)), (1.4, (4, -44, -14)), (2, (4, -46, -16)), (2.3, (10, 0, 0)), (ESCUTAR, O))}, "chest": {"rotation": chaves((0, O), (.5, (4, 8, 0)), (1.1, (4, 8, 0)), (1.4, (4, -8, 0)), (2, (8, -8, 0)), (ESCUTAR, O))},
        **{n: {"rotation": chaves((0, O), (.4, O), *((.6 + .1 * k, (0, 0, (9 if k % 2 else -4) * x)) for k in range(5)), (1.5, O), *((1.6 + .1 * k, (0, 0, (9 if k % 2 else -4) * x)) for k in range(5)), (2.2, O), (ESCUTAR, O))} for n, x, _ in CANTOS},
        "arm_left": {"rotation": chaves((0, O), (.5, (-14, 0, -10)), (2, (-14, 0, -10)), (ESCUTAR, O))}}
    tapa = {                                                 # roda o corpo inteiro para dar força ao braço, e quase cai
        "body": {"rotation": chaves((0, O), (.35, (0, -34, 0)), (.55, (6, 42, 0)), (.75, (10, 52, 8)), (1, (4, 20, -10)), (1.2, (0, 0, 6)), (TAPA, O)), "position": chaves((0, O), (.35, O), (.55, (0, .3, -2)), (.8, (0, .4, -2)), (TAPA, O))}, "chest": {"rotation": chaves((0, O), (.35, (-6, -22, 0)), (.55, (10, 26, 0)), (.8, (12, 28, 0)), (TAPA, O))},
        "arm_left": {"rotation": chaves((0, O), (.35, (-60, 0, -70)), (.55, (-94, 0, -20)), (.75, (-80, 0, 10)), (1.1, (-20, 0, -30)), (TAPA, O))}, "head": {"rotation": chaves((0, O), (.35, (0, 30, 0)), (.55, (0, -34, 0)), (.8, (0, -40, -8)), (1.1, (0, 0, 10)), (TAPA, O))},
        "leg_left": {"rotation": chaves((0, O), (.5, (-26, 0, 0)), (.8, (-22, 0, 0)), (TAPA, O))}, "leg_right": {"rotation": chaves((0, O), (.5, (22, 0, 0)), (.8, (26, 0, 0)), (TAPA, O))}, "drips": {"rotation": chaves((0, O), (.35, (20, 0, 0)), (.6, (-40, 0, 20)), (1, (16, 0, 0)), (TAPA, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "gritar": gesto(GRITAR, gritar), "escutar": gesto(ESCUTAR, escutar), "tapa": gesto(TAPA, tapa)}


MOB = Mob(
    nome="golenzinho_corrompido", titulo={"pt_BR": "Golenzinho Corrompido", "en_US": "Sculk Shrieker Servant"}, corpo=corpo, movimentos=movimentos, densidade=4, estados=("calmo", "alerta"),
    faz="Vaga no escuro da cidade antiga. Quando escuta alguém, o emissor de sculk da cabeça grita e chama o Guarda (Warden).", no_estado={"gritar": "alerta"}, esconde={"calmo": ("wave_a", "wave_b")},
    acoes={"gritar": (GRITAR, "minecraft:echo_shard"), "escutar": (ESCUTAR, "minecraft:sculk_sensor"), "tapa": (TAPA, "minecraft:cobblestone")},
    melhor={"gritar": .36, "escutar": .3, "tapa": .4}, ovo=("#86857F", "#0B4A5C"), caixa=(.7, 1), limites=(2.4, 2.2, .8), longe=16, vida=16)
