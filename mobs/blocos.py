"""O que os blocos de verdade usam igual. Um bloco não tem animação: cada pose dele vira uma geometria, com as mesmas peças em outro lugar.

O corpo é o de um mob comum (`Mob`), só para a folha de textura, as prévias e a página saírem do mesmo jeito."""
from PIL import Image

from .base import DONO, _encaixa

ACESAS = ("brasa", "clarao")                                 # os ossos com luz própria


def folha(modelo):
    """({(osso, cubo, lado): canto na folha}, a folha). As faces iguais dividem a pintura, e cada uma tem uma beira repetida em volta, para a cor da vizinha não vazar de longe."""
    ossos, pintura = modelo.montado()
    faces = {(b["name"], i, lado): pintura.crop((*uv["uv"], uv["uv"][0] + uv["uv_size"][0], uv["uv"][1] + uv["uv_size"][1])) for b in ossos for i, cubo in enumerate(b.get("cubes", [])) for lado, uv in cubo["uv"].items()}
    dono = {}
    for quem, img in faces.items():
        dono.setdefault((img.size, img.tobytes()), quem)
    for tamanho in (64, 128, 256):
        lugar, alto = _encaixa([(q, faces[q].width + 2, faces[q].height + 2) for q in dono.values()], tamanho)
        if alto <= tamanho:
            break
    sai = Image.new("RGB", (tamanho, tamanho), (52, 55, 63))
    for q, (x, y, _, _) in lugar.items():
        img = faces[q].convert("RGB")
        for a, b in ((0, 0), (2, 0), (0, 2), (2, 2), (1, 0), (0, 1), (2, 1), (1, 2), (1, 1)):
            sai.paste(img, (x + a, y + b))
    return {q: tuple(v + 1 for v in lugar[dono[img.size, img.tobytes()]][:2]) for q, img in faces.items()}, sai


def _no_lugar(cubo, pivo, mexe):
    """O cubo já na pose. O giro do osso soma no dele, porque os dois são no mesmo eixo e em volta do mesmo ponto."""
    sai = {k: v for k, v in cubo.items() if k != "uv"}
    gira, anda = mexe.get("rotation"), mexe.get("position", [0, 0, 0])
    if gira and any(gira):
        assert cubo.get("pivot", list(pivo)) == list(pivo)
        sai |= {"pivot": list(pivo), "rotation": [(a + b) % 360 for a, b in zip(cubo.get("rotation", [0, 0, 0]), gira)]}
    return sai | {k: [round(a + b, 3) for a, b in zip(sai[k], anda)] for k in ("origin", "pivot") if k in sai}


def geometria(modelo, nome, pose, escondidos, lugares, tamanho):
    cubos = []
    for b in modelo.montado()[0]:
        if b["name"] in escondidos:
            continue
        for i, cubo in enumerate(b.get("cubes", [])):
            acesa = {"material_instance": "brasa"} if b["name"] in ACESAS else {}
            uv = {lado: {"uv": list(lugares[b["name"], i, lado]), "uv_size": f["uv_size"], **acesa} for lado, f in cubo["uv"].items()}
            cubos.append({**_no_lugar(cubo, b["pivot"], pose.get(b["name"], {})), "uv": uv})
    return {"format_version": "1.16.0", "minecraft:geometry": [{
        "description": {"identifier": nome, "texture_width": tamanho, "texture_height": tamanho, "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, .5, 0]},
        "bones": [{"name": "bloco", "pivot": [0, 0, 0], "cubes": cubos}]}]}


def tintas(nome):
    """Um material só: o jogo recusa o bloco que mistura o opaco com o furado."""
    pele = {"texture": f"{DONO}_{nome}", "render_method": "opaque"}
    return {"*": pele, "brasa": {**pele, "face_dimming": False, "ambient_occlusion": False}}


def comuns(blocos):
    """Os dois arquivos que são um só para todos os blocos do pack."""
    return {"RP/blocks.json": {"format_version": [1, 1, 0], **{b.ID: {"sound": "metal"} for b in blocos}},
            "RP/textures/terrain_texture.json": {"resource_pack_name": DONO, "texture_name": "atlas.terrain", "padding": 8, "num_mip_levels": 4, "texture_data": {f"{DONO}_{b.NOME}": {"textures": f"textures/blocks/{b.NOME}"} for b in blocos}}}
