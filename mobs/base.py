"""O que todo mob usa: cubos, ossos, a folha de textura montada sozinha, e os ajudantes de animação.

As medidas são as do arquivo do modelo: 16 = um bloco, a frente é o -z, e o +x é a esquerda do bicho (a direita de quem olha ele de frente).
Cada cubo leva o pintor dele (tinta.py), e um pintor só para uma face quando ela é diferente (`north` é a frente, `up` é a de cima)."""
import math
import random
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from PIL import Image

from . import leve
from .tinta import Tela

DONO = "mobs"                # o começo dos ids: mobs:golem_de_sucata. Troque pelo do seu addon
LADOS = ("north", "south", "east", "west", "up", "down")
FURADO = "_furado"            # o osso que leva os cubos de pintura furada de outro osso


def cubo(pinta, de, tam, gira=None, pivo=None, **faces):
    """Um cubo: o pintor, o canto, o tamanho, e o giro em volta do pivô (o centro, se não vier)."""
    c = {"pinta": pinta, "origin": list(de), "size": list(tam), "faces": faces}
    if gira:
        c |= {"rotation": list(gira), "pivot": list(pivo or [a + b / 2 for a, b in zip(de, tam)])}
    return c


def detalhe(c):
    """Um enfeite: some no corpo de longe, por maior que seja."""
    return {**c, "detalhe": True}


def silhueta(c):
    """Uma peça pequena que faz o contorno dele: fica no corpo de longe."""
    return {**c, "silhueta": True}


def par(s, pinta, de, tam, gira=None, pivo=None, **faces):
    """O cubo no lado `s`: as medidas são escritas para o lado +x, e no outro ele sai espelhado."""
    if s < 0:
        faces = {{"east": "west", "west": "east"}.get(lado, lado): f for lado, f in faces.items()}
    return cubo(pinta, [de[0] if s > 0 else -de[0] - tam[0], de[1], de[2]], tam, gira and [gira[0], gira[1] * s, gira[2] * s], pivo and [pivo[0] * s, *pivo[1:]], **faces)


def dois(*args, **faces):
    return [par(s, *args, **faces) for s in (1, -1)]


def prisma(pinta, centro, raio, grosso, eixo="y", lados=6, tampa=None, **faces):
    """Uma porca (`lados`=6) ou um disco de 8 lados, feito de caixas giradas no `eixo` (y: deitado; z: em pé, de frente). `raio` é do centro até o meio de um lado.
    `tampa` pinta as duas pontas; as `faces` são só da primeira caixa, que é a mais grossa: a frente e a tampa inteira de cima são dela."""
    n, sai, largo = lados // 2, [], 2 * raio * math.tan(math.pi / lados)
    pontas = ("up", "down") if eixo == "y" else ("north", "south")
    for k in range(n):
        g = grosso - .12 * k                                 # cada caixa um fio mais fina, para as pontas não brigarem na tela
        tam = [largo, g, 2 * raio] if eixo == "y" else [largo, 2 * raio, g]
        sai.append(cubo(pinta, [m - t / 2 for m, t in zip(centro, tam)], tam, [180 / n * k if e == eixo else 0 for e in "xyz"] if k else None, centro, **{**({p: tampa for p in pontas} if tampa else {}), **(faces if not k else {})}))
    return sai


def anel(pinta, centro, fora, dentro, grosso, lados=8, **faces):
    """Um anel em pé, de frente, com o furo de verdade no meio."""
    largo = 2 * fora * math.tan(math.pi / lados)
    return [cubo(pinta, [centro[0] - largo / 2, centro[1] + dentro, centro[2] - (grosso - .12 * (k % 2)) / 2], [largo, fora - dentro, grosso - .12 * (k % 2)], [0, 0, 360 / lados * k] if k else None, centro, **faces) for k in range(lados)]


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


def _folha(faces):
    """(largura, altura, lugar de cada face): a menor potência de dois em que tudo cabe."""
    maior, opcoes = max(w for _, w, _ in faces), []
    for largura in (64, 128, 256, 512, 1024):
        if largura >= maior:
            onde, alto = _encaixa(faces, largura)
            alto = 2 ** math.ceil(math.log2(alto))
            opcoes.append((largura * alto, abs(math.log2(largura / alto)), largura, alto, onde))
    return min(opcoes, key=lambda o: o[:2])[2:]


def _so_o_cubo(c, **mais):
    return {**{k: [round(v, 3) for v in c[k]] for k in ("origin", "size", "pivot", "rotation") if k in c}, **mais}


