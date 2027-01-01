"""O Bloco Britadeira: as peças cabem no bloco, cada passo é a pose certa, e o clique e o pulso fazem o que ele promete."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_mobs as geral  # noqa: E402
from test_mobs import RAIZ, previa  # noqa: E402
from mobs import BLOCOS, MOBS, pacote  # noqa: E402
from mobs import bloco_britadeira as b  # noqa: E402

PASSOS = range(b.PASSOS + 1)
COMPONENTES = b.bloco()["minecraft:block"]


def _no_jogo(passo):
    lugares, pintura = b.folha()
    ossos = b.geometria(passo, lugares, pintura.width)["minecraft:geometry"][0]["bones"]
    return [(o, previa.Transf(), np.asarray(pintura.convert("RGBA"))) for o in ossos]


def _permutacao(passo):
    return next(p["components"] for p in COMPONENTES["permutations"] if p["condition"].endswith(f"{b.PASSO}') == {passo}"))


@pytest.mark.parametrize("passo", PASSOS)
def test_cabe_em_um_bloco_e_so_a_ponta_toca_no_chao(passo):
    p = previa.cantos(_no_jogo(passo))
    assert abs(p[:, (0, 2)]).max() <= 8.001 and p[:, 1].min() >= -.001 and p[:, 1].max() <= 16.001
    ponta = min(c["origin"][1] for c in _no_jogo(passo)[0][0]["cubes"] if c["size"] == [1.5, 1.5, 1.5])
    assert ponta == (0 if passo % 2 else b.DESCE)


@pytest.mark.parametrize("passo", PASSOS)
def test_o_bloco_e_igual_ao_modelo_na_mesma_pose(passo):
    """A geometria do passo, com os giros já somados nos cubos, tem os mesmos cantos do modelo com os ossos na pose."""
    solto = previa.cantos([x for x in previa.partes(b.MODELO, b.pose(passo), esconde=b.escondidos(passo))])
    junto = previa.cantos(_no_jogo(passo))
    assert solto.shape == junto.shape and np.abs(solto - junto).max() < .01


@pytest.mark.parametrize("passo", PASSOS)
def test_nenhuma_face_do_bloco_pisca(passo, monkeypatch):
    monkeypatch.setattr(previa, "partes", lambda mob: _no_jogo(passo))
    geral.test_nenhuma_face_pisca_em_cima_de_outra(b.MODELO)


def test_nenhuma_face_cortada_aparece():
    geral.test_nenhuma_face_cortada_aparece(b.MODELO)


def test_so_da_sinal_batendo():
    assert "minecraft:redstone_producer" not in COMPONENTES["components"]
    for passo in PASSOS[1:]:
        c = _permutacao(passo)
        assert ("minecraft:redstone_producer" in c) == (passo % 2 == 1)
        assert c["minecraft:geometry"]["identifier"] == b.modelo(passo) and c["minecraft:material_instances"]
    assert _permutacao(1)["minecraft:redstone_producer"]["power"] == 15
    assert COMPONENTES["description"]["states"][b.PASSO] == list(PASSOS)


def test_o_addon_so_cita_o_que_existe():
    a, t = pacote.arquivos(), pacote.texturas()
    modelos = {g["description"]["identifier"] for c, d in a.items() if c.startswith("RP/models/blocks/") for g in d["minecraft:geometry"]}
    assert {b.modelo(p) for p in PASSOS} <= modelos
    terreno = a["RP/textures/terrain_texture.json"]["texture_data"]
    tintas = COMPONENTES["components"]["minecraft:material_instances"]
    assert all(f"RP/{terreno[i['texture']]['textures']}.png" in t for i in tintas.values())
    assert len({i["render_method"] for i in tintas.values()}) == 1, "o jogo recusa o bloco que mistura materiais"
    usadas = {f["material_instance"] for c, d in a.items() if c.startswith("RP/models/blocks/") for g in d["minecraft:geometry"] for o in g["bones"] for q in o["cubes"] for f in q["uv"].values() if "material_instance" in f}
    assert usadas <= set(tintas)
    assert all(b.TEXTOS[lingua] in a[f"RP/texts/{lingua}.lang"] for lingua in b.TEXTOS)
    assert b.NOME not in {m.nome for m in MOBS}


def test_o_clique_e_o_pulso():
    """Roda o script de verdade com um mundo de mentira: liga, conta os pulsos de oito segundos, e desliga."""
    node = shutil.which("node")
    if not node:
        pytest.skip("sem o node")
    with open(os.path.join(RAIZ, "scripts", "bloco_britadeira.js"), encoding="utf-8") as f:
        codigo = f.read()
    linha = 'import { system } from "@minecraft/server";'
    assert linha in codigo
    falso = """
let peca; const nomes = [];
const system = { beforeEvents: { startup: { subscribe: (f) => f({ blockComponentRegistry: { registerCustomComponent: (n, c) => { nomes.push(n); peca = c; } } }) } } };
"""
    prova = """
const perm = (p) => ({ getState: (n) => n === "mobs:passo" ? p : undefined, withState: (n, v) => perm(v) });
let trocas = 0, sons = [];
const block = { permutation: perm(0), center: () => ({ x: .5, y: .5, z: .5 }), setPermutation(p) { trocas++; this.permutation = p; } };
const dimension = { playSound: (s) => sons.push(s), spawnParticle() {} };
const passo = () => block.permutation.getState("mobs:passo");
const sai = { nomes };
for (let i = 0; i < 20; i++) peca.onTick({ block, dimension });
sai.parado = [passo(), trocas, sons.length];
peca.onPlayerInteract({ block, dimension, player: { isSneaking: true } });
sai.agachado = passo();
peca.onPlayerInteract({ block, dimension, player: { isSneaking: false } });
sai.ligou = passo();
sai.passos = [];
for (let i = 0; i < 16; i++) { peca.onTick({ block, dimension }); sai.passos.push(passo()); }
sai.batidas = sons.filter((s) => s === "tile.piston.out").length;
peca.onTick({ block, dimension });
peca.onPlayerInteract({ block, dimension, player: {} });
sai.desligou = passo();
peca.onTick({ block, dimension });
sai.depois = passo();
console.log(JSON.stringify(sai));
"""
    p = subprocess.run([node, "--input-type=module"], input=(codigo.replace(linha, falso) + prova).encode(), capture_output=True, timeout=60)
    assert not p.returncode, p.stderr.decode("utf-8", "replace")
    sai = json.loads(p.stdout)
    assert sai["nomes"] == [b.COMPONENTE]
    assert sai["parado"] == [0, 0, 0], "em repouso ele não mexe em nada"
    assert sai["agachado"] == 0 and sai["ligou"] == b.PASSOS, "liga com a ponta em cima"
    assert sai["passos"] == [*PASSOS[1:]] * 2 and sai["batidas"] == 8, "um pulso por segundo"
    assert sai["desligou"] == sai["depois"] == 0


def test_a_pagina_tem_as_cores_de_todos():
    """Sem as cores de fundo de um deles, a página abre vazia."""
    with open(os.path.join(RAIZ, "visualizador", "index.html"), encoding="utf-8") as f:
        pagina = f.read()
    assert not [m.nome for m in (*MOBS, *(x.MODELO for x in BLOCOS)) if f'"{m.nome.replace("_", "-")}": [' not in pagina]
