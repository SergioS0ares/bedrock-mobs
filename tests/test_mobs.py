"""O que tem de valer para todo mob: o corpo, a folha, os movimentos e o addon de teste."""
import itertools
import json
import os
import re
import sys

import numpy as np
import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "ferramentas")]
import previa  # noqa: E402
from molang import avaliar  # noqa: E402
from mobs import MOBS, leve, pacote  # noqa: E402
from mobs.base import DONO, LADOS  # noqa: E402
from mobs.leve import plano  # noqa: E402
from mobs.pose import espelha, osso  # noqa: E402

todos = pytest.mark.parametrize("mob", MOBS, ids=lambda m: m.nome)
CHAO = {"golem_de_sucata", "golem_de_sino", "caranguejo_bau", "tatu_bigorna", "toupeira_mineira", "cavaleiro_vazio", "sentinela_real", "rei_bigorna", "golenzinho_corrompido",
        "trio_parafuso", "golem_de_lapide", "golem_de_mausoleu", "golem_de_ametista", "golem_de_magma", "golem_de_esponja", "golem_relojoeiro", "golem_de_magnetita", "golem_de_obsidiana", "piglin_parrudo", "brutamonte_coagulado", "vulto_da_sombra", "rainha_esmeril", "marionetista", "wendigo", "zumbi_primordial", "zumbi_costurado", "locomotiva", "vagao_de_passageiros", "britadeira", "bloco_motor", "feiticeiro_pillager", "golem_de_bau", "golem_de_bau_duplo", "golenzinho_de_feno", "leao_da_montanha", "besouro_assassino", "mercador_comprador", "caranguejo_eremita", "urgrath"}  # os que pisam


def _faces(mob):
    """Cada face no mundo: (quem é, centro, para onde olha, os dois meios lados, se tem pintura)."""
    sai = []
    for b, onde, folha in previa.partes(mob):
        for n, c in enumerate(b.get("cubes", [])):
            t = onde @ osso(espelha(c.get("pivot", (0, 0, 0))), c.get("rotation", (0, 0, 0)))
            r, d = np.array(t.r), np.array(t.t)
            for lado, (p, a, v, normal) in plano(c).items():
                if lado not in c["uv"]:
                    continue
                (u, w), (uw, uh) = c["uv"][lado]["uv"], c["uv"][lado]["uv_size"]
                a, v = np.array(a) / 2, np.array(v) / 2
                sai.append(((b["name"], n, lado), r @ (np.array(p) + a + v) + d, r @ np.array(normal), r @ a, r @ v, (folha[w:w + uh, u:u + uw, 3] > 0).any()))
    return sai


@todos
def test_nenhuma_face_pisca_em_cima_de_outra(mob):
    """Duas faces no mesmo plano, olhando para o mesmo lado e uma por cima da outra, brigam na tela."""
    faces = [f for f in _faces(mob) if f[5]]
    centro, normal = np.array([f[1] for f in faces]), np.array([f[2] for f in faces])
    mesmo = normal @ normal.T > .9995
    longe = np.abs(np.einsum("ijk,ik->ij", centro[None] - centro[:, None], normal))
    piscam = set()
    for i, j in zip(*np.nonzero(np.triu(mesmo & (longe < .02), 1))):
        (a, c0, _, a0, b0, _), (b, c1, _, a1, b1, _) = faces[i], faces[j]
        if a[:2] == b[:2]:
            continue
        for s, q in itertools.product((-.85, -.4, 0, .4, .85), repeat=2):
            for (o, u, v), (alvo, m, n) in (((c0, a0, b0), (c1, a1, b1)), ((c1, a1, b1), (c0, a0, b0))):
                d = o + s * u + q * v - alvo
                if abs(d @ m) < (m @ m) * .97 and abs(d @ n) < (n @ n) * .97:
                    piscam.add((a, b))
    assert not piscam, sorted(piscam)


@todos
def test_cada_face_tem_o_seu_pedaco_da_folha(mob):
    for estado in mob.estados:
        ossos, folha = mob.montado(estado)
        usada = np.zeros((folha.height, folha.width), bool)
        for b in ossos:
            for c in b.get("cubes", []):
                assert c["uv"] and set(c["uv"]) <= set(LADOS)
                for f in c["uv"].values():
                    (x, y), (w, h) = f["uv"], f["uv_size"]
                    assert x + w <= folha.width and y + h <= folha.height and not usada[y:y + h, x:x + w].any()
                    usada[y:y + h, x:x + w] = True
        assert folha.width <= 512 and folha.height <= 512
        assert len(folha.getcolors(1 << 16)) <= 90, "poucas cores, de borda dura"


def _poses(mob):
    """O corpo parado, andando, olhando para os lados, e o meio de cada ação."""
    fica = mob.base[0]
    yield {}
    for k in range(3):
        yield previa.pose(mob, {fica: 1.3 * k, mob.base[1]: 1.3 * k}, anda=2.1 * k, modified_move_speed=1, target_x_rotation=25 - 25 * k, target_y_rotation=60 * k - 60)
    for estado, a in mob.repouso.items():
        for k in range(2):
            yield previa.pose(mob, {a: 1.3 * k, **({mob.passeio[estado]: 1.3 * k} if estado in mob.passeio else {})}, anda=2.1 * k, modified_move_speed=1)
    for nome, (dura, _) in mob.acoes.items():
        for k in (.3, .6):
            yield previa.pose(mob, {mob.parado_em(mob.no_estado.get(nome)): dura * k, nome: dura * k})


