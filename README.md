# ARTEX + Strix — CyberHuntLab (orquestrador)

Junta **BaaRai/ARTEX** e **usestrix/strix** sem misturar o código deles:
são processos separados, cada um com sua licença. Este pacote só chama
os dois, na ordem certa, e junta os relatórios.

> Use só no seu ambiente ou com permissão escrita. As duas ferramentas
> atacam de verdade o alvo que você apontar.

## O que cada um faz (conferido nos repositórios, 2026-12-17)

| | ARTEX | Strix |
|---|---|---|
| Repositório | https://github.com/BaaRai/ARTEX | https://github.com/usestrix/strix |
| Licença | **AGPL-3.0** | **Apache-2.0** |
| Forma | Plataforma self-hosted: binário Go + UI Next.js embutida + PostgreSQL, painel em http://localhost:8787 | CLI Python, roda em sandbox Docker |
| Como pensa | Planner divide objetivo em intents, workers executam com ferramentas reais; dois grafos (assets + exploração); finding preso à requisição/resposta que prova | Time de agentes (recon, exploração, validação) com PoC real; alvo pode ser pasta, repositório, URL, API/OpenAPI |
| Saída | Painel, findings com evidência, reteste | `strix_runs/<run>/`, relatório, `strix view` |

## Por que orquestrador e não "fundir o código"

- ARTEX é AGPL-3.0: se você modificar e oferecer como serviço pela rede,
  precisa publicar o código-fonte correspondente. Copiar código dele pra
  dentro de um produto fechado quebra a licença.
- Strix é Apache-2.0: permissiva, mas exige manter avisos de licença.
- Go (ARTEX) + Python (Strix) também não se fundem num binário só de
  forma honesta. O caminho certo é este: **agregação separada** —
  cada ferramenta intacta, orquestrador nosso por cima (AGPL-3.0).

## Instalação (Kali/Linux, Docker rodando)

```bash
unzip ARTEX-Strix-CyberHuntLab.zip
cd ARTEX-Strix-CyberHuntLab
python3 cyberhunt.py doctor
python3 cyberhunt.py setup          # clona o ARTEX em vendor/ARTEX
curl -sSL https://strix.ai/install | bash   # instala o Strix (oficial)
cp .env.example .env                # edite POSTGRES_PASSWORD e ARTEX_RUNNER_TOKEN
python3 cyberhunt.py artex-up       # build + sobe ARTEX (painel :8787)
```

Token do primeiro login do ARTEX:
```bash
docker compose -f vendor/ARTEX/docker-compose.yml logs artex | grep "Setup token"
```
Configure o LLM do ARTEX no painel (System → LLM). Chave nunca vai no chat.

## Uso

```bash
export STRIX_LLM="openrouter/z-ai/glm-5.3"   # exemplo do README do Strix; troque pelo seu provedor
export LLM_API_KEY="sua-chave"               # só no terminal

# 1) Strix primeiro (rápido, com teto de gasto)
python3 cyberhunt.py strix-scan --target ./meu-app --mode quick --budget 5

# 2) Pipeline: Strix + instruções pra task no ARTEX no mesmo escopo
python3 cyberhunt.py pipeline --target https://meu-app.exemplo --mode quick --budget 5

# 3) Relatório unificado: copie export do ARTEX e achados do Strix pra runs/
python3 cyberhunt.py merge-report
cat runs/relatorio-unificado.txt

python3 cyberhunt.py artex-down
```

Fluxo recomendado: Strix acha e prova rápido → ARTEX aprofunda com
grafos/evidência/reteste no mesmo escopo autorizado → relatório unificado.

## Limites honestos

- **Não há importação automática** Strix→ARTEX confirmada nas APIs
  públicas conferidas; a ponte hoje é manual (hint na task do ARTEX).
  Não inventamos integração que não existe.
- `docker-compose.yml` deste pacote é só o painel de status do
  orquestrador; o ARTEX sobe pelo compose **dele** (runner/worker/egress),
  via `artex-up`. Não tente subir ARTEX só com imagem solta.
- As duas consomem LLM pago conforme seu provedor; use `--budget`.
- Achado de agente não é prova: valide com PoC antes de reportar.
- Termux/Android: Docker não roda nativo; use Kali/PC/VPS.

## Licenças

Orquestrador CyberHuntLab: AGPL-3.0. ARTEX © seus autores, AGPL-3.0.
Strix © seus autores, Apache-2.0. Veja NOTICE.txt. Isto não é
aconselhamento jurídico.
