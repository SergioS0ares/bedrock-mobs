"""Bloco Britadeira: a britadeira encolhida para caber em um bloco de verdade, que se põe no mundo e solta pulsos de redstone.

O estado `mobs:passo` diz tudo: 0 é o repouso, e de 1 a 8 ele está ligado. Nos passos ímpares a ponta bate no chão e o bloco dá sinal 15 para os seis lados; nos pares ela sobe
e o sinal some. Cada passo dura meio segundo, e o volante anda um oitavo de volta. Um bloco não tem animação: cada passo é uma geometria, com as mesmas peças em outro lugar
(`pose`), e quem troca de passo é o scripts/bloco_britadeira.js. Assim não há entidade junto dele, e parado ele não custa quase nada."""
import math

from PIL import Image

from .base import DONO, LADOS, Mob, _encaixa, anel, cubo as c, osso, sempre
from .britadeira import FERRO_MOTOR, LATAO, PEDRA, PEDREGULHO, REDSTONE, VIDRO, boca, brasa, cano, carcaca, cravo, haste, latao, mostrador, no, pano, ponteiro, punho, sapata, tabua, trilho, valvula, vigia
from .tinta import nada, onde

NOME = "bloco_britadeira"
ID, PASSO, COMPONENTE = f"{DONO}:{NOME}", f"{DONO}:passo", f"{DONO}:pulsar"
TITULO = {"pt_BR": "Bloco Britadeira", "en_US": "Jackhammer Block"}
PASSOS = 8                                                   # ligado, de 1 a 8: uma volta inteira do volante
TIQUES = 10                                                  # quanto dura cada passo: meio segundo batendo, meio segundo subindo
SINAL, LUZ = 15, 7
DESCE = 1.5                                                  # quanto a ponta desce para encostar no chão
MOTOR, RAIO = 10, 2.9                                        # a altura do meio do motor, e o raio do volante
EIXO, PINO, AGULHA = (7, MOTOR, 0), (-6.9, MOTOR, 0), (-2.9, 14.2, -5.3)      # em volta do que giram o volante, a alavanca e o ponteiro
VIRA = {"north": 0, "west": 90, "south": 180, "east": -90}   # lado do bloco -> quanto o modelo gira


# ---------- a pintura que a britadeira grande não tem ----------

def costas(t, lado, cubo):
    """Atrás: a grelha de respiro dos dois lados da tomada."""
    carcaca(t, lado, cubo)
    for x in (5, t.w - 9):
        t.cor(FERRO_MOTOR[0], t.caixa(x - 1, 2, 6, t.h - 4))
        t.cor(FERRO_MOTOR[3], t.caixa(x, 3, 4, t.h - 6) & (t.y % 2 == 1))


