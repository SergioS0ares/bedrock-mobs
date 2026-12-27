"""O addon de teste: um ovo para cada mob, que anda, olha e mostra cada ação quando você toca nele com o item certo.

Aqui não tem luta nem mecânica: é para ver o corpo, a pintura e os movimentos dentro do jogo. A propriedade `mobs:acao` diz qual ação toca, e
`mobs:estado`, qual pintura (o Golem de Fornalha aceso ou apagado). No seu mod, quem escreve nelas é o seu script ou os seus eventos."""
import numpy as np
from PIL import Image

from . import MOBS
from .base import DONO
from .tinta import Tela  # noqa: F401  (quem só quer pintar importa daqui)

ACAO, ESTADO = f"{DONO}:acao", f"{DONO}:estado"
FUMACA = f"{DONO}:fumaca"
PASTA = f"textures/{DONO}"


def _numeros(mob): return {nome: i for i, nome in enumerate(mob.acoes, 1)}


# ---------- o comportamento ----------

def entidade(mob):
    solto, preso, caido, para = f"{DONO}:solto", f"{DONO}:preso", f"{DONO}:caido", f"{DONO}:para"
    tempos = {nome: f"{DONO}:faz_{nome}" for nome in mob.acoes}
    olhar = {"minecraft:behavior.look_at_player": {"priority": 7, "look_distance": 8, "probability": .02}, "minecraft:behavior.random_look_around": {"priority": 8}}
    if mob.fixo:
        andar = {"minecraft:movement": {"value": 0}, **olhar}
    elif mob.voa:                                            # achar caminho no ar é o que mais pesa num mob: `interval` faz ele pensar nisso de vez em quando
        andar = {"minecraft:movement": {"value": .1}, "minecraft:flying_speed": {"value": .08},
                 "minecraft:behavior.random_hover": {"priority": 6, "xz_dist": 10, "y_dist": 6, "y_offset": -1, "interval": 40, "hover_height": [1, 5]}, **olhar}
    else:
        andar = {"minecraft:movement": {"value": .2}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": .8}, **olhar}
    base = {
        "minecraft:type_family": {"family": [mob.nome, "mob"]}, "minecraft:health": {"value": mob.vida, "max": mob.vida},
        "minecraft:collision_box": {"width": mob.caixa[0], "height": mob.caixa[1]},
        **({} if mob.voa else {"minecraft:physics": {}}), "minecraft:persistent": {}, "minecraft:nameable": {},
        "minecraft:knockback_resistance": {"value": 1}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
        "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 48, "max_dropped_ticks": 7, "use_motion_prediction_hints": True}},   # longe do jogador, menos avisos de posição
        "minecraft:damage_sensor": {"triggers": [{"cause": "fall", "deals_damage": "no"}, {"cause": "suffocation", "deals_damage": "no"}]},
        "minecraft:interact": {"interactions": [{
            "on_interact": {"filters": {"all_of": [{"test": "is_family", "subject": "other", "value": "player"}, {"test": "has_equipment", "subject": "other", "domain": "hand", "value": item.split(":")[1]}]},
                            "event": tempos[nome], "target": "self"},
            "use_item": False, "interact_text": f"action.{DONO}.{nome}"} for nome, (_, item) in mob.acoes.items()]}}
    if mob.voa:
        base |= {"minecraft:can_fly": {}, "minecraft:movement.hover": {}, "minecraft:navigation.hover": {"can_path_over_water": True, "can_path_from_air": True, "avoid_damage_blocks": True}}
    else:
        base |= {"minecraft:movement.basic": {}, "minecraft:jump.static": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True},
                 "minecraft:variable_max_auto_step": {"base_value": 1.0625, "jump_prevented_value": .5625}}
        if not mob.fixo:
            base["minecraft:behavior.float"] = {"priority": 0}
    base |= mob.componentes
    propriedades = {ACAO: {"type": "int", "range": [0, max(1, len(mob.acoes))], "default": 0, "client_sync": True}}
    if len(mob.estados) > 1:
        propriedades[ESTADO] = {"type": "int", "range": [0, len(mob.estados) - 1], "default": 0, "client_sync": True}

    # quem voa leva a gravidade nos grupos, porque ela muda: o Golem de Fornalha apagado cai no chão e fica lá
    no_ar = {"minecraft:flying_speed": {"value": 0}, "minecraft:physics": {"has_gravity": False}} if mob.voa else {}
    grupos = {solto: {**andar, **({"minecraft:physics": {"has_gravity": False}} if mob.voa else {})}, preso: {"minecraft:movement": {"value": 0}, **no_ar}}
    if mob.repouso:
        grupos[caido] = {"minecraft:movement": {"value": 0}, **no_ar, **({"minecraft:physics": {"has_gravity": True}} if mob.voa else {})}
    corpos = list(grupos)
    grupos |= {tempos[nome]: {"minecraft:timer": {"looping": False, "time": dura, "time_down_event": {"event": para, "target": "self"}}} for nome, (dura, _) in mob.acoes.items()}

    def troca(muda, entra, **so_se):
        """Primeiro sai tudo, depois entra o novo: grupos que mexem no mesmo componente não podem se cruzar."""
        return {"sequence": [{**so_se, "set_property": muda, "remove": {"component_groups": [*corpos, *tempos.values()]}}, {**so_se, "add": {"component_groups": entra}}]}

    def faz(nome, numero):
        estado = mob.no_estado.get(nome, mob.estados[0])     # a ação diz em que estado ele fica: apagar apaga, abastecer acende
        return troca({ACAO: numero, **({ESTADO: mob.estados.index(estado)} if len(mob.estados) > 1 else {})}, [caido if estado in mob.repouso else preso, tempos[nome]])

    def no_repouso(sim):
        return {"filters": {"any_of" if sim else "all_of": [{"test": "int_property", "domain": ESTADO, "operator": "==" if sim else "!=", "value": mob.estados.index(e)} for e in mob.repouso]}}
    volta = troca({ACAO: 0}, [solto])
    if mob.repouso:                                          # parado num estado de repouso, ele não volta a andar
        volta = {"sequence": [*troca({ACAO: 0}, [caido], **no_repouso(True))["sequence"], *troca({ACAO: 0}, [solto], **no_repouso(False))["sequence"]]}
    return {"format_version": "1.21.0", "minecraft:entity": {
        "description": {"identifier": mob.id, "is_spawnable": True, "is_summonable": True, "properties": propriedades},
        "components": base, "component_groups": grupos,
        "events": {"minecraft:entity_spawned": {"add": {"component_groups": [solto]}}, **{tempos[nome]: faz(nome, i) for nome, i in _numeros(mob).items()}, para: volta}}}


