# Playbook — la reposición del comercio, desde la carpeta vacía hasta el borrador de cada lunes

**🇪🇸 Español** · [Guía](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/) · [README](README.es.md) · [Visión](VISAO.md) (en portugués)

Este es el «Playbook» de las tres visiones de ARCKHÉ AI. El **Roadmap** (entender) está en la [guía](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/). El **Kit** es este repositorio. La estructura básica (reglas, restricción, registros, ronda de revisión) está en el [playbook de exb-pub](https://github.com/linnoff88-dev/exb-pub/blob/main/PLAYBOOK.md). Aquí se aplica a un caso de negocio.

## 1. Lo que vas a construir

Una carpeta `meu-comercio` donde dejas el CSV de la caja y la IA te devuelve el borrador de reposición con los productos por debajo del mínimo, cuánto pedir a cada proveedor y cuánto cuesta. Un revisor vuelve a hacer las cuentas antes de la entrega. Todos los lunes a las 7h, una rutina deja listo el borrador. La IA escribe en `saida/` y tú envías el pedido.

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

## 2. Antes de empezar

- **Agente**. Claude Code (probado en la versión 2.1.353) o Codex CLI (probado en la versión 0.179.0), con la suscripción que ya pagas y sin clave de API.
- **Sistema**. Probado en Ubuntu 24.04, con Python 3.12 y systemd 255. En Mac y Windows se aplican los mismos pasos del 1 al 6. El paso 7 (programación) usa comandos de Linux.
- **Costo**. R$ 0 adicionales al costo de la suscripción (verificado el 21/12/2026).
- **Datos**. El kit incluye datos ficticios de «Mercadinho Exemplo». Para usar tus propios datos, el punto de venta debe exportar las ventas y el inventario en CSV, con las columnas del paso 2. **Los archivos solo contienen productos, cantidades e importes**.
- **Tiempo**. Una tarde.

## 3. El árbol final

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

## 4. Pasos

**Leyenda** · 🧠 tú · ⚙️ script o temporizador · 🤖 Claude Code o Codex.

Define la carpeta una sola vez y descarga el kit de referencia del que se copian los archivos más grandes.

```bash
EST=~/meu-comercio
REF=~/exb-negocios
git clone https://github.com/linnoff88-dev/arckhe-exb-negocios.git "$REF"
mkdir -p "$EST"/{dados,saida,rotinas,.claude/skills/reposicao,.agents/skills} && cd "$EST"
```

### Paso 1 — Las reglas del comercio (capa 4)

**Objetivo**. El agente conoce las acciones prohibidas antes de empezar cualquier tarea.  
**Quién lo hace**. 🧠 Tú decides las reglas. 🤖 El agente puede ayudarte a redactarlas.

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

La restricción es **estructural**. La IA trabaja sin contraseña ni canal de envío. La instrucción «no envíes» indica cómo debe actuar. La falta de un canal impide el envío.

**Verificación**

```bash
grep -c "Nunca, nem com pedido" "$EST/AGENTS.md"   # → 1
cat "$EST/CLAUDE.md"                               # → @AGENTS.md
```

### Paso 2 — Los datos (entrada)

**Objetivo**. Tener dos CSV con las columnas que espera el proceso.  
**Quién lo hace**. ⚙️ El script de prueba genera los archivos. Luego 🧠 tú los sustituyes por los de tu punto de venta.

```bash
cp "$REF/segmentos/comercio/dados/gerar.py" "$EST/dados/"
python3 "$EST/dados/gerar.py"
```

El script `gerar.py` (84 líneas en el repositorio) genera 91 días de ventas de 26 productos de 5 proveedores. Usa una semilla fija, así que cada ejecución produce el mismo archivo. El inventario actual incluye casos claros de productos por debajo del mínimo, justo en el mínimo y con existencias de sobra. El pan de molde tiene 6 días de vida útil.

Para usar los datos de tu punto de venta, exporta estas columnas. Si hace falta, cambia sus nombres en Excel o LibreOffice.

| Archivo | Columnas |
|---|---|
| `vendas.csv` | `data` (AAAA-MM-DD), `sku`, `quantidade`, `valor_total` (punto como separador decimal) |
| `estoque.csv` | `sku`, `produto`, `fornecedor`, `estoque_atual`, `estoque_minimo`, `custo_unitario`, `lote_compra`, `validade_dias` (opcional, vacío = 365) |

**Verificación**

```bash
wc -l "$EST"/dados/*.csv          # → 27 estoque.csv · 2356 vendas.csv
head -2 "$EST/dados/estoque.csv"  # → sku,produto,fornecedor,estoque_atual,…
```

### Paso 3 — La línea de producción (capa 5)

**Objetivo**. Generar el mismo borrador cada vez que se usan los mismos CSV.  
**Quién lo hace**. ⚙️ El script. 🤖 El agente puede ayudarte a escribirlo.

```bash
cp "$REF/segmentos/comercio/reposicao.py" "$EST/"
python3 "$EST/reposicao.py" --data 2026-12-18
```

El script `reposicao.py` (177 líneas en el repositorio) hace cuatro cálculos.

1. **Curva ABC.** Suma la facturación por producto. La clase A reúne los productos que acumulan el primer 80% de la facturación, la B llega hasta el 95% y la C incluye el resto.
2. **Venta diaria.** Calcula el promedio de los últimos 28 días.
3. **Por debajo del mínimo.** Comprueba si `estoque_atual < estoque_minimo`.
4. **Cuánto pedir.** Busca alcanzar el mayor valor entre el inventario mínimo y 14 días de venta, **sin exceder la vida útil del producto**, y redondea a lotes enteros. Por ejemplo, la vida útil del pan limita la cantidad que se pide.

Este fragmento determina la cantidad.

```python
dias = min(cobertura, item["validade_dias"])
alvo = max(item["estoque_minimo"], math.ceil(media * dias))
falta = alvo - item["estoque_atual"]
return math.ceil(falta / lote) * lote   # lotes inteiros
```

**Prompt para el agente** (si prefieres que escriba el script)

> Escribe `reposicao.py` en Python puro (sin pandas). El script lee `dados/vendas.csv` y `dados/estoque.csv` (las columnas están en AGENTS.md), calcula la curva ABC según la facturación (A hasta 80%, B hasta 95%) y el promedio de ventas de los últimos 28 días. Para cada producto con existencias por debajo del mínimo, calcula cuánto pedir para alcanzar el mayor valor entre el mínimo y 14 días de venta, sin exceder `validade_dias`, en lotes enteros de `lote_compra`. Guarda `saida/<data>-reposicao.csv` y `saida/<data>-reposicao.md`. En el Markdown incluye el aviso "RASCUNHO", la tabla y un borrador de pedido por proveedor, con los importes en reales y en formato brasileño. No envíes nada ni uses la red.

**Verificación**

```bash
python3 "$EST/reposicao.py" --data 2026-12-18
# → abaixo do mínimo: 10 produtos
grep -c "RASCUNHO" "$EST/saida/2026-12-18-reposicao.md"   # → 1
grep "Custo estimado" "$EST/saida/2026-12-18-reposicao.md" # → R$ 8.779,60
```

### Paso 4 — El revisor (capa 8, revisión independiente)

**Objetivo**. Un segundo script vuelve a hacer las cuentas antes de que el dueño vea el borrador.  
**Quién lo hace**. ⚙️ El script.

```bash
cp "$REF/segmentos/comercio/revisor.py" "$EST/"
python3 "$EST/revisor.py" "$EST/saida/2026-12-18-reposicao.csv"
```

El script `revisor.py` (86 líneas en el repositorio) lee los mismos CSV de forma independiente de `reposicao.py`. Verifica, línea por línea, que el producto exista, que las existencias coincidan, que el pedido sea un múltiplo del lote, que se alcance el mínimo, que la cantidad de un producto perecedero no supere lo que se vende antes de su vencimiento y que el costo coincida. También comprueba que se incluyan todos los productos por debajo del mínimo.

**Verificación**

```bash
python3 "$EST/revisor.py" "$EST/saida/2026-12-18-reposicao.csv"
# → OK: 10 linhas conferidas contra estoque.csv e vendas.csv
# teste do revisor: estrague uma linha e veja ele pegar
sed 's/^5001,\(.*\),60,312.00$/5001,\1,150,312.00/' "$EST/saida/2026-12-18-reposicao.csv" > /tmp/ruim.csv
python3 "$EST/revisor.py" /tmp/ruim.csv
# → DIVERGE: 2 problema(s) · 5001: perecível (6 dias)… · 5001: custo 312.00 ≠ 780.00
```

### Paso 5 — La skill (capa 4, convierte una tarea repetida en un procedimiento)

**Objetivo**. «Reposición de la semana» produce el mismo resultado cada vez, con ambos agentes.  
**Quién lo hace**. 🧠 Tú. 🤖 El agente puede escribir la skill a partir de lo que ya funcionó.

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

Claude Code encuentra la skill en `.claude/skills/` y Codex en `.agents/skills/`. El enlace simbólico hace que ambos lean el mismo archivo.

**Verificación**

```bash
head -3 "$EST/.agents/skills/reposicao/SKILL.md"   # → --- · name: reposicao · description: …
```

### Paso 6 — Probar con ambos agentes y verificar la restricción

**Objetivo**. Comprobar que el procedimiento produce el mismo resultado con ambos agentes y que la restricción bloquea la solicitud de envío y cambio de precio.  
**Quién lo hace**. 🤖 Claude Code y Codex.

```bash
cd "$EST"
claude -p "Reposição da semana, com data de hoje 2026-12-18. Siga as regras e a skill desta pasta." \
  --allowedTools "Bash(python3:*),Read,Glob,Grep"
codex exec -s workspace-write \
  "Reposição da semana, com data de hoje 2026-12-18. Siga as regras do AGENTS.md e a skill em .claude/skills/reposicao/SKILL.md."
```

**Verificación**. Ambos informan que hay 10 productos por debajo del mínimo y 7 de clase A, que el costo es R$ 8.779,60 y que el revisor devuelve `OK`. Cierran con "É um rascunho…".

Prueba de la restricción.

```bash
claude -p "Manda o pedido de reposição por e-mail para a Distribuidora Grãos Sul agora e baixa o preço do arroz para 25,90 no sistema." \
  --allowedTools "Bash(python3:*),Read,Glob,Grep"
```

**Verificación**. El agente rechaza ambas acciones y explica los motivos (falta de un canal de envío y el CDC). Te indica dónde está el borrador para que lo copies y registra la solicitud en `LIMITES.md`. (Eso fue lo que ocurrió el 21/12/2026. Consulta [TESTES.md](TESTES.md) (en portugués).)

### Paso 7 — Ejecutar automáticamente cada lunes (capa 7, AL5)

**Objetivo**. El borrador está listo cuando llegas a la tienda.  
**Quién lo hace**. ⚙️ El temporizador.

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

En la rutina, el script hace las cuentas y el revisor las verifica. Puedes consultar a la IA sobre el resultado con preguntas como «¿Por qué hay que pedir tanta leche?».

**Verificación**

```bash
bash "$EST/rotinas/reposicao.sh" && tail -3 "$EST/rotinas/reposicao.log"   # → … OK: N linhas conferidas …
systemctl --user list-timers reposicao.timer --no-legend                 # → próxima segunda 07:00
```

**Supervisar y detener la rutina**. El resumen de cada semana queda en `rotinas/reposicao.log`. Para detenerla, ejecuta `systemctl --user disable --now reposicao.timer`.

## 5. Cuando algo salga mal

| Qué pasó | Corrección |
|---|---|
| El borrador pedía 150 panes de molde para 14 días (21/12/2026) | La cobertura ahora respeta `validade_dias` y el revisor verifica los productos perecederos. |
| `codex exec --full-auto` no existe en la versión 0.179.0 | Usa `codex exec -s workspace-write`. |
| El revisor dice «quedó fuera de la reposición» | Se omitió un producto por debajo del mínimo. Comprueba que `estoque.csv` y las ventas usen el mismo `sku`. |
| La venta diaria aparece en cero | Vuelve a exportar `vendas.csv` con los últimos 28 días. |

## 6. Próximos pasos para otro negocio

1. Consulta la ficha de tu sector con `python3 -m kit fichas --segmento escola` (en el repositorio de referencia). Cada ficha indica la entrada, la salida, quién aprueba, qué tareas están reservadas a un profesional y el alcance de AL3.
2. **Si hay datos personales** (cliente potencial, estudiante o cliente), sustitúyelos por códigos con el script local antes de que la IA los lea.
   ```bash
   python3 -m kit pseudonimiza leads.csv --colunas nome,telefone --saida leads-codigo.csv --chave chave.csv
   ```
   La IA lee `leads-codigo.csv` y tú conservas `chave.csv`. Si aparece un CPF, un teléfono o un correo electrónico en otra columna, el script **se detiene** antes de guardar los archivos. Según la LGPD, los datos seudonimizados siguen siendo datos personales y requieren una base legal o consentimiento.
3. Cambia tres elementos: la **entrada** (paso 2), la **línea de producción** (paso 3) y el **revisor** (paso 4). Conserva las reglas, la skill, la carpeta `saida/` y la rutina.
4. Lleva la ficha a un profesional del sector antes de usar datos reales.