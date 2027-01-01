"""O Pulsador Britadeira: cabe na placa, o sinal sai só pela frente, e o clique e o tempo fazem o que prometem."""
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_mobs as geral  # noqa: E402
from test_mobs import RAIZ, previa  # noqa: E402
from mobs import pacote  # noqa: E402
from mobs import pulsador as p  # noqa: E402

BLOCO = p.bloco()["minecraft:block"]
TODOS = [(m, t) for m in p.MODOS for t in range(len(p.TEMPOS))]


def _no_jogo(modo, tempo):
    lugares, pintura = p.folha()
    return [(o, previa.Transf(), np.asarray(pintura.convert("RGBA"))) for o in p.geometria(modo, tempo, lugares, pintura.width)["minecraft:geometry"][0]["bones"]]


def _componentes(modo, tempo, lado):
    """Os componentes que valem, com as permutações resolvidas como no jogo: a última ganha."""
    estados, sai = {p.MODO: modo, p.TEMPO: tempo, "minecraft:cardinal_direction": lado}, dict(BLOCO["components"])
    for q in BLOCO["permutations"]:
        conta = re.sub(r"q\.block_state\('([^']+)'\)", lambda m: repr(estados[m[1]]), q["condition"]).replace("&&", "and")
        if eval(conta, {}):
            sai |= q["components"]
    return sai


@pytest.mark.parametrize("modo,tempo", TODOS)
def test_a_pose_de_cada_geometria(modo, tempo):
    """Cabe no bloco, não entra no chão, e é igual ao modelo com os ossos na pose."""
    c = previa.cantos(_no_jogo(modo, tempo))
    assert abs(c[:, (0, 2)]).max() <= 8.001 and c[:, 1].min() >= -.001 and c[:, 1].max() <= 16.001
    solto = previa.cantos(previa.partes(p.MODELO, p.pose(modo, tempo), esconde=p.escondidos(modo)))
    assert solto.shape == c.shape and np.abs(solto - c).max() < .01


@pytest.mark.parametrize("modo", p.MODOS)
def test_nenhuma_face_pisca(modo, monkeypatch):
    monkeypatch.setattr(previa, "partes", lambda mob: _no_jogo(modo, 1))
    geral.test_nenhuma_face_pisca_em_cima_de_outra(p.MODELO)


def test_nenhuma_face_cortada_aparece():
    geral.test_nenhuma_face_cortada_aparece(p.MODELO)


def test_o_sinal_sai_so_pela_frente():
    para = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    for lado in p.VIRA:
        for modo, tempo in TODOS:
            c = _componentes(modo, tempo, lado)
            sinal = c.get("minecraft:redstone_producer")
            assert (sinal is not None) == (modo == p.PULSO) and c["minecraft:geometry"]["identifier"] == p.modelo(modo, tempo)
            if sinal:
                assert sinal == {"power": 15, "strongly_powered_face": lado, "connected_faces": [lado]}
                a = np.radians(c["minecraft:transformation"]["rotation"][1])   # a frente do modelo (-z), girada, aponta para a saída
                assert np.allclose((-np.sin(a), -np.cos(a)), para[lado], atol=1e-6)
    assert "y_rotation_offset" not in BLOCO["description"]["traits"]["minecraft:placement_direction"], "a frente fica para longe de quem põe"


def test_o_addon_so_cita_o_que_existe():
    a, t = pacote.arquivos(), pacote.texturas()
    modelos = {g["description"]["identifier"] for c, d in a.items() if c.startswith("RP/models/blocks/") for g in d["minecraft:geometry"]}
    assert {p.modelo(*q) for q in TODOS} <= modelos
    terreno = a["RP/textures/terrain_texture.json"]["texture_data"]
    for nome in ("pulsador", "bloco_britadeira"):
        assert f"RP/{terreno[f'mobs_{nome}']['textures']}.png" in t and f"mobs:{nome}" in a["RP/blocks.json"]
    with open(os.path.join(RAIZ, "scripts", "pulsador.js"), encoding="utf-8") as f:
        script = f.read()
    assert f"TEMPOS = {list(p.TEMPOS)}" in script
    for lingua in ("pt_BR", "en_US"):
        assert all(f"\nmobs.pulsador.{q}=" in a[f"RP/texts/{lingua}.lang"] for q in ("repouso", *range(len(p.TEMPOS))))


def test_o_clique_o_tempo_e_o_pulso():
    """Roda o script de verdade com um mundo de mentira."""
    node = shutil.which("node")
    if not node:
        pytest.skip("sem o node")
    with open(os.path.join(RAIZ, "scripts", "pulsador.js"), encoding="utf-8") as f:
        codigo = f.read()
    linha = 'import { system } from "@minecraft/server";'
    assert linha in codigo
    falso = "let peca; const system = { beforeEvents: { startup: { subscribe: (f) => f({ blockComponentRegistry: { registerCustomComponent: (n, c) => { peca = c; } } }) } } };"
    prova = """
const perm = (e) => ({ getState: (n) => e[n], withState: (n, v) => perm({ ...e, [n]: v }) });
const dimension = { id: "minecraft:overworld", playSound() {} };
let trocas = 0; const avisos = [];
const novo = (x) => ({ dimension, location: { x, y: 0, z: 0 }, permutation: perm({ "mobs:modo": 0, "mobs:tempo": 0 }), center: () => ({ x, y: 0, z: 0 }), setPermutation(p) { trocas++; this.permutation = p; } });
const clica = (block, isSneaking) => peca.onPlayerInteract({ block, dimension, player: { isSneaking, onScreenDisplay: { setActionBar: (m) => avisos.push(m.translate) } } });
const roda = (block, n) => Array.from({ length: n }, () => { peca.onTick({ block, dimension }); return block.permutation.getState("mobs:modo"); });
const a = novo(1), b = novo(2), sai = {};
sai.parado = [Math.max(...roda(a, 40)), trocas];
sai.tempos = [];
clica(a, false);
for (let t = 0; t < 4; t++) { sai.tempos.push(roda(a, 32)); clica(a, true); }
sai.voltou = a.permutation.getState("mobs:tempo");
clica(a, false);
sai.desligou = roda(a, 5);
clica(a, true);
sai.mudou_parado = [a.permutation.getState("mobs:modo"), a.permutation.getState("mobs:tempo")];
clica(b, false); const um = roda(b, 1); clica(a, false); sai.juntos = [um, roda(a, 4), roda(b, 2)];
sai.avisos = avisos.slice(0, 2).concat(avisos.slice(5, 6));
console.log(JSON.stringify(sai));
"""
    r = subprocess.run([node, "--input-type=module"], input=(codigo.replace(linha, falso) + prova).encode(), capture_output=True, timeout=60)
    assert not r.returncode, r.stderr.decode("utf-8", "replace")
    sai = json.loads(r.stdout)
    assert sai["parado"] == [0, 0], "em repouso ele não mexe em nada"
    for vezes, modos in zip(p.TEMPOS, sai["tempos"], strict=True):
        assert modos == [p.PULSO if i % vezes == 0 else p.ESPERA for i in range(32)], f"um pulso a cada {vezes * p.TIQUES / 20} s, e o primeiro sai logo"
    assert sai["voltou"] == 0 and sai["desligou"] == [0] * 5
    assert sai["mudou_parado"] == [0, 1], "dá para escolher o tempo antes de ligar"
    assert sai["juntos"] == [[2], [2, 1, 1, 1], [1, 2]], "um não atrapalha a conta do outro"
    assert sai["avisos"] == ["mobs.pulsador.0", "mobs.pulsador.1", "mobs.pulsador.repouso"]
