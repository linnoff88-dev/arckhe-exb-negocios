# exb-negocios — a Estrutura ARCKHÉ AI aplicada a outros negócios (VISÃO v0.4)

> **O que é medido e o que é proposto.** O ARCKHÉ AI mediu a estrutura só na produção de conteúdo (exb-pub, 20/12/2026). Este projeto é **aplicação proposta**. Cada item leva um selo:
> - **MEDIDO**: rodou no ARCKHÉ AI, com data (só conteúdo);
> - **TESTADO (dados fictícios)**: o kit rodou de ponta a ponta com dados inventados;
> - **PROPOSTO**: desenho, ainda sem teste.
>
> E mais uma marca: **validado por profissional do setor: sim/não**.
>
> v0.4 incorpora a revisão independente do Fable (20/12/2026): rodada 1 nota 6/10, conferência da v0.2 nota 7/10, conferência da v0.3 aprovada 8/10 (dois ajustes aplicados na v0.4).

## 1. A tese

A estrutura é a mesma: regras, receita (skill), revisor independente, portão de aprovação e registro de falhas. Em cada negócio mudam **cinco coisas**:

1. **de onde vem o dado** (exportação do PDV, XML, planilha, áudio do campo);
2. **o que se fabrica** (a linha de produção: relatório, conferência, diário, rascunho de mensagem);
3. **para onde vai** (arquivo, e-mail, planilha, em vez de YouTube);
4. **quem aprova** (o dono, o corretor, a coordenação, o engenheiro responsável);
5. **o que a lei reserva ao profissional** (CRC, CREA/ART, receituário agronômico, CRECI, CDC, LGPD).

O ARCKHÉ AI mediu isso só em conteúdo. Aqui está o desenho para sete negócios, e um deles (Comércio) será testado com dados fictícios.

## 2. O que muda nas 8 regras

| Regra do exb-pub | Nos negócios |
|---|---|
| 1. Custo fixo pela assinatura | **Adapta.** O motor continua pela assinatura. Envio por WhatsApp, ERP ou previsão do tempo pode exigir API; cada uma, só com autorização para aquele serviço. No AL3 não há nenhuma: a entrada é arquivo e a saída é arquivo. |
| 2. Trava técnica, não só pedido | **Igual, e mais estrita** (ver seção 3). |
| 3. Quem escreveu não revisa | Igual. |
| 4. Toda falha vira uma linha | Igual. |
| 5. Processo escrito em passos | Igual. |
| 6. Um padrão só | Igual. |
| 7. Publicar é salvar no git | **Adapta.** Vira "toda saída é um arquivo com data, guardado". Git é opcional; o histórico, não. |
| 8. Espera longa não segura a conversa | Igual. |

## 3. Duas verdades que o exb-pub não precisou dizer

**O motor é externo.** Claude Code e Codex rodam nos servidores dos provedores: tudo o que a IA lê sai da sua máquina. Não existe "o dado não sai do computador" sem modelo local, e pequeno negócio raramente tem servidor com GPU. Por isso, no AL3 a IA só lê:
- **dado não pessoal** (estoque, vendas por produto, cronograma, calendário, lista de documentos sem o conteúdo);
- ou **dado pseudonimizado**: um **script local, sem IA**, troca nome, CPF/CNPJ e endereço por um código antes de a IA ler, e a tabela código → pessoa fica só com você. Atenção: pela LGPD (art. 13, §4º) dado pseudonimizado **continua sendo dado pessoal**. Ele reduz o que vaza, mas não dispensa base legal nem consentimento.

**Fora do AL3, sem exceção:** dado de menor, de saúde, documentos financeiros de terceiros (notas, extratos, dados bancários), voz e rosto de pessoas. Essas entradas só entram com modelo local ou com contrato e autorização formais, e isso já não é o começo. Indicadores agregados que uma empresa cliente entrega sobre ela mesma (faturamento, margem), com autorização no contrato, podem entrar no AL3, como na Consultoria.

**Texto livre e foto não têm trava completa.** O script local troca o que está em colunas (nome, CPF, telefone, endereço). Num texto livre ele só procura padrões (CPF, telefone, e-mail, nomes de uma lista sua) e para a leitura quando acha algum; o que ele não reconhece passa. Foto não tem script: um humano olha antes de a IA ler. Por isso, no AL3, prefira planilha a texto livre e não use fotos com pessoas.

