"""Roda os testes em quatro processos ao mesmo tempo: python ferramentas/testes.py"""
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from mobs import MOBS  # noqa: E402

nomes = [m.nome for m in MOBS]
partes = [" or ".join(f"[{n}]" for n in nomes[i::3]) for i in range(3)] + ["not (" + " or ".join(f"[{n}]" for n in nomes) + ")"]
rodando = [subprocess.Popen([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=short", "-p", "no:cacheprovider", "tests", "-k", k], cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for k in partes]
for p in rodando:
    print(p.communicate()[0].decode("utf-8", "replace").strip())
sys.exit(max(p.returncode for p in rodando))
