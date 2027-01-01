"""Pulsador Britadeira: uma placa baixa como a do repetidor, com uma mini britadeira no lugar das tochas. De tempos em tempos ela bate e sai um pulso de redstone pela frente.

Como no repetidor, a frente é o lado para onde o jogador olhava ao pôr, e é só por ela que o sinal sai. O `mobs:modo` diz o que ele faz (0 em repouso, 1 esperando a hora, 2 pulsando) e o
`mobs:tempo`, de quanto em quanto tempo ele pulsa: é o pino vermelho, que corre no trilho da placa. Cada par de modo e tempo é uma geometria pronta; quem troca é o scripts/pulsador.js."""
import math

import numpy as np

from . import blocos
from .base import DONO, Mob, anel, cubo as c, osso, sempre
from .britadeira import FERRO_MOTOR, GRADE, LATAO, PEDRA, REDSTONE, VIDRO, boca, brasa, cano, haste, latao, mostrador, no, ponteiro, punho, sapata, tabua, trilho, vigia
from .bloco_britadeira import brita, vermelho
from .tinta import nada, onde

NOME = "pulsador"
ID, MODO, TEMPO, COMPONENTE = f"{DONO}:{NOME}", f"{DONO}:modo", f"{DONO}:tempo", f"{DONO}:{NOME}"
TITULO = {"pt_BR": "Pulsador Britadeira", "en_US": "Jackhammer Pulser"}
REPOUSO, ESPERA, PULSO = MODOS = (0, 1, 2)
TIQUES = 5                                                   # de quanto em quanto o bloco acorda, e quanto dura o pulso: um quarto de segundo
TEMPOS = (2, 4, 8, 16)                                       # de quantas em quantas vezes ele pulsa: a cada 0,5, 1, 2 e 4 segundos
SINAL, LUZ = 15, 4
SOBE = 1.4                                                   # quanto a britadeira levanta para bater
MOTOR, RAIO, FUNDO = 8.9, 1.9, 1.2                           # a altura do meio do motor, o raio do volante, e o z do meio da britadeira
EIXO, AGULHA = (3.5, MOTOR, FUNDO), (-5.4, 2.9, 2.7)
PINO = (-4.35, -1.45, 1.45, 4.35)                            # onde o pino para, do mais rápido, perto da saída, ao mais lento
VIRA = {"north": 0, "west": 90, "south": 180, "east": -90}   # para onde sai o sinal -> quanto o modelo gira


# ---------- a pintura ----------

