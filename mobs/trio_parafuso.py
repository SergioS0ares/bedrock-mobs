"""Trio Parafuso: Porca, Parafuso e Arruela, os três golenzinhos do Rei Bigorna.

O corpo do modelo é o dos três separados. No estado `montado`, a animação de repouso leva cada um para o lugar dele no golem grande: a Porca estica as pernas, o
Parafuso enrosca no furo dela e as chaves das costas viram braços, e a Arruela é a cabeça. `S` guarda esses lugares, e juntar e separar saem dele."""
from .base import OLHAR, Mob, anel, chaves, cubo as c, dois, gesto, onda, osso, par, passo, prisma, retas, sempre
from .rei_bigorna import OURO, PRETO, VERMELHO
from .tinta import ESCURO, FERRO, FERRUGEM, FOGO, chapa, escuro, liso

CROMO = [(48, 52, 60), (74, 80, 90), (104, 111, 122), (134, 142, 152), (164, 172, 180), (194, 201, 206), (226, 230, 232)]
LADOS = (("left", 1), ("right", -1))
PORCA, PARAFUSO, ARRUELA = (13, -2), (0, 6), (-13, -4)       # onde cada um fica, em x e z

preto, ferro, vermelho = chapa(.1, None, PRETO), chapa(.45, None, FERRO), chapa(.08, None, VERMELHO, gasto=FERRO)
latao, cromo = chapa(.06, None, OURO, tom=-1, gasto=FERRUGEM), chapa(.1, None, CROMO, gasto=FERRUGEM)
tampa_preta, tampa_vermelha = liso(PRETO, 4), liso(VERMELHO, 3)


def _olho(t, x, y, w, h, zanga=0):
    """Uma cova escura com a brasa dentro; `zanga` desce o canto de dentro da pálpebra."""
    t.cor((14, 10, 12), t.caixa(x - 1, y - 1, w + 2, h + 2))
    dentro = t.x - x if zanga > 0 else x + w - 1 - t.x
    aceso = t.caixa(x, y, w, h) & (t.y >= y + dentro * abs(zanga))
    t.tons(FOGO, 3 + (t.y < y + h / 2), aceso, luz=True)


def cara_da_porca(t, lado, cubo):
    preto(t, lado, cubo)
    _olho(t, 3, 5, 4, 5, .6)
    _olho(t, t.w - 7, 5, 4, 5, -.6)
    t.cor((14, 10, 12), t.caixa(5, 13, t.w - 10, 2))
    t.cor(PRETO[5], t.caixa(5, 13, t.w - 10, 1) & (t.x % 2 == 0))


def cara_do_parafuso(t, lado, cubo):
    """Um olho maior que o outro: ele vive tonto de tanto girar."""
    ferro(t, lado, cubo)
    _olho(t, 2, 3, 4, 6)
    _olho(t, 10, 4, 3, 4)
    t.cor((14, 10, 12), t.caixa(5, 11, 6, 2))


def fenda(t, lado, cubo):
    """A cabeça do parafuso vista de cima, com a fenda em cruz."""
    tampa_vermelha(t, lado, cubo)
    x, y = abs(t.x - (t.w - 1) / 2), abs(t.y - (t.h - 1) / 2)
    cruz = (x < 1.6) & (y < 6) | (y < 1.6) & (x < 6)
    t.cor(VERMELHO[5], (x < 2.6) & (y < 7) | (y < 2.6) & (x < 7))
    t.cor(ESCURO, cruz)


def furo_da_porca(t, lado, cubo):
    t.cor((12, 10, 14), t.x >= 0)
    t.cor(PRETO[2], (t.beira() == 1) | (t.beira() == 3) & (t.x > t.w / 2))


def olhao(t, lado, cubo):
    """O olho único da Arruela: a brasa em volta e a pupila no meio."""
    t.cor((14, 10, 12), t.x >= 0)
    if lado in ("north", "south"):
        t.tons(FOGO, 2 + (t.beira() > 1) + (t.beira() > 2), t.beira() > 0, luz=True)
        t.cor((40, 12, 8), (abs(t.x - (t.w - 1) / 2) < 1.2) & (t.beira() > 2))


