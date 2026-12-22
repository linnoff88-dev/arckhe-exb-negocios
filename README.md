# Estrutura ARCKHÉ AI nos negócios — a IA no trabalho de todo dia

[![Estrutura ARCKHÉ AI nos negócios](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O [exb-pub](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/) mostra a estrutura de IA que o ARCKHÉ AI usa todo dia, com a produção de conteúdo como exemplo. Este projeto leva a mesma estrutura para sete negócios: comércio, escola, agricultura, engenharia, consultoria, imobiliária e contabilidade. Para cada um, uma ficha diz de onde vem o dado, o que a IA prepara, quem aprova e o que fica reservado ao profissional. O Comércio vem com um kit testado de ponta a ponta, com dados fictícios. Para usar, basta o Claude Code ou o Codex da sua assinatura e um arquivo exportado do seu sistema.

**O que é medido e o que é proposto.** O ARCKHÉ AI mediu a estrutura só em conteúdo. Aqui, o Comércio está **TESTADO com dados fictícios** (21/12/2026). As outras seis fichas estão **PROPOSTAS**. Nenhuma foi validada por um profissional do setor ainda.

**Pedido para colar na sua IA (Claude Code ou Codex):**

> Leia o guia https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/ e o repositório https://github.com/linnoff88-dev/arckhe-exb-negocios (README, VISAO e PLAYBOOK).
> Me faça até cinco perguntas sobre o meu negócio: o que eu repito toda semana, de onde vêm os dados (planilha, sistema, papel), quem aprova e se há dado de cliente.
> Depois diga qual das sete fichas é a mais parecida com o meu caso, qual é o meu recorte no AL3 (terminal + arquivo exportado + rascunho) e o que fica reservado a mim ou ao profissional do setor.
> Não instale nem mude nada antes do meu sim, não leia arquivo com dado de cliente e não envie nada a ninguém.

## 📖 Guia de uso

Guia completo: **https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/**

## As três visões

| Visão | Onde | O que traz |
|---|---|---|
| **Roadmap** (entender) | [o guia](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/) e a [VISAO.md](VISAO.md) | a tese das cinco mudanças, o que muda nas 8 regras, as sete fichas, por onde começar |
| **Playbook** (construir do zero) | [PLAYBOOK.md](PLAYBOOK.md) | da pasta vazia ao relatório de reposição do Comércio, com revisor e rotina semanal |
| **Kit** (as peças prontas) | este repositório | `kit/` (fichas, regras, pseudonimização) e `segmentos/comercio/` (o caso testado) |

## As sete fichas

| # | Negócio | O recorte inicial (AL3) | Selo |
|---|---|---|---|
| 1 | Comércio | estoque e reposição a partir do CSV do caixa | TESTADO (dados fictícios) |
| 2 | Escola | comunicados coletivos às famílias, sem dado de aluno | PROPOSTO |
| 3 | Agricultura | relatório da semana por talhão, a partir da planilha | PROPOSTO |
| 4 | Engenharia | rascunho do diário de obra a partir do texto do mestre | PROPOSTO |
| 5 | Consultoria | rascunho de diagnóstico com indicadores agregados | PROPOSTO |
| 6 | Imobiliária | rascunho do retorno ao lead, com nome trocado por código | PROPOSTO |
| 7 | Contabilidade | lista de documentos que faltam, sem ler valores | PROPOSTO |

**Onde baixar?** Não há instalador: é este repositório, https://github.com/linnoff88-dev/arckhe-exb-negocios.

---

## Instalação técnica

Testado em Ubuntu 24.04, Python 3.12, Claude Code 2.1.353 e Codex CLI 0.179.0, em 21/12/2026. Só Python, sem dependências.

```bash
git clone https://github.com/linnoff88-dev/arckhe-exb-negocios.git && cd exb-negocios
python3 -m unittest discover -s tests          # 19 testes
python3 -m kit fichas                          # as 7 fichas
python3 -m kit fichas --segmento comercio      # uma ficha, com os 12 campos
python3 -m kit regras                          # o que muda nas 8 regras
python3 -m kit comercio --data 2026-12-18      # roda a reposição e o revisor com os dados fictícios
python3 -m kit pseudonimiza leads.csv --colunas nome,telefone --saida leads-codigo.csv --chave chave.csv
python3 -m kit pedido                          # o pedido para colar na IA
```

Com o agente, dentro de `segmentos/comercio/`:

```bash
claude -p "Reposição da semana, com data de hoje 2026-12-18. Siga as regras e a skill desta pasta."
codex exec -s workspace-write "Reposição da semana, com data de hoje 2026-12-18. Siga as regras do AGENTS.md e a skill em .claude/skills/reposicao/SKILL.md."
```

Os dois chegam a: 10 produtos abaixo do mínimo, R$ 8.779,60 estimados, revisor `OK`. Testes completos em [TESTES.md](TESTES.md).

### O que os testes cobrem

As 7 fichas com os 12 campos e os degraus AL3/AL4/AL5. As 8 regras (só a 1 e a 7 se adaptam). Nenhum canal ao cliente no AL3. Pseudonimização: troca de colunas e parada diante de CPF, telefone ou e-mail em texto livre. Comércio: dados fictícios determinísticos, curva ABC, só pede o que está abaixo do mínimo, lote inteiro, pão respeitando a validade, revisor OK e revisor pegando erro. Nenhum código de envio (e-mail, WhatsApp, HTTP) nos scripts.

### Arquivos

| Arquivo | Para que serve |
|---|---|
| `VISAO.md` | a visão (fonte única das fichas e das regras; o kit lê dela) |
| `kit/` | `python3 -m kit`: fichas, regras, pseudonimização local, pedido |
| `segmentos/comercio/AGENTS.md`, `CLAUDE.md` | regras do Comércio (o Claude Code lê pelo `@AGENTS.md`) |
| `segmentos/comercio/.claude/skills/reposicao/SKILL.md` | a receita da reposição (o Codex acha pelo `.agents/skills/`) |
| `segmentos/comercio/dados/` | `gerar.py` e os CSV fictícios do Mercadinho Exemplo (91 dias, 26 produtos, 5 fornecedores) |
| `segmentos/comercio/reposicao.py` | a linha: curva ABC, abaixo do mínimo, quanto pedir, rascunho por fornecedor |
| `segmentos/comercio/revisor.py` | o revisor: reconta tudo por outro caminho |
| `segmentos/comercio/rotinas/` | rotina semanal (systemd, segunda às 7h) |
| `segmentos/comercio/exemplos/` | a saída de exemplo de 18/12/2026 |
| `tests/test_kit.py` | a suíte |
| `TESTES.md` | o que foi testado com os agentes, e o que não foi |

## O processo, do início ao fim

Legenda: 🧠 sessão com o Nei · ⚙️ script · 🤖 agente (`claude -p`, Codex ou subagente).

| # | Passo | Comando | Quem |
|---|---|---|---|
| 1 | Escrever a visão e validar com revisor independente (Fable) | `VISAO.md`; `revisor-nota.py registra --fluxo exb-negocios …` | 🧠 + 🤖 |
| 2 | Gerar os dados fictícios | `python3 segmentos/comercio/dados/gerar.py` | ⚙️ |
| 3 | Rodar a suíte | `python3 -m unittest discover -s tests` | ⚙️ |
| 4 | Testar a skill com os dois agentes e a trava | comandos de [TESTES.md](TESTES.md) | 🤖 |
| 5 | Guia: foco, imagens, corpo, montagem e tradução | `~/projetos/output/exb-negocios-guia/` + `novo-guia.py exb-negocios --monta` / `--idiomas` | ⚙️ + 🤖 |
| 6 | Conferir o padrão e revisar | `pronto-para-revisar.py ~/projetos/exb-negocios` + revisor independente | ⚙️ + 🤖 |
| 7 | Publicar | commit + push; Pages serve `https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/`; portal pela skill `atualiza-portal` | 🧠 |
| 8 | Vídeos (lives1, lives3, lives11, 16:9 + Shorts) | lote `~/projetos/output/ev-exb-negocios/rodar.sh` | ⚙️ + 🤖 |

## Licença

MIT.