@todos
def test_nenhuma_face_cortada_aparece(mob):
    """Desenha o corpo inteiro com as faces cortadas em magenta: se um ponto magenta aparece, o jogo mostraria um buraco ali."""
    aparecem, *_ = mob.planta()
    folha = np.array([[(0, 160, 0, 255), (255, 0, 255, 255)]], np.uint8)
    corpo = []
    for o, b in enumerate(mob.corpo(mob.estados[0])):
        cubos = [{**c, "uv": {lado: {"uv": [int((o, i, lado) in mob.cortadas), 0], "uv_size": [1, 1]} for lado in LADOS if (o, i, lado) in aparecem | mob.cortadas}} for i, c in enumerate(b["cubes"])]
        corpo.append({**b, "cubes": cubos})
    for mexe in _poses(mob):
        lugares, todas = {}, []
        for b in corpo:
            m = mexe.get(b["name"], {})
            gira = [x + y for x, y in zip(b.get("rotation", (0, 0, 0)), m.get("rotation", (0, 0, 0)))]
            aqui = osso(espelha(b["pivot"]), gira, m.get("position", (0, 0, 0)), m.get("scale", (1, 1, 1)))
            lugares[b["name"]] = lugares[b["parent"]] @ aqui if "parent" in b else aqui
            todas.append((b, lugares[b["name"]], folha))
        for giro, inclina in ((40, 25), (200, -30)):
            img = np.asarray(previa.desenhar(todas, giro, inclina, 8, (200, 200), cabe=1.05)).astype(int)
            magenta = (img[..., 0] > 60) & (img[..., 1] < 20) & (img[..., 2] > 60)
            assert magenta.sum() <= 2, (giro, inclina, int(magenta.sum()))       # um ponto solto na quina é arredondamento


@todos
def test_a_busca_das_faces_nunca_vistas_esta_em_dia(mob):
    """Se o corpo ou um movimento mudou depois da busca, ela não corta mais nada: rode ferramentas/nunca_vistas.py com ele de novo."""
    feito = leve.NUNCA.get(mob.nome)
    assert not feito or feito["marca"] == leve.marca(mob)


@todos
def test_o_mob_e_leve(mob):
    peso, chefe = mob.peso(), mob.longe > 24
    assert peso["perto"]["faces"] <= (850 if chefe else 420) and peso["longe"]["faces"] <= (360 if chefe else 310) and peso["longe"]["faces"] < peso["perto"]["faces"], peso
    assert peso["folha"][0] * peso["folha"][1] <= 256 * 256, peso
    assert len(mob.montado()[0]) <= 52, "o visualizador leva até 52 ossos"
    # o material opaco serve para tudo que não está na lista dos furados
    furados = set(mob.furados())
    for longe in (False, True):
        for estado in mob.estados:
            ossos, folha = mob.montado(estado, longe)
            alfa = np.asarray(folha)[..., 3]
            for b in ossos:
                for c in b.get("cubes", []):
                    tem_furo = any((alfa[f["uv"][1]:f["uv"][1] + f["uv_size"][1], f["uv"][0]:f["uv"][0] + f["uv_size"][0]] == 0).any() for f in c["uv"].values())
                    assert not tem_furo or b["name"] in furados, (b["name"], estado)
    material = pacote.materiais(mob)
    assert material["default"] in ("entity", "entity_emissive") and ("furado" in material) == bool(furados)


@todos
def test_de_longe_a_silhueta_e_a_mesma(mob):
    """O corpo de longe tem os mesmos ossos e quase o mesmo contorno, para a troca não dar pulo."""
    assert [b["name"] for b in mob.montado(longe=True)[0]] == [b["name"] for b in mob.montado()[0]]
    some = mob.esconde.get(mob.estados[0], ())
    for giro in (0, 90, 215):
        # o mesmo enquadramento para os dois: a escala que cabe o corpo de perto
        escala, centro = previa.enquadra(mob, (160, 160))
        a, b = ((np.asarray(previa.desenhar(previa.partes(mob, esconde=some, longe=longe), giro, 12, escala, (160, 160), centro)) != previa.FUNDO).any(2) for longe in (False, True))
        assert (a & b).sum() / (a | b).sum() > .88, giro


@todos
def test_os_estados_usam_o_mesmo_corpo(mob):
    corpos = [json.dumps(mob.montado(e)[0], sort_keys=True) for e in mob.estados]
    assert len(set(corpos)) == 1, "a pintura muda, o modelo não"


@todos
def test_ossos_e_movimentos_combinam(mob):
    ossos = mob.montado()[0]
    nomes = [b["name"] for b in ossos]
    assert len(set(nomes)) == len(nomes)
    for i, b in enumerate(ossos):
        assert b.get("parent") in {None, *nomes[:i]}, "o pai vem antes do filho"
    anims = mob.movimentos()
    assert set(mob.acoes) | set(mob.base) | set(mob.repouso.values()) | set(mob.passeio.values()) == set(anims)
    for nome, a in anims.items():
        assert set(a["bones"]) <= set(nomes), (nome, set(a["bones"]) - set(nomes))
        assert not re.search(r"\bthis\b", json.dumps(a)), "`this` não vale o que parece no jogo"


@todos
def test_toda_conta_das_animacoes_da_um_numero_que_presta(mob):
    for nome, a in mob.movimentos().items():
        dura = a.get("animation_length", 6)
        for t in np.linspace(0, dura, 25):
            mexe = previa.pose(mob, {nome: float(t)}, anda=float(t) * 2, modified_move_speed=1, target_x_rotation=20, target_y_rotation=-30)
            for o, canais in mexe.items():
                for canal, v in canais.items():
                    assert np.isfinite(v).all() and (canal != "scale" or min(v) > 0), (nome, o, canal, t)


