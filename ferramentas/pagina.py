"""Escreve visualizador/mobs.js: os modelos, as pinturas e os movimentos no formato da página que gira eles no navegador (visualizador/index.html).

Sai dos mesmos dados que vão para o jogo. As contas em Molang viram contas em JavaScript, com os mesmos nomes."""
import base64
import io
import json
import os
import re

from mobs import MOBS
from mobs.base import LADOS

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUNCOES = {"sin", "cos", "abs", "min", "max", "clamp", "mod", "floor"}
ITENS = {"iron_shovel": "pá de ferro", "poppy": "papoula", "iron_ingot": "barra de ferro", "coal": "carvão", "snowball": "bola de neve", "stick": "graveto", "feather": "pena", "bone": "osso", "lead": "laço",
         "wither_rose": "rosa do wither", "gold_ingot": "barra de ouro", "chest": "baú", "bell": "sino", "sand": "areia", "sandstone": "arenito"}


def conta(v):
    """Molang -> JavaScript. A gramática é a mesma; só mudam os nomes."""
    if not isinstance(v, str):
        return json.dumps(v)
    assert set(re.findall(r"math\.(\w+)", v)) <= FUNCOES, v
    return re.sub(r"\bmath\.", "M.", re.sub(r"\bquery\.", "q.", v))


def canal(c):
    """Uma função que dá os três números, ou as chaves [tempo, função, curva macia]."""
    def tres(v): return "q=>[" + ",".join(conta(x) for x in (v if isinstance(v, list) else [v] * 3)) + "]"
    if not isinstance(c, dict):
        return tres(c)
    return "[" + ",".join(f"[{float(t):g},{tres(v['post'] if isinstance(v, dict) else v)},{int(isinstance(v, dict))}]" for t, v in sorted(c.items(), key=lambda k: float(k[0]))) + "]"


def movimento(a):
    ossos = ",".join(f"{o}:{{" + ",".join(f"{k}:{canal(v)}" for k, v in canais.items()) + "}" for o, canais in a["bones"].items())
    return f"{{dura:{a.get('animation_length', 0)},repete:{int(a.get('loop') is True)},segura:{int(a.get('loop') == 'hold_on_last_frame')},ossos:{{{ossos}}}}}"


def pintura(img):
    b = io.BytesIO()
    img.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def ossos(mob):
    """[nome, pai, pivô, giro, cubos], e cada cubo [canto, tamanho, giro, pivô, uv das seis faces]."""
    return [[b["name"], b.get("parent"), b["pivot"], b.get("rotation", 0),
             [[c["origin"], c["size"], c.get("rotation", 0), c.get("pivot", 0), [c["uv"][lado]["uv"] + c["uv"][lado]["uv_size"] for lado in LADOS]] for c in b.get("cubes", [])]] for b in mob.montado()[0]]


def escrever():
    from mobs.pacote import NOMES_DAS_ACOES
    sai = ["// Gerado por build.py a partir de mobs/. Não edite aqui.", "const MOBS=["]
    for m in MOBS:
        folha = m.montado()[1]
        dados = {
            "id": m.nome.replace("_", "-"), "nome": m.titulo["pt_BR"], "faz": m.faz, "vida": m.vida, "ossos": ossos(m), "folha": folha.size, "pinturas": [pintura(i) for i in m.texturas().values()],
            "estados": m.estados, "esconde": m.esconde, "repouso": m.repouso, "noEstado": m.no_estado, "base": m.base, "voa": m.voa, "fixo": m.fixo,
            "cubos": sum(len(b.get("cubes", [])) for b in m.montado()[0]),
            "acoes": [[a, NOMES_DAS_ACOES[a][0], ITENS[item.split(":")[1]]] for a, (_, item) in m.acoes.items()]}
        sai.append(json.dumps(dados, ensure_ascii=False, separators=(",", ":"))[:-1] + ",movimentos:{" + ",".join(f"{n}:{movimento(a)}" for n, a in m.movimentos().items()) + "}},")
    with open(os.path.join(RAIZ, "visualizador", "mobs.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sai) + "\n];\n")
