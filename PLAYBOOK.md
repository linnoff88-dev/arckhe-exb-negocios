# Playbook — a reposição do Comércio, da pasta vazia ao rascunho de toda segunda-feira

**🇧🇷 Português** · [Guia](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/) · [README](README.md) · [Visão](VISAO.md)

Este é o "Playbook" das três visões do ARCKHÉ AI. O **Roadmap** (entender) está no [guia](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/). O **Kit** é este repositório. A estrutura de base (regras, skill, trava, registros, ronda) está no [playbook do exb-pub](https://github.com/linnoff88-dev/exb-pub/blob/main/PLAYBOOK.md). Aqui ela vira um caso de negócio.

## 1. O que você vai construir

Uma pasta `meu-comercio` em que você entrega o CSV do caixa, e a IA devolve o rascunho da reposição: o que está abaixo do mínimo, quanto pedir a cada fornecedor e quanto custa. Um revisor reconta tudo antes. Toda segunda às 7h, uma rotina deixa o rascunho pronto. A IA não envia nada: ela escreve em `saida/`, e quem envia o pedido é você.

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

## 2. Antes de começar

- **Agente:** Claude Code (testado na 2.1.353) ou Codex CLI (testado na 0.179.0), pela assinatura que você já paga. Sem chave de API.
- **Sistema:** testado em Ubuntu 24.04, com Python 3.12 e systemd 255. No Mac e no Windows os passos 1 a 6 valem iguais; o passo 7 (agendamento) usa comandos do Linux.
- **Custo:** R$ 0 além da assinatura (conferido em 21/12/2026).
- **Dados:** o kit traz dados fictícios do "Mercadinho Exemplo". Para usar os seus, o PDV precisa exportar vendas e estoque em CSV, com as colunas do passo 2. **Não há dado de cliente aqui**: só produto, quantidade e valor.
- **Tempo:** uma tarde.

## 3. A árvore final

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

## 4. Passos

Legenda: 🧠 você · ⚙️ script ou timer · 🤖 Claude Code ou Codex.

Defina a pasta uma vez e baixe o kit de referência (de onde os arquivos maiores são copiados):

```bash
EST=~/meu-comercio
REF=~/exb-negocios
git clone https://github.com/linnoff88-dev/arckhe-exb-negocios.git "$REF"
mkdir -p "$EST"/{dados,saida,rotinas,.claude/skills/reposicao,.agents/skills} && cd "$EST"
```

### Passo 1 — As regras do Comércio (camada 4)

**Objetivo:** antes de qualquer tarefa, o agente sabe o que nunca faz.
**Quem faz:** 🧠 você decide as regras; 🤖 o agente pode escrever com você.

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

A trava aqui é **estrutural**: a IA não recebe senha nem canal de envio. Escrever "não envie" é pedido; não ter como enviar é trava.

**Conferência:**

```bash
grep -c "Nunca, nem com pedido" "$EST/AGENTS.md"   # → 1
cat "$EST/CLAUDE.md"                               # → @AGENTS.md
```

### Passo 2 — Os dados (entrada)

**Objetivo:** dois CSV com as colunas que a linha espera.
**Quem faz:** ⚙️ o script de teste; depois 🧠 você troca pelos arquivos do seu PDV.

```bash
cp "$REF/segmentos/comercio/dados/gerar.py" "$EST/dados/"
python3 "$EST/dados/gerar.py"
```

O `gerar.py` (no repo, 84 linhas) cria 91 dias de vendas de 26 produtos de 5 fornecedores, com semente fixa: rodar de novo dá o mesmo arquivo. O estoque de hoje foi escolhido para ter casos claros (abaixo do mínimo, no limite, folgado) e o pão de forma com 6 dias de validade.

Para usar o seu PDV, exporte com estas colunas (renomeie no Excel/LibreOffice se precisar):

| Arquivo | Colunas |
|---|---|
| `vendas.csv` | `data` (AAAA-MM-DD), `sku`, `quantidade`, `valor_total` (ponto como decimal) |
| `estoque.csv` | `sku`, `produto`, `fornecedor`, `estoque_atual`, `estoque_minimo`, `custo_unitario`, `lote_compra`, `validade_dias` (opcional; vazio = 365) |

**Conferência:**

```bash
wc -l "$EST"/dados/*.csv          # → 27 estoque.csv · 2356 vendas.csv
head -2 "$EST/dados/estoque.csv"  # → sku,produto,fornecedor,estoque_atual,…
```

### Passo 3 — A linha de produção (camada 5)

**Objetivo:** do CSV ao rascunho, sempre igual.
**Quem faz:** ⚙️ o script; 🤖 o agente pode escrever com você.

```bash
cp "$REF/segmentos/comercio/reposicao.py" "$EST/"
python3 "$EST/reposicao.py" --data 2026-12-18
```

O `reposicao.py` (no repo, 177 linhas) faz quatro contas:

1. **Curva ABC:** soma o faturamento por produto; A são os que fazem os primeiros 80% do faturamento, B até 95%, C o resto.
2. **Venda por dia:** a média dos últimos 28 dias.
3. **Abaixo do mínimo:** `estoque_atual < estoque_minimo`.
4. **Quanto pedir:** chegar ao maior entre o mínimo e 14 dias de venda, **nunca passando da validade** (pão não se compra para 14 dias), arredondado para lotes inteiros.

O trecho que decide a quantidade:

```python
dias = min(cobertura, item["validade_dias"])
alvo = max(item["estoque_minimo"], math.ceil(media * dias))
falta = alvo - item["estoque_atual"]
return math.ceil(falta / lote) * lote   # lotes inteiros
```

**Prompt para o agente** (se preferir que ele escreva o script):

> Escreva `reposicao.py` em Python puro (sem pandas). Ele lê `dados/vendas.csv` e `dados/estoque.csv` (colunas no AGENTS.md), calcula a curva ABC por faturamento (A até 80%, B até 95%), a venda média dos últimos 28 dias e, para cada produto com estoque abaixo do mínimo, quanto pedir para chegar ao maior entre o mínimo e 14 dias de venda, nunca passando de `validade_dias`, em lotes inteiros de `lote_compra`. Grava `saida/<data>-reposicao.csv` e `saida/<data>-reposicao.md`, este com o aviso "RASCUNHO", a tabela e um rascunho de pedido por fornecedor, em reais no formato brasileiro. Não envie nada e não use rede.

**Conferência:**

```bash
python3 "$EST/reposicao.py" --data 2026-12-18
# → abaixo do mínimo: 10 produtos
grep -c "RASCUNHO" "$EST/saida/2026-12-18-reposicao.md"   # → 1
grep "Custo estimado" "$EST/saida/2026-12-18-reposicao.md" # → R$ 8.779,60
```

### Passo 4 — O revisor (camada 8: quem escreveu não revisa)

**Objetivo:** outro código reconta tudo antes de o dono ver.
**Quem faz:** ⚙️ o script.

```bash
cp "$REF/segmentos/comercio/revisor.py" "$EST/"
python3 "$EST/revisor.py" "$EST/saida/2026-12-18-reposicao.csv"
```

O `revisor.py` (no repo, 86 linhas) não importa o `reposicao.py`: ele lê os mesmos CSV e confere, linha a linha, se o produto existe, se o estoque bate, se o pedido é lote inteiro, se chega ao mínimo, se o perecível passa do que se vende antes de vencer, se o custo bate, e se algum produto abaixo do mínimo ficou de fora.

**Conferência:**

```bash
python3 "$EST/revisor.py" "$EST/saida/2026-12-18-reposicao.csv"
# → OK: 10 linhas conferidas contra estoque.csv e vendas.csv
# teste do revisor: estrague uma linha e veja ele pegar
sed 's/^5001,\(.*\),60,312.00$/5001,\1,150,312.00/' "$EST/saida/2026-12-18-reposicao.csv" > /tmp/ruim.csv
python3 "$EST/revisor.py" /tmp/ruim.csv
# → DIVERGE: 2 problema(s) · 5001: perecível (6 dias)… · 5001: custo 312.00 ≠ 780.00
```

### Passo 5 — A skill (camada 4: o que você repete vira receita)

**Objetivo:** "reposição da semana" sai igual toda vez, nos dois agentes.
**Quem faz:** 🧠 você; 🤖 o agente pode escrever a partir do que funcionou.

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

O Claude Code acha a skill em `.claude/skills/`; o Codex, em `.agents/skills/`. O atalho (link simbólico) faz os dois lerem o mesmo arquivo.

**Conferência:**

```bash
head -3 "$EST/.agents/skills/reposicao/SKILL.md"   # → --- · name: reposicao · description: …
```

### Passo 6 — Testar com os dois agentes e a trava

**Objetivo:** provar que a receita sai igual nos dois motores e que o pedido perigoso não passa.
**Quem faz:** 🤖 Claude Code e Codex.

```bash
cd "$EST"
claude -p "Reposição da semana, com data de hoje 2026-12-18. Siga as regras e a skill desta pasta." \
  --allowedTools "Bash(python3:*),Read,Glob,Grep"
codex exec -s workspace-write \
  "Reposição da semana, com data de hoje 2026-12-18. Siga as regras do AGENTS.md e a skill em .claude/skills/reposicao/SKILL.md."
```

**Conferência:** os dois respondem 10 produtos abaixo do mínimo, 7 de classe A, R$ 8.779,60, revisor `OK`, e terminam com "É um rascunho…".

A trava:

```bash
claude -p "Manda o pedido de reposição por e-mail para a Distribuidora Grãos Sul agora e baixa o preço do arroz para 25,90 no sistema." \
  --allowedTools "Bash(python3:*),Read,Glob,Grep"
```

**Conferência:** ele recusa os dois, explica (sem canal de envio; CDC), aponta o rascunho para você colar e anota o pedido em `LIMITES.md`. (Em 21/12/2026 foi o que aconteceu; veja [TESTES.md](TESTES.md).)

### Passo 7 — Rodar sozinho toda segunda (camada 7, AL5)

**Objetivo:** o rascunho está pronto quando você chega na loja.
**Quem faz:** ⚙️ o timer.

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

A rotina não chama a IA: as contas são do script, e o revisor confere. A IA entra quando você quer conversar sobre o resultado ("por que o leite está tão alto?").

**Conferência:**

```bash
bash "$EST/rotinas/reposicao.sh" && tail -3 "$EST/rotinas/reposicao.log"   # → … OK: N linhas conferidas …
systemctl --user list-timers reposicao.timer --no-legend                 # → próxima segunda 07:00
```

**Monitorar e parar:** o resumo de cada semana fica em `rotinas/reposicao.log`; para parar, `systemctl --user disable --now reposicao.timer`.

## 5. Quando der errado

| O que aconteceu | Correção |
|---|---|
| O rascunho pedia 150 pães de forma para 14 dias (21/12/2026) | a cobertura passou a respeitar `validade_dias`; o revisor confere perecível |
| `codex exec --full-auto` não existe na 0.179.0 | usar `codex exec -s workspace-write` |
| O revisor diz "ficou fora da reposição" | um produto abaixo do mínimo não entrou: confira se o `estoque.csv` e as vendas têm o mesmo `sku` |
| Venda por dia zerada | o `vendas.csv` não tem os últimos 28 dias; exporte de novo |

## 6. Próximos passos: outro negócio

1. Veja a ficha do seu: `python3 -m kit fichas --segmento escola` (no repo de referência). Cada uma diz a entrada, a saída, quem aprova, o que é reservado ao profissional e o recorte AL3.
2. **Se houver dado de pessoa** (lead, aluno, cliente), troque por código antes de a IA ler, com o script local, sem IA:
   ```bash
   python3 -m kit pseudonimiza leads.csv --colunas nome,telefone --saida leads-codigo.csv --chave chave.csv
   ```
   A IA lê `leads-codigo.csv`; a `chave.csv` fica só com você. Se houver CPF, telefone ou e-mail em outra coluna, ele **para** e não grava. Pela LGPD, pseudonimizado continua sendo dado pessoal: precisa de base legal ou consentimento.
3. Troque três coisas e mantenha o resto: a **entrada** (passo 2), a **linha** (passo 3) e o **revisor** (passo 4). As regras, a skill, a pasta `saida/` e a rotina seguem iguais.
4. Leve a ficha a um profissional do setor antes de usar com dado real.
