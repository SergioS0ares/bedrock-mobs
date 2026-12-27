"""Contas de lugar dos ossos do Bedrock, para a prévia e os testes.

Os arquivos do jogo têm o X espelhado. Aqui tudo é feito no espaço "de verdade" (direita do bicho = +X, cima = +Y, frente = -Z, 16 = um bloco)
e só se converte na entrada."""
import math


def soma(a, b): return tuple(x + y for x, y in zip(a, b))
def menos(a, b): return tuple(x - y for x, y in zip(a, b))
def escala(a, k): return tuple(x * k for x in a)
def ponto(a, b): return sum(x * y for x, y in zip(a, b))
def vezes(m, n): return tuple(tuple(sum(m[i][k] * n[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def aplica(m, v): return tuple(ponto(linha, v) for linha in m)
def espelha(v): return (-v[0], v[1], v[2])


def rotacao(graus):
    """Rotação [x, y, z] de um arquivo do Bedrock -> matriz."""
    x, y, z = (math.radians(g) for g in (-graus[0], -graus[1], graus[2]))
    rx = ((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x)))
    ry = ((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y)))
    rz = ((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1))
    return vezes(rz, vezes(ry, rx))


class Transf:
    """Uma matriz (giro e tamanho) seguida de translação."""
    def __init__(self, r=rotacao((0, 0, 0)), t=(0, 0, 0)):
        self.r, self.t = r, t

    def __call__(self, v): return soma(aplica(self.r, v), self.t)
    def __matmul__(self, o): return Transf(vezes(self.r, o.r), self(o.t))


def osso(pivo, gira=(0, 0, 0), anda=(0, 0, 0), tamanho=(1, 1, 1)):
    """O que o jogo faz com um osso ou cubo: cresce e gira em volta do pivô, e desloca. `pivo` já no espaço de verdade; `anda` como no arquivo."""
    r = tuple(tuple(x * k for x, k in zip(linha, tamanho)) for linha in rotacao(gira))
    return Transf(r, soma(menos(pivo, aplica(r, pivo)), espelha(anda)))
