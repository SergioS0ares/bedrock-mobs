"""Gera tudo: python build.py

  modelos/<mob>/   o modelo, as animações e a pintura de cada um, para levar para outro mod ou abrir no Blockbench
  visualizador/    a página que gira os modelos no navegador
  Mobs.mcaddon     o addon de teste, com um ovo para cada mob"""
import glob
import hashlib
import json
import os
import shutil
import sys
import zipfile

from mobs import BLOCOS, MOBS, pacote

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))
DIST, MODELOS, SAIDA, VERSAO = (os.path.join(RAIZ, n) for n in ("dist", "modelos", "Mobs.mcaddon", "versao.json"))
# IDs fixos: o mundo reconhece cada build como atualização do mesmo pack
UUIDS = {"bp": "3c5f7a90-1f0a-4b7c-9f44-6a1d0a6c2e31", "bp_dados": "a1f7e8d2-7a34-4c59-8f0b-52c1b7d90e46", "bp_scripts": "7b9d2e46-0c58-4f1b-8a37-e4c6159af203", "rp": "5e0b62cd-83c1-4d1e-b1a5-0c7e94f3a872", "rp_recursos": "d86a19f4-2b5e-47f3-9c60-7e3f1b8a4d25"}
MIN_ENGINE = [1, 26, 10]


def manifestos(versao):
    def cabeca(q):
        return {"name": f"Mobs {q.upper()} (teste)", "description": "Os modelos 3D novos, com um ovo para cada um: " + ", ".join(m.titulo["pt_BR"] for m in MOBS) + ".", "uuid": UUIDS[q], "version": versao, "min_engine_version": MIN_ENGINE}
    return {
        "BP/manifest.json": {"format_version": 2, "header": cabeca("bp"), "modules": [{"type": "data", "uuid": UUIDS["bp_dados"], "version": versao}, {"type": "script", "language": "javascript", "entry": "scripts/main.js", "uuid": UUIDS["bp_scripts"], "version": versao}],
                             "dependencies": [{"uuid": UUIDS["rp"], "version": versao}, {"module_name": "@minecraft/server", "version": "2.9.0"}]},
        # "pbr": sem dizer que aguenta o Visual Vibrante, o jogo desliga esse modo no mundo onde o pack está
        "RP/manifest.json": {"format_version": 2, "header": cabeca("rp"), "modules": [{"type": "resources", "uuid": UUIDS["rp_recursos"], "version": versao}], "capabilities": ["pbr"]}}


def gravar(pasta, caminho, dados, junto=False):
    """`junto`: sem espaço nem quebra de linha, para o arquivo que só o jogo lê."""
    destino = os.path.join(pasta, *caminho.split("/"))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    if hasattr(dados, "save"):
        dados.save(destino, optimize=True)
        return
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        f.write(dados if isinstance(dados, str) else json.dumps(dados, ensure_ascii=False, **({"separators": (",", ":")} if junto else {"indent": 2})))


def opaca(img):
    """A mesma pintura sem a marca de luz própria: no Blockbench, o alfa baixo apareceria quase transparente."""
    sai = img.copy()
    sai.putalpha(img.getchannel("A").point(lambda a: 255 if a else 0))
    return sai


def modelos_soltos():
    for m in MOBS:
        gravar(MODELOS, f"{m.nome}/{m.nome}.geo.json", m.geometria())
        gravar(MODELOS, f"{m.nome}/{m.nome}.longe.geo.json", m.geometria(longe=True))
        gravar(MODELOS, f"{m.nome}/{m.nome}.animation.json", m.animacoes())
        for nome, img in m.texturas().items():
            gravar(MODELOS, f"{m.nome}/{nome}.png", img)
            gravar(MODELOS, f"{m.nome}/blockbench/{nome}_opaca.png", opaca(img))
    for b in BLOCOS:                                         # de bloco, uma geometria por passo; as cores já são opacas
        for caminho, dados in {**b.arquivos(), **b.texturas()}.items():
            if caminho.startswith(("RP/models/", "RP/textures/blocks/")):
                gravar(MODELOS, f"{b.NOME}/{os.path.basename(caminho)}", dados, junto=True)


def scripts():
    """O main.js só chama o de cada bloco, para dar para levar um de cada vez."""
    sai = {"BP/scripts/main.js": "".join(f'import "./{b.NOME}.js";\n' for b in BLOCOS)}
    for b in BLOCOS:
        with open(os.path.join(RAIZ, "scripts", f"{b.NOME}.js"), encoding="utf-8") as f:
            sai[f"BP/scripts/{b.NOME}.js"] = f.read()
    return sai


def marca():
    """Impressão digital do conteúdo, sem os manifestos: a versão só sobe quando algo mudou."""
    h = hashlib.sha256()
    for c in sorted(glob.glob(os.path.join(DIST, "**", "*"), recursive=True)):
        if os.path.isfile(c) and os.path.basename(c) != "manifest.json":
            with open(c, "rb") as f:
                h.update(os.path.relpath(c, DIST).replace(os.sep, "/").encode() + b"\0" + hashlib.sha256(f.read()).digest())
    return h.hexdigest()[:16]


def icone():
    import previa
    m = MOBS[0]
    return previa.desenhar(previa.partes(m), 35, 20, 20, (256, 256), cabe=1.12)


def main():
    if os.path.isdir(DIST):                                  # dist/ é só o que este script gera
        shutil.rmtree(DIST)
    for caminho, dados in {**pacote.arquivos(), **pacote.texturas(), **scripts()}.items():
        gravar(DIST, caminho, dados, junto=caminho.startswith(("RP/models/", "RP/animations/")))
    figura = icone()
    for pack in ("BP", "RP"):
        gravar(DIST, f"{pack}/pack_icon.png", figura)
    guardada = {"versao": [1, 0, 0]}
    if os.path.isfile(VERSAO):
        with open(VERSAO, encoding="utf-8") as f:
            guardada = json.load(f)
    nova = marca()
    maior, menor, ultimo = guardada["versao"]
    versao = [maior, menor, ultimo + (guardada.get("marca") not in (None, nova))]
    for caminho, dados in manifestos(versao).items():
        gravar(DIST, caminho, dados)
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as z:
        for c in sorted(glob.glob(os.path.join(DIST, "**", "*"), recursive=True)):
            if os.path.isfile(c):
                z.write(c, os.path.relpath(c, DIST).replace(os.sep, "/"))
    modelos_soltos()
    import pagina
    pagina.escrever()
    gravar(RAIZ, "versao.json", json.dumps({"versao": versao, "marca": nova}) + "\n")
    print("Pronto:", SAIDA, "versão", ".".join(map(str, versao)))


if __name__ == "__main__":
    main()