def placa(t, lado, cubo):
    """A placa: pedra lisa como a do repetidor, com a beira de ferro, as quinas de latão, o caminho da redstone e o trilho do pino."""
    if lado != "up":
        t.tons(FERRO_MOTOR, 2 - (t.y > 0) - (t.y == t.h - 1))
        t.tons(LATAO, 2 - (t.y > 1), np.minimum(t.x, t.w - 1 - t.x) < 4)
        t.cor(LATAO[0], np.minimum(t.x, t.w - 1 - t.x) == 4)
        return
    x, _, z = onde(t, lado, cubo)
    a = t.ruido(4)
    t.tons(PEDRA, 2 + (a > .62) - (a < .2))
    t.cor(PEDRA[1], t.beira() == 2)
    t.tons(FERRO_MOTOR, 2 - (t.beira() == 1), t.beira() < 2)
    canto = np.minimum(t.x, t.w - 1 - t.x) + np.minimum(t.y, t.h - 1 - t.y)
    t.tons(LATAO, 3 - (canto > 2), canto < 6)
    t.cor(LATAO[0], canto == 6)
    t.cor(FERRO_MOTOR[0], (abs(x) < 1.5) & (t.beira() > 1))                   # o caminho da redstone, apagado
    t.cor(REDSTONE[0], (abs(x) < 1) & (t.beira() > 1))
    t.cor(REDSTONE[1], (abs(x) < 1) & (t.beira() > 1) & ((t.y // 2 + t.x) % 3 == 0))
    chapa = (abs(x) < 3.5) & (abs(z - FUNDO) < 3.5)                          # a chapa em que ela bate, gasta no meio
    t.tons(GRADE, 1 + (t.ruido(2) > .5), chapa)
    t.cor(GRADE[0], chapa & ((abs(x) > 3) | (abs(z - FUNDO) > 3)))
    rasgo = (abs(x - 5.5) < 1) & (abs(z) < 5.5)                               # o trilho do pino, com um risco em cada parada
    t.cor(FERRO_MOTOR[1], rasgo)
    t.cor(VIDRO, rasgo & (abs(x - 5.5) < .5))
    for p in PINO:
        t.cor(LATAO[3], (abs(z - p) < .3) & (x > 3.9) & (x < 4.5))


def disco(t, lado, cubo):
    _, y, z = onde(t, lado, cubo)
    t.cor(FERRO_MOTOR[0], t.y >= 0)
    t.tons(LATAO, 2, (y - MOTOR) ** 2 + (z - FUNDO) ** 2 > (RAIO - .6) ** 2)


def lata(t, lado, cubo):
    """A carcaça do motor pequeno: ferro escuro, um rebite perto de cada canto, e só a pontinha das quinas de latão."""
    a = t.ruido(4)
    t.tons(FERRO_MOTOR, 1 + (a > .35) + (a > .7) + (lado == "up") - (lado == "down"))
    t.cor(FERRO_MOTOR[0], t.beira() == 0)
    dx, dy = np.minimum(t.x, t.w - 1 - t.x), np.minimum(t.y, t.h - 1 - t.y)
    t.tons(LATAO, 2 - (t.y > t.h / 2) + (dx + dy == 0), dx + dy < 2)
    t.cor(FERRO_MOTOR[4], (dx == 2) & (dy == 2))


def janela(t, lado, cubo):
    """O vidro da vigia, com a redstone apagada no fundo."""
    lata(t, lado, cubo)
    r = np.hypot(t.x - (t.w - 1) / 2, t.y - (t.h - 1) / 2)
    t.cor(VIDRO, r < 3.4)
    t.tons(REDSTONE, r < 1.2, r < 2.2)


def saida(t, lado, cubo):
    """O pó de redstone da saída, apagado."""
    t.tons(REDSTONE, 1 - (t.beira() == 0) + (lado == "up"))


# ---------- o corpo ----------

def corpo_inteiro():
    f, largo = FUNDO, 2 * RAIO * math.tan(math.pi / 8)
    volante = [c(latao, [EIXO[0] - (.7 - .12 * k) / 2, MOTOR - RAIO, f - largo / 2], [.7 - .12 * k, 2 * RAIO, largo], [45 * k, 0, 0] if k else None, EIXO, east=disco, west=disco) for k in range(4)]
    volante += [c(latao, [EIXO[0] - g / 2, MOTOR - a / 2, f - b / 2], [g, a, b], None, EIXO) for g, a, b in ((.84, 3, .6), (.9, .6, 3))]
    return [
        osso("root", None, (0, 0, 0), [
            c(placa, [-8, 0, -8], [16, 2, 16]),
            c(latao, [-1.7, 1.9, -7.6], [3.4, .9, 2.4]), c(saida, [-1, 2.7, -7], [2, .7, 1.2]),                       # a saída, na frente
            c(mostrador, [-6.8, 1.9, 2.3], [2.8, 2.6, .5], north=latao, up=latao, down=nada, east=latao, west=latao, south=mostrador)]),       # virado para quem pôs o bloco
        osso("martelo", "root", (0, 0, 0), [
            *[c(trilho, [x - .5, 2, f - 1.9], [1, .8, 3.8]) for x in (-1.4, 1.4)], c(sapata, [-2.2, 2.7, f - 2.2], [4.4, .8, 4.4]),
            c(haste, [-.8, 3.4, f - .8], [1.6, 1, 1.6]), c(tabua, [-2.5, 4.3, f - 2.5], [5, 1.1, 5]), c(brita, [-2.3, 5.3, f - 2.3], [4.6, 1.6, 4.6]),
            c(janela, [-3, MOTOR - 2.1, f - 2.6], [6, 4.2, 5.2], east=lata, west=lata, up=lata, down=lata),
            *anel(latao, (0, MOTOR, f - 2.8), 2, 1.35, .6, down=nada), *anel(latao, (0, MOTOR, f + 2.8), 2, 1.35, .6, down=nada),
            c(latao, [2.9, MOTOR - .5, f - .5], [.5, 1, 1]),
            *[c(trilho, [x, 10.9, f - .4], [.8, 1.3, .8]) for x in (-2.2, 1.4)], c(trilho, [-2.6, 12, f - .5], [5.2, 1, 1]),
            *[c(punho, [x, 11.8, f - .7], [2.3, 1.4, 1.4]) for x in (-4.7, 2.4)], c(no, [-.7, 11.75, f - .75], [1.4, 1.5, 1.5]),
            c(cano, [-2.3, 10.9, f + .9], [1.2, 1.2, 1.2], up=boca)]),
        osso("volante", "root", EIXO, volante),
        osso("ponteiro", "root", AGULHA, [c(ponteiro, [-5.65, 2.7, 2.75], [.5, 1.3, .2])]),
        osso("pino", "root", (5.5, 2, 0), [c(trilho, [5.1, 1.9, -.4], [.8, 1.1, .8]), c(vermelho, [4.7, 2.9, -.8], [1.6, 1.3, 1.6])]),
        osso("brasa", "root", (0, 0, 0), [c(brasa, [-.8, MOTOR - .8, f + z], [1.6, 1.6, .2], **{some: nada}) for z, some in ((-2.75, "south"), (2.55, "north"))]),
        osso("clarao", "root", (0, 0, 0), [*[c(brasa, [-1.25, MOTOR - 1.25, f + z], [2.5, 2.5, .3], **{some: nada}) for z, some in ((-2.85, "south"), (2.55, "north"))],
                                           c(brasa, [-1.1, 2.6, -7.1], [2.2, .9, 1.4], down=nada),
                                           *[c(brasa, [-1, 1.95, z], [2, .1, g], north=nada, south=nada, east=nada, west=nada, down=nada) for z, g in ((-5.2, 2.9), (4.7, 2.3))]])]


def pose(modo, tempo=1):
    """Onde cada peça está. Esperando, ela fica levantada; no pulso, desce de uma vez e o volante dá o tranco."""
    alto = [0, SOBE * (modo == ESPERA), 0]
    return {"martelo": {"position": alto}, "volante": {"position": alto, "rotation": [45 * (modo == ESPERA), 0, 0]}, "brasa": {"position": alto}, "clarao": {"position": [0, 0, 0]},
            "ponteiro": {"rotation": [0, 0, (-50, 10, 50)[modo]]}, "pino": {"position": [0, 0, PINO[tempo]]}}


def escondidos(modo):
    return {REPOUSO: ("brasa", "clarao"), ESPERA: ("clarao",), PULSO: ("brasa",)}[modo]


def poses():
    """Todas as poses do bloco, cada uma com os ossos que ela esconde."""
    return [(pose(m, t), escondidos(m)) for m in MODOS for t in range(len(TEMPOS))]


def corpo(estado="repouso"):
    return blocos.enxuga(NOME, corpo_inteiro(), poses())


def movimentos():
    """Só para a página e as imagens: o bloco no segundo tempo, um pulso por segundo."""
    bate, volta = TIQUES / 20, TEMPOS[1] * TIQUES / 20
    def quadros(pulso, espera): return {"0.00": pulso, f"{bate - .01:.2f}": pulso, f"{bate:.2f}": espera, f"{volta - .01:.2f}": espera}
    ligado = {o: {canal: quadros(v, pose(ESPERA)[o][canal]) for canal, v in canais.items()} for o, canais in pose(PULSO).items()}
    ligado["clarao"]["scale"] = quadros([1, 1, 1], [.01, .01, .01])
    return {"parado": sempre(pose(REPOUSO)), "andar": sempre({}), "ligado": sempre(ligado, animation_length=volta)}


MODELO = Mob(nome=NOME, titulo=TITULO, corpo=corpo, movimentos=movimentos, estados=("repouso", "ligado"), repouso={"ligado": "ligado"}, esconde={"repouso": escondidos(REPOUSO)}, fixo=True, caixa=(1, .9), limites=(2, 2, .5),
             faz="Um bloco baixinho, como o repetidor: de tempos em tempos a mini britadeira bate e sai um pulso de redstone pela frente. O clique liga e desliga; agachado, muda o tempo.")


# ---------- o bloco ----------

def modelo(modo, tempo):
    return f"geometry.{NOME}_{modo}_{tempo}"


def folha():
    return blocos.folha(MODELO)


def geometria(modo, tempo, lugares, tamanho):
    return blocos.geometria(MODELO, modelo(modo, tempo), pose(modo, tempo), escondidos(modo), lugares, tamanho)


def bloco():
    tintas = blocos.tintas(NOME)
    def e(estado, valor): return f"q.block_state('{estado}') == " + (f"'{valor}'" if isinstance(valor, str) else str(valor))
    return {"format_version": "1.21.130", "minecraft:block": {
        "description": {"identifier": ID, "menu_category": {"category": "items"}, "states": {MODO: list(MODOS), TEMPO: list(range(len(TEMPOS)))},
                        # sem virar 180: a frente aponta para longe de quem põe, como no repetidor
                        "traits": {"minecraft:placement_direction": {"enabled_states": ["minecraft:cardinal_direction"]}}},
        "components": {
            "minecraft:geometry": {"identifier": modelo(REPOUSO, 0)}, "minecraft:material_instances": tintas,
            "minecraft:collision_box": {"origin": [-8, 0, -8], "size": [16, 2, 16]}, "minecraft:selection_box": {"origin": [-8, 0, -8], "size": [16, 14, 16]},
            "minecraft:destructible_by_mining": {"seconds_to_destroy": .4}, "minecraft:light_dampening": 0, "minecraft:map_color": "#8A8A8C",
            "minecraft:tick": {"interval_range": [TIQUES, TIQUES], "looping": True}, COMPONENTE: {}},
        "permutations": [*({"condition": e("minecraft:cardinal_direction", lado), "components": {"minecraft:transformation": {"rotation": [0, gira, 0]}}} for lado, gira in VIRA.items()),
                         *({"condition": f"{e(MODO, m)} && {e(TEMPO, t)}", "components": {"minecraft:geometry": {"identifier": modelo(m, t)}, "minecraft:material_instances": tintas}} for m in MODOS for t in range(len(TEMPOS))),
                         {"condition": f"q.block_state('{MODO}') != {REPOUSO}", "components": {"minecraft:light_emission": LUZ}},
                         # o lado da saída vai escrito para cada direção, e é forte: atravessa o bloco da frente, como o do repetidor
                         *({"condition": f"{e(MODO, PULSO)} && {e('minecraft:cardinal_direction', lado)}", "components": {"minecraft:redstone_producer": {"power": SINAL, "strongly_powered_face": lado, "connected_faces": [lado]}}} for lado in VIRA)]}}


AVISOS = {"pt_BR": ("Em repouso", "Um pulso a cada meio segundo", "Um pulso a cada segundo", "Um pulso a cada 2 segundos", "Um pulso a cada 4 segundos"),
          "en_US": ("At rest", "One pulse every half second", "One pulse every second", "One pulse every 2 seconds", "One pulse every 4 seconds")}
TEXTOS = {lingua: "\n".join([f"tile.{ID}.name={nome}", *(f"{DONO}.{NOME}.{chave}={frase}" for chave, frase in zip(("repouso", 0, 1, 2, 3), AVISOS[lingua], strict=True))]) for lingua, nome in TITULO.items()}


def arquivos():
    lugares, pintura = folha()
    return {f"BP/blocks/{NOME}.json": bloco(), **{f"RP/models/blocks/{NOME}_{m}_{t}.geo.json": geometria(m, t, lugares, pintura.width) for m in MODOS for t in range(len(TEMPOS))}}


def texturas():
    return {f"RP/textures/blocks/{NOME}.png": folha()[1]}