@todos
def test_as_acoes_comecam_e_terminam_paradas(mob):
    for nome, (dura, _) in mob.acoes.items():
        a = mob.movimentos()[nome]
        assert a["animation_length"] == dura and a.get("loop") in (None, "hold_on_last_frame")
        for o, canais in a["bones"].items():
            for canal, chaves in canais.items():
                horas = sorted(chaves, key=float)
                assert float(horas[0]) == 0 and float(horas[-1]) == dura, (nome, o)
                if "loop" not in a and (nome, o) not in {("emergir", "root")}:
                    ultimo = [avaliar(v) for v in (chaves[horas[-1]]["post"] if isinstance(chaves[horas[-1]], dict) else chaves[horas[-1]])]
                    # a hélice pode parar em qualquer volta: ela está recolhida
                    assert o == "propeller" or ultimo == ([1, 1, 1] if canal == "scale" else [0, 0, 0]), (nome, o, canal)


@todos
def test_quem_pisa_pisa_no_chao(mob):
    if mob.nome not in CHAO:
        pytest.skip("voa ou sai do chão")
    parado = previa.cantos(previa.partes(mob))[:, 1].min()
    assert abs(parado) < .6, parado
    for estado in mob.estados:
        for anda in np.linspace(0, 9, 19):
            andando = {} if mob.travado_em(estado) else {mob.anda_em(estado): 0}
            baixo = previa.cantos(previa.partes(mob, previa.pose(mob, {mob.parado_em(estado): 0, **andando}, anda=float(anda), modified_move_speed=1), esconde=mob.esconde.get(estado, ())))[:, 1].min()
            assert -2.2 < baixo < 1.6, (estado, anda, baixo)


@todos
def test_o_corpo_cabe_no_que_o_jogo_desenha(mob):
    """Fora dos limites do modelo, o bicho some da tela quando a câmera chega perto da beira."""
    largo, alto, meio = (v * 16 for v in mob.limites)
    p = previa.cantos(previa.partes(mob))
    assert abs(p[:, 0]).max() <= largo / 2 and p[:, 1].max() <= meio + alto / 2
    assert p[:, 1].min() >= meio - alto / 2 or mob.fixo


@todos
def test_o_addon_so_cita_o_que_existe(mob):
    a, texturas = pacote.arquivos(mob), pacote.texturas(mob)
    d = a[f"RP/entity/{mob.nome}.entity.json"]["minecraft:client_entity"]["description"]
    anims = a[f"RP/animations/{mob.nome}.animation.json"]["animations"]
    maquinas = a[f"RP/animation_controllers/{mob.nome}.animation_controllers.json"]["animation_controllers"]
    assert set(d["animations"].values()) <= set(anims) | set(maquinas)
    assert {k for t in d["scripts"]["animate"] for k in (t if isinstance(t, dict) else [t])} <= set(d["animations"])
    # variável que ninguém escreve antes das animações dá erro no jogo
    prontas = {linha.split(" = ")[0] for linha in d["scripts"].get("pre_animation", [])}
    assert set(re.findall(r"\bv\.\w+", json.dumps(anims))) == prontas and all(linha.endswith(";") for linha in d["scripts"].get("pre_animation", []))
    assert all(f"RP/{t}.png" in texturas for t in d["textures"].values())
    assert sorted(f"RP/{t}.png" for t in a["RP/textures/textures_list.json"]) == sorted(texturas)
    corpos = {a[f"RP/models/entity/{mob.nome}{n}.geo.json"]["minecraft:geometry"][0]["description"]["identifier"] for n in ("", ".longe")}
    assert set(d["geometry"].values()) == corpos and set(d["materials"]) == {"default", *(["furado"] if mob.furados() else [])}
    c = a[f"RP/render_controllers/{mob.nome}.render_controllers.json"]["render_controllers"][d["render_controllers"][0]]
    assert set(re.findall(r"Texture\.(\w+)", json.dumps(c))) == set(d["textures"])
    e = a[f"BP/entities/{mob.nome}.json"]["minecraft:entity"]
    assert e["description"]["identifier"] == d["identifier"] == mob.id
    grupos, eventos = e["component_groups"], e["events"]
    assert not {k for g in grupos.values() for k in g} & set(e["components"]), "o que os eventos trocam não fica também na base"
    texto = json.dumps(eventos)
    citados = {g for lista in re.findall(r'"component_groups": \[([^\]]*)\]', texto) for g in re.findall(r'"([^"]+)"', lista)}
    assert citados == set(grupos)
    pedidos = {i["on_interact"]["event"] for i in e["components"]["minecraft:interact"]["interactions"]} | {g["minecraft:timer"]["time_down_event"]["event"] for g in grupos.values() if "minecraft:timer" in g}
    assert pedidos <= set(eventos)
    itens = [i for _, i in mob.acoes.values()]
    assert len(set(itens)) == len(itens), "cada ação com o seu item"
    for lingua in ("pt_BR", "en_US"):
        for texto in (a[f"RP/texts/{lingua}.lang"],):
            assert f"entity.{mob.id}.name=" in texto and all(f"action.{DONO}.{acao}=" in texto for acao in mob.acoes)


def test_as_medidas_da_folha_do_golem_de_sucata():
    """Tronco de 20 por 12, vigas de 22x2x14, e os nomes da hierarquia da folha."""
    ossos = {b["name"]: b for b in MOBS[0].montado()[0]}
    assert {"root", "body", "head", "chimney", "backpack", "arm_right", "arm_left", "leg_right", "leg_left"} <= set(ossos)
    tamanhos = [c["size"] for c in ossos["torso"]["cubes"]]
    assert tamanhos.count([22, 2, 14]) == 2 and any(w == 20 and d == 12 for w, _, d in tamanhos)