@dataclass
class Mob:
    """Um mob: o corpo, a pintura e os movimentos, e o pouco que o addon de teste precisa para ele andar no mundo."""
    nome: str                                   # golem_de_sucata: vira o id, o arquivo e o nome do modelo
    titulo: dict                                # {"pt_BR": ..., "en_US": ...}
    corpo: object                               # corpo(estado) -> ossos
    movimentos: object                          # movimentos() -> {nome: animação}
    contas: dict = field(default_factory=dict)  # {"v.nome": conta}: o que muitas animações repetem, feito uma vez só por quadro, antes delas
    densidade: float = 2                        # pontos de pintura por medida: 2 = textura 32x32, 1 = 16x16
    estados: tuple = ("normal",)                # pinturas diferentes no mesmo corpo
    acoes: dict = field(default_factory=dict)   # {nome: (segundos, item que mostra ela no addon de teste)}
    base: tuple = ("parado", "andar")           # o que toca sempre, e o que toca quando se mexe
    repouso: dict = field(default_factory=dict) # {estado: a animação que toma o lugar do parado nele}
    passeio: dict = field(default_factory=dict) # {estado: a animação que toma o lugar do andar nele}. Num estado de repouso sem passeio, ele não sai do lugar
    no_estado: dict = field(default_factory=dict)  # {ação: o estado em que ela acontece}
    ovo: tuple = ("#808080", "#A0623C")
    faz: str = ""                               # uma linha, para o catálogo
    caixa: tuple = (1.0, 2.0)                   # largura e altura de colisão, em blocos
    limites: tuple = (4, 4, 1.5)                # largura, altura e centro do que aparece na tela, em blocos
    vida: int = 20
    componentes: dict = field(default_factory=dict)
    melhor: dict = field(default_factory=dict)  # {ação: que parte dela (0 a 1) vai na folha de prévia}
    esconde: dict = field(default_factory=dict) # {estado: ossos que não aparecem nele}
    poses: bool = False                         # os estados são poses de estande de armadura: agachar e tocar passa para a próxima, devagar, e as ações não mexem nela
    recebe: str = ""                            # a ação que toca quando alguém dá um item para ele segurar (o osso `rightItem` é a mão)
    exemplo: tuple = ()                         # ossos que só existem na prévia e no visualizador: o item na mão
    voa: bool = False
    fixo: bool = False                          # não sai do lugar
    longe: int = 24                             # a partir de quantos blocos entra o corpo simples

    @property
    def id(self): return f"{DONO}:{self.nome}"

    @property
    def modelo(self): return f"geometry.{self.nome}"

    def parado_em(self, estado): return self.repouso.get(estado, self.base[0])

    def travado_em(self, estado): return estado in self.repouso and estado not in self.passeio and not self.fixo

    def anda_em(self, estado): return self.passeio.get(estado, self.base[1])

    @lru_cache(maxsize=None)
    def comeca_fora(self):
        """As ações que começam na pose de outro estado ou fora do lugar (montar, sair da terra). Nessas, misturar o começo com a pose de antes daria um pulo."""
        def primeira(canais): return [v["post"] if isinstance(v, dict) else v for v in (min(k.items(), key=lambda i: float(i[0]))[1] for k in canais.values())]
        neutro = ([0, 0, 0], [1, 1, 1])
        return tuple(a for a in self.acoes if any(v not in neutro for canais in self.movimentos()[a]["bones"].values() for v in primeira(canais)))

    def solta_fumaca(self): return any("fumaca" in b.get("locators", {}) for b in self.montado()[0])

    def animacao(self, nome): return f"animation.{self.nome}.{nome}"

    # ---------- o corpo leve (leve.py): só o que aparece vira face ----------

    @lru_cache(maxsize=None)
    def _pintado(self, estado):
        """{(osso, cubo, lado): os pontos da face}, de todas as faces, até as que não vão para o jogo."""
        sai = {}
        for o, b in enumerate(self.corpo(estado)):
            for i, c in enumerate(b["cubes"]):
                for lado in LADOS:
                    tela = Tela(*medida(c, lado, self.densidade), random.Random(f"{b['name']} {i} {lado}"))
                    c["faces"].get(lado, c["pinta"])(tela, lado, c)
                    sai[o, i, lado] = tela
        return sai

    @lru_cache(maxsize=None)
    def planta(self):
        """O que é igual em todos os estados: as faces que existem, os cubos com furo, os do corpo de longe, e o lugar de tudo na folha."""
        corpo = self.corpo(self.estados[0])
        alfas = {quem: [self._pintado(e)[quem].px[..., 3] for e in self.estados] for quem in self._pintado(self.estados[0])}
        cheias = {q for q, a in alfas.items() if all(x.all() for x in a)}
        acesos = {q[:2] for q, a in alfas.items() if any(((x > 0) & (x < 255)).any() for x in a)}
        existem = {q for q, a in alfas.items() if any(x.any() for x in a)}
        mexem = {o for a in self.movimentos().values() for o in a["bones"]} | {o for ossos in self.esconde.values() for o in ossos}
        cobre = leve.Cobertura(corpo, mexem, {q[:2] for q in cheias if all((*q[:2], lado) in cheias for lado in LADOS)})
        fora = {(o, i, lado) for o, b in enumerate(corpo) for i, c in enumerate(b["cubes"]) for lado in leve.beiras(c, .3)}
        nunca, nunca_longe = leve.nunca_vistas(self, corpo)
        aparecem = {q for q in existem - fora - nunca if not cobre.enterrada(q)}
        cubos = {q[:2] for q in aparecem}
        furados = {q[:2] for q in aparecem if q not in cheias}
        ficam = leve.de_longe(corpo, cubos, self.longe, acesos)
        tapadas = {(*q, lado) for q in ficam for lado in LADOS if (*q, lado) not in existem or (*q, lado) in nunca_longe or cobre.enterrada((*q, lado), ficam)}
        self.cortadas = existem - fora - aparecem            # para os testes: nenhuma destas pode aparecer
        return aparecem, cubos, furados, ficam, tapadas, _folha([(q, *medida(corpo[q[0]]["cubes"][q[1]], q[2], self.densidade)) for q in aparecem])

    @lru_cache(maxsize=None)
    def montado(self, estado=None, longe=False):
        """(os ossos com o lugar de cada face na folha, a folha pintada). Os cubos com furo ficam em ossos só deles: só esses pagam pelo material transparente."""
        estado = estado or self.estados[0]
        aparecem, cubos, furados, ficam, tapadas, (largura, alto, onde) = self.planta()
        folha = Image.new("RGBA", (largura, alto))
        for quem, (x, y, _, _) in onde.items():
            folha.paste(self._pintado(estado)[quem].imagem(), (x, y))
        ossos, fica = [], ficam if longe else cubos
        for o, b in enumerate(self.corpo(estado)):
            meus = {}
            for i, c in enumerate(b["cubes"]):
                if (o, i) in fica:
                    uvs = {lado: {"uv": list(onde[o, i, lado][:2]), "uv_size": list(onde[o, i, lado][2:])} for lado in LADOS if (o, i, lado) in aparecem}
                    meus[i] = _so_o_cubo(c, uv=leve.faces_de_longe(c, uvs, lambda lado: (o, i, lado) in tapadas) if longe else uvs)
            com, sem = [c for i, c in meus.items() if (o, i) in furados], [c for i, c in meus.items() if (o, i) not in furados]
            resto = {k: v for k, v in b.items() if k != "cubes"}
            separa = b["name"] + FURADO in self.furados()    # o corpo de perto e o de longe têm os mesmos ossos
            ossos.append(resto | ({"cubes": sem if separa else com + sem} if (sem if separa else meus) else {}))
            if separa:
                ossos.append({"name": b["name"] + FURADO, "parent": b["name"], "pivot": b["pivot"], **({"cubes": com} if com else {})})
        return ossos, folha

    @lru_cache(maxsize=None)
    def furados(self):
        """Os ossos que precisam do material com furo. Num osso misturado, os cubos com furo vão para um osso filho, só deles."""
        _, cubos, furados, *_ = self.planta()
        com, sem = {o for o, _ in furados}, {o for o, _ in cubos - furados}
        return [b["name"] + FURADO * (o in sem) for o, b in enumerate(self.corpo(self.estados[0])) if o in com]

    def com_furado(self, ossos):
        """Os ossos, e junto de cada um o que leva os cubos com furo dele."""
        return [o for n in ossos for o in (n, n + FURADO) if o == n or o in self.furados()]

    def tem_luz(self):
        return any(((a := np.asarray(img)[..., 3]) > 0).any() and ((a > 0) & (a < 255)).any() for img in self.texturas().values())

    def peso(self):
        """O que o jogo tem de desenhar: de perto, de longe, e como era se cada cubo levasse as seis faces."""
        def conta(longe):
            cs = [c for b in self.montado(longe=longe)[0] for c in b.get("cubes", [])]
            return {"cubos": len(cs), "faces": sum(len(c["uv"]) for c in cs)}
        folha = self.montado()[1]
        return {"perto": conta(False), "longe": conta(True), "cheio": 6 * sum(len(b["cubes"]) for b in self.corpo(self.estados[0])), "folha": folha.size}

    def textura_de(self, estado):
        """O nome da pintura de um estado. Se for igual à de um estado anterior (só mudam os ossos que aparecem), é a mesma."""
        img = self.montado(estado)[1].tobytes()
        dono = next(e for e in self.estados if self.montado(e)[1].tobytes() == img)
        return self.nome if dono in ("normal", self.estados[0]) else f"{self.nome}_{dono}"

    def texturas(self):
        return {self.textura_de(e): self.montado(e)[1] for e in reversed(self.estados)}

    def geometria(self, longe=False):
        ossos, folha = self.montado(longe=longe)
        ossos = [b for b in ossos if b["name"] not in self.exemplo]
        largo, alto, meio = self.limites
        return {"format_version": "1.12.0", "minecraft:geometry": [{
            "description": {"identifier": self.modelo + ".longe" * longe, "texture_width": folha.width, "texture_height": folha.height,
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
    return {"loop": True, "bones": {o: {canal: list(v) if isinstance(v, tuple) else v for canal, v in canais.items()} for o, canais in ossos.items()}, **mais}


def gesto(dura, ossos, **mais):
    """Uma ação com começo e fim: começa e termina parada, para emendar com o resto."""
    return {"animation_length": dura, "bones": ossos, **mais}


OLHAR = ["q.target_x_rotation * 0.6", "math.clamp(q.target_y_rotation, -55, 55) * 0.7", 0]