def espelho(t, lado, cubo):
    """A chapa da alavanca, com o rasgo por onde ela corre."""
    latao(t, lado, cubo)
    t.cor(VIDRO, t.caixa(1, t.h // 2 - 1, t.w - 2, 2))


def vermelho(t, lado, cubo):
    tons = [(120, 10, 8), (176, 18, 12), (228, 40, 24)]
    t.tons(tons, 1 + (t.y == 0) - (t.y == t.h - 1))


def disco(t, lado, cubo):
    """O fundo do volante: escuro, com o aro de latão na beira. Os raios são peças por cima."""
    _, y, z = onde(t, lado, cubo)
    t.cor(FERRO_MOTOR[0], t.y >= 0)
    t.tons(LATAO, 2, (y - MOTOR) ** 2 + z * z > (RAIO - .9) ** 2)


def brita(t, lado, cubo):
    """O corpo de pedra do pistão. É baixo demais para levar a moldura que ele tem na britadeira grande."""
    t.tons(PEDRA, PEDREGULHO[(t.y + 4) % 12, (t.x + 5 * (lado in ("east", "west"))) % 16])


def tomada(t, lado, cubo):
    """A saída do pulso, com o pó de redstone apagado lá no fundo."""
    boca(t, lado, cubo)
    t.tons(REDSTONE, 1 - (t.beira() == 2), t.beira() >= 2)


# ---------- o corpo ----------

def corpo(estado="repouso"):
    largo = 2 * RAIO * math.tan(math.pi / 8)
    volante = [c(latao, [EIXO[0] - (.9 - .12 * k) / 2, MOTOR - RAIO, -largo / 2], [.9 - .12 * k, 2 * RAIO, largo], [45 * k, 0, 0] if k else None, EIXO, east=disco, west=disco) for k in range(4)]
    volante += [c(latao, [EIXO[0] - g / 2, MOTOR - a / 2, -b / 2], [g, a, b], None, EIXO) for g, a, b in ((1.04, 5, .8), (1.1, .8, 5))]      # os raios, em cruz
    quinas = [c(latao, [x, y, z], [3, 2.5, 3]) for x in (-8, 5) for y in (0, 13.5) for z in (-8, 5)]
    lados = [c(trilho, [x, y, -5], [1.3, 1.3, 10]) for x in (-7.3, 6) for y in (.3, 14.2)]                       # os trilhos que fecham a armação de cada lado
    postes = [c(trilho, [x, 2.5, z], [1.8, 11, 1.8]) for x in (-7.5, 5.7) for z in (-7.5, 5.7)]
    return [
        osso("root", None, (0, 0, 0), [
            *quinas, *postes, *lados,
            c(carcaca, [-6, 7, -6], [12, 6, 12], north=vigia, south=costas),
            c(brita, [-4.5, 5.5, -4.5], [9, 1.5, 9]),
            *anel(latao, (0, MOTOR, -6.4), 3, 2.1, .8),
            c(latao, [-1.7, MOTOR - 1.7, 6], [3.4, 3.4, .7], south=tomada),               # a tomada, atrás
            c(latao, [6, MOTOR - .7, -.7], [.8, 1.4, 1.4]),                               # o eixo do volante
            c(espelho, [-6.5, 7.9, -1.9], [.5, 4.2, 3.8]),
            c(trilho, [-6.5, 14.1, -.75], [13, 1.5, 1.5]), *[c(punho, [x, 13.9, -.95], [3.2, 1.9, 1.9]) for x in (-5.6, 2.4)],
            *[c(trilho, [x, 13, -.5], [1, 1.2, 1]) for x in (-2.2, 1.2)],
            c(no, [-.95, 13.95, -.95], [1.9, 1.85, 1.9]), c(pano, [-.8, 13.1, -1.3], [1.6, 2.4, .35]),       # o lenço da graxa, amarrado no guidão
            c(mostrador, [-4.4, 13, -5.2], [3, 2.8, .6], south=latao, up=latao, down=latao, east=latao, west=latao),
            c(cano, [2, 13, 2.8], [2, 2.5, 2], up=boca)]),
        osso("ponta", "root", (0, 0, 0), [
            c(haste, [-1.2, 5.5, -1.2], [2.4, 2.4, 2.4]), c(tabua, [-4.5, 4, -4.5], [9, 1.5, 9]), c(sapata, [-4, 3, -4], [8, 1, 8]),
            *[c(cravo, [x - .75, DESCE, z - .75], [1.5, 1.5, 1.5]) for x in (-2.8, 0, 2.8) for z in (-2.8, 0, 2.8)]]),
        osso("volante", "root", EIXO, [*volante, c(latao, [7.3, MOTOR - .6, -.6], [.5, 1.2, 1.2]), c(punho, [7.35, MOTOR + 1.5, -.55], [.6, 1.1, 1.1], east=latao)]),
        osso("alavanca", "root", PINO, [c(trilho, [-7.3, MOTOR - .5, -.45], [.8, 2.6, .9]), c(vermelho, [-7.75, MOTOR + 2, -.8], [1.5, 1.5, 1.6])]),
        osso("ponteiro", "root", AGULHA, [c(ponteiro, [-3.15, 14, -5.35], [.5, 1.3, .3])]),
        *[osso(f"valvula_{n}", "root", (x + .8, 13, 4), [c(valvula, [x, 12, 3.2], [1.6, 2.3, 1.6], up=latao)]) for n, x in (("a", -4), ("b", -1.6))],
        osso("brasa", "root", (0, MOTOR, -6), [c(brasa, [-1.2, MOTOR - 1.2, -6.2], [2.4, 2.4, .2], south=nada)]),
        osso("clarao", "root", (0, MOTOR, 0), [c(brasa, [-1.9, MOTOR - 1.9, -6.4], [3.8, 3.8, .4], south=nada), c(brasa, [-1.1, MOTOR - 1.1, 6.7], [2.2, 2.2, .1], north=nada)])]


def pose(passo):
    """Onde cada peça está: {osso: {position ou rotation}}."""
    bate = passo % 2
    return {"ponta": {"position": [0, -DESCE * bate, 0]}, "volante": {"rotation": [45 * max(0, passo - 1), 0, 0]}, "alavanca": {"rotation": [-36 if passo else 36, 0, 0]},
            "ponteiro": {"rotation": [0, 0, 50 if not passo else -50 if bate else -10]}, "valvula_a": {"position": [0, .5 * bate, 0]}, "valvula_b": {"position": [0, .5 * (1 - bate) * (passo > 0), 0]}}


def escondidos(passo):
    return ("brasa", "clarao") if not passo else ("brasa",) if passo % 2 else ("clarao",)


def movimentos():
    """Só para a página e as imagens: os passos do bloco, com o mesmo tranco que ele tem no jogo."""
    meio = TIQUES / 20
    def degraus(valor): return {f"{t:.2f}": valor(p) for p in range(1, PASSOS + 1) for t in ((p - 1) * meio, p * meio - .01)}
    ligado = {o: {canal: degraus(lambda p, o=o, canal=canal: pose(p)[o][canal]) for canal in canais} for o, canais in pose(1).items()}
    ligado["clarao"] = {"scale": degraus(lambda p: [1, 1, 1] if p % 2 else [.01, .01, .01])}
    return {"parado": sempre(pose(0)), "andar": sempre({}), "ligado": sempre(ligado, animation_length=PASSOS * meio)}


MODELO = Mob(nome=NOME, titulo=TITULO, corpo=corpo, movimentos=movimentos, estados=("repouso", "ligado"), repouso={"ligado": "ligado"}, esconde={"repouso": escondidos(0)}, fixo=True, caixa=(1, 1), limites=(2, 2, .5),
             faz="Um bloco de verdade: ponha no chão e clique com o botão direito para ligar e desligar. Ligado, bate a ponta e solta um pulso de redstone por segundo.")


# ---------- o bloco ----------

def folha():
    """({(osso, cubo, lado): canto na folha}, a folha). As faces iguais dividem a pintura, e cada uma tem uma beira repetida em volta, para a cor da vizinha não vazar de longe."""
    ossos, pintura = MODELO.montado()
    faces = {(b["name"], i, lado): pintura.crop((*uv["uv"], uv["uv"][0] + uv["uv_size"][0], uv["uv"][1] + uv["uv_size"][1])) for b in ossos for i, cubo in enumerate(b.get("cubes", [])) for lado, uv in cubo["uv"].items()}
    dono = {}
    for quem, img in faces.items():
        dono.setdefault((img.size, img.tobytes()), quem)
    for tamanho in (64, 128, 256):
        unicas = [(q, faces[q].width + 2, faces[q].height + 2) for q in dono.values()]
        lugar, alto = _encaixa(unicas, tamanho)
        if alto <= tamanho:
            break
    sai = Image.new("RGB", (tamanho, tamanho), FERRO_MOTOR[1])
    for q, (x, y, w, h) in lugar.items():
        img = faces[q].convert("RGB")
        for a, b in ((0, 0), (2, 0), (0, 2), (2, 2), (1, 0), (0, 1), (2, 1), (1, 2), (1, 1)):
            sai.paste(img, (x + a, y + b))
    return {q: tuple(v + 1 for v in lugar[dono[img.size, img.tobytes()]][:2]) for q, img in faces.items()}, sai


def _no_lugar(cubo, pivo, mexe):
    """O cubo já na pose: o giro do osso soma no dele, porque os dois são no mesmo eixo e em volta do mesmo ponto."""
    sai = {k: v for k, v in cubo.items() if k != "uv"}
    sobe, gira = mexe.get("position", [0, 0, 0]), mexe.get("rotation")
    for k in ("origin", "pivot"):
        if k in sai:
            sai[k] = [round(a + b, 3) for a, b in zip(sai[k], sobe)]
    if gira and any(gira):
        assert cubo.get("pivot", list(pivo)) == list(pivo)
        sai |= {"pivot": list(pivo), "rotation": [(a + b) % 360 for a, b in zip(cubo.get("rotation", [0, 0, 0]), gira)]}
    return sai


def modelo(passo):
    return f"geometry.{NOME}_{passo}"


def geometria(passo, lugares, tamanho):
    cubos = []
    for b in MODELO.montado()[0]:
        if b["name"] in escondidos(passo):
            continue
        for i, cubo in enumerate(b.get("cubes", [])):
            acesa = {"material_instance": "brasa"} if b["name"] in ("brasa", "clarao") else {}
            uv = {lado: {"uv": list(lugares[b["name"], i, lado]), "uv_size": f["uv_size"], **acesa} for lado, f in cubo["uv"].items()}
            cubos.append({**_no_lugar(cubo, b["pivot"], pose(passo).get(b["name"], {})), "uv": uv})
    return {"format_version": "1.16.0", "minecraft:geometry": [{
        "description": {"identifier": modelo(passo), "texture_width": tamanho, "texture_height": tamanho, "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, .5, 0]},
        "bones": [{"name": "bloco", "pivot": [0, 0, 0], "cubes": cubos}]}]}


def bloco():
    pele = {"texture": f"{DONO}_{NOME}", "render_method": "opaque"}
    tintas = {"*": pele, "brasa": {**pele, "face_dimming": False, "ambient_occlusion": False}}
    def quando(passo):
        # a geometria e a pintura andam juntas: o jogo recusa uma sem a outra
        sai = {"minecraft:geometry": {"identifier": modelo(passo)}, "minecraft:material_instances": tintas, "minecraft:light_emission": LUZ}
        return sai | ({"minecraft:redstone_producer": {"power": SINAL, "connected_faces": ["down", "up", "north", "south", "west", "east"]}} if passo % 2 else {})
    return {"format_version": "1.21.130", "minecraft:block": {           # desde a 1.21.130 o sinal se atualiza na troca de estado
        "description": {"identifier": ID, "menu_category": {"category": "items"}, "states": {PASSO: list(range(PASSOS + 1))},
                        "traits": {"minecraft:placement_direction": {"enabled_states": ["minecraft:cardinal_direction"], "y_rotation_offset": 180}}},
        "components": {
            "minecraft:geometry": {"identifier": modelo(0)}, "minecraft:material_instances": tintas,
            "minecraft:destructible_by_mining": {"seconds_to_destroy": 1.5}, "minecraft:light_dampening": 0, "minecraft:map_color": "#4A4E58",
            "minecraft:tick": {"interval_range": [TIQUES, TIQUES], "looping": True}, COMPONENTE: {}},
        "permutations": [*({"condition": f"q.block_state('minecraft:cardinal_direction') == '{lado}'", "components": {"minecraft:transformation": {"rotation": [0, gira, 0]}}} for lado, gira in VIRA.items()),
                         *({"condition": f"q.block_state('{PASSO}') == {p}", "components": quando(p)} for p in range(1, PASSOS + 1))]}}


TEXTOS = {lingua: f"tile.{ID}.name={nome}" for lingua, nome in TITULO.items()}


def arquivos():
    lugares, pintura = folha()
    return {f"BP/blocks/{NOME}.json": bloco(), **{f"RP/models/blocks/{NOME}_{p}.geo.json": geometria(p, lugares, pintura.width) for p in range(PASSOS + 1)},
            "RP/blocks.json": {"format_version": [1, 1, 0], ID: {"sound": "metal"}},
            "RP/textures/terrain_texture.json": {"resource_pack_name": DONO, "texture_name": "atlas.terrain", "padding": 8, "num_mip_levels": 4, "texture_data": {f"{DONO}_{NOME}": {"textures": f"textures/blocks/{NOME}"}}}}


def texturas():
    return {f"RP/textures/blocks/{NOME}.png": folha()[1]}