def test_o_gelo_so_aparece_na_fornalha_apagada():
    a = pacote.arquivos()["RP/render_controllers/golem_de_fornalha.render_controllers.json"]["render_controllers"]["controller.render.golem_de_fornalha"]
    contas = {o: v for p in a["part_visibility"] for o, v in p.items()}
    assert set(contas) == {"ice", "ice_furado", "fire"} and contas["ice"] == contas["ice_furado"]
    conta = contas["ice"]
    assert avaliar(conta.replace(f"q.property('{DONO}:estado')", "q.estado"), {"q.estado": 0}) == 0 and avaliar(conta.replace(f"q.property('{DONO}:estado')", "q.estado"), {"q.estado": 1}) == 1
    aceso, apagado = (np.asarray(MOBS[1].montado(e)[1])[..., 3] for e in ("aceso", "apagado"))
    assert (aceso == 18).any() and not (apagado == 18).any(), "apagado não tem luz própria"


def _roda(entidade, evento, tem, props):
    """O que um evento faz com os grupos e as propriedades, na ordem do arquivo."""
    for passo in entidade["events"][evento].get("sequence", [entidade["events"][evento]]):
        f = passo.get("filters", {})
        passa = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b}
        contas = [passa[x["operator"]](props[x["domain"]], x["value"]) for x in f.get("any_of", f.get("all_of", []))]
        if not f or (any(contas) if "any_of" in f else all(contas)):
            tem -= set(passo.get("remove", {}).get("component_groups", []))
            entra = passo.get("add", {}).get("component_groups", [])
            for g in entra:
                assert not {k for outro in tem for k in entidade["component_groups"][outro]} & set(entidade["component_groups"][g]), "dois grupos no mesmo componente"
                tem.add(g)
            props |= passo.get("set_property", {})


@todos
def test_cada_acao_toca_e_ele_volta_ao_normal(mob):
    e = pacote.entidade(mob)["minecraft:entity"]
    tem, props = set(), {k: v["default"] for k, v in e["description"]["properties"].items()}
    _roda(e, "minecraft:entity_spawned", tem, props)
    assert tem == {f"{DONO}:solto"}
    for i, nome in enumerate(mob.acoes, 1):
        parado = mob.travado_em(mob.no_estado.get(nome))
        _roda(e, f"{DONO}:faz_{nome}", tem, props)
        assert tem == {f"{DONO}:caido" if parado else f"{DONO}:preso", f"{DONO}:faz_{nome}"} and props[f"{DONO}:acao"] == i
        _roda(e, f"{DONO}:para", tem, props)
        assert tem == {f"{DONO}:caido" if parado else f"{DONO}:solto"} and props[f"{DONO}:acao"] == 0
        if mob.voa:
            (g,) = tem
            assert e["component_groups"][g]["minecraft:physics"]["has_gravity"] is parado, "apagado, ele cai"


def test_o_martelo_encosta_no_sino():
    sino = next(m for m in MOBS if m.nome == "golem_de_sino")
    t = previa.partes(sino, previa.pose(sino, {"parado": .55, "tocar": .55}))
    martelo, cabeca = (previa.cantos([p for p in t if p[0]["name"] == n]) for n in ("hammer", "head"))
    folga = np.maximum(martelo.min(0) - cabeca.max(0), cabeca.min(0) - martelo.max(0)).max()
    assert folga < .5, folga


def test_o_rabo_do_tatu_bate_na_bigorna():
    tatu = next(m for m in MOBS if m.nome == "tatu_bigorna")
    t = previa.partes(tatu, previa.pose(tatu, {"parado": .7, "martelar": .7}))
    ossos = {b["name"] for b, *_ in t}
    martelo, bigorna = (previa.cantos([p for p in t if p[0]["name"] == n]) for n in ("hammer" if "hammer" in ossos else "tail_tip", "anvil"))
    folga = np.maximum(martelo.min(0) - bigorna.max(0), bigorna.min(0) - martelo.max(0)).max()
    assert folga < .6, folga


def test_a_mao_esquerda_da_sentinela_pega_a_espada():
    """No golpe, as duas mãos no cabo; na guarda, a esquerda apoia a lâmina (as contas são de ferramentas/maos.py)."""
    mob = next(m for m in MOBS if m.nome == "sentinela_real")
    for acao, t, ponto in (("golpe", .5, (7.5, 10.3, 0)), ("golpe", .72, (7.5, 10.3, 0)), ("golpe", 1.1, (7.5, 10.3, 0)), ("guarda", 1.0, (7.5, 28, 1.2))):
        lugar = {b["name"]: onde for b, onde, _ in previa.partes(mob, previa.pose(mob, {acao: t}))}
        assert np.linalg.norm(np.subtract(lugar["gauntlet_left"]((-7.5, 12.7, .05)), lugar["sword"](ponto))) < 1.5, (acao, t)


def test_o_monte_da_sentinela_fica_em_cima_do_chao():
    mob = next(m for m in MOBS if m.nome == "sentinela_real")
    for b, onde, folha in previa.partes(mob, previa.pose(mob, {"desmontar": 2.0})):
        if b.get("cubes") and b["name"] not in ("cape", "cape_low", "soul"):
            assert -1.2 < previa.cantos([(b, onde, folha)])[:, 1].min() < 12, b["name"]


def test_o_caranguejo_escondido_e_so_um_bau():
    mob = next(m for m in MOBS if m.nome == "caranguejo_bau")
    for b, onde, folha in previa.partes(mob, previa.pose(mob, {"parado": 1.0, "esconder": 1.0})):
        if b.get("cubes") and b["name"] not in ("chest", "lid"):
            assert previa.cantos([(b, onde, folha)])[:, 1].max() < .3, b["name"]


