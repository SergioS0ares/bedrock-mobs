"""O que deixa um mob leve: descobrir as faces que ninguém vê, e escolher os cubos que bastam de longe.

Uma face está enterrada quando tudo que fica encostado nela, do lado de fora, é o miolo de outros cubos. Só contam cubos opacos que nunca se mexem em
relação a ela: a ponta do braço dentro do ombro continua no modelo, porque o braço gira e ela aparece."""
import hashlib
import json
import os

import numpy as np

from .pose import Transf, espelha, osso

PASSO = .25                  # de quanto em quanto a face é conferida; 16 = um bloco
MIUDO = .12                  # de longe, some a peça menor que um quadrado deste lado, vezes a distância em blocos: uns seis pontos de tela

ARQUIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nunca_vistas.json")
NUNCA = json.load(open(ARQUIVO, encoding="utf-8")) if os.path.exists(ARQUIVO) else {}      # feito por ferramentas/nunca_vistas.py


def marca(mob):
    """Impressão digital das formas e dos movimentos: se um deles mudar, a busca antiga não vale mais."""
    formas = [[b["name"], b.get("parent"), b["pivot"], b.get("rotation"), [[c.get(k) for k in ("origin", "size", "pivot", "rotation")] for c in b["cubes"]]] for b in mob.corpo(mob.estados[0])]
    return hashlib.sha256(json.dumps([formas, mob.movimentos(), mob.esconde, mob.longe, *([mob.contas] if mob.contas else [])], sort_keys=True, default=float).encode()).hexdigest()[:16]


def nunca_vistas(mob, corpo):
    """(de perto, de longe): as faces que não aparecem em nenhum movimento, de nenhum lado. Uma busca vencida não corta nada."""
    feito = NUNCA.get(mob.nome)
    if not feito or feito["marca"] != marca(mob):
        return set(), set()
    numero = {b["name"]: o for o, b in enumerate(corpo)}
    return tuple({(numero[n], i, lado) for n, i, lado in feito[k]} for k in ("perto", "longe"))


def plano(c):
    """{lado: (canto de cima à esquerda, passo para a direita, passo para baixo, para onde olha)}, no espaço de verdade, como o jogo mapeia a folha."""
    (ox, y, z), (w, h, d) = c["origin"], c["size"]
    x = -(ox + w)
    X, Y, Z = x + w, y + h, z + d
    return {"north": ((X, Y, z), (-w, 0, 0), (0, -h, 0), (0, 0, -1)), "south": ((x, Y, Z), (w, 0, 0), (0, -h, 0), (0, 0, 1)),
            "east": ((X, Y, Z), (0, 0, -d), (0, -h, 0), (1, 0, 0)), "west": ((x, Y, z), (0, 0, d), (0, -h, 0), (-1, 0, 0)),
            "up": ((X, Y, Z), (-w, 0, 0), (0, 0, -d), (0, 1, 0)), "down": ((X, y, z), (-w, 0, 0), (0, 0, d), (0, -1, 0))}


class Cobertura:
    """Quem cobre quem, no corpo parado. `mexem`: ossos com movimento próprio. `solidos`: cubos (osso, número) sem nenhum furo."""
    def __init__(self, corpo, mexem, solidos):
        lugar, grupo, self.lugares, self.cubos, self.grupo = {}, {}, {}, {}, {}
        for o, b in enumerate(corpo):
            n, pai = b["name"], b.get("parent")
            lugar[n] = lugar.get(pai, Transf()) @ osso(espelha(b["pivot"]), b.get("rotation", (0, 0, 0)))
            grupo[n] = n if n in mexem or pai is None else grupo[pai]
            for i, c in enumerate(b["cubes"]):
                t = lugar[n] @ osso(espelha(c.get("pivot", (0, 0, 0))), c.get("rotation", (0, 0, 0)))
                self.lugares[o, i], self.cubos[o, i], self.grupo[o, i] = (np.array(t.r), np.array(t.t)), c, grupo[n]
        self.solidos = set(solidos)
        self.bola = {q: (r @ (np.array(espelha(c["origin"])) + np.array(c["size"]) / 2 * (-1, 1, 1)) + t, np.linalg.norm(c["size"]) / 2) for q, c in self.cubos.items() for r, t in (self.lugares[q],)}

    def enterrada(self, face, so=None):
        """`so`: os únicos cubos que contam, para conferir o corpo de longe, que tem menos peças."""
        quem, lado = face[:2], face[2]
        r, t = self.lugares[quem]
        canto, a, v, n = (np.array(x, float) for x in plano(self.cubos[quem])[lado])
        na, nv = np.linalg.norm(a), np.linalg.norm(v)
        meio, raio = r @ (canto + a / 2 + v / 2) + t, np.hypot(na, nv) / 2
        perto = [o for o in self.solidos if o != quem and (so is None or o in so) and self.grupo[o] == self.grupo[quem] and np.linalg.norm(self.bola[o][0] - meio) < self.bola[o][1] + raio + .1]
        perto.sort(key=lambda o: -self.bola[o][1])           # os maiores tapam mais: a conta acaba antes
        for grade in (3, None):                              # primeiro poucos pontos: quase toda face aparece logo neles
            s, q = (np.linspace(.01 / max(k, .02), 1 - .01 / max(k, .02), grade or max(3, int(k / PASSO) + 2)) for k in (na, nv))
            s, q = (x.ravel()[:, None] for x in np.meshgrid(s, q))
            falta = (canto + s * a + q * v + n * .01) @ r.T + t
            for outro in perto:
                r2, t2 = self.lugares[outro]
                (ox, y, z), (w, h, d) = self.cubos[outro]["origin"], self.cubos[outro]["size"]
                p = (falta - t2) @ r2                        # no espaço do outro cubo; a inversa de um giro é a transposta
                falta = falta[~((p >= (-(ox + w), y, z)) & (p <= (-ox, y + h, z + d))).all(1)]
                if not len(falta):
                    break
            if len(falta):
                return False
        return True


def beiras(c, limite):
    """Os lados que são só a grossura de uma chapa mais fina que `limite`."""
    fino, meio, _ = sorted(c["size"])
    if fino > limite or meio < 4 * fino or meio < 1:
        return set()
    return {lado for lado, (*_, n) in plano(c).items() if c["size"][max(range(3), key=lambda k: abs(n[k]))] != fino}


def de_longe(corpo, cubos, distancia, acesos):
    """Os cubos do corpo de longe: sai a peça pequena demais para fazer falta. Os olhos e o fogo ficam, porque aparecem no escuro."""
    limite = (MIUDO * distancia) ** 2
    def fica(q):
        c = corpo[q[0]]["cubes"][q[1]]
        return not c.get("detalhe") and (q in acesos or c.get("silhueta") or np.prod(sorted(c["size"])[1:]) >= limite)
    return {q for q in cubos if fica(q)}


def faces_de_longe(c, uvs, enterrada):
    """O mapa de pintura do cubo no corpo de longe. A face que estava tapada por uma peça que saiu pega emprestada a pintura da maior face dele, e a
    beira de uma chapa fina some."""
    fora, maior = beiras(c, 1), max(uvs.values(), key=lambda u: u["uv_size"][0] * u["uv_size"][1])
    return {lado: uvs.get(lado, maior) for lado in plano(c) if lado not in fora and not enterrada(lado)}
