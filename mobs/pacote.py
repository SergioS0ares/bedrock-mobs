"""O addon de teste: um ovo para cada mob, que anda, olha e mostra cada ação quando você toca nele com o item certo.

Aqui não tem luta nem mecânica: é para ver o corpo, a pintura e os movimentos dentro do jogo. A propriedade `mobs:acao` diz qual ação toca, e
`mobs:estado`, qual pintura (o Golem de Fornalha aceso ou apagado). No seu mod, quem escreve nelas é o seu script ou os seus eventos."""
import numpy as np
from PIL import Image

from . import BLOCOS, MOBS, blocos
from .base import DONO
from .tinta import Tela  # noqa: F401  (quem só quer pintar importa daqui)

ACAO, ESTADO = f"{DONO}:acao", f"{DONO}:estado"
TROCA_POSE = f"{DONO}:troca_pose"
FUMACA = f"{DONO}:fumaca"
PASTA = f"textures/{DONO}"


def _numeros(mob): return {nome: i for i, nome in enumerate(mob.acoes, 1)}


# ---------- o comportamento ----------

JOGADOR = {"test": "is_family", "subject": "other", "value": "player"}


def _agachado(sim): return {"test": "is_sneak_held", "subject": "other", "value": sim}
def _mao(quem): return {"test": "all_slots_empty", "subject": quem, "operator": "not", "value": "hand"}


def toques(mob):
    """O que acontece quando o jogador toca nele: cada ação tem o seu item, quem tem poses troca com o jogador agachado, e quem segura item recebe e devolve como o Allay."""
    sai = [{"on_interact": {"filters": {"all_of": [JOGADOR, _agachado(True)]}, "event": TROCA_POSE, "target": "self"}, "use_item": False, "interact_text": f"action.{TROCA_POSE.replace(':', '.')}"}] if mob.poses else []
    sai += [{"on_interact": {"filters": {"all_of": [JOGADOR, {"test": "has_equipment", "subject": "other", "domain": "hand", "value": item.split(":")[1]}]}, "event": f"{DONO}:faz_{nome}", "target": "self"},
             "use_item": False, "interact_text": f"action.{DONO}.{nome}"} for nome, (_, item) in mob.acoes.items() if item]
    if mob.recebe:
        sai.append({"on_interact": {"filters": {"all_of": [JOGADOR, _agachado(False), {"any_of": [_mao("other"), _mao("self")]}]}, "event": f"{DONO}:faz_{mob.recebe}", "target": "self"},
                    "give_item": True, "take_item": True, "interact_text": f"action.{DONO}.{mob.recebe}"})
    return sai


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
        "minecraft:interact": {"interactions": toques(mob)}, **({"minecraft:inventory": {"inventory_size": 1}} if mob.recebe else {})}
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
    travados = [e for e in mob.estados if mob.travado_em(e)]
    if travados:
        grupos[caido] = {"minecraft:movement": {"value": 0}, **no_ar, **({"minecraft:physics": {"has_gravity": True}} if mob.voa else {})}
    corpos = list(grupos)
    grupos |= {tempos[nome]: {"minecraft:timer": {"looping": False, "time": dura, "time_down_event": {"event": para, "target": "self"}}} for nome, (dura, _) in mob.acoes.items()}

    def troca(muda, entra, **so_se):
        """Primeiro sai tudo, depois entra o novo: grupos que mexem no mesmo componente não podem se cruzar."""
        return {"sequence": [{**so_se, "set_property": muda, "remove": {"component_groups": [*corpos, *tempos.values()]}}, {**so_se, "add": {"component_groups": entra}}]}

    def faz(nome, numero):
        estado = mob.no_estado.get(nome, mob.estados[0])     # a ação diz em que estado ele fica: apagar apaga, abastecer acende
        return troca({ACAO: numero, **({ESTADO: mob.estados.index(estado)} if len(mob.estados) > 1 and not mob.poses else {})}, [caido if estado in travados else preso, tempos[nome]])

    def no_repouso(sim):
        return {"filters": {"any_of" if sim else "all_of": [{"test": "int_property", "domain": ESTADO, "operator": "==" if sim else "!=", "value": mob.estados.index(e)} for e in travados]}}
    volta = troca({ACAO: 0}, [solto])
    if travados:                                             # num estado em que ele fica travado, ele não volta a andar
        volta = {"sequence": [*troca({ACAO: 0}, [caido], **no_repouso(True))["sequence"], *troca({ACAO: 0}, [solto], **no_repouso(False))["sequence"]]}
    return {"format_version": "1.21.0", "minecraft:entity": {
        "description": {"identifier": mob.id, "is_spawnable": True, "is_summonable": True, "properties": propriedades},
        "components": base, "component_groups": grupos,
        "events": {"minecraft:entity_spawned": {"add": {"component_groups": [solto]}}, **{tempos[nome]: faz(nome, i) for nome, i in _numeros(mob).items()}, para: volta,
                   **({TROCA_POSE: {"set_property": {ESTADO: f"math.mod(query.property('{ESTADO}') + 1, {len(mob.estados)})"}}} if mob.poses else {})}}}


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
    anda, em = f"{_q(ACAO)} == 0 ? math.min(1, q.modified_move_speed * 2) : 0", {e: f"{_q(ESTADO)} == {i}" for i, e in enumerate(estados)}
    # a respiração de quem está parado some de longe; a batida de asa de quem voa, não
    perto = "" if mob.voa else f"{LONGE} < {2 * mob.longe}"
    toca = [{mob.base[0]: perto} if perto else mob.base[0]]
    if mob.poses:
        toca, animacoes["poses"] = ["poses"], f"controller.animation.{mob.nome}.poses"
    elif mob.repouso:
        toca = [{mob.base[0]: " || ".join(em[e] for e in estados if e not in mob.repouso)}, *({a: em[e]} for e, a in mob.repouso.items())]
    # cada jeito de andar vale nos estados dele, e em nenhum quando ele fica travado
    for a in dict.fromkeys(mob.anda_em(e) for e in estados):
        vale = [e for e in estados if mob.anda_em(e) == a and not mob.travado_em(e)]
        toca.append({a: anda if len(vale) == len(estados) else f"({' || '.join(em[e] for e in vale)}) && {anda}"})
    toca += ["acoes"] if mob.acoes else []
    if mob.acoes:
        animacoes["acoes"] = f"controller.animation.{mob.nome}.acoes"
    descricao = {
        "identifier": mob.id, "materials": materiais(mob),
        "textures": {"default" if len(estados) == 1 else e: f"{PASTA}/{mob.textura_de(e)}" for e in estados},
        "geometry": {"default": mob.modelo, "longe": f"{mob.modelo}.longe"}, "animations": animacoes, "scripts": {**({"pre_animation": [f"{v} = {conta};" for v, conta in mob.contas.items()]} if mob.contas else {}), "animate": toca}, "render_controllers": [f"controller.render.{mob.nome}"],
        "spawn_egg": {"base_color": mob.ovo[0], "overlay_color": mob.ovo[1]}}
    if mob.recebe:
        descricao["enable_attachables"] = True               # sem isto, o arco e o escudo não aparecem na mão dele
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
    # o que some leva junto o osso dos cubos com furo dele. Um osso que some em mais de um estado leva uma conta só: no jogo, de duas entradas do mesmo osso vale a última
    some = {}
    for e, ossos in mob.esconde.items():
        for o in mob.com_furado(ossos):
            some.setdefault(o, []).append(f"{_q(ESTADO)} != {mob.estados.index(e)}")
    if some:
        c["part_visibility"] = [{o: " && ".join(contas)} for o, contas in some.items()]
    return {"format_version": "1.8.0", "render_controllers": {f"controller.render.{mob.nome}": c}}