def test_a_magnetita_troca_de_pose_segura_o_item_e_carrega_a_chunk():
    mob = next(m for m in MOBS if m.nome == "golem_de_magnetita")
    e = pacote.entidade(mob)["minecraft:entity"]
    conta = e["events"][pacote.TROCA_POSE]["set_property"][pacote.ESTADO].replace(f"query.property('{pacote.ESTADO}')", "q.pose")
    n = len(mob.estados)
    assert [avaliar(conta, {"q.pose": i}) for i in range(n)] == [(i + 1) % n for i in range(n)]
    toques = e["components"]["minecraft:interact"]["interactions"]
    assert toques[0]["on_interact"]["event"] == pacote.TROCA_POSE and [t for t in toques if t.get("give_item") and t.get("take_item")]
    assert e["components"]["minecraft:inventory"]["inventory_size"] == 1 and "minecraft:tick_world" in e["components"]
    assert not {"example"} & {b["name"] for b in mob.geometria()["minecraft:geometry"][0]["bones"]}, "a espada da prévia não vai para o jogo"


def test_o_que_a_lapide_guarda_fica_enterrado():
    """O baú e os itens só aparecem quando ele cava. Na pazada, o monte amassa um pouco e continua cobrindo."""
    mob = next(m for m in MOBS if m.nome == "golem_de_lapide")
    for mexe in ({}, *(previa.pose(mob, {"proteger": t}) for t in np.linspace(.3, 1.8, 16)), *(previa.pose(mob, {"descansar": t}) for t in (1, 2, 3))):
        caixas = {b["name"]: previa.cantos([(b, onde, folha)]) for b, onde, folha in previa.partes(mob, mexe) if b.get("cubes")}
        monte = caixas["mound"][:16]                         # os dois degraus de terra, sem as flores
        for nome in ("chest", "lid", "item_sword", "item_apple", "clod"):
            p = caixas[nome]
            assert (p[:, [0, 2]].max(0) < monte[:, [0, 2]].max(0)).all() and (p[:, [0, 2]].min(0) > monte[:, [0, 2]].min(0)).all() and p[:, 1].max() < monte[:, 1].max(), nome


@pytest.mark.parametrize("mob", [m for m in MOBS if m.nome == "baleia_das_nuvens"], ids=lambda m: m.nome)
def test_a_nadadeira_da_baleia_espera_no_chao_e_pousa_na_beira_do_jardim(mob):
    """No `pousar` a nadadeira esquerda deita no chão, quieta, e depois dobra por cima do flanco até a ponta pousar na beira do canteiro, sem entrar nele.
    A batida de asa do parado continua tocando por baixo, em qualquer fase (o parado e a ação têm cada um o seu tempo, e o tempo de vida é um só): a ação desfaz ela."""
    def cantos(mexe, osso): return next(previa.cantos([(b, onde, folha)]) for b, onde, folha in previa.partes(mob, mexe) if b["name"] == osso)
    for vida in np.linspace(0, 6, 13):
        for t in (*np.arange(2.4, 4.21, .05), 5.1, 5.5):
            mexe = previa.pose(mob, {"parado": vida, "pousar": t}, life_time=vida + 7)
            if t < 4.5:                                      # do pouso até ela sair do chão, sem afundar nem antes nem depois da espera
                assert -1 < cantos(mexe, "fin_tip_left")[:, 1].min() < (1.2 if 2.9 <= t <= 3.9 else 4), (vida, t)
            else:                                            # a nadadeira e o jardim são do mesmo corpo: sem o giro dele, a beira do canteiro fica em pé
                reto = {o: v for o, v in mexe.items() if o != "body"}
                ponta, beira = cantos(reto, "fin_tip_left") * (-1, 1, 1), (cantos(reto, "garden")[:8] * (-1, 1, 1)).max(0)[:2]
                assert np.abs(ponta[12:, :2] - beira).max() < 4 and not (ponta[:, :2] < beira).all(1).any(), (vida, t)


def test_a_cusparada_do_coagulo_so_sai_quando_ele_cospe():
    """Parado, andando, olhando para qualquer lado e nas outras ações, a cusparada fica inteira dentro do miolo da bola; e as gotas ajudantes, fora do pingar."""
    mob = next(m for m in MOBS if m.nome == "coagulo")
    (x, y, z), (w, h, d) = next((c["origin"], c["size"]) for c in next(b for b in mob.montado()[0] if b["name"] == "flesh")["cubes"] if c["size"] == [10.9, 10.7, 10.8])
    olhares = [dict(target_x_rotation=a, target_y_rotation=b) for a in (-60, 0, 60) for b in (-50, 0, 50)]
    poses = [(None, previa.pose(mob, {"parado": t, "andar": t}, anda=2 * t, modified_move_speed=1, **q)) for t in np.linspace(0, 3, 7) for q in olhares]
    poses += [(acao, previa.pose(mob, {"parado": t, acao: t}, **q)) for acao, (dura, _) in mob.acoes.items() for t in np.linspace(0, dura, 23) for q in olhares[::4]]
    for acao, mexe in poses:
        onde = {b["name"]: (b, lugar, folha) for b, lugar, folha in previa.partes(mob, mexe)}
        r, t = np.array(onde["flesh"][1].r), np.array(onde["flesh"][1].t)
        for nome, solta in (("glob", "cuspir_longe"), ("fall_0", "pingar"), ("fall_1", "pingar")):
            if acao != solta:
                p = np.linalg.solve(r, (previa.cantos([onde[nome]]) - t).T).T      # no espaço da carne, que incha, murcha e gira
                assert (p > (-(x + w), y, z)).all() and (p < (-x, y + h, z + d)).all(), (nome, acao)