# ---------- o que aparece ----------

def _q(propriedade): return f"q.property('{propriedade}')"


def materiais(mob):
    """O material mais barato que serve: opaco e de um lado só. Só os ossos com furo na pintura pagam pelo teste de transparência."""
    luz = "_emissive" * mob.tem_luz()
    return {"default": f"entity{luz}", **({"furado": f"entity{luz}_alpha_one_sided" if luz else "entity_alphatest_one_sided"} if mob.furados() else {})}


LONGE = "q.distance_from_camera"


def visual(mob):
    nomes, estados = mob.movimentos(), mob.estados
    animacoes = {n: mob.animacao(n) for n in nomes}
    anda = f"{_q(ACAO)} == 0 ? math.min(1, q.modified_move_speed * 2) : 0"
    # a respiração de quem está parado some de longe; a batida de asa de quem voa, não
    perto = "" if mob.voa else f"{LONGE} < {2 * mob.longe}"
    toca = [{mob.base[0]: perto} if perto else mob.base[0]]
    if mob.repouso:
        toca = [{mob.base[0]: " || ".join(f"{_q(ESTADO)} == {i}" for i, e in enumerate(estados) if e not in mob.repouso)},
                *({a: f"{_q(ESTADO)} == {estados.index(e)}"} for e, a in mob.repouso.items())]
        anda = f"{_q(ESTADO)} == 0 && {anda}"
    toca += [{mob.base[1]: anda}] + (["acoes"] if mob.acoes else [])
    if mob.acoes:
        animacoes["acoes"] = f"controller.animation.{mob.nome}.acoes"
    descricao = {
        "identifier": mob.id, "materials": materiais(mob),
        "textures": {"default" if len(estados) == 1 else e: f"{PASTA}/{mob.textura_de(e)}" for e in estados},
        "geometry": {"default": mob.modelo, "longe": f"{mob.modelo}.longe"}, "animations": animacoes, "scripts": {"animate": toca}, "render_controllers": [f"controller.render.{mob.nome}"],
        "spawn_egg": {"base_color": mob.ovo[0], "overlay_color": mob.ovo[1]}}
    if mob.solta_fumaca():
        animacoes["fumaca"] = f"controller.animation.{mob.nome}.fumaca"
        toca.append("fumaca")
        descricao["particle_effects"] = {"fumaca": FUMACA}
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": descricao}}


