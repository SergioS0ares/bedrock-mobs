"""Procura, nos blocos, as faces que quase não aparecem, e guarda em mobs/pouco_vistas.json: python ferramentas/pouco_vistas.py [bloco ...]

Um bloco entra no desenho do mundo, e o jogo refaz esse pedaço do mundo a cada pulso: cada face a menos conta. Aqui saem as que, em todas as poses e vistas do melhor ângulo,
mostram menos que `blocos.POUCO` de área (1 = um pixel de um bloco comum). Rode de novo quando o corpo ou as poses de um bloco mudarem; um teste avisa."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mobs import BLOCOS, blocos, leve  # noqa: E402
from mobs.pose import espelha, osso  # noqa: E402

DIRECOES = 170
FINO = .3                    # de quanto em quanto a face é conferida antes de sair: com menos pontos, a barra que só aparece entre dois punhos sumia


def direcoes():
    """Espalhadas por igual em volta do bloco, menos as que olham bem de baixo."""
    i = np.arange(DIRECOES) + .5
    y, volta = 1 - 2 * i / DIRECOES, np.pi * (1 + 5 ** .5) * i
    r = np.sqrt(1 - y * y)
    return np.stack([np.cos(volta) * r, y, np.sin(volta) * r], 1)[y > -.6]


def mede(corpo, pose, escondidos, vistas=()):
    """{(osso, cubo, lado): a maior área que aparece dela, de qualquer lado}, numa pose. `vistas`: as que já apareceram em outra."""
    todos = []
    for b in corpo:
        for i, c in enumerate(b["cubes"] if b["name"] not in escondidos else ()):
            q = blocos._no_lugar({k: v for k, v in c.items() if k in ("origin", "size", "pivot", "rotation")}, b["pivot"], pose.get(b["name"], {}))
            t = osso(espelha(q.get("pivot", (0, 0, 0))), q.get("rotation", (0, 0, 0)))
            (ox, y, z), (w, h, d) = q["origin"], q["size"]
            todos.append(((b["name"], i), q, np.array(t.r, float), np.array(t.t, float), np.array([-(ox + w), y, z]), np.array([-ox, y + h, z + d])))
    de, sai = direcoes(), {}
    raios = [de @ r for _, _, r, *_ in todos]
    raios = [1 / np.where(abs(x) < 1e-9, 1e-9, x) for x in raios]
    for quem, q, r, t, *_ in todos:
        for lado, medidas in leve.plano(q).items():
            if (*quem, lado) in vistas:
                continue
            canto, a, b, n = (np.array(x, float) for x in medidas)
            na, nb, frente = np.linalg.norm(a), np.linalg.norm(b), de @ (r @ n)
            olha = np.flatnonzero(frente > .02)
            for passo in (3, FINO):                          # primeiro poucos pontos: quase toda face já mostra que aparece
                s, v = (x.ravel()[:, None] for x in np.meshgrid(*((np.arange(k) + .5) / k for k in (max(4, int(np.ceil(m / passo))) for m in (na, nb)))))
                p = (canto + s * a + v * b + n * .004) @ r.T + t
                livre = np.ones((len(p), len(olha)), bool)
                for (_, _, r2, t2, baixo, cima), inv in zip(todos, raios):
                    aqui = (p - t2) @ r2
                    um, dois = (baixo - aqui)[:, None] * inv[olha][None], (cima - aqui)[:, None] * inv[olha][None]
                    livre &= np.maximum(um, dois).min(2) <= np.maximum(np.minimum(um, dois).max(2), 0) + 1e-6
                    if not livre.any():
                        break
                sai[(*quem, lado)] = na * nb * (livre.mean(0) * frente[olha]).max()
                if sai[(*quem, lado)] > 2 * blocos.POUCO:
                    break
    return sai


def procura(bloco):
    corpo, maior = bloco.corpo_inteiro(), {}
    for pose, escondidos in bloco.poses():
        for q, area in mede(corpo, pose, escondidos, {q for q, a in maior.items() if a >= blocos.POUCO}).items():
            maior[q] = max(maior.get(q, 0), area)
    return {"marca": blocos.marca(bloco.corpo_inteiro(), bloco.poses()), "faces": sorted([list(q) for q, area in maior.items() if area < blocos.POUCO])}


if __name__ == "__main__":
    feito = dict(blocos.POUCO_VISTAS)
    quais = [b for b in BLOCOS if not sys.argv[1:] or b.NOME in sys.argv[1:]]
    with ThreadPoolExecutor() as juntos:
        for b, achado in zip(quais, juntos.map(procura, quais)):
            feito[b.NOME] = achado
            print(b.NOME, len(achado["faces"]))
    with open(blocos.ARQUIVO, "w", encoding="utf-8", newline="\n") as f:
        json.dump(feito, f, separators=(",", ":"))