def test_a_rainha_amola_na_beira_do_rebolo_e_guarda_as_faiscas_dentro_dele():
    """Amolando, as lâminas encostam na beira do rebolo do meio sem entrar na pedra. Fora das ações, as faíscas e os glifos ficam no miolo do rebolo de baixo."""
    mob = next(m for m in MOBS if m.nome == "rainha_esmeril")

    def fundo(mexe, roda, quem):
        """Quanto cada canto está dentro do rebolo (negativo: a folga)."""
        caixas = {b["name"]: previa.cantos([(b, onde, folha)]) for b, onde, folha in previa.partes(mob, mexe) if b.get("cubes")}
        pedra, p = caixas[roda], np.concatenate([k for n, k in caixas.items() if n.startswith(quem)])
        raio = np.hypot(pedra[:, 0], pedra[:, 2]).max() * np.cos(np.pi / 8)
        return np.minimum.reduce([raio - np.hypot(p[:, 0], p[:, 2]), p[:, 1] - pedra[:, 1].min(), pedra[:, 1].max() - p[:, 1]])
    for t in np.linspace(.9, 2.05, 12):
        assert -4 < fundo(previa.pose(mob, {"parado": t, "amolar": t}), "wheel_mid", "blade_").max() < 0, t
    for t in (0, 1.3, 2.9):
        assert fundo(previa.pose(mob, {"parado": t}), "wheel_low", ("spark_", "glyph_")).min() > .5, t


def test_a_armadura_derrubada_do_marionetista_fica_dentro_do_peito():
    """A armadura que caiu não some: fica encolhida dentro do peito dele, que é um cubo fechado. Nenhum canto dela, nem dos fios, pode sair dali: parado, andando, caído ou morto,
    nem enquanto ele despenca, se levanta ou tomba, com o peito dobrando em volta do que guarda."""
    mob, tempos = next(m for m in MOBS if m.nome == "marionetista"), np.linspace(0, 9, 10)
    casos = [("um", "b", {"parado_um": t}) for t in tempos] + [("um", "b", {"parado_um": t, "andar_um": t}) for t in tempos] + [("nenhum", "ab", {"caido": t}) for t in tempos]
    casos += [("um", "b", {"parado_um": t, "cortar": t}) for t in (2.6, 2.9, 3.2)] + [("nenhum", "b", {"caido": t, "cair": t}) for t in np.linspace(0, 3.6, 19)] + [("nenhum", "a", {"caido": t, "cair": t}) for t in np.linspace(2, 3.6, 9)]
    casos += [("dois", "ab", {"parado": t, "erguer": t}) for t in np.linspace(0, 2.15, 12)] + [("nenhum", "ab", {"caido": t, "morte": t}) for t in np.linspace(0, 4.2, 22)]
    for estado, guardadas, toca in casos:
        todas = previa.partes(mob, previa.pose(mob, toca, anda=toca.get("andar_um", 0), modified_move_speed=1), estado)
        peito, onde = next((b["cubes"][0], onde) for b, onde, _ in todas if b["name"] == "torso")
        (x, y, z), (w, h, d) = peito["origin"], peito["size"]
        for k in guardadas:
            dela = [p for p in todas if p[0]["name"].endswith(f"_{k}") and not p[0]["name"].startswith(("cross", "wood"))]
            assert len(dela) == 14, "quatro fios, quatro pêndulos, quatro peças e duas pernas"
            dentro = (previa.cantos(dela) - onde.t) @ np.linalg.inv(onde.r).T       # no espaço do peito, para valer com ele dobrado
            assert ((dentro > (-x - w, y, z)) & (dentro < (-x, y + h, z + d))).all(), (estado, k, toca)


def test_o_anel_e_a_mancha_do_zumbi_ficam_dentro_da_bacia():
    """O anel do grito e a mancha de sculk só aparecem na hora deles: parado, andando, mordendo e escutando, a bacia cobre os dois."""
    mob = next(m for m in MOBS if m.nome == "zumbi_primordial")
    soltas = [("morder", t) for t in np.linspace(0, 1.6, 17)] + [("escutar", t) for t in np.linspace(0, 3, 16)]
    for mexe in ({}, *(previa.pose(mob, {"parado": t, "andar": t}, anda=t * 2) for t in np.linspace(0, 6, 25)), *(previa.pose(mob, {"parado": t, acao: t}) for acao, t in soltas)):
        caixas = {b["name"]: previa.cantos([(b, onde, folha)]) for b, onde, folha in previa.partes(mob, mexe) if b.get("cubes")}
        bacia = caixas["body"]
        for nome in ("wave", "patch"):
            p = caixas[nome]
            assert (p.max(0) < bacia.max(0)).all() and (p.min(0) > bacia.min(0)).all(), nome


def test_a_biela_da_locomotiva_da_a_volta_sem_girar():
    """A biela vai presa no pino da roda e fica sempre deitada, andando e quando as rodas patinam na partida."""
    mob = next(m for m in MOBS if m.nome == "locomotiva")
    poses = [previa.pose(mob, {"parado": 0, "andar": 0}, anda=float(d), modified_move_speed=1) for d in np.linspace(0, 2, 9)] + [previa.pose(mob, {"parado": t, "arrancar_trem": t}) for t in np.linspace(.3, 1.1, 5)]
    alturas = set()
    for mexe in poses:
        ossos = {b["name"]: (b, onde) for b, onde, _ in previa.partes(mob, mexe)}
        for nome in ("rod_left", "rod_right"):
            b, onde = ossos[nome]
            assert np.allclose(onde.r, np.eye(3), atol=1e-6), nome
            pino, eixo = onde(espelha(b["pivot"])), ossos["axle_mid"][0]["pivot"]
            assert abs(np.hypot(pino[1] - eixo[1], pino[2] - eixo[2]) - 2.5) < 1e-6, nome
            alturas.add(round(pino[1], 1))
    assert len(alturas) > 4, "a biela sobe e desce com a roda"