def desenho(mob):
    """O corpo de perto ou o de longe, qual textura e quais ossos aparecem em cada estado."""
    listas = {"geometries": {"Array.corpos": ["Geometry.default", "Geometry.longe"]}}
    c = {"arrays": listas, "geometry": f"Array.corpos[{LONGE} > {mob.longe}]", "materials": [{"*": "Material.default"}, *({o: "Material.furado"} for o in mob.furados())], "textures": ["Texture.default"]}
    if len(mob.estados) > 1:
        listas["textures"] = {"Array.estados": [f"Texture.{e}" for e in mob.estados]}
        c["textures"] = [f"Array.estados[{_q(ESTADO)}]"]
    # o que some leva junto o osso dos cubos com furo dele
    some = [{o: f"{_q(ESTADO)} != {mob.estados.index(e)}"} for e, ossos in mob.esconde.items() for o in mob.com_furado(ossos)]
    if some:
        c["part_visibility"] = some
    return {"format_version": "1.8.0", "render_controllers": {f"controller.render.{mob.nome}": c}}


def controles(mob):
    """Um estado por ação, e o vai e vem que solta a fumaça de tempos em tempos."""
    sai = {}
    if mob.acoes:
        todos = {"solto": 0, **_numeros(mob)}
        sai[f"controller.animation.{mob.nome}.acoes"] = {"initial_state": "solto", "states": {
            nome: {**({"animations": [nome]} if n else {}), "blend_transition": .1, "transitions": [{outro: f"{_q(ACAO)} == {i}"} for outro, i in todos.items() if outro != nome]} for nome, n in todos.items()}}
    if mob.solta_fumaca():
        ligado = f" && {_q(ESTADO)} == 0" if len(mob.estados) > 1 else ""
        sai[f"controller.animation.{mob.nome}.fumaca"] = {"initial_state": "espera", "states": {
            "espera": {"transitions": [{"solta": f"math.mod(q.life_time, 0.8) < 0.4 && {LONGE} < {mob.longe}{ligado}"}]},
            "solta": {"particle_effects": [{"effect": "fumaca", "locator": "fumaca"}], "transitions": [{"espera": "math.mod(q.life_time, 0.8) >= 0.4"}]}}}
    return {"format_version": "1.10.0", "animation_controllers": sai}


def fumaca():
    """Um tufo branco de pontos, como nas folhas: sobe, cresce e some."""
    return {"format_version": "1.10.0", "particle_effect": {
        "description": {"identifier": FUMACA, "basic_render_parameters": {"material": "particles_blend", "texture": f"{PASTA}/fumaca"}},
        "components": {
            "minecraft:emitter_lifetime_once": {"active_time": .05}, "minecraft:emitter_rate_instant": {"num_particles": 2},
            "minecraft:emitter_shape_sphere": {"radius": .06, "direction": "outwards"},
            "minecraft:particle_lifetime_expression": {"max_lifetime": "1.0 + v.particle_random_1 * 0.6"}, "minecraft:particle_initial_speed": .25,
            "minecraft:particle_motion_dynamic": {"linear_acceleration": [0, 1.1, 0], "linear_drag_coefficient": .8},
            "minecraft:particle_appearance_billboard": {
                "size": ["0.10 + v.particle_age * 0.12", "0.10 + v.particle_age * 0.12"], "facing_camera_mode": "rotate_xyz",
                "uv": {"texture_width": 32, "texture_height": 8, "uv": ["math.floor(v.particle_random_2 * 3.99) * 8", 0], "uv_size": [8, 8]}},
            "minecraft:particle_appearance_tinting": {"color": {"interpolant": "v.particle_age / v.particle_lifetime", "gradient": {"0.0": "#E6FFFFFF", "0.5": "#C8FFFFFF", "1.0": "#00FFFFFF"}}}}}}


def tufos():
    """Quatro nuvenzinhas de 8x8."""
    px = np.zeros((8, 32, 4), np.uint8)
    for k, bolas in enumerate((((3.5, 3.5, 3.2),), ((3, 4.5, 2.6), (5, 3, 2.2)), ((4, 3, 2.4), (2.6, 5, 1.8), (5.4, 5, 1.6)), ((3.5, 4, 2.2), (5.6, 2.6, 1.3)))):
        y, x = np.mgrid[0:8, 0:8]
        fora = np.min([np.hypot(x - a, y - b) - r for a, b, r in bolas], axis=0)
        px[:, k * 8:k * 8 + 8][fora <= 0] = (222, 224, 226, 255)
        px[:, k * 8:k * 8 + 8][(fora <= -.9) & (y < 5)] = (248, 249, 250, 255)
        px[:, k * 8:k * 8 + 8][(fora <= 0) & (fora > -.9) & (y > 4)] = (178, 182, 188, 255)
    return Image.fromarray(px)