def controles(mob):
    """Um estado por ação, e o vai e vem que solta a fumaça de tempos em tempos."""
    sai = {}
    if mob.acoes:
        todos = {"solto": 0, **_numeros(mob)}
        sai[f"controller.animation.{mob.nome}.acoes"] = {"initial_state": "solto", "states": {
            nome: {**({"animations": [nome]} if n else {}), "blend_transition": 0 if mob.comeca_fora() else .1, "transitions": [{outro: f"{_q(ACAO)} == {i}"} for outro, i in todos.items() if outro != nome]} for nome, n in todos.items()}}
    if mob.poses:
        sai[f"controller.animation.{mob.nome}.poses"] = {"initial_state": mob.estados[0], "states": {
            e: {"animations": [mob.parado_em(e)], "blend_transition": .4, "transitions": [{outro: f"{_q(ESTADO)} == {i}"} for i, outro in enumerate(mob.estados) if outro != e]} for e in mob.estados}}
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
    "bocarra": ("Abrir a bocarra", "Open the maw"), "cuspir_triplo": ("Cuspir pelos três bicos", "Triple spit"), "chicotada": ("Chicotada", "Lash"), "soltar_crias": ("Soltar as crias", "Drop the brood"),
    "porrada": ("Porrada no chão", "Ground smash"), "estocada": ("Estocada com o osso", "Bone thrust"), "trombada": ("Trombada", "Shoulder charge"), "urro": ("Urro", "Bellow"),
    "arar": ("Arar a terra", "Hoe the soil"), "semear": ("Semear", "Sow the seeds"), "colher": ("Colher", "Harvest"), "entregar_colheita": ("Entregar a colheita", "Hand over the harvest"), "regar": ("Regar a plantação", "Water the crops"),
    "murro": ("Murro com o braço de ferro", "Iron arm punch"), "bracada": ("Arrancar o braço e bater com ele", "Rip his arm off and swing it"), "descarga": ("Descarga elétrica", "Electric discharge"), "despertar": ("Levar um raio e acordar", "Struck awake by lightning"),
    "carinho": ("Fazer carinho", "Pet"), "pirueta": ("Pirueta", "Barrel roll"), "cochilo": ("Cochilo", "Nap"), "vestir": ("Vestir a roupinha", "Dress up"),
    "cavucar": ("Cavucar", "Dig"), "plantar": ("Plantar", "Plant"), "consertar": ("Consertar", "Repair"), "abastecer": ("Abastecer", "Refuel"), "apagar": ("Apagar o fogo", "Put out the fire"), "bufar": ("Bufar", "Puff"),
    "mergulho": ("Mergulho", "Dive"), "rugido": ("Rugido", "Roar"), "rajada": ("Rajada", "Gust"), "agarrar": ("Agarrar", "Grab"), "morte": ("Morte", "Death"), "abrir": ("Abrir", "Open"), "esconder": ("Esconder", "Hide"),
    "beliscar": ("Beliscar", "Pinch"), "tocar": ("Tocar o sino", "Ring the bell"), "alerta": ("Alerta", "Alarm"), "saudar": ("Saudar", "Wave"), "emergir": ("Emergir", "Emerge"), "bote": ("Bote", "Strike"),
    "cuspir": ("Cuspir", "Spit"), "enterrar": ("Enterrar", "Burrow"),
    "iluminar": ("Iluminar", "Light up"), "avisar": ("Avisar do perigo", "Warn"), "rodear": ("Voar em volta", "Circle around"), "enrolar": ("Virar bola", "Roll up"), "martelar": ("Martelar", "Hammer"),
    "farejar": ("Farejar", "Sniff"), "acordar": ("Acordar", "Wake up"), "fincar": ("Fincar no chão", "Stand on the stake"), "ceifar": ("Ceifar", "Reap"), "espantar": ("Espantar", "Scare away"),
    "cavar": ("Cavar", "Burrow"), "entregar": ("Trazer o minério", "Bring the ore"), "engolir": ("Engolir", "Swallow"), "misturar": ("Misturar", "Brew"), "golpe": ("Golpe", "Slash"),
    "guarda": ("Entrar em guarda", "Guard"), "desmontar": ("Desmontar", "Fall apart"), "gritar": ("Gritar", "Shriek"), "escutar": ("Escutar", "Listen"), "tapa": ("Dar um tapa", "Slap"),
    "martelada": ("Martelada", "Hammer blow"), "atrair": ("Ligar o ímã", "Turn on the magnet"), "crescer": ("Crescer", "Grow"),
    "juntar": ("Montar o golem grande", "Assemble"), "rodopio": ("Rodopio", "Whirlwind"), "separar": ("Separar", "Split up"), "rolar": ("Rolar em volta", "Roll around"),
    "devolver": ("Devolver os itens", "Give the items back"), "proteger": ("Proteger os itens", "Protect the items"), "descansar": ("Descansar em paz", "Rest in peace"),
    "cantar_ouro": ("Cantar a nota do ouro", "Sing the gold note"), "cantar_diamante": ("Cantar a nota do diamante", "Sing the diamond note"), "cantar_esmeralda": ("Cantar a nota da esmeralda", "Sing the emerald note"), "afinar": ("Afinar", "Tune up"),
    "trilha": ("Fazer o caminho de pedra", "Lay the stone path"), "erupcao": ("Erupção", "Eruption"), "esfriar": ("Esfriar", "Cool down"), "esquentar": ("Quebrar a casca", "Break the shell"),
    "beber": ("Beber a água", "Drink the water"), "esguichar": ("Esguichar", "Squirt"), "espremer": ("Espremer", "Wring out"),
    "acelerar": ("Acelerar o tempo", "Speed up time"), "dar_corda": ("Dar corda", "Wind up"), "oxidar": ("Oxidar", "Oxidize"), "encerar": ("Encerar", "Wax"),
    "receber": ("Entregar ou pegar o item", "Give or take the item"), "carregar": ("Carregar a chunk", "Load the chunk"),
    "arremessar": ("Arremessar um bloco", "Throw a block"), "esmagar": ("Esmagar", "Smash"), "invocar": ("Abrir o portal", "Open the portal"),
    "cantar": ("Cantar", "Sing"), "chover": ("Chover na plantação", "Rain on the crops"), "jorrar": ("Soltar um arco-íris", "Blow a rainbow"), "pousar": ("Descer para você subir", "Come down to board"),
    "cascudo": ("Cascudo", "Knuckle rap"), "barrigada": ("Barrigada", "Belly bump"), "fincar_marco": ("Fincar o marco do território", "Plant the territory post"), "tacada": ("Tacada com o tronco", "Log swing"),
    "pulsar": ("Pulsar", "Throb"), "pingar": ("Pingar", "Drip"), "cuspir_longe": ("Cuspir de longe", "Spit from afar"),
    "encarar": ("Encarar", "Stare"), "espiar": ("Espiar de lado", "Peek"), "apontar": ("Apontar para você", "Point at you"), "sorrir": ("Sorrir", "Grin"), "sumir": ("Sumir na sombra", "Sink into the shadow"),
    "amolar": ("Amolar as lâminas", "Sharpen the blades"), "arrancar": ("Arrancar o encantamento", "Rip the enchantment off"), "feitico": ("Lançar o feitiço roubado", "Cast the stolen spell"),
    "cortar": ("Cortar os fios de uma armadura", "Cut one armour's strings"), "cair": ("Cortar os últimos fios", "Cut the last strings"), "erguer": ("Erguer as armaduras de novo", "Raise the armours again"),
    "levantar": ("Ficar de pé", "Rise on two legs"), "investida": ("Investida de quatro", "Charge on all fours"), "bramido": ("Bramido", "Bellow"), "garrada": ("Garrada", "Claw sweep"),
    "sugar": ("Sugar o XP", "Suck the XP"), "fechar": ("Fechar a pálpebra", "Shut the eyelid"),
    "nascer": ("Sair do chão", "Claw out of the ground"), "morder": ("Morder", "Bite"), "grito": ("Grito das almas", "Soul shriek"),
    "apitar": ("Apitar", "Blow the whistle"), "alimentar": ("Pôr carvão na fornalha", "Stoke the firebox"), "arrancar_trem": ("Dar a partida", "Pull away"), "frear": ("Frear", "Brake"),
    "embarcar": ("Abrir a porta para embarcar", "Open the door to board"), "acender": ("Acender os lampiões", "Light the lanterns"), "sacolejar": ("Sacolejar no trilho", "Rattle on the track"), "engatar": ("Engatar", "Couple up"),
    "dar_partida": ("Ligar", "Start it"), "britar": ("Quebrar em 3x3", "Break in 3x3"), "superaquecer": ("Superaquecer", "Overheat"), "desligar": ("Desligar", "Switch off"),
    "ligar_motor": ("Ligar o motor", "Switch the motor on"), "pulso": ("Soltar um pulso de redstone", "Send a redstone pulse"), "engasgar": ("Engasgar", "Sputter"), "desligar_motor": ("Desligar o motor", "Switch the motor off"),
    "transformar": ("Transformar em devastador", "Turn into a ravager"), "rugir": ("Rugido da fera", "Beast roar"), "cajadada": ("Cajadada", "Staff strike"), "beber_pocao": ("Beber a poção", "Drink the brew"),
    "sentar": ("Sentar e ficar quietinho", "Sit and stay"), "ficar_de_pe": ("Levantar para seguir você", "Get up and follow"), "mostrar": ("Abrir a tampa", "Open the lid"), "guardar_item": ("Guardar um item", "Stow an item"), "guardar_tudo": ("Guardar várias coisas de uma vez", "Stow a whole load"),
    "espreitar": ("Espreitar a presa", "Stalk the prey"), "salto": ("Dar o bote", "Pounce"), "rosnar": ("Rosnar", "Snarl"), "patada": ("Patada", "Paw swipe"),
    "tesourada": ("Tesourada das mandíbulas", "Mandible snap"), "zumbir": ("Abrir as asas e zumbir", "Spread wings and buzz"), "virar_pedra": ("Fingir de pedra", "Play boulder"), "cavucar_chao": ("Cavar a rocha", "Dig the rock"),
    "avaliar": ("Avaliar a mercadoria", "Appraise the goods"), "pesar": ("Pesar na balança", "Weigh on the scale"), "pagar": ("Pagar em esmeraldas", "Pay in emeralds"), "recusar": ("Recusar a oferta", "Turn the offer down"),
    "mudar_de_casa": ("Trocar a concha pelo capacete", "Swap the shell for the helmet"), "entregar_concha": ("Dar o balde: ele entrega a concha e se enterra", "Give the bucket: he hands over the shell and digs in"), "entregar_capacete": ("Dar o balde: ele entrega o capacete e se enterra", "Give the bucket: he hands over the helmet and digs in"), "desenterrar": ("Sair da areia", "Come out of the sand"), "recolher": ("Entrar na concha", "Duck into the shell")}