def _poe(ossos, onde):
    """Os mesmos ossos, em outro lugar do chão."""
    dx, dz = onde

    def anda(p): return [p[0] + dx, p[1], p[2] + dz]
    return [{**b, "pivot": anda(b["pivot"]), "cubes": [{**k, "origin": anda(k["origin"]), **({"pivot": anda(k["pivot"])} if "pivot" in k else {})} for k in b["cubes"]]} for b in ossos]


def _porca():
    return [
        osso("nut", "root", (0, 0, 0)),
        osso("nut_body", "nut", (0, 5, 0), [
            *prisma(preto, (0, 9.5, 0), 8, 9, tampa=tampa_preta, north=cara_da_porca), *[c(cromo, [-5.5, 13.8, z], [11, 1.6, 1.5]) for z in (-5.5, 4)], *dois(cromo, [4, 13.8, -4], [1.5, 1.55, 8]),
            c(furo_da_porca, [-4.1, 13.6, -4.1], [8.2, .8, 8.2])]),
        *[b for n, s in LADOS for b in (
            osso(f"nut_hip_{n}", "nut", (4 * s, 13, 0)),
            osso(f"nut_leg_{n}", f"nut_hip_{n}", (4 * s, 5, 0), [par(s, escuro(CROMO, 3), [2.6, 2, -1.4], [2.8, 11, 2.8]), par(s, preto, [1.2, 0, -5], [5.6, 3, 7.6])]),
            osso(f"nut_arm_{n}", "nut_body", (9.6 * s, 11.5, 0), [par(s, escuro(), [8.8, 6.5, -1.3], [2.2, 6, 2.6]), par(s, cromo, [8.3, 4, -1.9], [3.2, 3.2, 3.8])]))]]


CHAVE = 25                                                   # a inclinação das chaves cruzadas nas costas


def _chave(n, s):
    """Uma chave de boca. É desenhada pendurada, como braço, e a pose de descanso deita ela nas costas de boca para cima."""
    x, y, z = -4.6 * s, 4.5, 8.8 + 2.4 * (s < 0)
    return osso(f"wrench_{n}", "bolt_body", (x, y, z), [
        c(cromo, [x - 2.4, y - 2.4, z - 1.1], [4.8, 4.8, 2.2]), c(cromo, [x - 1.4, y - 14, z - .8], [2.8, 12, 1.6]), c(cromo, [x - 3.8, y - 17, z - 1.15], [7.6, 3.4, 2.3]),
        *[c(cromo, [x + a, y - 21.5, z - 1.1], [2.4, 5, 2.2]) for a in (-3.7, 1.3)]], (0, 0, (180 - CHAVE) * s))


def _parafuso():
    return [
        osso("bolt", "root", (0, 0, 0)),
        osso("bolt_body", "bolt", (0, 3, 0), [
            c(ferro, [-4, 2.5, -4], [8, 15.5, 8], north=lambda t, lado, cubo: cara_do_parafuso(t, lado, cubo)), *[c(cromo, [-4.7, y, -4.7], [9.4, 1.2, 9.4], [5, 0, 6]) for y in (3.4, 6, 8.6)],
            *prisma(vermelho, (0, 20, 0), 7.2, 5, tampa=tampa_vermelha, up=fenda), c(escuro(), [-2.4, 11.5, 3.8], [4.8, 3, 6.8])]),
        *[osso(f"bolt_leg_{n}", "bolt_body", (2.3 * s, 3.4, 0), [par(s, escuro(), [1.4, 1, -.9], [1.8, 3, 1.8]), par(s, vermelho, [.6, 0, -3.2], [3.2, 1.6, 4.8])]) for n, s in LADOS],
        *[_chave(*k) for k in LADOS]]


def _arruela():
    return [
        osso("washer", "root", (0, 0, 0)),
        osso("washer_ring", "washer", (0, 9.5, 0), anel(latao, (0, 9.5, 0), 7.5, 4.2, 3)),
        osso("washer_eye", "washer", (0, 9.5, 0), [c(escuro(), [-5, 8.9, -.6], [10, 1.2, 1.2]), c(olhao, [-2.6, 6.9, -1.7], [5.2, 5.2, 3.4])]),
        *[b for n, s in LADOS for b in (
            osso(f"washer_leg_{n}", "washer", (2.3 * s, 3.4, 0), [par(s, escuro(), [1.4, 1, -.8], [1.6, 3, 1.6]), par(s, latao, [.8, 0, -3], [3, 1.5, 4.4])]),
            osso(f"washer_arm_{n}", "washer", (7.2 * s, 9.5, 0), [par(s, escuro(), [6.8, 5.4, -.7], [1.6, 4.6, 1.4]), par(s, latao, [6.3, 3.4, -1.2], [2.6, 2.4, 2.4])], (0, 0, -14 * s)))]]