**A trava do setor é estrutural, não um aviso.** O gancho `trava.py` só confere comandos de terminal. Escrever "não emita dose" no AGENTS.md é pedido, e a regra 2 diz que pedido não basta. A trava de verdade é a IA **não ter o meio**:
- sem credencial (nada de certificado digital, senha de ERP, e-CAC, conta bancária);
- sem canal de envio (não manda WhatsApp, e-mail nem pedido de compra);
- só escreve **rascunho em arquivo**, numa pasta `saida/`, que um humano lê, decide e envia.

Toda mensagem a cliente é rascunho. Sem exceção "o pedido já vale como OK".

## 4. A ficha de cada negócio (12 campos)

| Campo | Pergunta |
|---|---|
| Papéis | quem pede · quem aprova · quem assina (responsável técnico) |
| Entrada de dados | de onde vem e em que formato (CSV, XML, planilha, áudio) |
| Dado sensível | tem? como o script local pseudonimiza antes de a IA ler? |
| Canal interno (2) | por onde o dono pede (terminal no AL3; bot no AL4) |
| Canal do cliente final | existe? (no AL3: nenhum; a IA não fala com cliente) |
| Regras e saber (4) | skill do setor, tabela, modelo de documento |
| Linha de produção (5) | o que fabrica, em passos fixos |
| Revisor (8) | o que o agente independente confere |
| Portão | o que só sai com o sim de quem aprova |
| Saída (6) | arquivo em `saida/`, planilha, rascunho de e-mail |
| Reservado ao profissional | o que a IA nunca faz, e a lei que reserva |
| Degraus | o recorte AL3 · o que entra no AL4 · o que entra no AL5 |

Pela régua do exb-pub: **AL3** = terminal + arquivo exportado + rascunho; **AL4** = canal (bot), fila, portão, revisor; **AL5** = rotina agendada, Vigia.

## 5. Os sete negócios

Ordem: do mais fácil de começar ao mais delicado. Em todas as fichas, no AL3, o **canal interno é o terminal** (o dono roda a skill) e **não existe canal do cliente final** (a IA nunca fala com cliente).

### 5.1 Comércio — estoque e vendas · TESTADO (dados fictícios, 21/12/2026: Claude Code 2.1.353 e Codex 0.179.0) · validado por profissional: não

| Campo | No Comércio |
|---|---|
| Papéis | o dono pede, aprova e decide; ninguém assina |
| Entrada de dados | exportação CSV do PDV (vendas e estoque por produto) |
| Dado sensível | nenhum: só produto, quantidade e valor; sem nome de cliente |
| Canal interno | AL3 terminal · AL4 bot |
| Canal do cliente final | nenhum (cortado: resposta automática de FAQ; informação errada sobre troca ou prazo vincula a loja, CDC art. 30) |
| Regras e saber | AGENTS.md do comércio + skill `reposicao` + tabela de estoque mínimo e fornecedores |
| Linha de produção | lê o CSV → curva ABC → abaixo do mínimo → lista de reposição → rascunho do pedido ao fornecedor |
| Revisor | reconta quantidades e totais direto do CSV, por outro caminho |
| Portão | o dono lê o rascunho e ele mesmo envia o pedido |
| Saída | `saida/AAAA-MM-DD-reposicao.md` e `.csv` |
| Reservado ao humano | comprar, mudar preço, dar desconto, prometer ao cliente |
| Degraus | **AL3** skill no terminal com o CSV da semana · **AL4** pede pelo bot, revisor automático · **AL5** rotina semanal de estoque mínimo com resumo da manhã |

### 5.2 Escola — comunicação com as famílias · PROPOSTO · validado por profissional: não

| Campo | Na Escola |
|---|---|
| Papéis | a secretaria pede; a coordenação aprova |
| Entrada de dados | calendário escolar e modelos de comunicado |
| Dado sensível | nenhum no AL3: nenhum dado de aluno entra |
| Canal interno | AL3 terminal · AL4 bot da secretaria |
| Canal do cliente final | nenhum: a escola envia pelo app/WhatsApp dela |
| Regras e saber | AGENTS.md da escola + skill `comunicado` + modelos e tom da escola |
| Linha de produção | evento → comunicado coletivo → versão curta para app → checklist de envio |
| Revisor | confere data, turma, horário e tom contra o calendário |
| Portão | a coordenação aprova cada comunicado |
| Saída | `saida/AAAA-MM-DD-comunicado-<evento>.md` |
| Reservado à escola | contato sobre aluno específico, nota, frequência, sanção (cortado: "alunos em risco", que seria perfilamento de menor, LGPD art. 14) |
| Degraus | **AL3** comunicado no terminal · **AL4** pedido pelo bot com prévia · **AL5** rotina mensal que prepara os comunicados do calendário |