def test_os_dois_passageiros_cabem_no_vagao():
    """Cada um senta em cima de um banco, com a cabeça embaixo do teto e longe dos lampiões, e o lugar do addon é o ponto do modelo (no addon o z é positivo para a frente)."""
    mob = next(m for m in MOBS if m.nome == "vagao_de_passageiros")
    corpo = next(b for b in mob.montado()[0] if b["name"] == "body")
    teto = max(corpo["cubes"], key=lambda c: c["size"][0] * c["size"][2])
    monta = mob.componentes["minecraft:rideable"]
    assert list(corpo["locators"]) == ["seat_1", "seat_2"] and monta["seat_count"] == len(monta["seats"]) == 2
    for (x, y, z), lugar in zip(corpo["locators"].values(), monta["seats"]):
        assert np.allclose(lugar["position"], (x, y / 16 - .2, -z / 16), atol=.01)
        assert y + 20 <= teto["origin"][1], "um jogador sentado tem 20 de altura"
        assert any(abs(c["origin"][1] + c["size"][1] - y) < .01 and c["origin"][0] < x - 4 and x + 4 < c["origin"][0] + c["size"][0] and c["origin"][2] < z < c["origin"][2] + c["size"][2] for c in corpo["cubes"]), "tem banco embaixo"
    # a cabeça é uma caixa de 8 a partir de 12 acima do assento, e não acompanha os ossos: os lampiões não tocam nela parados, andando, nem balançando numa ação
    cabecas = [np.array(((x - 4, y + 12, z - 4), (x + 4, y + 20, z + 4))) for x, y, z in corpo["locators"].values()]
    poses = [previa.pose(mob, {"parado": t, "andar": t}, anda=1.7 * t, modified_move_speed=1) for t in np.linspace(0, 9, 60)]
    poses += [previa.pose(mob, {"parado": t, nome: t}) for nome, (dura, _) in mob.acoes.items() for t in np.linspace(0, dura, 60)]
    for mexe in poses:
        for b, onde, folha in previa.partes(mob, mexe):
            for c in b.get("cubes", []) if b["name"].startswith("lantern") else []:
                p = previa.cantos([({"cubes": [c]}, onde, folha)])
                assert all(np.maximum(p.min(0) - cima, baixo - p.max(0)).max() > .2 for baixo, cima in cabecas), b["name"]


def test_as_lascas_e_os_sopros_da_britadeira_ficam_guardados():
    """Fora da ação deles, as lascas e os sopros ficam dentro da carcaça e do pistão: pintados de magenta, nenhum ponto aparece, nem com ela tremendo, pulando ou inchando."""
    mob = next(m for m in MOBS if m.nome == "britadeira")
    lascas, sopros = {f"chip_{i}" for i in range(5)}, {"puff_left", "puff_right"}
    for toca, guardados in (({}, lascas | sopros), ({"ligada": .7}, lascas | sopros), ({"ligada": 1.13, "dar_partida": 1.13}, lascas | {"puff_right"}), ({"ligada": 2.3, "superaquecer": 2.3}, lascas), ({"parado": 1.86, "desligar": 1.86}, lascas | {"puff_right"})):
        todas = [(b, onde, np.full_like(folha, (255, 0, 255, 255)) if b["name"] in guardados else folha) for b, onde, folha in previa.partes(mob, previa.pose(mob, toca))]
        for giro, inclina in ((35, 20), (215, 20), (0, -70), (0, 80)):
            img = np.asarray(previa.desenhar(todas, giro, inclina, 8, (240, 240), cabe=1.1)).astype(int)
            assert not ((img[..., 0] > 200) & (img[..., 1] < 40) & (img[..., 2] > 200)).any(), (toca, giro, inclina)


def test_o_que_o_motor_guarda_fica_dentro_da_carcaca():
    """O clarão, a fuligem e os riscos de pó só saem da chapa na ação deles."""
    mob = next(m for m in MOBS if m.nome == "bloco_motor")
    usa = {"pulso": {"flare", "flare_back"}, "engasgar": {"flare", "puff"}, "ligar_motor": {"puff"}, "desligar_motor": {"puff"}}
    guarda = {"flare", "flare_back", "puff", "streak_front", "streak_back", "streak_left", "streak_right"}
    for acao, t in [(None, t) for t in np.linspace(0, 1, 9)] + [(a, t) for a, (dura, _) in mob.acoes.items() for t in np.linspace(0, dura, 41)]:
        for fase in (0, .4):
            fica = mob.parado_em(mob.no_estado.get(acao, "ligado" if acao is None else None))
            lugar = previa.partes(mob, previa.pose(mob, {fica: t + fase, **({acao: t} if acao else {})}))
            corpo = next(onde for b, onde, _ in lugar if b["name"] == "body")
            for b, onde, folha in lugar:
                if b["name"] in guarda - usa.get(acao, set()) and not (acao == "pulso" and b["name"].startswith("streak")):
                    p = np.linalg.solve(np.array(corpo.r), (previa.cantos([(b, onde, folha)]) - corpo.t).T).T
                    assert abs(p[:, [0, 2]]).max() < 7.5 and .5 < p[:, 1].min() and p[:, 1].max() < 15.5, (b["name"], acao, t)