def corpo(estado="separados"):
    return [osso("root", None, (0, 0, 0)), *_poe(_porca(), PORCA), *_poe(_parafuso(), PARAFUSO), *_poe(_arruela(), ARRUELA)]


# ---------- o golem grande: quanto cada peça sai do lugar dela ----------

O, UM, SOME = (0, 0, 0), (1, 1, 1), (.05, .05, .05)
SOBE = 8                                                     # quanto as pernas da Porca esticam
S = {"nut": (-PORCA[0], 0, -PORCA[1]), "nut_body": (0, SOBE, 0), "bolt": (0, 11.5, -PARAFUSO[1]), "washer": (-ARRUELA[0], 32, -ARRUELA[1])}
BRACO = 1.3
OMBRO = {n: (14.8 * s, 14.7, -(8.8 + 2.4 * (s < 0))) for n, s in LADOS}        # do cinto das costas para o lado da cabeça sextavada
GIRO = {n: -(180 - CHAVE) * s for n, s in LADOS}
SOMEM = tuple(f"{q}_{p}_{n}" for q, p in (("bolt", "leg"), ("washer", "leg"), ("washer", "arm")) for n, _ in LADOS)
JUNTAR, SEPARAR, RODOPIO, ROLAR = 4.2, 2.6, 2.8, 3.4
VOLTA, MARCHA = 95, 24


def _mais(a, b): return tuple(x + y for x, y in zip(a, b))
def _vezes(a, k): return tuple(x * k for x in a)


def _corrida():
    """A Arruela rolando em volta dos outros dois: sai do lugar, dá a volta e volta. O disco fica sempre de lado para o centro."""
    import math
    raio, passos, sai, vira, roda = 27, 12, [(0, O), (.35, (0, 1.4, 0))], [(0, O), (.35, O)], [(0, O), (.35, O)]
    for k in range(passos + 1):
        a, t = math.radians(-90 - 360 / passos * k), .7 + (ROLAR - 1.3) * k / passos
        sai.append((t, (raio * math.cos(a) - ARRUELA[0], -2, raio * math.sin(a) + 3 - ARRUELA[1])))
        vira.append((t, (0, 360 / passos * k, 0)))
        roda.append((t, (0, 0, 1300 / passos * k)))
    fim = ROLAR - .25
    return (chaves(*sai, (fim, (0, 1.2, 0)), (ROLAR, O)), retas(*vira, (fim, (0, 360, 0)), (fim + .01, O), (ROLAR, O)), retas(*roda, (fim, (0, 0, 1440)), (fim + .01, O), (ROLAR, O)))


