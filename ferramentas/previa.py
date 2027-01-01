"""Desenha os mobs sem abrir o jogo, com um boneco cinza do tamanho de um jogador ao lado, para medir.

Uso: python ferramentas/previa.py                                   -> docs/imagens/<mob>.png, de todos
     python ferramentas/previa.py golem_de_sucata                   -> só ele
     python ferramentas/previa.py golem_de_sucata:cavucar           -> previa/<mob>_<ação>.png, com seis instantes da ação
     python ferramentas/previa.py golem_de_sucata:cavucar:90        -> a mesma, com a câmera de lado (0 é de frente)"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.dirname(os.path.abspath(__file__))]
from molang import avaliar  # noqa: E402
from mobs import BLOCOS, MOBS  # noqa: E402
from mobs.leve import plano as faces  # noqa: E402
from mobs.pose import Transf, espelha, osso, rotacao  # noqa: E402

FUNDO = (206, 220, 232)


# ---------- a pose ----------

def _na_hora(canal, t, vars_):
    """O valor de um canal no tempo `t`: uma conta, um número só para os três eixos, ou chaves no tempo."""
    if not isinstance(canal, dict):
        return [avaliar(v, vars_) for v in (canal if isinstance(canal, list) else [canal] * 3)]
    horas = sorted((float(h), v["post"] if isinstance(v, dict) else v, isinstance(v, dict)) for h, v in canal.items())
    vals = [[avaliar(x, vars_) for x in (v if isinstance(v, list) else [v] * 3)] for _, v, _ in horas]
    if t <= horas[0][0] or len(horas) == 1:
        return vals[0]
    if t >= horas[-1][0]:
        return vals[-1]
    i = max(k for k, h in enumerate(horas) if h[0] <= t)
    k = (t - horas[i][0]) / (horas[i + 1][0] - horas[i][0])
    if not (horas[i][2] or horas[i + 1][2]):
        return [a + (b - a) * k for a, b in zip(vals[i], vals[i + 1])]
    p = [vals[max(0, i - 1)], vals[i], vals[i + 1], vals[min(len(vals) - 1, i + 2)]]
    return [.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3) for a, b, c, d in zip(*p)]


def pose(mob, tocando, anda=0, **consultas):
    """{osso: {canal: valor}} com as animações somadas, como no jogo. `tocando`: {animação: instante}."""
    todas, sai = mob.movimentos(), {}
    vida = max(tocando.values(), default=0)                  # o tempo de vida é um só para todas as animações que tocam juntas, como no jogo
    for nome, t in tocando.items():
        a = todas[nome]
        if a.get("loop") is True and a.get("animation_length"):
            t = t % a["animation_length"]
        vars_ = {"q.anim_time": t, "q.life_time": vida, "q.modified_distance_moved": anda, **{f"q.{k}": v for k, v in consultas.items()}}
        for v, conta in mob.contas.items():
            vars_[v] = avaliar(conta, vars_)
        for o, canais in a["bones"].items():
            for canal, valor in canais.items():
                v = _na_hora(valor, t, vars_)
                antes = sai.setdefault(o, {}).get(canal, [1, 1, 1] if canal == "scale" else [0, 0, 0])
                sai[o][canal] = [a * b if canal == "scale" else a + b for a, b in zip(antes, v)]
    return sai


def partes(mob, mexe=None, estado=None, lugar=Transf(), esconde=(), longe=False):
    """[(osso, onde ele ficou, folha)]"""
    ossos, folha = mob.montado(estado, longe)
    lugares, folha, sai, fora = {}, np.asarray(folha), [], set()
    for b in ossos:
        m = (mexe or {}).get(b["name"], {})
        gira = [x + y for x, y in zip(b.get("rotation", (0, 0, 0)), m.get("rotation", (0, 0, 0)))]
        aqui = osso(espelha(b["pivot"]), gira, m.get("position", (0, 0, 0)), m.get("scale", (1, 1, 1)))
        lugares[b["name"]] = lugares.get(b.get("parent"), lugar) @ aqui
        if b["name"] in esconde or b.get("parent") in fora:
            fora.add(b["name"])
            continue
        sai.append((b, lugares[b["name"]], folha))
    return sai


# ---------- o desenho ----------

def _luz(n):
    """A luz do jogo nas entidades, pelo lado para onde a face olha."""
    x, y, z = np.asarray(n) / max(1e-9, np.linalg.norm(n))
    return x * x * .78 + y * y * (1 if y > 0 else .5) + z * z * (.92 if z < 0 else .7)


def desenhar(todas, giro=30, inclina=10, escala=8, tam=(460, 480), centro=(0, 16, 0), fundo=FUNDO, cabe=None):
    """Sem perspectiva. `giro` 0 = de frente; a câmera dá a volta pela esquerda dele. `cabe`: acha a escala e o centro sozinho, com essa folga."""
    cam = Transf(rotacao((inclina, 0, 0))) @ Transf(rotacao((0, giro, 0)))
    tela, perto, meio = np.full((tam[1], tam[0], 3), fundo, np.uint8), np.full((tam[1], tam[0]), 1e9), cam(centro)
    if cabe:
        p = np.array([cam(v) for v in cantos(todas)])
        baixo, cima = p.min(0), p.max(0)
        meio, escala = (baixo + cima) / 2, min(escala, *(t / ((b - a) * cabe) for t, a, b in zip(tam, baixo, cima)))

    def na_tela(p):
        return np.array([tam[0] / 2 - (p[0] - meio[0]) * escala, tam[1] / 2 - (p[1] - meio[1]) * escala, p[2]])
    for b, onde, folha in todas:
        for c in b.get("cubes", []):
            t = cam @ onde @ osso(espelha(c.get("pivot", (0, 0, 0))), c.get("rotation", (0, 0, 0)))
            tm = onde @ osso(espelha(c.get("pivot", (0, 0, 0))), c.get("rotation", (0, 0, 0)))
            for lado, (p, a, v, n) in faces(c).items():
                if lado not in c["uv"]:
                    continue
                o, pa, pv = na_tela(t(p)), na_tela(t([i + j for i, j in zip(p, a)])), na_tela(t([i + j for i, j in zip(p, v)]))
                A, V = pa - o, pv - o
                det = A[0] * V[1] - A[1] * V[0]
                if det < 1e-6:                               # de costas para a câmera: o material do jogo não desenha. Pelo desenho, e não pela normal: ela mente no osso achatado
                    continue
                xs, ys = [o[0] + i * A[0] + j * V[0] for i in (0, 1) for j in (0, 1)], [o[1] + i * A[1] + j * V[1] for i in (0, 1) for j in (0, 1)]
                x0, x1, y0, y1 = max(0, int(min(xs))), min(tam[0], int(max(xs)) + 2), max(0, int(min(ys))), min(tam[1], int(max(ys)) + 2)
                if x0 >= x1 or y0 >= y1:
                    continue
                Y, X = np.mgrid[y0:y1, x0:x1] + .5
                dx, dy = X - o[0], Y - o[1]
                s, q = (dx * V[1] - dy * V[0]) / det, (dy * A[0] - dx * A[1]) / det
                dentro = (s >= 0) & (s < 1) & (q >= 0) & (q < 1)
                if not dentro.any():
                    continue
                (u, w_), (uw, uh) = c["uv"][lado]["uv"], c["uv"][lado]["uv_size"]
                cor = folha[np.clip((w_ + q * uh).astype(int), 0, folha.shape[0] - 1), np.clip((u + s * uw).astype(int), 0, folha.shape[1] - 1)]
                z = o[2] + s * A[2] + q * V[2]
                vale = dentro & (cor[..., 3] > 0) & (z < perto[y0:y1, x0:x1])
                k = np.where(cor[..., 3:] < 40, 1, _luz([sum(tm.r[i][j] * n[j] for j in range(3)) for i in range(3)]))
                tela[y0:y1, x0:x1][vale], perto[y0:y1, x0:x1][vale] = (cor[..., :3] * k).astype(np.uint8)[vale], z[vale]
    return Image.fromarray(tela)


# o corpo de um jogador, em caixas lisas
_CINZA = np.array([[(150, 156, 166, 255)]], np.uint8)


def jogador(x, z=0):
    caixas = [([-4, 24, -4], [8, 8, 8]), ([-4, 12, -2], [8, 12, 4]), ([-8, 12, -2], [4, 12, 4]), ([4, 12, -2], [4, 12, 4]), ([-3.9, 0, -2], [3.8, 12, 4]), ([.1, 0, -2], [3.8, 12, 4])]
    lados = ("north", "south", "east", "west", "up", "down")
    return [({"cubes": [{"origin": o, "size": s, "uv": {lado: {"uv": [0, 0], "uv_size": [1, 1]} for lado in lados}} for o, s in caixas]}, Transf(t=(x, 0, z)), _CINZA)]


def _letra(n):
    for nome in ("segoeui.ttf", "DejaVuSans.ttf"):           # a letra padrão do Pillow não tem acento
        try:
            return ImageFont.truetype(nome, n)
        except OSError:
            pass
    return ImageFont.load_default(n)


def cantos(todas):
    """Os cantos de todos os cubos, no espaço de verdade."""
    sai = []
    for b, onde, _ in todas:
        for c in b.get("cubes", []):
            t = onde @ osso(espelha(c.get("pivot", (0, 0, 0))), c.get("rotation", (0, 0, 0)))
            (x, y, z), (w, h, d) = c["origin"], c["size"]
            sai += [t((-(x + i * w), y + j * h, z + k * d)) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    return np.array(sai)


def enquadra(mob, tam, folga=1.24):
    """(escala, centro) para o corpo parado caber no quadro de qualquer lado."""
    p = cantos(partes(mob, esconde=mob.esconde.get(mob.estados[0], ())))
    baixo, cima = p.min(0), p.max(0)
    largo = max(cima[0] - baixo[0], cima[2] - baixo[2])
    return min(tam[0] / (largo * folga), tam[1] / ((cima[1] - baixo[1]) * folga * 1.08)), tuple((baixo + cima) / 2 * (0, 1, 1))


def folha(mob, tam=None):
    """A folha de um mob: as vistas da referência e as poses que ele tem."""
    tam = tam or ((640, 420) if mob.limites[0] > 10 else (470, 500))
    escala, centro = enquadra(mob, tam)
    quadros = [("frente", 0, 4, {}, None), ("lado", 90, 4, {}, None), ("costas", 180, 4, {}, None), ("de cima", 0, 89, {}, None), ("3D", 35, 24, {}, None), ("3D por trás", 215, 24, {}, None), (f"de longe ({mob.longe} blocos)", 35, 24, {}, None)]
    for e in mob.estados[1:]:
        quadros.append((e.replace("_", " "), 35, 24, {} if e in mob.repouso else {mob.base[0]: 0}, e))
    for nome, (dura, _) in mob.acoes.items():
        quadros.append((nome.replace("_", " "), 35, 14, {nome: dura * mob.melhor.get(nome, .5)}, mob.no_estado.get(nome)))
    if mob not in MOBS:                                      # um bloco não tem corpo de longe
        quadros = [q for q in quadros if not q[0].startswith("de longe")]
    colunas = 4
    img = Image.new("RGB", (colunas * tam[0], -(-len(quadros) // colunas) * tam[1]), FUNDO)
    for i, (nome, giro, inclina, toca, estado) in enumerate(quadros):
        mexe = pose(mob, toca if mob.base[0] in toca else {mob.parado_em(estado): 0, **toca})
        todas = partes(mob, mexe, estado, esconde=mob.esconde.get(estado or mob.estados[0], ()), longe=nome.startswith("de longe"))
        if nome == "3D":                                     # com o jogador ao lado, para medir
            todas = todas + jogador(cantos(todas)[:, 0].min() - 11)
        q = desenhar(todas, giro, inclina, escala, tam, centro, cabe=1.2 if inclina != 4 else None)
        ImageDraw.Draw(q).text((12, 8), nome, fill=(40, 50, 66), font=_letra(20))
        img.paste(q, (i % colunas * tam[0], i // colunas * tam[1]))
    return img


def tira(mob, acao, n=6, tam=(400, 420), giro=35, inclina=12):
    """Instantes seguidos de uma animação."""
    a = mob.movimentos()[acao]
    dura = a.get("animation_length", 2.0)
    escala, centro = enquadra(mob, tam, 1.05)
    estado = mob.no_estado.get(acao) or next((e for d in (mob.repouso, mob.passeio) for e, x in d.items() if x == acao), None)
    fica, some = mob.parado_em(estado), mob.esconde.get(estado or mob.estados[0], ())
    anda = acao in (mob.base[1], *mob.passeio.values())
    img = Image.new("RGB", (3 * tam[0], -(-n // 3) * tam[1]), FUNDO)
    for i in range(n):
        t = dura * i / (n - 1 if "loop" not in a else n)
        mexe = pose(mob, {acao: t} if acao == fica else {fica: t, acao: t}, anda=9 * i / n * anda, modified_move_speed=int(anda))
        q = desenhar(partes(mob, mexe, estado, esconde=some), giro, inclina, escala, tam, centro, cabe=1.15)
        ImageDraw.Draw(q).text((10, 8), f"{acao} {t:.2f}s", fill=(40, 50, 66), font=_letra(16))
        img.paste(q, (i % 3 * tam[0], i // 3 * tam[1]))
    return img


def mini(mob, tam=(220, 220)):
    """O retrato pequeno do índice do README."""
    todas = partes(mob, pose(mob, {mob.parado_em(None): 0}), esconde=mob.esconde.get(mob.estados[0], ()))
    escala, centro = enquadra(mob, tam)
    return desenhar(todas, 35, 20, escala, tam, centro, cabe=1.12)


def _faz(pedido):
    """Uma imagem. Fica solta para rodar em outro processo."""
    nome, acao, giro = pedido
    mob = next(m for m in (*MOBS, *(b.MODELO for b in BLOCOS)) if m.nome == nome)
    if acao == "mini":
        mini(mob).save(os.path.join(RAIZ, "docs", "imagens", "mini", f"{nome}.png"), optimize=True)
    elif acao:
        tira(mob, acao, giro=giro).save(os.path.join(RAIZ, "previa", f"{nome}_{acao}.png"))
    else:
        folha(mob).save(os.path.join(RAIZ, "docs", "imagens", f"{nome}.png"))


def main(args):
    """`mob` = a folha dele, `mob:ação` ou `mob:ação:giro` = os instantes da ação, `mini` = os retratos do índice do README. Sem nada, a folha de todos."""
    if args == ["mini"]:
        args = [f"{m.nome}:mini" for m in MOBS]
    pedidos = [(*(a.split(":") + ["", ""])[:2], int((a.split(":") + ["", "", "35"])[2] or 35)) for a in args] or [(m.nome, "", 0) for m in MOBS]
    for pasta in ("previa", os.path.join("docs", "imagens", "mini")):
        os.makedirs(os.path.join(RAIZ, pasta), exist_ok=True)
    # um processo por imagem, no máximo metade dos núcleos, para não travar o computador
    with ProcessPoolExecutor(max(1, min(len(pedidos), (os.cpu_count() or 2) // 2, 6))) as juntos:
        list(juntos.map(_faz, pedidos))


if __name__ == "__main__":
    main(sys.argv[1:])
