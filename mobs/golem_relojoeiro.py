"""Golem Relojoeiro: um cavalheiro de cobre com um relógio no peito, pêndulo na barriga e chave de corda nas costas. Perto dele o tempo anda mais rápido.

Os estados são as pinturas do cobre: `novo`, `acelerado` (o mostrador aceso) e `oxidado`, quando ele verdeja e trava na pose `POSE` até alguém passar cera."""
import numpy as np

from .base import OLHAR, Mob, chaves, cubo as c, detalhe, dois, gesto, onda, osso, par, passo, retas, sempre, silhueta
from .tinta import campo, escuro, onde

COBRE = [(84, 38, 26), (124, 58, 40), (162, 80, 54), (190, 102, 70), (212, 126, 90), (234, 160, 122), (252, 204, 170)]
VERDE = [(26, 62, 54), (40, 88, 76), (56, 114, 98), (74, 140, 119), (98, 166, 140), (130, 192, 164), (174, 220, 196)]
LATAO = [(104, 66, 18), (150, 98, 26), (196, 138, 40), (226, 174, 62), (246, 208, 104), (255, 236, 164)]
ESMALTE = [(150, 136, 106), (196, 182, 148), (226, 214, 182), (242, 234, 208), (252, 248, 232)]
HORA = [(232, 150, 40), (252, 200, 84), (255, 232, 150), (255, 250, 220)]
NEGRO = (26, 20, 22)
LADOS = (("left", 1), ("right", -1))
CENTRO, RAIO = 29, 6.7                                       # o mostrador


