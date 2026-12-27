"""Um Molang pequeno para os testes: o bastante para as chaves que o build escreve (yamato/poses.py) e para as contas do attachable.

Como no jogo: ângulos em graus, verdadeiro = 1, `a ?? b` vale `b` quando `a` é uma variável que ninguém escreveu, e ler uma
variável (v.*) que ninguém escreveu fora do `??` é erro ("unhandled request for unknown variable"). Consulta (q.*) que ninguém
passou vale 0, como num jogador comum parado no chão.
"""
import functools
import math
import re

_TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_][\w.]*(?:->[A-Za-z_][\w.]*)?)|(\?\?|&&|\|\||==|!=|<=|>=|[-+*/()?:<>!,]))")


class Faltou(KeyError):
    """Leitura de variável que ninguém escreveu."""


_SEM = object()
_GRAUS = math.pi / 180
_FUNCOES = {
    "math.sin": lambda x: math.sin(x * _GRAUS), "math.cos": lambda x: math.cos(x * _GRAUS),
    "math.asin": lambda x: math.asin(x) / _GRAUS, "math.acos": lambda x: math.acos(x) / _GRAUS,
    "math.atan": lambda x: math.atan(x) / _GRAUS, "math.atan2": lambda y, x: math.atan2(y, x) / _GRAUS,
    "math.sqrt": math.sqrt, "math.abs": abs, "math.pow": math.pow, "math.min": min, "math.max": max,
    "math.clamp": lambda x, a, b: min(max(x, a), b), "math.lerp": lambda a, b, t: a + (b - a) * t,
    "math.round": lambda x: math.floor(x + 0.5), "math.floor": math.floor, "math.ceil": math.ceil, "math.trunc": math.trunc,
    "math.mod": math.fmod, "math.exp": math.exp, "math.ln": math.log,
}
_APELIDOS = (("variable.", "v."), ("query.", "q."), ("temp.", "t."), ("context.", "c."))


def _nome(n):
    n = n.lower()
    for longo, curto in _APELIDOS:
        if n.startswith(longo):
            return curto + n[len(longo):]
    return n


@functools.lru_cache(maxsize=None)
def _tokens(expr):
    saida, i, texto = [], 0, str(expr)
    while i < len(texto):
        m = _TOKEN.match(texto, i)
        if not m or m.end() == i:
            if texto[i:].strip() == "":
                break
            raise SyntaxError(f"Molang: não entendi {texto[i:i + 20]!r} em {texto!r}")
        numero, nome, sinal = m.groups()
        saida.append(("n", float(numero)) if numero else ("v", _nome(nome)) if nome else ("s", sinal))
        i = m.end()
    return saida


def avaliar(expr, ctx=None):
    """O valor de uma expressão (ou número) com as variáveis e consultas de `ctx` ({"v.x": 1, "q.is_sneaking": 0, "this": 0})."""
    if isinstance(expr, bool):
        return float(expr)
    if isinstance(expr, (int, float)):
        return float(expr)
    ctx = {_nome(k): v for k, v in (ctx or {}).items()}
    toks, pos = _tokens(expr), [0]

    def olha(*sinais):
        return pos[0] < len(toks) and toks[pos[0]][0] == "s" and toks[pos[0]][1] in sinais

    def pega(sinal):
        if not olha(sinal):
            raise SyntaxError(f"Molang: esperava {sinal!r} em {expr!r}")
        pos[0] += 1

    def ler(nome):
        if nome in ctx:
            return ctx[nome]
        if nome == "this":
            return 0.0
        if nome.startswith("v."):
            return _SEM
        return 0.0

    def numero(x):
        if x is _SEM:
            raise Faltou(f"variável que ninguém escreveu em {expr!r}")
        return float(x)

    # cada nível devolve uma função sem argumentos: o ternário e o ?? só calculam o lado que vale
    def ternario():
        cond = coalesce()
        if olha("?"):
            pos[0] += 1
            sim = ternario()
            pega(":")
            nao = ternario()
            return lambda: sim() if numero(cond()) != 0 else nao()
        return cond

    def coalesce():
        a = ou()
        while olha("??"):
            pos[0] += 1
            b, ant = ou(), a
            a = (lambda ant=ant, b=b: (lambda x: b() if x is _SEM else x)(ant()))
        return a

    def binario(proximo, sinais, conta):
        def nivel():
            a = proximo()
            while olha(*sinais):
                s = toks[pos[0]][1]
                pos[0] += 1
                b, ant = proximo(), a
                a = (lambda ant=ant, b=b, s=s: conta(s, ant, b))
            return a
        return nivel

    ou = binario(lambda: e_(), ("||",), lambda s, a, b: 1.0 if numero(a()) != 0 or numero(b()) != 0 else 0.0)
    e_ = binario(lambda: igual(), ("&&",), lambda s, a, b: 1.0 if numero(a()) != 0 and numero(b()) != 0 else 0.0)
    igual = binario(lambda: compara(), ("==", "!="), lambda s, a, b: float((numero(a()) == numero(b())) == (s == "==")))
    compara = binario(lambda: soma(), ("<", ">", "<=", ">="), lambda s, a, b: float(
        {"<": numero(a()) < numero(b()), ">": numero(a()) > numero(b()), "<=": numero(a()) <= numero(b()), ">=": numero(a()) >= numero(b())}[s]))
    soma = binario(lambda: produto(), ("+", "-"), lambda s, a, b: numero(a()) + numero(b()) if s == "+" else numero(a()) - numero(b()))
    produto = binario(lambda: unario(), ("*", "/"), lambda s, a, b: numero(a()) * numero(b()) if s == "*" else numero(a()) / numero(b()))

    def unario():
        if olha("-"):
            pos[0] += 1
            a = unario()
            return lambda: -numero(a())
        if olha("!"):
            pos[0] += 1
            a = unario()
            return lambda: 0.0 if numero(a()) != 0 else 1.0
        if olha("+"):  # o jogo tem `-x` e `!x`, mas não `+x`
            raise SyntaxError(f"Molang: `+` na frente de um valor em {expr!r}")
        return atomo()

    def atomo():
        if pos[0] >= len(toks):
            raise SyntaxError(f"Molang: acabou cedo em {expr!r}")
        tipo, valor = toks[pos[0]]
        pos[0] += 1
        if tipo == "n":
            return lambda: valor
        if tipo == "s" and valor == "(":
            dentro = ternario()
            pega(")")
            return dentro
        if tipo == "v":
            if olha("("):
                pos[0] += 1
                args = []
                if not olha(")"):
                    args.append(ternario())
                    while olha(","):
                        pos[0] += 1
                        args.append(ternario())
                pega(")")
                f = _FUNCOES[valor]
                return lambda: float(f(*(numero(a()) for a in args)))
            return lambda: ler(valor)
        raise SyntaxError(f"Molang: não esperava {valor!r} em {expr!r}")

    raiz = ternario()
    if pos[0] != len(toks):
        raise SyntaxError(f"Molang: sobrou {toks[pos[0]:]} em {expr!r}")
    return numero(raiz())