### 5.3 Agricultura — relatório operacional · PROPOSTO · validado por profissional: não

| Campo | Na Agricultura |
|---|---|
| Papéis | o produtor pede e aprova o relatório; o agrônomo aprova o que for recomendação |
| Entrada de dados | planilha de chuva, aplicações e estoque de insumos (o gargalo real é a planilha estar em dia; a skill começa apontando o que falta preencher) |
| Dado sensível | nenhum: dado da propriedade, sem pessoas |
| Canal interno | AL3 terminal · AL4 bot no celular, no campo |
| Canal do cliente final | nenhum |
| Regras e saber | AGENTS.md do campo + skill `relatorio-talhao` + lista de talhões e insumos |
| Linha de produção | planilha → relatório de 1 página da semana por talhão → insumo abaixo do mínimo |
| Revisor | confere cada número contra a planilha de origem |
| Portão | o produtor lê; recomendação técnica só com o agrônomo |
| Saída | `saida/AAAA-MM-DD-talhoes.md` |
| Reservado ao agrônomo | receituário agronômico, dose, recomendação de defensivo (cortado: diagnóstico de praga por foto) |
| Degraus | **AL3** relatório no terminal · **AL4** pedido pelo bot · **AL5** rotina semanal; alerta de clima exige serviço de previsão (API), só com autorização |

### 5.4 Engenharia — diário de obra · PROPOSTO · validado por profissional: não

| Campo | Na Engenharia |
|---|---|
| Papéis | o mestre de obras registra; o engenheiro responsável aprova e assina |
| Entrada de dados | **AL3: texto** do mestre (o que foi feito, por etapa) e a planilha do cronograma. Fotos sem pessoas identificáveis. Áudio e rosto ficam fora do AL3 (voz é dado pessoal) |
| Dado sensível | trabalhadores: nenhum nome entra; equipe por função ("2 pedreiros") |
| Canal interno | AL3 terminal · AL4 bot do mestre de obras |
| Canal do cliente final | nenhum: o engenheiro envia o relatório ao cliente |
| Regras e saber | AGENTS.md da obra + skill `diario-obra` + cronograma e lista de etapas |
| Linha de produção | texto do dia → rascunho do diário de obra → lista "etapas do cronograma sem registro hoje" |
| Revisor | confere se cada afirmação do diário tem uma linha do texto do mestre ou uma foto por trás |
| Portão | o engenheiro revisa e assina o diário |
| Saída | `saida/AAAA-MM-DD-diario.md` |
| Reservado ao engenheiro | julgar atraso ou qualidade (a IA diz "sem registro", não "atrasado"), laudo, alteração de projeto, ART/RRT |
| Degraus | **AL3** diário a partir de texto · **AL4** bot recebe texto e foto · **AL5** relatório semanal pronto para o engenheiro revisar; áudio só com transcrição local |

### 5.5 Consultoria — diagnóstico e acompanhamento · PROPOSTO · validado por profissional: não

| Campo | Na Consultoria |
|---|---|
| Papéis | o consultor pede e aprova antes de o cliente ver |
| Entrada de dados | questionário e indicadores **agregados** da empresa cliente (faturamento, margem, prazo médio), sem dado de pessoas |
| Dado sensível | dado da empresa sob confidencialidade contratual: o script local troca o nome da empresa por código; uma pasta por cliente, nunca misturadas; só com autorização do cliente no contrato |
| Canal interno | AL3 terminal · AL4 bot do consultor |
| Canal do cliente final | nenhum: o consultor apresenta |
| Regras e saber | AGENTS.md da consultoria + skill `diagnostico` + o método do consultor |
| Linha de produção | questionário → indicadores → rascunho de diagnóstico com 3 prioridades → plano de 90 dias |
| Revisor | confere se cada recomendação tem um dado do cliente por trás |
| Portão | o consultor aprova o diagnóstico |
| Saída | `saida/<codigo-cliente>/AAAA-MM-DD-diagnostico.md` |
| Reservado ao consultor | a recomendação final e o que vai ao cliente |
| Degraus | **AL3** diagnóstico no terminal · **AL4** pedido pelo bot · **AL5** rotina mensal com os indicadores do acompanhamento |

### 5.6 Imobiliária — acompanhamento de leads · PROPOSTO · validado por profissional: não