def cobre(estado, tom=0, corte=True):
    """Chapa de cobre. A oxidação sai pelo lugar no corpo: começa em pintas nas beiras e, no `oxidado`, sobra só um resto de cobre."""
    velho = estado == "oxidado"

    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a, m = campo(x, y, z, 2.8), campo(x, y, z, 2.1, 9)
        i = 2 + tom + (a > .4) + (a > .64) + (lado == "up") - (lado == "down")
        if min(t.w, t.h) >= 8:
            i = i + (((t.x + t.y) % 17 < 3) & (a > .45))
        t.tons(COBRE, i)
        t.moldura(COBRE)
        verde = m > (.3 if velho else .76)
        t.tons(VERDE, i + (lado == "up"), verde)
        t.cor(VERDE[0] if velho else COBRE[0], (t.beira() == 0) & (min(t.w, t.h) >= 4))
        if corte and min(t.w, t.h) >= 12:                    # o risco do bloco de cobre cortado
            t.cor((VERDE if velho else COBRE)[1], (t.y == t.h // 2) & (t.beira() > 1))
    return pinta


def latao(estado, tom=0):
    def pinta(t, lado, cubo):
        x, y, z = onde(t, lado, cubo)
        a = campo(x, y, z, 1.8, 3)
        t.tons(LATAO, 1 + tom + (a > .36) + (a > .6) + (lado == "up") - (lado == "down") - (estado == "oxidado"))
        if min(t.w, t.h) >= 4:
            t.cor(LATAO[0], t.beira() == 0)
        if estado == "oxidado":
            t.tons(VERDE, 2 + (a > .5), campo(x, y, z, 1.6, 9) > .62)
    return pinta


def mostrador(estado):
    """O mostrador de esmalte com doze riscos, em volta dele o aro de latão, e fora do aro o cobre."""
    fora, aro = cobre(estado, 0, False), latao(estado)

    def pinta(t, lado, cubo):
        fora(t, lado, cubo)
        x, y, _ = onde(t, lado, cubo)
        y = y - CENTRO
        r, hora = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 30
        guarda = t.px.copy()
        aro(t, lado, cubo)
        t.px[r >= RAIO + .9] = guarda[r >= RAIO + .9]
        a = campo(x, y, y, 1.7, 4)
        dentro = r < RAIO - .15
        if estado == "acelerado":
            t.tons(HORA, 2 + (r < 4.6) - (r > 6) + (a > .6), dentro, luz=True)
        else:
            t.tons(ESMALTE, 3 + (r < 3.4) - (r > 5.9) - (a < .34) - (estado == "oxidado") * (1 + (a > .55)), dentro)
        t.cor(LATAO[0], (r >= RAIO - .15) & (r < RAIO + .15))
        perto = np.minimum(hora, 30 - hora) * r * np.pi / 180
        grande = (np.minimum(abs(x), abs(y)) < .5) & (r > 4.4)
        t.cor(NEGRO, dentro & (r < 6.1) & (grande | (perto < .3) & (r > 5.1)))
        if estado == "oxidado":                              # o esmalte rachou
            t.cor(ESMALTE[0], dentro & (abs(x * .8 + y * .5 - 1.4 + (a - .5) * 3) < .26) & (y > -2))
    return pinta


def vao(t, lado, cubo):
    """O fundo da caixa do pêndulo, forrado de veludo."""
    a = t.ruido(3)
    t.tons([(44, 18, 26), (62, 26, 36), (82, 36, 46)], (a > .4) + (a > .66) * 1)


def rosto(estado):
    """O olho direito é uma conta de vidro; o esquerdo fica atrás da lupa, que é uma peça de verdade."""
    base = cobre(estado, 1, False)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        x, y, _ = onde(t, lado, cubo)
        olho = (x < -1) & (x > -3.1) & (y > 41) & (y < 43.4)
        t.cor(NEGRO, olho)
        if estado == "oxidado":
            t.cor(LATAO[1], olho & (y < 41.6))
        else:
            t.tons(HORA, 2 + (y > 42.4), olho & (x < -1.4) & (x > -2.8) & (y > 41.4) & (y < 43), luz=True)
        t.cor(COBRE[0], (x < -.8) & (x > -3.4) & (abs(y - 44.1) < .3))
    return pinta


def lente(estado):
    def pinta(t, lado, cubo):
        latao(estado, 1)(t, lado, cubo)
        if lado == "north":
            dentro = t.beira() > 0
            if estado == "oxidado":
                t.cor(VERDE[1], dentro)
            else:
                t.tons(HORA, 1 + (t.beira() > 1) + (t.x + t.y < 5), dentro, luz=True)
    return pinta


def chapeu(estado):
    """A cartola, com a fita de veludo."""
    base = cobre(estado, -1, False)

    def pinta(t, lado, cubo):
        base(t, lado, cubo)
        if lado not in ("up", "down"):
            t.tons([(60, 20, 30), (92, 32, 44), (124, 46, 58)], 1 + (t.y == t.h - 5), (t.y >= t.h - 5) & (t.y < t.h - 1))
            if lado == "north":
                t.tons(LATAO, 3 + (t.beira() > 1), (abs(t.x - (t.w - 1) / 2) < 2) & (t.y >= t.h - 5) & (t.y < t.h - 1))
    return pinta


def corpo(estado="novo"):
    k, claro, l, eixo = cobre(estado), cobre(estado, 1, False), latao(estado), escuro(LATAO, 1)

    def dente(cx, cy, cz, raio, grosso):
        """Uma engrenagem: dois quadrados cruzados e o miolo."""
        return [silhueta(c(l, [cx - grosso / 2 - .06 * i, cy - raio, cz - raio], [grosso + .12 * i, 2 * raio, 2 * raio], [45 * i, 0, 0] if i else None, [cx, cy, cz])) for i in (0, 1)]
    return [
        osso("root", None, (0, 0, 0)),
        osso("body", "root", (0, 13, 0), [c(claro, [-5, 11.4, -3.4], [10, 3.4, 6.8]), c(vao, [-4, 14.7, 1.4], [8, 7, 1.6]), *dois(k, [3.4, 14.7, -3], [2, 6.8, 6.2]), silhueta(c(l, [-5.7, 14, -3.7], [11.4, 1, 7.4]))]),
        osso("pendulum", "body", (0, 21, -.6), [c(eixo, [-.4, 16.6, -.9], [.8, 4.8, .6]), silhueta(c(l, [-1.5, 14.9, -1.3], [3, 3, 1.3]))]),
        *[osso(f"tail_{n}", "body", (2.7 * s, 13.6, 3.2), [par(s, k, [.3, 4.4, 3.3], [4.8, 9.6, 1.1])], (10, 0, -4 * s)) for n, s in LADOS],
        osso("torso", "body", (0, 21, 0), [
            c(k, [-9, CENTRO - 5, -4], [18, 10, 8]), c(k, [-7.6, CENTRO - 7.6, -4.4], [15.2, 15.2, 8.6], north=mostrador(estado)), c(k, [-5, CENTRO - 9, -4.2], [10, 18, 8.3]), detalhe(c(l, [-2.4, CENTRO - 2.4, 4], [4.8, 4.8, .9]))]),
        osso("hand_hour", "torso", (0, CENTRO, -4.9), [silhueta(c(liso_negro, [-.7, CENTRO - .7, -5.1], [1.4, 4.4, .5]))], (0, 0, 60)), osso("hand_minute", "torso", (0, CENTRO, -5.4), [silhueta(c(liso_negro, [-.45, CENTRO - .6, -5.55], [.9, 6.2, .4])), detalhe(c(l, [-.8, CENTRO - .8, -5.9], [1.6, 1.6, .5]))]),
        osso("key", "torso", (0, CENTRO, 6), [c(eixo, [-.9, CENTRO - .9, 4.6], [1.8, 1.8, 4.2]), *[silhueta(p) for p in dois(l, [.7, CENTRO - 3, 7.4], [4.8, 6, 1.4], north=alca, south=alca)]]),
        osso("head", "torso", (0, 38, 0), [
            c(eixo, [-1.7, 37.4, -1.7], [3.4, 2, 3.4]), c(claro, [-4, 39, -3.8], [8, 6.4, 7.6], north=rosto(estado)), c(lente(estado), [.7, 40.6, -6], [3, 3, 2.4]), detalhe(c(l, [3.6, 41.6, -4.4], [.8, .8, 5])),
            *[silhueta(p) for p in dois(liso_negro, [.1, 39.9, -4.6], [4.4, 1, .9], (0, 0, 16), (0, 40.4, -4.2))], *[detalhe(p) for p in dois(liso_negro, [3.7, 40.6, -4.55], [1, 1.5, .8], (0, 0, 16), (0, 40.4, -4.2))]]),
        osso("hat", "head", (0, 45, 0), [c(claro, [-5.6, 44.9, -5.4], [11.2, 1, 10.8]), c(chapeu(estado), [-3.8, 45.8, -3.6], [7.6, 6.2, 7.2]), silhueta(c(l, [-.5, 51.9, -.5], [1, 4, 1])), silhueta(c(l, [-1.2, 55.6, -1.2], [2.4, 2.4, 2.4]))], (0, 0, -5)),
        *[b for n, s in LADOS for b in (
            osso(f"leg_{n}", "body", (3.2 * s, 12, 0), [par(s, eixo, [2.1, 6.8, -1.1], [2.2, 5.6, 2.2])]),
            osso(f"shin_{n}", f"leg_{n}", (3.2 * s, 6.8, 0), [*dente(3.2 * s, 6.8, 0, 1.7, 2.6), par(s, k, [1.7, 1.8, -1.6], [3, 4.6, 3.2])]),
            osso(f"foot_{n}", f"shin_{n}", (3.2 * s, 2, 0), [par(s, claro, [1.1, 0, -5], [4.2, 2.1, 7.4]), detalhe(par(s, l, [1.5, 2, -3], [3.4, .8, 1.6]))]))],
        *[b for n, s in LADOS for b in (
            osso(f"arm_{n}", "torso", (10.6 * s, 33.4, 0), [par(s, claro, [8.8, 31, -2.6], [4, 5, 5.2]), par(s, eixo, [9.6, 24.6, -1.1], [2.2, 6.6, 2.2])], (0, 0, -9 * s)),
            osso(f"gear_{n}", f"arm_{n}", (10.7 * s, 23.8, 0), dente(10.7 * s, 23.8, 0, 1.9, 3)),
            osso(f"forearm_{n}", f"arm_{n}", (10.7 * s, 23.8, 0), [par(s, k, [9, 16.4, -1.7], [3.4, 6.4, 3.4]), silhueta(par(s, l, [8.6, 15.6, -2.1], [4.2, 1.2, 4.2]))], (-16, 0, 6 * s)),
            osso(f"hand_{n}", f"forearm_{n}", (10.7 * s, 15.6, 0), [par(s, luva, [9.1, 12.8, -1.7], [3.2, 3, 3.4])]))],
        # a pinça na mão direita, o relógio de bolso na esquerda
        osso("tweezers", "hand_right", (-10.7, 13, 0), [silhueta(par(-1, l, [9.3, 8.4, -.6], [.9, 4.8, 1.2], (0, 0, -5))), silhueta(par(-1, l, [11.2, 8.4, -.6], [.9, 4.8, 1.2], (0, 0, 5)))]),
        osso("watch", "hand_left", (10.7, 13, 0), [detalhe(par(1, eixo, [10.4, 9.2, -.3], [.6, 4, .6])), silhueta(par(1, l, [8.8, 5.6, -.8], [3.8, 3.8, 1.6], north=reloginho, south=reloginho))], (16, 0, 3))]


def liso_negro(t, lado, cubo):
    t.tons([NEGRO, (44, 34, 38), (70, 56, 60)], 0 + (lado == "up") + (t.grao() > .8))


def luva(t, lado, cubo):
    t.tons(ESMALTE, 2 + (t.ruido(2) > .4) + (lado == "up") - (lado == "down"))
    t.cor(ESMALTE[0], t.beira() == 0)
    if lado == "north":
        t.cor(ESMALTE[0], (t.x % 2 == 0) & (t.y > 2))


def alca(t, lado, cubo):
    """A asa da chave: latão com o furo escuro."""
    latao("novo")(t, lado, cubo)
    t.cor(NEGRO, t.beira() >= 3)


def reloginho(t, lado, cubo):
    latao("novo")(t, lado, cubo)
    t.cor(ESMALTE[3], t.beira() >= 1)
    meio = (t.w // 2, t.h // 2)
    t.cor(NEGRO, (t.x == meio[0]) & (t.y <= meio[1]) & (t.y > 1) | (t.y == meio[1]) & (t.x >= meio[0]) & (t.x < t.w - 2))


ACELERAR, DAR_CORDA, OXIDAR, ENCERAR = 3.8, 3.0, 2.6, 3.6
O, UM = (0, 0, 0), (1, 1, 1)
# travado no meio de uma reverência, com os braços caídos
POSE = {"body": {"position": (0, -.6, 0)}, "torso": {"rotation": (20, 8, 4)}, "head": {"rotation": (16, -10, 9)}, "hat": {"rotation": (8, 0, 9)}, "arm_left": {"rotation": (-34, 0, 4)}, "arm_right": {"rotation": (-20, 0, -4)}, "forearm_left": {"rotation": (-34, 0, 0)},
        "forearm_right": {"rotation": (-8, 0, 0)}, "leg_left": {"rotation": (-10, 0, 0), "position": (0, .5, 0)}, "shin_left": {"rotation": (16, 0, 0)}, "foot_left": {"rotation": (-6, 0, 0)}, "leg_right": {"rotation": (6, 0, 0), "position": (0, .5, 0)}, "foot_right": {"rotation": (-6, 0, 0)}, "watch": {"rotation": (48, 0, 0)}, "pendulum": {"rotation": (0, 0, 14)}}


def _vezes(v, k): return tuple(a * k for a in v)


def movimentos():
    tique = "(math.sin(q.anim_time * 180) > 0 ? 1 : -1)"     # de um segundo em um segundo, de uma vez, como ponteiro
    parado = {
        "hand_minute": {"rotation": [0, 0, "math.floor(q.anim_time) * 6"]}, "hand_hour": {"rotation": [0, 0, "q.anim_time * 0.5"]}, "pendulum": {"rotation": [0, 0, onda(20, 180)]}, "key": {"rotation": [0, 0, "math.floor(q.anim_time) * 15"]},
        **{f"gear_{n}": {"rotation": [f"math.floor(q.anim_time * 2) * {22.5 * s}", 0, 0]} for n, s in LADOS}, "torso": {"rotation": [onda(.8, 60), 0, 0]}, "head": {"rotation": [OLHAR[0], OLHAR[1], f"{tique} * 2.5"]}, "watch": {"rotation": [onda(4, 90), 0, onda(14, 180)]},
        "arm_left": {"rotation": [onda(1.5, 60, 40), 0, 0]}, "arm_right": {"rotation": [onda(1.5, 60, 40), 0, 0]}, "tweezers": {"scale": [f"{tique} * 0.06 + 1", 1, 1]}}
    volta = 48
    andar = {                                                # passo de cavalheiro: joelho alto, corpo reto, e o relógio balançando
        "body": {"position": [0, f"math.abs({passo(.9, 0, volta)}) - 0.3", 0], "rotation": [0, passo(4, 0, volta), 0]}, "torso": {"rotation": [-3, passo(-7, 0, volta), 0]}, **{f"leg_{n}": {"rotation": [passo(30 * s, 0, volta), 0, 0]} for n, s in LADOS},
        **{f"shin_{n}": {"rotation": [f"math.max(0, {passo(52 * s, -90, volta)})", 0, 0]} for n, s in LADOS}, **{f"foot_{n}": {"rotation": [passo(-12 * s, 0, volta), 0, 0]} for n, s in LADOS}, **{f"arm_{n}": {"rotation": [passo(-22 * s, 0, volta), 0, 0]} for n, s in LADOS},
        **{f"tail_{n}": {"rotation": [f"math.abs({passo(16, 0, volta)})", 0, 0]} for n, _ in LADOS}, "watch": {"rotation": [passo(24, 60, volta), 0, 0]}}
    giro = lambda voltas, ini, fim: retas((0, O), (ini, O), (ini + .3, (0, 0, voltas * 20)), (fim, (0, 0, voltas * 360)), (fim + .01, O), (ACELERAR, O))
    acelerar = {                                             # abre os braços, e o relógio inteiro dispara
        "hand_minute": {"rotation": giro(9, .5, 3.2)}, "hand_hour": {"rotation": giro(2, .5, 3.2)}, "key": {"rotation": giro(-5, .5, 3.2)}, "pendulum": {"rotation": chaves((0, O), *[(.5 + .12 * k, (0, 0, 24 if k % 2 else -24)) for k in range(22)], (3.3, O), (ACELERAR, O))},
        **{f"gear_{n}": {"rotation": retas((0, O), (.5, O), (3.2, (1440 * s, 0, 0)), (3.21, O), (ACELERAR, O))} for n, s in LADOS}, "torso": {"rotation": chaves((0, O), (.4, (10, 0, 0)), (.8, (-10, 0, 0)), (3, (-8, 0, 0)), (ACELERAR, O)), "scale": chaves((0, UM), (.8, (1.05, 1.05, 1.05)), *[(1 + .24 * k, (1.02, 1.02, 1.02) if k % 2 else (1.07, 1.07, 1.07)) for k in range(9)], (3.3, UM), (ACELERAR, UM))},
        **{f"arm_{n}": {"rotation": chaves((0, O), (.4, (-10, 0, 0)), (.8, (-30, 0, -96 * s)), (1.6, (-26, 0, -104 * s)), (2.4, (-30, 0, -96 * s)), (3, (-26, 0, -100 * s)), (ACELERAR, O))} for n, s in LADOS}, **{f"forearm_{n}": {"rotation": chaves((0, O), (.8, (-14, 0, -40 * s)), (3, (-14, 0, -40 * s)), (ACELERAR, O))} for n, s in LADOS},
        "head": {"rotation": chaves((0, O), (.4, (12, 0, 0)), (.8, (-14, 0, 0)), (3, (-12, 0, 0)), (ACELERAR, O))}, "hat": {"position": chaves((0, O), (.7, O), (1, (0, 4.5, 0)), (1.3, (0, 3, 0)), *[(1.5 + .2 * k, (0, 4 if k % 2 else 2.6, 0)) for k in range(7)], (3.1, O), (ACELERAR, O)), "rotation": retas((0, O), (.8, O), (3.0, (0, 720, 0)), (3.01, O), (ACELERAR, O))}}
    corda = {                                                # leva a mão às costas e dá três voltas na chave; em cada uma ele fica mais reto
        "arm_right": {"rotation": chaves((0, O), (.5, (64, 0, -14)), *[p for k in range(3) for p in ((.7 + .5 * k, (66, 0, -20)), (.95 + .5 * k, (70, 0, -8)))], (2.4, (60, 0, -10)), (DAR_CORDA, O))}, "forearm_right": {"rotation": chaves((0, O), (.5, (-30, 0, -50)), (2.3, (-30, 0, -50)), (DAR_CORDA, O))},
        "key": {"rotation": retas((0, O), *[p for k in range(3) for p in ((.7 + .5 * k, (0, 0, 120 * k)), (.98 + .5 * k, (0, 0, 120 * k + 120)))], (2.4, (0, 0, 360)), (2.41, O), (DAR_CORDA, O))}, "torso": {"rotation": chaves((0, O), (.5, (14, -12, 0)), *[(.95 + .5 * k, (9 - 6 * k, -12, 0)) for k in range(3)], (2.4, (-8, 0, 0)), (DAR_CORDA, O))},
        "head": {"rotation": chaves((0, O), (.5, (10, 30, 0)), (2, (0, 34, 0)), (2.4, (-10, 0, 0)), (DAR_CORDA, O))}, "hat": {"position": chaves((0, O), *[p for k in range(3) for p in ((.9 + .5 * k, O), (1 + .5 * k, (0, 1.6, 0)), (1.15 + .5 * k, O))], (DAR_CORDA, O))}, "pendulum": {"rotation": chaves((0, O), *[(.6 + .2 * k, (0, 0, (6 + 2 * k) * (1 if k % 2 else -1))) for k in range(9)], (2.6, O), (DAR_CORDA, O))}}
    # vai parando aos trancos: a cada tique anda menos
    trancos = [(.3, -1), (.42, -.8), (.8, -.78), (.94, -.52), (1.35, -.5), (1.5, -.2), (1.9, -.18), (2.05, .08), (2.25, 0)]
    oxidar = {o: {canal: chaves((0, _vezes(v, -1)), *[(t, _vezes(v, k)) for t, k in trancos], (OXIDAR, O)) for canal, v in canais.items()} for o, canais in POSE.items()}
    ruge = [(.2 + .15 * k, 1 + .07 * (1 if k % 2 else -1)) for k in range(6)]
    encerar = {o: {canal: chaves((0, v), *[(t, _vezes(v, k)) for t, k in ruge], (1.5, _vezes(v, -.25)), (1.75, O), (ENCERAR, O)) for canal, v in canais.items()} for o, canais in POSE.items()}
    encerar |= {                                             # destrava, estica o corpo, e tira a cartola para agradecer
        "arm_right": {"rotation": chaves((0, POSE["arm_right"]["rotation"]), (1.1, POSE["arm_right"]["rotation"]), (1.6, (-40, 0, 20)), (2, (-146, 0, -10)), (2.3, (-146, 0, -10)), (2.7, (-60, 0, 40)), (3.1, (-120, 0, -4)), (ENCERAR, O))}, "forearm_right": {"rotation": chaves((0, POSE["forearm_right"]["rotation"]), (1.1, POSE["forearm_right"]["rotation"]), (2, (-60, 0, -24)), (2.3, (-60, 0, -24)), (2.7, (-40, 0, 0)), (3.1, (-60, 0, -24)), (ENCERAR, O))},
        "hat": {"position": chaves((0, O), (2.2, O), (2.7, (-10, -11, -18)), (2.9, (-4, -2.5, -13)), (3.2, O), (ENCERAR, O)), "rotation": chaves((0, POSE["hat"]["rotation"]), (1.1, POSE["hat"]["rotation"]), (1.6, O), (2.2, O), (2.7, (-50, 0, 20)), (2.9, (-50, 0, 20)), (3.2, O), (ENCERAR, O))},
        "torso": {"rotation": chaves((0, POSE["torso"]["rotation"]), *[(t, _vezes(POSE["torso"]["rotation"], k)) for t, k in ruge], (1.5, (-12, 0, 0)), (2.1, O), (2.7, (24, 0, 0)), (2.9, (24, 0, 0)), (3.2, O), (ENCERAR, O))}}
    return {"parado": sempre(parado), "andar": sempre(andar), "travado": sempre(POSE), "acelerar": gesto(ACELERAR, acelerar), "dar_corda": gesto(DAR_CORDA, corda), "oxidar": gesto(OXIDAR, oxidar), "encerar": gesto(ENCERAR, encerar)}


MOB = Mob(
    nome="golem_relojoeiro", titulo={"pt_BR": "Golem Relojoeiro", "en_US": "Clockmaker Golem"}, corpo=corpo, movimentos=movimentos, densidade=2, estados=("novo", "acelerado", "oxidado"), repouso={"oxidado": "travado"},
    faz="Perto dele a plantação e a fornalha andam mais rápido. Com o tempo o cobre verdeja e ele trava, até alguém passar cera.", no_estado={"acelerar": "acelerado", "oxidar": "oxidado"},
    acoes={"acelerar": (ACELERAR, "minecraft:clock"), "dar_corda": (DAR_CORDA, "minecraft:copper_ingot"), "oxidar": (OXIDAR, "minecraft:water_bucket"), "encerar": (ENCERAR, "minecraft:honeycomb")},
    melhor={"acelerar": .45, "dar_corda": .4, "oxidar": .95, "encerar": .77}, ovo=("#BE6646", "#F6D068"), caixa=(1.1, 3.1), limites=(5, 6.5, 2.2), vida=40)
