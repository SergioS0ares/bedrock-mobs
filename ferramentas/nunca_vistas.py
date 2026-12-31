"""Acha as faces que ninguém vê em nenhum movimento, de nenhum lado: python ferramentas/nunca_vistas.py mob [mob ...]

O corte do dia a dia (mobs/leve.py) só pega a face enterrada em peça parada. Este sorteia centenas de poses (parado, andando, olhando para os lados e no meio
de cada ação) e, em cada uma, solta raios de cada face para todos os lados. Se nenhum raio escapa em nenhuma pose, a face sai do modelo.
O resultado fica em mobs/nunca_vistas.json, e vale até o corpo ou um movimento do mob mudar. Depois, rode python build.py."""
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.dirname(os.path.abspath(__file__))]
import previa  # noqa: E402
from mobs import MOBS, leve  # noqa: E402
from mobs.base import LADOS  # noqa: E402
from mobs.pose import Transf, espelha, osso  # noqa: E402

POSES, RAIOS = 600, 300
_k = np.arange(RAIOS) + .5
_alto, _volta = np.arccos(1 - 2 * _k / RAIOS), np.pi * (1 + 5 ** .5) * _k
DIRECOES = np.stack([np.cos(_volta) * np.sin(_alto), np.cos(_alto), np.sin(_volta) * np.sin(_alto)], 1)


def poses(mob, sorte):
    """(estado, pose): o que o jogo pode mostrar, com a emenda entre uma ação e outra."""
    for j in range(POSES):
        vida, estado, acao = sorte.uniform(0, 60), sorte.choice(mob.estados), None
        olhar = {f"target_{e}_rotation": sorte.choice((0, 0, -60, 60, sorte.uniform(-60, 60))) for e in "xy"}
        toca = {mob.parado_em(estado): vida}
        if j % 4 == 1 and not mob.travado_em(estado):
            toca[mob.anda_em(estado)] = vida
        elif j % 4 > 1 and mob.acoes:
            acao = sorte.choice(list(mob.acoes))
            estado = mob.no_estado.get(acao, estado)
            toca = {mob.parado_em(estado): vida}
        mexe = previa.pose(mob, toca, anda=sorte.uniform(0, 60), modified_move_speed=int(j % 4 == 1), **olhar)
        if acao:
            peso = sorte.choice((1, 1, 1, sorte.random()))
            for o, canais in previa.pose(mob, {acao: sorte.uniform(0, mob.acoes[acao][0])}, **olhar).items():
                for canal, v in canais.items():
                    antes = mexe.setdefault(o, {}).get(canal, [1, 1, 1] if canal == "scale" else [0, 0, 0])
                    mexe[o][canal] = [a * (1 + (b - 1) * peso) if canal == "scale" else a + b * peso for a, b in zip(antes, v)]
        yield estado, mexe


