"""Escreve visualizador/mobs.js: os modelos, as pinturas e os movimentos no formato da página que gira eles no navegador (visualizador/index.html).

Sai dos mesmos dados que vão para o jogo. As contas em Molang viram contas em JavaScript, com os mesmos nomes."""
import base64
import io
import json
import os
import re

from mobs import BLOCOS, MOBS
from mobs.base import LADOS

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUNCOES = {"sin", "cos", "abs", "min", "max", "clamp", "mod", "floor"}
ITENS = {"iron_shovel": "pá de ferro", "poppy": "papoula", "iron_ingot": "barra de ferro", "coal": "carvão", "snowball": "bola de neve", "stick": "graveto", "feather": "pena", "bone": "osso", "lead": "laço",
         "wither_rose": "rosa do wither", "gold_ingot": "barra de ouro", "chest": "baú", "bell": "sino", "sand": "areia", "sandstone": "arenito", "glowstone_dust": "pó de pedra luminosa", "shield": "escudo",
         "raw_iron": "ferro bruto", "raw_gold": "ouro bruto", "torch": "tocha", "wheat": "trigo", "iron_hoe": "enxada de ferro", "iron_pickaxe": "picareta de ferro", "nether_wart": "fungo do Nether",
         "glass_bottle": "frasco de vidro", "iron_sword": "espada de ferro", "echo_shard": "fragmento de eco", "sculk_sensor": "sensor de vibrações", "cobblestone": "pedregulho", "anvil": "bigorna",
         "lodestone": "magnetita", "iron_block": "bloco de ferro", "iron_nugget": "pepita de ferro", "gold_nugget": "pepita de ouro", "iron_axe": "machado de ferro", "slime_ball": "bola de slime", "diamond": "diamante", "emerald": "esmeralda",
         "amethyst_shard": "fragmento de ametista", "magma_cream": "creme de magma", "water_bucket": "balde de água", "lava_bucket": "balde de lava", "bucket": "balde", "prismarine_shard": "fragmento de prismarinho", "clock": "relógio",
         "copper_ingot": "barra de cobre", "honeycomb": "favo de mel", "obsidian": "obsidiana", "crying_obsidian": "obsidiana chorona", "flint_and_steel": "isqueiro", "soul_sand": "areia das almas", "compass": "bússola",
         "goat_horn": "chifre de cabra", "saddle": "sela",
         "leather": "couro", "crimson_fungus": "fungo carmesim", "golden_axe": "machado de ouro",
         "beef": "bife cru", "redstone": "pó de redstone", "rotten_flesh": "carne podre",
         "ender_eye": "olho de Ender", "spyglass": "luneta", "arrow": "flecha", "carved_pumpkin": "abóbora entalhada", "ink_sac": "bolsa de tinta",
         "grindstone": "rebolo", "enchanted_book": "livro encantado", "lapis_lazuli": "lápis-lazúli", "shears": "tesoura",
         "flint": "sílex", "string": "linha",
         "experience_bottle": "frasco de experiência",
         "lightning_rod": "para-raios", "wheat_seeds": "sementes de trigo", "sculk": "sculk",
         "rail": "trilho", "lever": "alavanca",
         "iron_door": "porta de ferro", "lantern": "lampião",
         "blaze_powder": "pó de chamas",
         "totem_of_undying": "totem da imortalidade",
         "hopper": "funil",
         "rabbit": "coelho cru",
         "phantom_membrane": "membrana de fantasma", "deepslate": "ardosiabissal",
         "iron_helmet": "capacete de ferro", "nautilus_shell": "concha de náutilo"}


def conta(v):
    """Molang -> JavaScript. A gramática é a mesma; só mudam os nomes."""
    if not isinstance(v, str):
        return json.dumps(v)
    assert set(re.findall(r"math\.(\w+)", v)) <= FUNCOES, v
    return re.sub(r"\bv\.", "q.v_", re.sub(r"\bmath\.", "M.", re.sub(r"\bquery\.", "q.", v)))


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


def cubos(b):
    """Cada cubo é [canto, tamanho, giro, pivô, uv das seis faces], com 0 na face que não existe."""
    return [[c["origin"], c["size"], c.get("rotation", 0), c.get("pivot", 0), [c["uv"][lado]["uv"] + c["uv"][lado]["uv_size"] if lado in c["uv"] else 0 for lado in LADOS]] for c in b.get("cubes", [])]


def ossos(mob):
    """[nome, pai, pivô, giro, cubos, cubos de longe]"""
    return [[b["name"], b.get("parent"), b["pivot"], b.get("rotation", 0), cubos(b), cubos(de_longe)] for b, de_longe in zip(mob.montado()[0], mob.montado(longe=True)[0], strict=True)]


def escrever():
    from mobs.pacote import NOMES_DAS_ACOES, NOMES_DOS_ESTADOS
    sai = ["// Gerado por build.py a partir de mobs/. Não edite aqui.", "const MOBS=["]
    for m in (*MOBS, *(b.MODELO for b in BLOCOS)):
        folha, texturas = m.montado()[1], m.texturas()
        nomes = list(texturas)
        dados = {
            "id": m.nome.replace("_", "-"), "nome": m.titulo["pt_BR"], "faz": m.faz, "vida": m.vida, "ossos": ossos(m), "folha": folha.size, "pinturas": [pintura(i) for i in texturas.values()], "pinta": [nomes.index(m.textura_de(e)) for e in m.estados],
            "estados": m.estados, "nomes": [NOMES_DOS_ESTADOS.get(e, e) for e in m.estados], "esconde": {e: m.com_furado(o) for e, o in m.esconde.items()}, "repouso": m.repouso, "passeio": m.passeio, "noEstado": m.no_estado, "base": m.base, "voa": m.voa, "poses": m.poses, "fixo": m.fixo,
            "bloco": int(m not in MOBS), "longe": m.longe, "peso": [m.peso()["perto"]["faces"], m.peso()["longe"]["faces"]],
            "acoes": [[a, NOMES_DAS_ACOES[a][0], ITENS[item.split(":")[1]] if item else "qualquer item", int(a in m.comeca_fora())] for a, (_, item) in m.acoes.items()]}
        sai.append(json.dumps(dados, ensure_ascii=False, separators=(",", ":"))[:-1] + ",movimentos:{" + ",".join(f"{n}:{movimento(a)}" for n, a in m.movimentos().items()) + "}" + (",contas:{" + ",".join(f"{conta(v)[2:]}:q=>{conta(c)}" for v, c in m.contas.items()) + "}" if m.contas else "") + "},")
    with open(os.path.join(RAIZ, "visualizador", "mobs.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sai) + "\n];\n")