def movimentos():
    parado = {                                               # cada um no seu ritmo: a Porca bufa, o Parafuso balança tonto, a Arruela não para quieta
        "nut_body": {"position": [0, onda(.35, 90, 0, .1), 0], "rotation": [0, OLHAR[1], 0]}, **{f"nut_arm_{n}": {"rotation": [onda(5, 90, 40), 0, onda(4 * s, 90, 0, -6 * s)]} for n, s in LADOS},
        "bolt_body": {"rotation": [onda(2.5, 75), "math.clamp(q.target_y_rotation, -55, 55) * 0.5 + math.sin(q.anim_time * 40) * 14", onda(3.5, 52)]},
        "washer": {"position": [0, "math.abs(math.sin(q.anim_time * 230)) * 0.9", 0]}, "washer_ring": {"rotation": [0, 0, onda(24, 60)]}, "washer_eye": {"rotation": OLHAR}, **{f"washer_arm_{n}": {"rotation": [0, 0, onda(-16 * s, 230, 0, -14 * s)]} for n, s in LADOS}}
    andar = {                                                # fogem: a Porca marcha, o Parafuso vai aos pulos, e a Arruela corre com os braços para cima
        "nut": {"position": [0, f"math.abs({passo(.8, 0, VOLTA)})", 0], "rotation": [0, 0, passo(5, 0, VOLTA)]}, **{f"nut_leg_{n}": {"rotation": [passo(34 * s, 0, VOLTA), 0, 0], "position": [0, f"math.max(0, {passo(1.6 * s, -90, VOLTA)})", 0]} for n, s in LADOS}, **{f"nut_arm_{n}": {"rotation": [passo(-36 * s, 0, VOLTA), 0, 0]} for n, s in LADOS},
        "bolt": {"position": [0, f"math.abs({passo(4.5, 30, VOLTA)})", 0], "rotation": [passo(4, 60, VOLTA), 0, 0]}, "bolt_body": {"rotation": [8, 0, 0]}, **{f"bolt_leg_{n}": {"rotation": [f"math.abs({passo(1, 30, VOLTA)}) * -30 + 12", 0, 0]} for n, _ in LADOS},
        "washer": {"rotation": [6, passo(9, 0, VOLTA), passo(9, 0, VOLTA)]}, **{f"washer_leg_{n}": {"rotation": [passo(42 * s, 0, VOLTA), 0, 0], "position": [0, f"math.max(0, {passo(1.4 * s, -90, VOLTA)})", 0]} for n, s in LADOS}, **{f"washer_arm_{n}": {"rotation": [passo(20 * s, 0, VOLTA), 0, -120 * s]} for n, s in LADOS}}

    montado = {
        "nut": {"position": S["nut"]}, "nut_body": {"position": [0, onda(.5, 60, 0, SOBE), 0]}, **{f"nut_arm_{n}": {"rotation": [0, 0, onda(-4 * s, 60, 0, -36 * s)]} for n, s in LADOS},
        "bolt": {"position": [S["bolt"][0], onda(.5, 60, 0, S["bolt"][1]), S["bolt"][2]], "rotation": [0, onda(4, 40), 0]}, "washer": {"position": [S["washer"][0], onda(.5, 60, 0, S["washer"][1]), S["washer"][2]], "rotation": OLHAR}, "washer_ring": {"rotation": [0, 0, "q.anim_time * 24"]},
        **{o: {"scale": SOME} for o in SOMEM}, **{f"wrench_{n}": {"position": OMBRO[n], "rotation": [onda(3, 60, 50), 0, onda(-2 * s, 60, 0, GIRO[n] - 7 * s)], "scale": (BRACO,) * 3} for n, s in LADOS}}
    baixo = f"math.abs({passo(1, 0, MARCHA)}) * 1.6 - 0.6"
    marchar = {                                              # anda como um golem de verdade, com o corpo inteiro descendo a cada passo
        **{o: {"position": [0, baixo, 0]} for o in ("nut_body", "washer")}, "bolt": {"position": [0, baixo, 0], "rotation": [0, passo(9, 0, MARCHA), 0]}, "nut_body": {"position": [0, baixo, 0], "rotation": [0, passo(-7, 0, MARCHA), 0]},
        **{f"nut_hip_{n}": {"rotation": [passo(26 * s, 0, MARCHA), 0, 0], "position": [0, f"math.max(0, {passo(2.6 * s, -90, MARCHA)})", 0]} for n, s in LADOS}, **{f"nut_leg_{n}": {"rotation": [passo(-16 * s, 0, MARCHA), 0, 0]} for n, s in LADOS},
        **{f"wrench_{n}": {"rotation": [passo(-24 * s, 0, MARCHA), 0, 0]} for n, s in LADOS}, "washer": {"position": [0, baixo, 0], "rotation": [0, passo(-5, 0, MARCHA), 0]}}

    N, B, A = (_vezes(S[o], -1) for o in ("nut", "bolt", "washer"))
    cheio = tuple(1 / k for k in SOME)
    juntar = {                                               # começa com os três nos lugares deles: a Porca corre para o meio, o Parafuso pula, enrosca, e a Arruela sobe por último
        "nut": {"position": chaves((0, N), (.15, _mais(N, (0, .6, 0))), (.55, O), (JUNTAR, O))}, "nut_body": {"position": chaves((0, (0, -SOBE, 0)), (1.2, (0, -SOBE, 0)), (1.35, (0, -SOBE - 1.2, 0)), (1.6, (0, -SOBE, 0)), (2.75, (0, -SOBE - .8, 0)), (3.05, (0, 1, 0)), (3.2, O), (JUNTAR, O))},
        "bolt": {"position": chaves((0, B), (.5, B), (.95, (0, 9, 3)), (1.25, (0, 3, 0)), (1.35, (0, 2, 0)), (2.1, (0, -SOBE, 0)), (2.75, (0, -SOBE - .8, 0)), (3.05, (0, 1, 0)), (3.2, O), (JUNTAR, O)), "rotation": retas((0, O), (.55, O), (2.1, (0, -1440, 0)), (2.11, O), (JUNTAR, O))},
        "washer": {"position": chaves((0, A), (1.6, A), (1.75, _mais(A, (0, -.4, 0))), (2.05, (-6, 1, -3)), (2.3, (0, -SOBE + 1, 0)), (2.4, (0, -SOBE, 0)), (2.75, (0, -SOBE - .8, 0)), (3.05, (0, 1, 0)), (3.2, O), (JUNTAR, O))}, "washer_eye": {"scale": chaves((0, UM), (3.1, UM), (3.4, (1.35, 1.35, 1.35)), (3.8, UM), (JUNTAR, UM))},
        **{o: {"scale": retas((0, cheio), (a, cheio), (a + .25, UM), (JUNTAR, UM))} for o in SOMEM for a in ((.9,) if o.startswith("bolt") else (2.1,))},
        **{f"wrench_{n}": {"position": chaves((0, _vezes(OMBRO[n], -1)), (2.7, _vezes(OMBRO[n], -1)), (3.1, O), (JUNTAR, O)), "scale": chaves((0, (1 / BRACO,) * 3), (2.7, (1 / BRACO,) * 3), (3.1, UM), (JUNTAR, UM)),
                           "rotation": retas((0, (0, 0, -GIRO[n] + 7 * s)), (2.7, (0, 0, -GIRO[n] + 7 * s)), (3.05, (0, 0, 244 * s)), (3.2, (0, 0, 232 * s)), (3.5, (0, 0, 244 * s)), (3.85, (0, 0, 360 * s)), (3.86, O), (JUNTAR, O))} for n, s in LADOS}, **{f"nut_arm_{n}": {"rotation": chaves((0, (0, 0, 30 * s)), (1, (0, 0, -90 * s)), (2.6, (0, 0, -90 * s)), (3.1, O), (JUNTAR, O))} for n, s in LADOS}}
    separar = {                                              # desmonta de cima para baixo, e cada um pula para o seu canto
        "nut": {"position": chaves((0, S["nut"]), (1.5, S["nut"]), (1.95, (0, .8, 0)), (2.1, O), (SEPARAR, O))}, "nut_body": {"position": chaves((0, (0, SOBE, 0)), (.3, O), (.4, (0, -.8, 0)), (.55, O), (SEPARAR, O))},
        "washer": {"position": chaves((0, S["washer"]), (.3, _mais(S["washer"], (0, -SOBE, 0))), (.55, (7, 34, 2)), (.95, (0, -.4, 0)), (1.1, (0, 1.5, 0)), (1.25, O), (SEPARAR, O)), "rotation": chaves((0, O), (.45, O), (.7, (-20, 0, 0)), (.95, (10, 0, 0)), (1.2, O), (SEPARAR, O))},
        "bolt": {"position": chaves((0, S["bolt"]), (.3, _mais(S["bolt"], (0, -SOBE, 0))), (.6, _mais(S["bolt"], (0, -SOBE, 0))), (1.15, _mais(S["bolt"], (0, 5, 0))), (1.4, (0, 12, -2)), (1.7, (0, -.4, 0)), (1.85, (0, 1, 0)), (2, O), (SEPARAR, O)), "rotation": retas((0, O), (.6, O), (1.6, (0, 1080, 0)), (1.61, O), (SEPARAR, O))},
        "bolt_body": {"rotation": chaves((0, O), (1.7, O), (1.95, (0, 0, 12)), (2.2, (0, 0, -9)), (2.4, (0, 0, 4)), (SEPARAR, O))}, **{o: {"scale": retas((0, SOME), (a, SOME), (a + .25, UM), (SEPARAR, UM))} for o in SOMEM for a in ((1.2,) if o.startswith("bolt") else (.4,))},
        **{f"wrench_{n}": {"position": chaves((0, OMBRO[n]), (.4, O), (SEPARAR, O)), "scale": chaves((0, (BRACO,) * 3), (.4, UM), (SEPARAR, UM)), "rotation": chaves((0, (0, 0, GIRO[n] - 7 * s)), (.4, O), (SEPARAR, O))} for n, s in LADOS}}
    rodopio = {                                              # abre as chaves e gira o Parafuso inteiro, com a Porca firme embaixo
        "bolt": {"rotation": retas((0, O), (.5, (0, 50, 0)), (.8, (0, -60, 0)), (2.2, (0, -1440, 0)), (2.45, (0, -1470, 0)), (2.7, (0, -1440, 0)), (2.71, O), (RODOPIO, O))}, "nut_body": {"rotation": chaves((0, O), (.5, (0, -16, 0)), (.9, (0, 14, 0)), (2.2, (0, 10, 0)), (RODOPIO, O))},
        **{f"wrench_{n}": {"rotation": chaves((0, O), (.5, (-20, 0, -40 * s)), (.9, (0, 0, -78 * s)), (2.2, (0, 0, -80 * s)), (RODOPIO, O))} for n, s in LADOS}, "washer": {"rotation": chaves((0, O), (.5, (6, 24, 0)), (.9, (-6, -10, 8)), (1.3, (-6, 10, -8)), (1.7, (-6, -10, 8)), (2.2, O), (RODOPIO, O))},
        **{f"nut_hip_{n}": {"rotation": chaves((0, O), (.5, (0, 0, -9 * s)), (2.2, (0, 0, -9 * s)), (RODOPIO, O))} for n, s in LADOS}, **{f"nut_leg_{n}": {"rotation": chaves((0, O), (.5, (0, 0, 9 * s)), (2.2, (0, 0, 9 * s)), (RODOPIO, O))} for n, s in LADOS}}
    anda, vira, roda = _corrida()
    rolar = {                                                # recolhe as pernas e corre em volta dos irmãos, que acompanham com os olhos
        "washer": {"position": anda, "rotation": vira}, "washer_ring": {"rotation": roda}, "washer_eye": {"rotation": roda}, **{o: {"scale": retas((0, UM), (.3, UM), (.5, SOME), (ROLAR - .4, SOME), (ROLAR - .2, UM), (ROLAR, UM))} for o in SOMEM if o.startswith("washer")},
        "nut_body": {"rotation": chaves((0, O), (.7, (0, 40, 0)), (1.5, (0, -50, 0)), (2.2, (0, 50, 0)), (2.9, (0, 40, 0)), (ROLAR, O))}, "bolt_body": {"rotation": chaves((0, O), (.7, (6, 10, 0)), (1.3, (0, 90, 8)), (1.9, (-4, 180, -8)), (2.5, (0, 270, 8)), (2.95, (0, 360, 0)), (3.2, (0, 360, 0)), (3.21, O), (ROLAR, O))}, **{f"nut_arm_{n}": {"rotation": chaves((0, O), (.7, (0, 0, -120 * s)), (2.9, (0, 0, -120 * s)), (ROLAR, O))} for n, s in LADOS}}
    return {"parado": sempre(parado), "andar": sempre(andar), "montado": sempre(montado), "marchar": sempre(marchar), "juntar": gesto(JUNTAR, juntar), "rodopio": gesto(RODOPIO, rodopio), "separar": gesto(SEPARAR, separar), "rolar": gesto(ROLAR, rolar)}


MOB = Mob(
    nome="trio_parafuso", titulo={"pt_BR": "Trio Parafuso", "en_US": "Bolt Trio"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("separados", "montado"), repouso={"montado": "montado"}, passeio={"montado": "marchar"},
    faz="Porca, Parafuso e Arruela, os ajudantes do Rei Bigorna. Sozinhos fogem de você; juntos, se encaixam e viram um golem grande.", no_estado={"juntar": "montado", "rodopio": "montado"},
    acoes={"juntar": (JUNTAR, "minecraft:iron_nugget"), "rodopio": (RODOPIO, "minecraft:iron_axe"), "separar": (SEPARAR, "minecraft:gold_nugget"), "rolar": (ROLAR, "minecraft:slime_ball")},
    melhor={"juntar": .38, "rodopio": .55, "separar": .3, "rolar": .3}, ovo=("#48484E", "#F4C442"), caixa=(2.2, 1.5), limites=(6, 5, 1.9), vida=30)