def procura(mob, faces, cubos, solidos):
    """As `faces` que nenhum raio alcança. `cubos`: os que existem neste corpo; `solidos`: os que tapam a vista."""
    corpo, falta = mob.corpo(mob.estados[0]), set(faces)
    for estado, mexe in poses(mob, random.Random(mob.nome)):
        lugar, some, onde = {}, set(mob.esconde.get(estado, ())), {}
        for o, b in enumerate(corpo):
            m = mexe.get(b["name"], {})
            gira = [x + y for x, y in zip(b.get("rotation", (0, 0, 0)), m.get("rotation", (0, 0, 0)))]
            lugar[b["name"]] = lugar.get(b.get("parent"), Transf()) @ osso(espelha(b["pivot"]), gira, m.get("position", (0, 0, 0)), m.get("scale", (1, 1, 1)))
            if b.get("parent") in some:
                some.add(b["name"])
            for i, c in enumerate(b["cubes"]):
                if b["name"] not in some and (o, i) in cubos:
                    t = lugar[b["name"]] @ osso(espelha(c.get("pivot", (0, 0, 0))), c.get("rotation", (0, 0, 0)))
                    onde[o, i] = np.array(t.r, float), np.array(t.t, float)
        tapam = []
        for q in onde.keys() & solidos:
            (x, y, z), (w, h, d) = (corpo[q[0]]["cubes"][q[1]][k] for k in ("origin", "size"))
            tapam.append((q, np.linalg.inv(onde[q][0] + np.eye(3) * 1e-9), onde[q][1], np.array((-(x + w), y, z)), np.array((-x, y + h, z + d)), w * h * d))
        tapam.sort(key=lambda s: -s[-1])                     # os maiores tapam mais: a conta acaba antes
        for quem in [q for q in falta if q[:2] in onde]:
            r, t = onde[quem[:2]]
            p, a, v, n = (np.array(k, float) for k in leve.plano(corpo[quem[0]]["cubes"][quem[1]])[quem[2]])
            sobe = np.cross(r @ v, r @ a)
            sobe *= np.sign(sobe @ (r @ n)) / (np.linalg.norm(sobe) + 1e-12)
            # com pontos colados na beira: a face de dentro de um prisma encosta na quina, e o fio dela aparece
            s, k = (x.ravel()[:, None] for x in np.meshgrid(*(np.r_[.001, np.linspace(.015, .985, int(np.clip(np.linalg.norm(e) / .6, 5, 14))), .999] for e in (a, v))))
            pontos, raios = (p + s * a + k * v) @ r.T + t + sobe * .02, DIRECOES[DIRECOES @ sobe > .02]
            livre = np.ones((len(pontos), len(raios)), bool)
            for outro, volta, t2, baixo, cima, _ in tapam:
                if outro == quem[:2]:
                    continue
                de, para = (pontos - t2) @ volta.T, raios @ volta.T
                para = np.where(abs(para) < 1e-9, 1e-9, para)
                e, f = (baixo - de)[:, None] / para[None], (cima - de)[:, None] / para[None]
                livre &= np.maximum(e, f).min(2) <= np.maximum(np.minimum(e, f).max(2), 0)
                if not livre.any():
                    break
            else:
                falta.discard(quem)
    return falta


def busca(nome):
    mob = next(m for m in MOBS if m.nome == nome)
    leve.NUNCA.pop(nome, None)                               # parte do corpo inteiro, e não do que já foi cortado
    aparecem, cubos, _, ficam, tapadas, _ = mob.planta()
    corpo = mob.corpo(mob.estados[0])
    # só tapa a vista o cubo sem furo em nenhum estado e que não perdeu a beira de chapa
    solidos = {(o, i) for o, b in enumerate(corpo) for i, c in enumerate(b["cubes"]) if not leve.beiras(c, .3) and all(mob._pintado(e)[o, i, lado].px[..., 3].all() for e in mob.estados for lado in LADOS)}
    de_longe = {(*q, lado) for q in ficam for lado in LADOS if lado not in leve.beiras(corpo[q[0]]["cubes"][q[1]], 1)} - tapadas
    solidos_longe = {q for q in solidos & ficam if not leve.beiras(corpo[q[0]]["cubes"][q[1]], 1)}
    todos = {(o, i) for o, b in enumerate(corpo) for i in range(len(b["cubes"]))}
    perto, longe = procura(mob, aparecem, todos, solidos), procura(mob, de_longe, ficam, solidos_longe)
    return nome, {"marca": leve.marca(mob), **{k: sorted([corpo[o]["name"], i, lado] for o, i, lado in v) for k, v in (("perto", perto), ("longe", longe))}}


def main(nomes):
    with ProcessPoolExecutor(max(1, min(len(nomes), (os.cpu_count() or 2) // 2, 6))) as juntos:
        achados = dict(juntos.map(busca, nomes))
    for nome, v in achados.items():
        print(f"{nome}: {len(v['perto'])} faces a menos de perto, {len(v['longe'])} de longe")
    with open(leve.ARQUIVO, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(dict(sorted({**leve.NUNCA, **achados}.items())), ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"') + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
