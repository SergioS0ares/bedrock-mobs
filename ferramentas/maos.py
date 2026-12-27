"""As contas de lugar da Sentinela Real: o giro da espada para a lâmina apontar para onde se quer, o do outro braço para a mão alcançar a espada, e a altura
em que cada peça do monte encosta no chão. Imprime as tabelas ESPADA, ESQUERDA e MONTE, para colar em mobs/sentinela_real.py depois de mexer no corpo.

Uso: python ferramentas/maos.py"""
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import previa  # noqa: E402
from mobs import sentinela_real as cv  # noqa: E402

MAO, CABO, MEIO_DA_LAMINA = (-7.5, 12.7, .05), (7.5, 10.3, 0), (7.5, 28, 1.2)      # no espaço de verdade: +x é a direita dele


def lugares(acao, t):
    return {b["name"]: (b, onde, folha) for b, onde, folha in previa.partes(cv.MOB, previa.pose(cv.MOB, {acao: t}))}


def espada(acao, t, lamina, fio, perto=(0, 0, 0)):
    """O giro, em cima do de descanso, para a lâmina apontar para `lamina` com o fio virado para `fio`. Dos jeitos de escrever o mesmo giro, o mais `perto`."""
    y = np.array(lamina, float) / np.linalg.norm(lamina)
    f = np.array(fio, float)
    f -= y * (f @ y)
    f /= np.linalg.norm(f)
    m = np.array(lugares(acao, t)["gauntlet_right"][1].r).T @ np.column_stack([np.cross(y, -f), y, -f])
    x, y, z = math.atan2(m[2, 1], m[2, 2]), math.asin(-m[2, 0]), math.atan2(m[1, 0], m[0, 0])
    voltas = [np.degrees(v) + (360 * i, 0, 360 * k) for v in ((-x, -y, z), (math.pi - x, y - math.pi, z + math.pi)) for i in (-1, 0, 1) for k in (-1, 0, 1)]
    melhor = min((v - (cv.PUNHO, 0, 0) for v in voltas), key=lambda v: abs(v - perto).sum())
    return tuple(round(float(v)) for v in melhor)


def esquerda(acao, t, alvo, chute):
    """(giro do braço, dobra do cotovelo) que põem a mão esquerda em `alvo`, um ponto da espada."""
    p = previa.pose(cv.MOB, {acao: t})
    alvo = np.array({b["name"]: o for b, o, _ in previa.partes(cv.MOB, p)}["sword"](alvo))

    def erro(v):
        p["arm_left"], p["gauntlet_left"] = {"rotation": list(v[:3])}, {"rotation": [v[3], 0, 0]}
        mao = next(o for b, o, _ in previa.partes(cv.MOB, p) if b["name"] == "gauntlet_left")(MAO)
        return np.linalg.norm(mao - alvo) + .004 * abs(v[1]) + .004 * abs(v[2]) + max(0, v[3]) + max(0, -v[3] - 125)
    melhor, passo, sorte = np.array(chute, float), 40, np.random.default_rng(1)
    menor = erro(melhor)
    while passo > .4:
        tentou = False
        for _ in range(24):
            v = melhor + sorte.normal(0, passo, 4)
            e = erro(v)
            if e < menor:
                melhor, menor, tentou = v, e, True
        passo *= 1 if tentou else .7
    print(f"  # {acao} {t}: a mão ficou a {menor:.1f} do lugar", file=sys.stderr)
    return tuple(round(float(x)) for x in melhor[:3]), (round(float(melhor[3])), 0, 0)


def monte():
    sai, filhos = {}, {}
    for b in cv.corpo():
        filhos[b["name"]] = filhos.get(b.get("parent"), None) or (b["name"] if b["name"] in cv.MONTE else None)
    todos = previa.partes(cv.MOB, previa.pose(cv.MOB, {"desmontar": 2.0}))
    for nome, (onde, gira, t0, t1) in cv.MONTE.items():
        meus = [p for p in todos if filhos[p[0]["name"]] == nome and p[0]["name"] not in ("sword", "cape", "cape_low")]
        baixo = previa.cantos(meus)[:, 1].min()
        sai[nome] = ((onde[0], round(float(onde[1] - baixo + .1), 1), onde[2]), gira, t0, t1)
    return sai


if __name__ == "__main__":
    ergue, desce = espada("golpe", .5, (0, .75, .66), (0, .66, -.75), (90, 0, 0)), espada("golpe", .72, (0, -.3, -1), (0, -1, .3), (104, 0, 0))
    cv.ESPADA["golpe"] = [(.5, ergue), (.72, desce), (1.1, espada("golpe", 1.1, (0, -.45, -1), (0, -1, .45), desce))]
    cv.ESPADA["guarda"] = espada("guarda", 1.0, (-.8, .5, -.25), (.5, .8, 0))
    cv.ESQUERDA["golpe"] = tuple(list(x) for x in zip(*[((t, a), (t, d)) for t in (.5, .72, 1.1) for a, d in [esquerda("golpe", t, CABO, (-150 if t < .6 else -60, 0, 0, -10))]]))
    (a, d) = esquerda("guarda", 1.0, MEIO_DA_LAMINA, (-60, 10, 10, -30))
    cv.ESQUERDA["guarda"] = (cv.segura(a), cv.segura(d))
    cv.MONTE.update(monte())
    cv.ESPADA["desmontar"] = espada("desmontar", 2.0, (.35, .02, -1), (1, 0, .35))
    print("ESQUERDA =", cv.ESQUERDA)
    print("ESPADA =", cv.ESPADA)
    print("MONTE =", cv.MONTE)