# o nome de cada pintura, para o visualizador
NOMES_DOS_ESTADOS = {"apagado": "Apagado", "alerta": "Em alerta", "dia": "De dia, na estaca", "com_minerio": "Com o minério", "visao": "Poção de visão", "salto": "Poção de salto", "furia": "Em fúria", "montado": "Montado", "vazio": "Sem os itens",
                     "ouro": "Nota do ouro", "diamante": "Nota do diamante", "esmeralda": "Nota da esmeralda", "frio": "Com a casca fria", "encharcado": "Encharcado", "acelerado": "Tempo acelerado", "oxidado": "Oxidado", "aberto": "Portal aberto",
                     "chuva": "Chovendo", "carregado": "Carregado pelo raio", "cesto_cheio": "Com o cesto cheio", "roupinha": "De roupinha",
                     "visto": "Visto, sorrindo",
                     "encantada": "Com o encantamento roubado", "tombada": "Tombada",
                     "um": "Só uma armadura", "nenhum": "Sem armaduras, caído",
                     "de_quatro": "De quatro, como um alce",
                     "cheio": "Cheio de XP",
                     "aceso": "Lampiões acesos",
                     "ligada": "Ligada",
                     "ligado": "Ligado, pulsando",
                     "ritual": "No ritual",
                     "sentado": "Sentado, quietinho",
                     "nautilo": "Com a concha de náutilo", "capacete": "De capacete", "enterrado": "Enterrado na areia, de balde",
                     "mordomo": "Pose: mordomo", "heroi": "Pose: herói", "campeao": "Pose: campeão", "reverencia": "Pose: reverência", "apontar": "Pose: apontar", "pensador": "Pose: pensador", "bailarina": "Pose: bailarina", "continencia": "Pose: continência"}