@pytest.mark.parametrize("vida", (0, 4, 5, 5.5, 6, 6.5))
def test_o_repelao_do_feiticeiro_pillager_nao_entorta_as_acoes(vida):
    """Em qualquer ponto do repelão da pata, os chifres do cajado e a gaiola não somem dentro do chão, e a cabeça de luz nasce bem na frente dele."""
    mob = next(m for m in MOBS if m.nome == "feiticeiro_pillager")

    def onde_estao(acao, t, ossos):
        return previa.cantos([p for p in previa.partes(mob, previa.pose(mob, {"parado": t, acao: t}, life_time=vida + t)) if p[0].get("cubes") and p[0]["name"].startswith(ossos)])
    for t in np.linspace(0, mob.acoes["cajadada"][0], 46):
        assert onde_estao("cajadada", t, ("staff", "cage", "flame"))[:, 1].min() > -1, round(float(t), 2)
    for t in (2.2, 2.6, 2.9):
        x = onde_estao("transformar", t, "ghost")[:, 0]
        assert abs(x.min() + x.max()) < 2, (t, x.min(), x.max())


def test_o_besouro_fingindo_de_pedra_nao_mostra_pata_nem_cabeca():
    """Enquanto ele espera, só o casco e a picareta aparecem: o resto fica dentro do corpo, e o casco encosta no chão. Na dobra e na desdobra, nada atravessa a pedra."""
    mob = next(m for m in MOBS if m.nome == "besouro_assassino")

    def caixas_em(t): return {b["name"]: previa.cantos([(b, onde, folha)]) for b, onde, folha in previa.partes(mob, previa.pose(mob, {"parado": t, "virar_pedra": t})) if b.get("cubes")}
    for t in (.9, 1.5, 2):
        caixas = caixas_em(t)
        casco = np.concatenate([p for n, p in caixas.items() if n in ("body", "case_left", "case_right")])
        assert abs(casco[:, 1].min()) < .8, t
        for nome, p in caixas.items():
            if nome not in ("body", "case_left", "case_right", "pickaxe", "rope"):
                assert (p.max(0) < casco.max(0)).all() and (p.min(0) > casco.min(0)).all(), (nome, t)
    for t in (.42, .5, 4.15):
        caixas = caixas_em(t)
        largo = max(abs(caixas[n][:, 0]).max() for n in ("case_left", "case_right"))
        for nome, p in caixas.items():
            if "mandible" in nome:
                assert np.ptp(p, 0).max() < 1.5, (nome, t, "só cresce com a cabeça do lado de fora")
            elif nome.startswith(("leg", "shin")):
                assert abs(p[:, 0]).max() < largo, (nome, t, "as patas dobram para baixo do casco")


def test_a_balanca_do_mercador_comprador_fica_no_prumo():
    """O braço e o tronco giram, e o cabo da balança continua em pé; o travessão tomba na pesagem, e os pratos ficam deitados."""
    mob = next(m for m in MOBS if m.nome == "mercador_comprador")
    for acao, (dura, _) in mob.acoes.items():
        for t in np.linspace(0, dura, 60):
            lugar = {b["name"]: onde for b, onde, _ in previa.partes(mob, previa.pose(mob, {acao: float(t)}))}
            for nome in ("scale", "pan_left", "pan_right"):
                assert lugar[nome].r[1][1] > .985, (acao, round(float(t), 2), nome)      # menos de dez graus
    tomba = {b["name"]: onde for b, onde, _ in previa.partes(mob, previa.pose(mob, {"pesar": 1.95}))}
    assert tomba["beam"].r[1][1] < .97, "a mercadoria pesa"


def test_as_casas_guardadas_do_eremita_ficam_dentro_do_casco():
    """A casa que ele não veste e o monte de areia ficam encolhidos no miolo do casco, nos três estados e no meio de cada ação, para onde ele for."""
    mob = next(m for m in MOBS if m.nome == "caranguejo_eremita")
    cenas = [(e, {mob.parado_em(e): t, **({} if mob.travado_em(e) else {mob.anda_em(e): t})}, t) for e in mob.estados for t in np.linspace(0, 9, 19)]
    cenas += [(mob.no_estado.get(a, mob.estados[0]), {mob.parado_em(mob.no_estado.get(a)): t, a: t}, 0) for a, (dura, _) in mob.acoes.items() for t in np.arange(.035, dura, .05)]       # fora da troca, que dura um centésimo
    guardadas = {e: set() for e in mob.estados}
    for estado, toca, anda in cenas:
        mexe = previa.pose(mob, toca, anda=anda, modified_move_speed=1)
        ossos = {b["name"]: (b, onde, folha) for b, onde, folha in previa.partes(mob, mexe)}
        b, onde, _ = ossos["body"]
        casco, volta = b["cubes"][0], np.linalg.inv(np.array(onde.r))
        for casa in ("shell", "helmet", "bucket", "mound"):
            if max(mexe.get(casa, {}).get("scale", (1, 1, 1))) < .051:
                p = (previa.cantos([ossos[casa]] + [ossos["handle"]] * (casa == "bucket")) - onde.t) @ volta.T * (-1, 1, 1)       # nas medidas do casco
                assert (p > np.array(casco["origin"]) + .3).all() and (p < np.add(casco["origin"], casco["size"]) - .3).all(), (estado, casa, toca)
                if len(toca) < 2 or mob.anda_em(estado) in toca:
                    guardadas[estado].add(casa)
    assert guardadas == {"nautilo": {"helmet", "bucket", "mound"}, "capacete": {"shell", "bucket", "mound"}, "enterrado": {"shell", "helmet"}}
