#!/usr/bin/env python3
"""CyberHuntLab orchestrator: ARTEX (AGPL-3.0) + Strix (Apache-2.0).
Separate processes only. No upstream code copied. Authorized targets only."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ARTEX=ROOT/"vendor"/"ARTEX"
def run(cmd,cwd=None,env=None):
    print("+"," ".join(cmd)); return subprocess.run(cmd,cwd=cwd,env=env).returncode
def doctor():
    ok=True
    for x in ("docker","git","python3"):
        p=shutil.which(x); print(f"{x}: {p or 'NAO ENCONTRADO'}"); ok=ok and bool(p)
    print("strix:",shutil.which("strix") or "nao instalado (rode: curl -sSL https://strix.ai/install | bash)")
    print("ARTEX clone:",ARTEX if (ARTEX/".git").exists() else "nao clonado (rode: python3 cyberhunt.py setup)")
    print("STRIX_LLM:",os.getenv("STRIX_LLM") or "NAO DEFINIDO")
    print("LLM_API_KEY:", "definida" if os.getenv("LLM_API_KEY") else "NAO DEFINIDA")
    return 0 if ok else 1
def setup():
    (ROOT/"vendor").mkdir(exist_ok=True)
    if not (ARTEX/".git").exists():
        rc=run(["git","clone","https://github.com/BaaRai/ARTEX.git",str(ARTEX)])
        if rc: return rc
    else:
        print("ARTEX ja clonado; atualize com: git -C vendor/ARTEX pull")
    if not shutil.which("strix"):
        print("Instale o Strix (script oficial): curl -sSL https://strix.ai/install | bash")
        print("Alternativa: pipx install strix-agent")
    print("Proximo: cp .env.example .env  (edite senhas/chaves, nunca no chat)")
    print("Depois: python3 cyberhunt.py artex-up")
    return 0
def artex_up():
    if not (ARTEX/"docker-compose.yml").exists(): print("Rode setup primeiro."); return 1
    env_file=ROOT/".env"
    if not env_file.exists(): print("Falta .env (cp .env.example .env e edite)."); return 1
    # Delegate to ARTEX's own compose (runner/worker/egress build steps from its README).
    shutil.copy(env_file,ARTEX/".env")
    for cmd in (["docker","compose","build","artex","artex-runner"],
                ["docker","compose","--profile","build-only","build","artex-worker","artex-egress-proxy"],
                ["docker","compose","up","-d"]):
        rc=run(cmd,cwd=ARTEX)
        if rc: return rc
    print("Painel ARTEX: http://localhost:8787")
    print("Token inicial: docker compose -f vendor/ARTEX/docker-compose.yml logs artex | grep 'Setup token'")
    return 0
def artex_down():
    return run(["docker","compose","down"],cwd=ARTEX) if ARTEX.exists() else 1
def strix_scan(target,mode,budget):
    if not shutil.which("strix"): print("Strix nao instalado."); return 1
    if not os.getenv("STRIX_LLM") or not os.getenv("LLM_API_KEY"):
        print("Defina STRIX_LLM e LLM_API_KEY no terminal (nunca cole chave no chat)."); return 1
    cmd=["strix","-n","--target",target,"--scan-mode",mode]
    if budget: cmd+=["--max-budget",str(budget)]
    return run(cmd,cwd=ROOT)
def merge_report():
    """Collect text findings placed in runs/ (Strix strix_runs/ + ARTEX export manual). Dedupe by hash."""
    seen={}; out=[]
    for p in sorted((ROOT/"runs").rglob("*")):
        if p.is_file() and p.name!="relatorio-unificado.txt" and p.suffix.lower() in (".txt",".md",".json"):
            txt=p.read_text(errors="ignore")
            for block in txt.split("\n\n"):
                b=block.strip()
                if len(b)<20: continue
                h=hashlib.sha256(b.lower().encode()).hexdigest()[:12]
                if h not in seen: seen[h]=p.name; out.append(f"[{h}] ({p.relative_to(ROOT)})\n{b}")
    dest=ROOT/"runs"/"relatorio-unificado.txt"
    dest.write_text("CyberHuntLab ARTEX+Strix - relatorio unificado (deduplicado por hash)\n"
                    "NAO e prova de vulnerabilidade: valide cada item com PoC e escopo autorizado.\n\n"
                    +("\n\n".join(out) or "Nenhum achado em runs/. Rode Strix e/ou exporte do ARTEX para runs/."))
    print(dest); return 0
def main():
    a=argparse.ArgumentParser(description="ARTEX + Strix (CyberHuntLab) - somente alvos autorizados")
    s=a.add_subparsers(dest="cmd",required=True)
    s.add_parser("doctor"); s.add_parser("setup"); s.add_parser("artex-up"); s.add_parser("artex-down"); s.add_parser("merge-report")
    p=s.add_parser("strix-scan"); p.add_argument("--target",required=True); p.add_argument("--mode",default="quick",choices=["quick","standard","deep"]); p.add_argument("--budget",type=float)
    p=s.add_parser("pipeline"); p.add_argument("--target",required=True); p.add_argument("--mode",default="quick"); p.add_argument("--budget",type=float)
    x=a.parse_args()
    if x.cmd=="doctor": return doctor()
    if x.cmd=="setup": return setup()
    if x.cmd=="artex-up": return artex_up()
    if x.cmd=="artex-down": return artex_down()
    if x.cmd=="merge-report": return merge_report()
    if x.cmd=="strix-scan": return strix_scan(x.target,x.mode,x.budget)
    if x.cmd=="pipeline":
        rc=strix_scan(x.target,x.mode,x.budget)
        print("\nPipeline: Strix terminou (codigo %s). Resultados em strix_runs/."%rc)
        print("Agora abra http://localhost:8787 (ARTEX), crie task no MESMO escopo autorizado")
        print("e use os achados do Strix como hint manual. Nao ha importacao automatica")
        print("confirmada entre as ferramentas - nao inventamos API.")
        return rc
if __name__=="__main__": sys.exit(main())