def textos(lingua):
    linhas = []
    for m in MOBS:
        nome = m.titulo[lingua]
        linhas += [f"entity.{m.id}.name={nome}", f"item.spawn_egg.entity.{m.id}.name={f'Ovo de {nome}' if lingua == 'pt_BR' else f'{nome} Spawn Egg'}"]
    usadas = {a for m in MOBS for a in m.acoes}
    linhas += [f"action.{DONO}.{a}={NOMES_DAS_ACOES[a][lingua != 'pt_BR']}" for a in sorted(usadas)]
    if any(m.poses for m in MOBS):
        linhas.append(f"action.{TROCA_POSE.replace(':', '.')}={'Trocar de pose' if lingua == 'pt_BR' else 'Change pose'}")
    linhas += [b.TEXTOS[lingua] for b in BLOCOS]
    return "\n".join(linhas) + "\n"


def arquivos(*mobs):
    """{caminho no addon: conteúdo}, de todos ou só dos `mobs`: dicionário vira JSON, texto vira texto."""
    sai = {f"RP/particles/{DONO}_fumaca.particle.json": fumaca(), "RP/textures/textures_list.json": sorted(c[3:-4] for c in texturas(*mobs))}
    for m in mobs or MOBS:
        sai |= {f"BP/entities/{m.nome}.json": entidade(m), f"RP/entity/{m.nome}.entity.json": visual(m), f"RP/models/entity/{m.nome}.geo.json": m.geometria(), f"RP/models/entity/{m.nome}.longe.geo.json": m.geometria(longe=True),
                f"RP/animations/{m.nome}.animation.json": m.animacoes(), f"RP/animation_controllers/{m.nome}.animation_controllers.json": controles(m), f"RP/render_controllers/{m.nome}.render_controllers.json": desenho(m)}
    for pack in ("BP", "RP"):
        sai |= {f"{pack}/texts/{lingua}.lang": textos(lingua) for lingua in ("pt_BR", "en_US")} | {f"{pack}/texts/languages.json": ["pt_BR", "en_US"]}
    if not mobs:
        sai |= blocos.comuns(BLOCOS)
        for b in BLOCOS:
            sai |= b.arquivos()
    return sai


def texturas(*mobs):
    return {f"RP/{PASTA}/{nome}.png": img for m in mobs or MOBS for nome, img in m.texturas().items()} | {f"RP/{PASTA}/fumaca.png": tufos()} | {c: img for b in (() if mobs else BLOCOS) for c, img in b.texturas().items()}