| Campo | Na Imobiliária |
|---|---|
| Papéis | o corretor (CRECI) pede, aprova e envia |
| Entrada de dados | planilha de leads e planilha da carteira de imóveis |
| Dado sensível | dado pessoal do lead: o script local troca nome e telefone por código; só leads com consentimento registrado (pseudonimizado continua sendo dado pessoal) |
| Canal interno | AL3 terminal · AL4 bot do corretor |
| Canal do cliente final | nenhum: o corretor cola a mensagem no WhatsApp dele (automatizar o número arrisca bloqueio e mensagem com preço errado) |
| Regras e saber | AGENTS.md da imobiliária + skill `acompanha-lead` + carteira de imóveis |
| Linha de produção | ficha do lead → imóveis que batem → rascunho da mensagem com 3 sugestões → lembrete de retorno em 3 e 7 dias |
| Revisor | confere se cada imóvel existe e se preço e endereço batem com a carteira |
| Portão | o corretor lê e envia, mensagem por mensagem |
| Saída | `saida/AAAA-MM-DD-<codigo-lead>.md` |
| Reservado ao corretor | preço, condição, proposta |
| Degraus | **AL3** rascunho no terminal · **AL4** bot com a lista de retornos do dia · **AL5** rotina diária "leads sem retorno há 48 h" |

### 5.7 Contabilidade — controle de documentos · PROPOSTO · validado por profissional: não

| Campo | Na Contabilidade |
|---|---|
| Papéis | o auxiliar pede; o contador (CRC) aprova e responde pela escrituração |
| Entrada de dados | **AL3: só a lista** dos documentos recebidos (tipo, mês, quantidade), gerada por script local a partir da pasta. A IA não lê XML nem extrato: valores de terceiros ficam fora do AL3 |
| Dado sensível | nome e CNPJ do cliente trocados por código pelo script; sigilo profissional |
| Canal interno | AL3 terminal · AL4 bot do escritório |
| Canal do cliente final | nenhum: o contador envia o pedido de documentos |
| Regras e saber | AGENTS.md do escritório + skill `documentos-do-mes` + lista do que cada cliente deve entregar |
| Linha de produção | lista recebida × lista esperada → o que falta por cliente → rascunho do e-mail pedindo o que falta |
| Revisor | reconta o que falta direto da pasta |
| Portão | o contador lê e envia |
| Saída | `saida/AAAA-MM/<codigo-cliente>-faltando.md` |
| Reservado ao contador | conferir valores, escriturar, transmitir declaração, usar certificado digital, acessar o e-CAC |
| Degraus | **AL3** checklist de documentos · **AL4** alerta de prazo de obrigações · **AL5** ronda mensal; conferir notas × extrato só com modelo local ou contrato formal |

## 6. O que não prometemos

- Não prometemos resultado em negócio que o ARCKHÉ AI não opera.
- Não substituímos contador, engenheiro, agrônomo, corretor nem a coordenação.
- Não dizemos que o dado fica na sua máquina: com Claude Code ou Codex, ele sai.
- Não ligamos a IA ao seu ERP, banco, WhatsApp ou certificado digital no AL3.
- Cada ficha PROPOSTO pode sair no guia, mas sempre com o selo "validado por profissional: não". Só a leitura de um profissional do setor troca o selo para "sim".

## 7. Entregas (as três visões)

- **Roadmap:** guia `guia/index.html` (PT/EN/ES): a tese das 5 mudanças, a tabela das 8 regras, as duas verdades, as 7 fichas com selo, e "escolha o seu".
- **Playbook:** `PLAYBOOK.md` do **Comércio**, da pasta vazia ao relatório de reposição: AGENTS.md do setor, a skill `reposicao`, um script que lê o CSV, a pasta `saida/`, o revisor e a rotina semanal. Isso é mais que "o passo 2 trocado": a linha e a entrada de dados são a construção.
- **Kit:** `segmentos/comercio/` com um CSV fictício de PDV (3 meses), a skill e o teste (`comando → saída esperada`). Os outros seis segmentos ficam só como ficha `PROPOSTO` no guia, sem kit.

## 8. Ordem de trabalho

1. 🧠 Nei aprova esta visão (v0.4).
2. 🤖 Construir o kit do Comércio + CSV fictício e testar com Claude Code e Codex → selo TESTADO.
3. 🤖 PLAYBOOK.md a partir do que rodou.
4. ⚙️/🤖 Guia PT (skill `projetos-landing-guia`) → EN/ES pelo `arckhe-traduz`.
5. 🤖 Revisão independente da página.
6. 🧠 Leitura por profissionais do setor: não trava a publicação; é o que troca o selo de cada ficha para "validado: sim".
7. 🧠 Publicar: repo `linnoff88-dev/exb-negocios` + Pages + card no portal, com link a partir do exb-pub.
