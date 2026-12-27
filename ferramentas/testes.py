"""Roda os testes, um processo por mob e até dez ao mesmo tempo: python ferramentas/testes.py [mob ...]"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from mobs import MOBS  # noqa: E402

nomes = sys.argv[1:] or [m.nome for m in MOBS]
partes = [f"[{n}]" for n in nomes] + ([] if sys.argv[1:] else ["not (" + " or ".join(f"[{n}]" for n in nomes) + ")"])


def roda(k):
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=short", "-p", "no:cacheprovider", "tests", "-k", k], cwd=RAIZ, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return k, p.returncode, p.stdout.decode("utf-8", "replace").strip()


ruim = 0
# no máximo metade dos núcleos, para não travar o computador
with ThreadPoolExecutor(max(1, min(10, (os.cpu_count() or 2) // 2))) as juntos:
    for k, codigo, texto in juntos.map(roda, partes):
        ruim = max(ruim, codigo)
        print(k if len(k) < 40 else "o resto", texto if codigo else texto.splitlines()[-1], flush=True)
sys.exit(ruim)
