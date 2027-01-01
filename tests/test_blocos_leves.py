"""Os blocos ficam leves sem mudar de cara: as faces tiradas quase não aparecem, e ligado ou não eles custam pouco."""
import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_mobs import previa  # noqa: E402
from mobs import BLOCOS, blocos  # noqa: E402
from mobs import bloco_britadeira, pulsador  # noqa: E402

cada = pytest.mark.parametrize("bloco", BLOCOS, ids=lambda b: b.NOME)


@cada
def test_a_busca_esta_em_dia(bloco):
    assert blocos.POUCO_VISTAS[bloco.NOME]["marca"] == blocos.marca(bloco.corpo_inteiro(), bloco.poses()), f"rode: python ferramentas/pouco_vistas.py {bloco.NOME}"


@cada
def test_o_que_saiu_quase_nao_aparece(bloco):
    """Com as faces tiradas pintadas de magenta, nenhuma vista mostra mais que um risquinho delas."""
    fora = {tuple(q) for q in blocos.POUCO_VISTAS[bloco.NOME]["faces"]}
    folha = np.array([[(0, 160, 0, 255), (255, 0, 255, 255)]], np.uint8)
    poses = bloco.poses()
    for pose, escondidos in (poses[0], poses[len(poses) // 2], poses[-1]):
        cubos = [{**blocos._no_lugar({k: v for k, v in c.items() if k in ("origin", "size", "pivot", "rotation")}, b["pivot"], pose.get(b["name"], {})),
                  "uv": {lado: {"uv": [int((b["name"], i, lado) in fora), 0], "uv_size": [1, 1]} for lado in ("north", "south", "east", "west", "up", "down")}}
                 for b in bloco.corpo_inteiro() if b["name"] not in escondidos for i, c in enumerate(b["cubes"])]
        for giro, inclina in ((40, 25), (130, 50), (200, -20), (300, 10), (0, 15), (90, 15), (180, 15), (270, 15)):
            img = np.asarray(previa.desenhar([({"name": "bloco", "pivot": [0, 0, 0], "cubes": cubos}, previa.Transf(), folha)], giro, inclina, 12, (300, 300), cabe=1.05)).astype(int)
            magenta = (img[..., 0] > 60) & (img[..., 1] < 20) & (img[..., 2] > 60)
            verde = (img[..., 0] < 20) & (img[..., 1] > 40) & (img[..., 2] < 20)
            assert verde.sum() > 5000 and magenta.sum() < .005 * verde.sum(), (giro, inclina, int(magenta.sum()), int(verde.sum()))


@pytest.mark.parametrize("bloco,teto", ((bloco_britadeira, 285), (pulsador, 165)), ids=lambda b: getattr(b, "NOME", ""))
def test_poucas_faces(bloco, teto):
    for caminho, d in bloco.arquivos().items():
        if caminho.startswith("RP/models/"):
            assert sum(len(c["uv"]) for o in d["minecraft:geometry"][0]["bones"] for c in o["cubes"]) <= teto, caminho


@cada
def test_a_luz_nao_pisca_com_o_pulso(bloco):
    """Trocar de luz a cada pulso faria o jogo refazer a iluminação em volta; ligado, ela é sempre a mesma."""
    usadas = [q["components"]["minecraft:light_emission"] for q in bloco.bloco()["minecraft:block"]["permutations"] if "minecraft:light_emission" in q["components"]]
    assert usadas and len(set(usadas)) == 1 and json.dumps(bloco.bloco()).count("minecraft:light_emission") == len(usadas)