# ---------- tudo junto ----------

NOMES_DAS_ACOES = {
    "cavucar": ("Cavucar", "Dig"), "plantar": ("Plantar", "Plant"), "consertar": ("Consertar", "Repair"), "abastecer": ("Abastecer", "Refuel"), "apagar": ("Apagar o fogo", "Put out the fire"), "bufar": ("Bufar", "Puff"),
    "mergulho": ("Mergulho", "Dive"), "rugido": ("Rugido", "Roar"), "rajada": ("Rajada", "Gust"), "agarrar": ("Agarrar", "Grab"), "morte": ("Morte", "Death"), "abrir": ("Abrir", "Open"), "esconder": ("Esconder", "Hide"),
    "beliscar": ("Beliscar", "Pinch"), "tocar": ("Tocar o sino", "Ring the bell"), "alerta": ("Alerta", "Alarm"), "saudar": ("Saudar", "Wave"), "emergir": ("Emergir", "Emerge"), "bote": ("Bote", "Strike"),
    "cuspir": ("Cuspir", "Spit"), "enterrar": ("Enterrar", "Burrow"),
    "iluminar": ("Iluminar", "Light up"), "avisar": ("Avisar do perigo", "Warn"), "rodear": ("Voar em volta", "Circle around"), "enrolar": ("Virar bola", "Roll up"), "martelar": ("Martelar", "Hammer"),
    "farejar": ("Farejar", "Sniff"), "acordar": ("Acordar", "Wake up"), "fincar": ("Fincar no chão", "Stand on the stake"), "ceifar": ("Ceifar", "Reap"), "espantar": ("Espantar", "Scare away"),
    "cavar": ("Cavar", "Burrow"), "entregar": ("Trazer o minério", "Bring the ore"), "engolir": ("Engolir", "Swallow"), "misturar": ("Misturar", "Brew"), "golpe": ("Golpe", "Slash"),
    "guarda": ("Entrar em guarda", "Guard"), "desmontar": ("Desmontar", "Fall apart"), "gritar": ("Gritar", "Shriek"), "escutar": ("Escutar", "Listen"), "tapa": ("Dar um tapa", "Slap"),
    "martelada": ("Martelada", "Hammer blow"), "atrair": ("Ligar o ímã", "Turn on the magnet"), "crescer": ("Crescer", "Grow")}
# o nome de cada pintura, para o visualizador
NOMES_DOS_ESTADOS = {"apagado": "Apagado", "alerta": "Em alerta", "dia": "De dia, na estaca", "com_minerio": "Com o minério", "visao": "Poção de visão", "salto": "Poção de salto", "furia": "Em fúria"}


def textos(lingua):
    linhas = []
    for m in MOBS:
        nome = m.titulo[lingua]
        linhas += [f"entity.{m.id}.name={nome}", f"item.spawn_egg.entity.{m.id}.name={f'Ovo de {nome}' if lingua == 'pt_BR' else f'{nome} Spawn Egg'}"]
    usadas = {a for m in MOBS for a in m.acoes}
    linhas += [f"action.{DONO}.{a}={NOMES_DAS_ACOES[a][lingua != 'pt_BR']}" for a in sorted(usadas)]
    return "\n".join(linhas) + "\n"


def arquivos(*mobs):
    """{caminho no addon: conteúdo}, de todos ou só dos `mobs`: dicionário vira JSON, texto vira texto."""
    sai = {f"RP/particles/{DONO}_fumaca.particle.json": fumaca(), "RP/textures/textures_list.json": sorted(c[3:-4] for c in texturas(*mobs))}
    for m in mobs or MOBS:
        sai |= {f"BP/entities/{m.nome}.json": entidade(m), f"RP/entity/{m.nome}.entity.json": visual(m), f"RP/models/entity/{m.nome}.geo.json": m.geometria(), f"RP/models/entity/{m.nome}.longe.geo.json": m.geometria(longe=True),
                f"RP/animations/{m.nome}.animation.json": m.animacoes(), f"RP/animation_controllers/{m.nome}.animation_controllers.json": controles(m), f"RP/render_controllers/{m.nome}.render_controllers.json": desenho(m)}
    for pack in ("BP", "RP"):
        sai |= {f"{pack}/texts/{lingua}.lang": textos(lingua) for lingua in ("pt_BR", "en_US")} | {f"{pack}/texts/languages.json": ["pt_BR", "en_US"]}
    return sai


def texturas(*mobs):
    return {f"RP/{PASTA}/{nome}.png": img for m in mobs or MOBS for nome, img in m.texturas().items()} | {f"RP/{PASTA}/fumaca.png": tufos()}
