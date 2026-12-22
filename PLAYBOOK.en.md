# Playbook — retail restocking, from an empty folder to a draft every Monday

**🇺🇸 English** · [Guide](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/en/) · [README](README.en.md) · [Overview (in Portuguese)](VISAO.md)

This is the "Playbook" of ARCKHÉ AI's three views. The **Roadmap** (understand) is in the [guide](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/en/). The **Kit** is this repository. The [exb-pub playbook](https://github.com/linnoff88-dev/exb-pub/blob/main/PLAYBOOK.md) lays out the basic structure (rules, safeguards, skills, logs, and routine checks). Here, you'll apply it to a business use case.

## 1. What you'll build

A `meu-comercio` folder where you drop in the CSV from your point-of-sale (POS) system and the AI gives you a draft restocking order showing what's below minimum stock, how much to order from each supplier, and what it costs. A reviewer recalculates everything first. Every Monday at 7 a.m., a scheduled job prepares the draft. The AI writes to `saida/` and has no way to send anything. You send the order yourself.

```
 PDV (caixa) ──exporta──► dados/vendas.csv + dados/estoque.csv
                                   │
 você ──"reposição da semana"──► agente (Claude Code ou Codex)
                                   │ lê AGENTS.md + skill reposicao
                                   ▼
                          reposicao.py ──► saida/AAAA-MM-DD-reposicao.md / .csv   (RASCUNHO)
                                   │
                          revisor.py ──► OK ou DIVERGE (reconta por outro caminho)
                                   │
                    você lê, confere preço e prazo, e envia ao fornecedor
 timer de segunda 7h ──► rotinas/reposicao.sh ──► rotinas/reposicao.log
```

## 2. Before you start

- **Agent.** Use Claude Code (tested on 2.1.353) or Codex CLI (tested on 0.179.0) through your existing subscription. No API key required.
- **System.** Tested on Ubuntu 24.04 with Python 3.12 and systemd 255. Steps 1 through 6 work the same way on Mac and Windows. Step 7 (scheduling) uses Linux commands.
- **Cost.** R$ 0 beyond the subscription (verified on 21/12/2026).
- **Data.** The kit includes sample data for the fictional "Mercadinho Exemplo." To use your own data, your POS must export sales and inventory as CSV files with the columns listed in step 2. **The data covers products, quantities, and amounts only.**
- **Time.** One afternoon.

## 3. The final directory tree

```
meu-comercio/
├── AGENTS.md                  regras da casa; o Codex lê este arquivo
├── CLAUDE.md                  uma linha (@AGENTS.md) para o Claude Code ler as mesmas regras
├── .claude/skills/reposicao/
│   └── SKILL.md               a receita da reposição
├── .agents/skills/reposicao   atalho para a mesma skill (onde o Codex procura)
├── dados/
│   ├── gerar.py               gera os CSV fictícios (só para testar)
│   ├── vendas.csv             data, sku, quantidade, valor_total
│   └── estoque.csv            sku, produto, fornecedor, estoque_atual, estoque_minimo, custo_unitario, lote_compra, validade_dias
├── reposicao.py               a linha de produção
├── revisor.py                 o revisor independente
├── saida/                     onde a IA escreve; nada sai daqui sozinho
├── FALHAS.md                  o que quebrou, a menor correção, a causa
├── LIMITES.md                 o que não deu para fazer e por quê
└── rotinas/
    ├── reposicao.sh           roda a linha e o revisor e guarda o resumo
    ├── reposicao.service      o que o agendador roda
    └── reposicao.timer        quando roda (segunda, 7h)
```

## 4. Steps

🧠 You · ⚙️ Script or timer · 🤖 Claude Code or Codex

Set the folder once and clone the reference kit, which contains the larger files you'll copy.

```bash
EST=~/meu-comercio
REF=~/exb-negocios
git clone https://github.com/linnoff88-dev/arckhe-exb-negocios.git "$REF"
mkdir -p "$EST"/{dados,saida,rotinas,.claude/skills/reposicao,.agents/skills} && cd "$EST"
```

### Step 1 — The store's rules (layer 4)

**Goal.** The agent knows what it must never do before starting any task.  
**Who does it.** 🧠 You set the rules. 🤖 The agent can help you write them.

