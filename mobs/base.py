"""O que todo mob usa: cubos, ossos, a folha de textura montada sozinha, e os ajudantes de animação.

As medidas são as do arquivo do modelo: 16 = um bloco, a frente é o -z, e o +x é a esquerda do bicho (a direita de quem olha ele de frente).
Cada cubo leva o pintor dele (tinta.py), e um pintor só para uma face quando ela é diferente (`north` é a frente, `up` é a de cima)."""
import math
import random
from dataclasses import dataclass, field
from functools import lru_cache

from PIL import Image

from .tinta import Tela

DONO = "mobs"                # o começo dos ids: mobs:golem_de_sucata. Troque pelo do seu addon
LADOS = ("north", "south", "east", "west", "up", "down")


def cubo(pinta, de, tam, gira=None, pivo=None, **faces):
    """Um cubo: o pintor, o canto, o tamanho, e o giro em volta do pivô (o centro, se não vier)."""
    c = {"pinta": pinta, "origin": list(de), "size": list(tam), "faces": faces}
    if gira:
        c |= {"rotation": list(gira), "pivot": list(pivo or [a + b / 2 for a, b in zip(de, tam)])}
    return c


def par(s, pinta, de, tam, gira=None, pivo=None, **faces):
    """O cubo no lado `s`: as medidas são escritas para o lado +x, e no outro ele sai espelhado."""
    if s < 0:
        faces = {{"east": "west", "west": "east"}.get(lado, lado): f for lado, f in faces.items()}
    return cubo(pinta, [de[0] if s > 0 else -de[0] - tam[0], de[1], de[2]], tam, gira and [gira[0], gira[1] * s, gira[2] * s], pivo and [pivo[0] * s, *pivo[1:]], **faces)


def dois(*args, **faces):
    return [par(s, *args, **faces) for s in (1, -1)]


def osso(nome, pai, pivo, cubos=(), gira=None, **pontos):
    """Um osso. `pontos`: lugares com nome (locators), de onde sai fumaça ou onde alguém senta."""
    return {"name": nome, **({"parent": pai} if pai else {}), "pivot": list(pivo), **({"rotation": list(gira)} if gira else {}), "cubes": list(cubos),
            **({"locators": {n: list(p) for n, p in pontos.items()}} if pontos else {})}


