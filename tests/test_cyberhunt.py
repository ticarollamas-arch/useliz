import subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_help():
    r=subprocess.run([sys.executable,str(ROOT/"cyberhunt.py"),"--help"],capture_output=True,text=True)
    assert r.returncode==0 and "pipeline" in r.stdout
def test_merge_dedupe(tmp_path=None):
    (ROOT/"runs"/"a.txt").write_text("Finding X repetido com detalhe suficiente aqui.\n\nFinding X repetido com detalhe suficiente aqui.\n")
    r=subprocess.run([sys.executable,str(ROOT/"cyberhunt.py"),"merge-report"],capture_output=True,text=True)
    out=(ROOT/"runs"/"relatorio-unificado.txt").read_text()
    assert r.returncode==0 and out.count("Finding X")==1
    (ROOT/"runs"/"a.txt").unlink()