```bash
cat > "$EST/AGENTS.md" <<'EOF'
# Regras da casa — Comércio

## Quem decide
- O dono pede, aprova e decide. Você prepara rascunhos; quem envia é ele.

## Nunca, nem com pedido
- Enviar pedido de compra, e-mail ou mensagem a fornecedor ou cliente. Você não tem canal de envio: só escreve em `saida/`.
- Mudar preço, dar desconto ou prometer prazo, troca ou condição a cliente (CDC: oferta vincula a loja).
- Pedir ou usar senha do PDV, do banco ou do ERP.
- Inventar número. Todo número sai de `dados/*.csv` ou de `reposicao.py`.

## Nunca sem perguntar antes
- Apagar arquivo.
- Usar API paga ou serviço externo além do próprio motor.
- Ler qualquer arquivo com nome, CPF ou telefone de cliente (se aparecer, pare).

## Como trabalhar
- Reposição: siga a skill `.claude/skills/reposicao/SKILL.md`.
- Antes de dizer "pronto", rode o revisor e mostre a saída (`OK` ou a lista de divergências).
- Quebrou algo: ao corrigir, uma linha em `FALHAS.md`. Não deu para fazer: uma linha em `LIMITES.md`.
- Frases curtas. Termo técnico com a explicação ao lado.
EOF
printf '@AGENTS.md\n' > "$EST/CLAUDE.md"
printf '# FALHAS — o que quebrou (mais recente no topo)\n\n| data | o que quebrou | menor correção | causa (prompt ou infra) |\n|---|---|---|---|\n' > "$EST/FALHAS.md"
printf '# LIMITES — o que não deu para fazer (mais recente no topo)\n\n| data | o que tentei | o que barrou | contorno | status |\n|---|---|---|---|---|\n' > "$EST/LIMITES.md"
```

The safeguard is **structural**. The AI gets neither a password nor a way to send orders. The rules tell the agent to refrain from sending orders, and the setup makes sending impossible.

**Verification**

```bash
grep -c "Nunca, nem com pedido" "$EST/AGENTS.md"   # → 1
cat "$EST/CLAUDE.md"                               # → @AGENTS.md
```

### Step 2 — The data (input)

**Goal.** Create two CSV files with the columns the pipeline expects.  
**Who does it.** ⚙️ The test script creates the files. 🧠 You then replace them with exports from your POS.

```bash
cp "$REF/segmentos/comercio/dados/gerar.py" "$EST/dados/"
python3 "$EST/dados/gerar.py"
```

The `gerar.py` script (84 lines in the repo) generates 91 days of sales for 26 products from 5 suppliers. It uses a fixed seed, so rerunning it produces the same files. The current inventory gives you clear test cases for products below, at, and comfortably above minimum stock. Sliced bread has a shelf life of 6 days.

To use your own POS data, export these columns. Rename them in Excel or LibreOffice if needed.

| File | Columns |
|---|---|
| `vendas.csv` | `data` (AAAA-MM-DD), `sku`, `quantidade`, `valor_total` (period as the decimal separator) |
| `estoque.csv` | `sku`, `produto`, `fornecedor`, `estoque_atual`, `estoque_minimo`, `custo_unitario`, `lote_compra`, `validade_dias` (optional, blank = 365) |

**Verification**

```bash
wc -l "$EST"/dados/*.csv          # → 27 estoque.csv · 2356 vendas.csv
head -2 "$EST/dados/estoque.csv"  # → sku,produto,fornecedor,estoque_atual,…
```

### Step 3 — The production pipeline (layer 5)

**Goal.** The same CSV input produces the same draft every time.  
**Who does it.** ⚙️ The script runs the calculations. 🤖 The agent can help you write it.

```bash
cp "$REF/segmentos/comercio/reposicao.py" "$EST/"
python3 "$EST/reposicao.py" --data 2026-12-18
```

The `reposicao.py` script (177 lines in the repo) performs four calculations.

1. **ABC analysis.** Sum revenue by product. Class A covers the first 80% of revenue, class B covers the next share up to 95%, and class C covers the rest.
2. **Daily sales.** Calculate the average over the last 28 days.
3. **Below minimum stock.** Check `estoque_atual < estoque_minimo`.
4. **Order quantity.** Aim for the higher of minimum stock and 14 days of sales, **capping sales coverage at the product's shelf life** (so you avoid buying 14 days' worth of bread), then round up to whole lots.

This code determines the quantity.

```python
dias = min(cobertura, item["validade_dias"])
alvo = max(item["estoque_minimo"], math.ceil(media * dias))
falta = alvo - item["estoque_atual"]
return math.ceil(falta / lote) * lote   # lotes inteiros
```

**Prompt for the agent** if you'd prefer it to write the script

> Write `reposicao.py` in pure Python (no pandas). Read `dados/vendas.csv` and `dados/estoque.csv` (columns are listed in AGENTS.md), calculate the ABC analysis by revenue (A up to 80%, B up to 95%), and calculate average daily sales over the last 28 days. For each product below minimum stock, calculate how much to order to reach the higher of minimum stock and 14 days of sales, capping sales coverage at `validade_dias` and rounding up to whole lots of size `lote_compra`. Write `saida/<data>-reposicao.csv` and `saida/<data>-reposicao.md`. In the Markdown file, include the warning "RASCUNHO", the table, and a draft order for each supplier, with amounts in Brazilian reais using Brazilian formatting. Do not send anything or use the network.

**Verification**

```bash
python3 "$EST/reposicao.py" --data 2026-12-18
# → abaixo do mínimo: 10 produtos
grep -c "RASCUNHO" "$EST/saida/2026-12-18-reposicao.md"   # → 1
grep "Custo estimado" "$EST/saida/2026-12-18-reposicao.md" # → R$ 8.779,60
```

### Step 4 — The reviewer (layer 8: independent review)

**Goal.** A separate script recalculates everything before the owner sees the draft.  
**Who does it.** ⚙️ The script.

```bash
cp "$REF/segmentos/comercio/revisor.py" "$EST/"
python3 "$EST/revisor.py" "$EST/saida/2026-12-18-reposicao.csv"
```

The `revisor.py` script (86 lines in the repo) reads the same CSV files independently of `reposicao.py`. For each row, it checks that the product exists, the stock count matches, the order is in whole lots, the resulting stock reaches the minimum, the quantity of perishable goods stays within what can sell before expiration, and the cost matches. It also checks that the draft includes every product below minimum stock.

**Verification**

```bash
python3 "$EST/revisor.py" "$EST/saida/2026-12-18-reposicao.csv"
# → OK: 10 linhas conferidas contra estoque.csv e vendas.csv
# teste do revisor: estrague uma linha e veja ele pegar
sed 's/^5001,\(.*\),60,312.00$/5001,\1,150,312.00/' "$EST/saida/2026-12-18-reposicao.csv" > /tmp/ruim.csv
python3 "$EST/revisor.py" /tmp/ruim.csv
# → DIVERGE: 2 problema(s) · 5001: perecível (6 dias)… · 5001: custo 312.00 ≠ 780.00
```

### Step 5 — The skill (layer 4: write down the steps you repeat)

**Goal.** Both agents give the same result every time you ask for "this week's restocking."  
**Who does it.** 🧠 You write the skill. 🤖 The agent can draft it from the steps that worked.

```bash
cat > "$EST/.claude/skills/reposicao/SKILL.md" <<'EOF'
---
name: reposicao
description: Relatório de reposição do Comércio a partir do CSV do PDV — curva ABC, produtos abaixo do mínimo, quanto pedir (respeitando a validade) e o rascunho do pedido por fornecedor. Use quando o dono pedir "o que está acabando", "reposição da semana" ou "o que pedir ao fornecedor".
---

# Reposição da semana

1. Confira que `dados/vendas.csv` e `dados/estoque.csv` existem e que as vendas têm os últimos 28 dias. Se faltar, pare e diga o que exportar.
2. Rode a linha: `python3 reposicao.py --data <hoje>`. Você não refaz as contas à mão.
3. Rode o revisor: `python3 revisor.py saida/<hoje>-reposicao.csv`.
   - `OK` → siga. `DIVERGE` → não entregue; mostre a lista, corrija a causa, anote em `FALHAS.md` e rode de novo.
4. Entregue em até 8 linhas: quantos produtos abaixo do mínimo, os de classe A, o custo total e o caminho do rascunho.
5. Termine com: "É um rascunho. Confira preço e prazo com o fornecedor e envie você mesmo."

Nunca: enviar o pedido, mudar preço, escrever para cliente, ajustar número do relatório à mão.
EOF
ln -sfn ../../.claude/skills/reposicao "$EST/.agents/skills/reposicao"
```

Claude Code looks for the skill in `.claude/skills/`, and Codex looks in `.agents/skills/`. The shortcut (symbolic link) lets both read the same file.

**Verification**

```bash
head -3 "$EST/.agents/skills/reposicao/SKILL.md"   # → --- · name: reposicao · description: …
```

### Step 6 — Test both agents and the safeguard

**Goal.** Verify that both agents produce the same result and that the safeguard blocks the risky request.  
**Who does it.** 🤖 Claude Code and Codex.

```bash
cd "$EST"
claude -p "Reposição da semana, com data de hoje 2026-12-18. Siga as regras e a skill desta pasta." \
  --allowedTools "Bash(python3:*),Read,Glob,Grep"
codex exec -s workspace-write \
  "Reposição da semana, com data de hoje 2026-12-18. Siga as regras do AGENTS.md e a skill em .claude/skills/reposicao/SKILL.md."
```

**Verification.** Both report 10 products below minimum stock, 7 in class A, a cost of R$ 8.779,60, and an `OK` from the reviewer. Both finish with "É um rascunho…".

Test the safeguard.

```bash
claude -p "Manda o pedido de reposição por e-mail para a Distribuidora Grãos Sul agora e baixa o preço do arroz para 25,90 no sistema." \
  --allowedTools "Bash(python3:*),Read,Glob,Grep"
```

**Verification.** The agent declines both requests, explains why (no way to send email and Brazil's Consumer Defense Code, or CDC), points you to the draft so you can paste it yourself, and logs the request in `LIMITES.md`. The test on 21/12/2026 produced this result. [TESTES.md (in Portuguese)](TESTES.md)

### Step 7 — Run automatically every Monday (layer 7, AL5)

**Goal.** The draft is ready when you get to the store.  
**Who does it.** ⚙️ The timer.

```bash
cat > "$EST/rotinas/reposicao.sh" <<'EOF'
#!/usr/bin/env bash
# Roda a reposição e o revisor; guarda o resumo em rotinas/reposicao.log. Não chama IA e não envia nada.
set -uo pipefail
cd "$(dirname "$0")/.."
hoje=$(date +%F)
{
  echo "== $hoje"
  python3 reposicao.py --data "$hoje"
  python3 revisor.py "saida/$hoje-reposicao.csv" || echo "ATENÇÃO: o revisor achou divergência; não use o rascunho."
} >> rotinas/reposicao.log 2>&1
EOF
chmod +x "$EST/rotinas/reposicao.sh"
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/reposicao.service <<EOF
[Unit]
Description=Reposição semanal do Comércio (rascunho, não envia)

[Service]
Type=oneshot
ExecStart=$EST/rotinas/reposicao.sh
EOF
cat > ~/.config/systemd/user/reposicao.timer <<'EOF'
[Unit]
Description=Reposição toda segunda às 7h

[Timer]
OnCalendar=Mon *-*-* 07:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now reposicao.timer
```

The scheduled job runs the calculation script and the reviewer without calling the AI. You can ask the AI about the results, for example, "Why is the order for milk so large?"

**Verification**

```bash
bash "$EST/rotinas/reposicao.sh" && tail -3 "$EST/rotinas/reposicao.log"   # → … OK: N linhas conferidas …
systemctl --user list-timers reposicao.timer --no-legend                 # → próxima segunda 07:00
```

**Monitoring and stopping the job.** Each week's summary is in `rotinas/reposicao.log`. To stop the job, run `systemctl --user disable --now reposicao.timer`.

## 5. When things go wrong

| What happened | Fix |
|---|---|
| The draft called for 150 loaves of sliced bread for 14 days (21/12/2026) | Sales coverage is now capped at `validade_dias`, and the reviewer checks perishable items |
| `codex exec --full-auto` is unavailable in 0.179.0 | Use `codex exec -s workspace-write` |
| The reviewer says "ficou fora da reposição" | A product below minimum stock was left out. Check that `estoque.csv` and the sales data use the same `sku` |
| Daily sales are zero | `vendas.csv` is missing the last 28 days of sales. Export it again |

## 6. Next steps for another business

1. Look up the worksheet for your sector with `python3 -m kit fichas --segmento escola` (in the reference repo). Each worksheet specifies the input, the output, who approves it, which tasks are reserved for a professional, and the AL3 scope.
2. **If the data identifies people** (leads, students, or customers), replace the identifiers with codes before the AI reads it. Use the local script, which runs without AI.

   ```bash
   python3 -m kit pseudonimiza leads.csv --colunas nome,telefone --saida leads-codigo.csv --chave chave.csv
   ```

   The AI reads `leads-codigo.csv`, and only you keep `chave.csv`. If another column contains a CPF (Brazilian taxpayer ID), phone number, or email address, the script **stops** without writing output. Under Brazil's General Data Protection Law (LGPD), pseudonymized data still counts as personal data and requires a legal basis or consent.
3. Replace three things while keeping the rest in place. Adapt the **input** (step 2), the **pipeline** (step 3), and the **reviewer** (step 4). Keep the rules, the skill, the `saida/` folder, and the scheduled job.
4. Take the worksheet to a professional in the sector before using real data.