def medida(c, lado, densidade):
    """Quantos pontos de pintura tem a face."""
    w, h, d = c["size"]
    return tuple(max(1, math.ceil(v * densidade - .01)) for v in {"north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h), "up": (w, d), "down": (w, d)}[lado])


def _encaixa(faces, largura):
    """Prateleiras: as mais altas primeiro. Devolve o lugar de cada uma e a altura usada."""
    onde, x, y, linha = {}, 0, 0, 0
    for quem, w, h in sorted(faces, key=lambda f: (-f[2], -f[1], f[0])):
        if x + w > largura:
            x, y, linha = 0, y + linha, 0
        onde[quem] = (x, y, w, h)
        x, linha = x + w, max(linha, h)
    return onde, y + linha


def montar(corpo, densidade):
    """(os ossos com o lugar de cada face na folha, a folha pintada). A folha é a menor potência de dois em que tudo cabe."""
    faces = [((o, i, lado), *medida(c, lado, densidade)) for o, b in enumerate(corpo) for i, c in enumerate(b["cubes"]) for lado in LADOS]
    maior = max(w for _, w, _ in faces)
    opcoes = []
    for largura in (64, 128, 256, 512, 1024):
        if largura >= maior:
            onde, alto = _encaixa(faces, largura)
            opcoes.append((largura * 2 ** math.ceil(math.log2(alto)), abs(math.log2(largura / alto)), largura, 2 ** math.ceil(math.log2(alto)), onde))
    *_, largura, alto, onde = min(opcoes, key=lambda o: o[:2])
    folha = Image.new("RGBA", (largura, alto))
    for (o, i, lado), (x, y, w, h) in onde.items():
        c = corpo[o]["cubes"][i]
        tela = Tela(w, h, random.Random(f"{corpo[o]['name']} {i} {lado}"))
        c["faces"].get(lado, c["pinta"])(tela, lado, c)
        folha.paste(tela.imagem(), (x, y))
    ossos = []
    for o, b in enumerate(corpo):
        cubos = [{**{k: [round(v, 3) for v in c[k]] for k in ("origin", "size", "pivot", "rotation") if k in c},
                  "uv": {lado: {"uv": list(onde[o, i, lado][:2]), "uv_size": list(onde[o, i, lado][2:])} for lado in LADOS}} for i, c in enumerate(b["cubes"])]
        ossos.append({**b, "cubes": cubos} if cubos else {k: v for k, v in b.items() if k != "cubes"})
    return ossos, folha


@dataclass
class Mob:
    """Um mob: o corpo, a pintura e os movimentos, e o pouco que o addon de teste precisa para ele andar no mundo."""
    nome: str                                   # golem_de_sucata: vira o id, o arquivo e o nome do modelo
    titulo: dict                                # {"pt_BR": ..., "en_US": ...}
    corpo: object                               # corpo(estado) -> ossos
    movimentos: object                          # movimentos() -> {nome: animação}
    densidade: int = 2                          # pontos de pintura por medida: 2 = textura 32x32, 1 = 16x16
    estados: tuple = ("normal",)                # pinturas diferentes no mesmo corpo
    acoes: dict = field(default_factory=dict)   # {nome: (segundos, item que mostra ela no addon de teste)}
    base: tuple = ("parado", "andar")           # o que toca sempre, e o que toca quando se mexe
    repouso: dict = field(default_factory=dict) # {estado: a animação que toma o lugar do parado nele}
    no_estado: dict = field(default_factory=dict)  # {ação: o estado em que ela acontece}
    ovo: tuple = ("#808080", "#A0623C")
    faz: str = ""                               # uma linha, para o catálogo
    caixa: tuple = (1.0, 2.0)                   # largura e altura de colisão, em blocos
    limites: tuple = (4, 4, 1.5)                # largura, altura e centro do que aparece na tela, em blocos
    vida: int = 20
    componentes: dict = field(default_factory=dict)
    melhor: dict = field(default_factory=dict)  # {ação: que parte dela (0 a 1) vai na folha de prévia}
    esconde: dict = field(default_factory=dict) # {estado: ossos que não aparecem nele}
    voa: bool = False
    fixo: bool = False                          # não sai do lugar

    @property
    def id(self): return f"{DONO}:{self.nome}"

    @property
    def modelo(self): return f"geometry.{self.nome}"

    def parado_em(self, estado): return self.repouso.get(estado, self.base[0])

    def solta_fumaca(self): return any("fumaca" in b.get("locators", {}) for b in self.montado()[0])

    def animacao(self, nome): return f"animation.{self.nome}.{nome}"

    @lru_cache(maxsize=None)
    def montado(self, estado=None):
        return montar(self.corpo(estado or self.estados[0]), self.densidade)

    def texturas(self):
        return {self.nome if e == "normal" else f"{self.nome}_{e}": self.montado(e)[1] for e in self.estados}

    def geometria(self):
        ossos, folha = self.montado()
        largo, alto, meio = self.limites
        return {"format_version": "1.12.0", "minecraft:geometry": [{
            "description": {"identifier": self.modelo, "texture_width": folha.width, "texture_height": folha.height,
                            "visible_bounds_width": largo, "visible_bounds_height": alto, "visible_bounds_offset": [0, meio, 0]},
            "bones": ossos}]}

    def animacoes(self):
        return {"format_version": "1.8.0", "animations": {self.animacao(n): a for n, a in self.movimentos().items()}}

    def __hash__(self): return hash(self.nome)


# ---------- ajudantes de animação ----------

def onda(quanto, volta, atraso=0, base=0):
    """Vai e vem sem parar. `volta`: graus por segundo (360 = uma vez por segundo)."""
    return f"{base} + math.sin(q.anim_time * {volta} + {atraso}) * {quanto}"


def passo(quanto, atraso=0, volta=40):
    """Vai e vem com a distância andada, para o pé não escorregar."""
    return f"math.sin(q.modified_distance_moved * {volta} + {atraso}) * {quanto}"


def chaves(*passos):
    """{tempo: valor} com curva macia: ((0, (0, 0, 0)), (0.5, (10, 0, 0)), ...)."""
    return {f"{t:.2f}": {"post": list(v), "lerp_mode": "catmullrom"} for t, v in passos}


def retas(*passos):
    """{tempo: valor} em linha reta. Para tamanho perto de zero: a curva macia passaria do ponto e viraria o osso do avesso."""
    return {f"{t:.2f}": list(v) for t, v in passos}


def sempre(ossos, **mais):
    return {"loop": True, "bones": ossos, **mais}


def gesto(dura, ossos, **mais):
    """Uma ação com começo e fim: começa e termina parada, para emendar com o resto."""
    return {"animation_length": dura, "bones": ossos, **mais}


OLHAR = ["q.target_x_rotation * 0.6", "math.clamp(q.target_y_rotation, -55, 55) * 0.7", 0]
