# Estructura ARCKHÉ AI en los negocios — la IA en el trabajo de todos los días

[![Estructura ARCKHÉ AI en los negocios](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

El proyecto [exb-pub](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/) muestra la estructura de IA que el ARCKHÉ AI usa todos los días, con la producción de contenido como ejemplo. Este proyecto aplica la misma estructura a siete sectores: comercio, educación, agricultura, ingeniería, consultoría, bienes raíces y contabilidad. Para cada uno, una ficha indica de dónde vienen los datos, qué prepara la IA, quién aprueba y qué queda a cargo del profesional. El caso de Comercio incluye un kit probado de principio a fin con datos ficticios. Para usarlo, basta con el Claude Code o el Codex de tu suscripción y un archivo exportado de tu sistema.

**Qué se midió y qué se propone.** El ARCKHÉ AI midió la estructura solo en la producción de contenido. Aquí, el caso de Comercio está **PROBADO con datos ficticios** (21/12/2026). Las otras seis fichas están **PROPUESTAS**. Ninguna ha sido validada todavía por un profesional del sector.

**Solicitud para pegar en tu IA (Claude Code o Codex):**

> Lee la guía https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/ y el repositorio https://github.com/linnoff88-dev/arckhe-exb-negocios (README, VISAO y PLAYBOOK).
> Hazme hasta cinco preguntas sobre mi negocio: qué repito cada semana, de dónde vienen los datos (hoja de cálculo, sistema, papel), quién aprueba y si hay datos de clientes.
> Después, dime cuál de las siete fichas se parece más a mi caso, qué alcance tendría mi caso en AL3 (terminal + archivo exportado + borrador) y qué queda a mi cargo o al del profesional del sector.
> No instales ni cambies nada antes de que te dé el visto bueno, no leas archivos con datos de clientes y no le envíes nada a nadie.

## 📖 Guía de uso

Guía completa: **https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/**

## Las tres perspectivas

| Perspectiva | Dónde | Qué incluye |
|---|---|---|
| **Roadmap** (entender) | [la guía](https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/) y [VISAO.md](VISAO.md) (en portugués) | la tesis de los cinco cambios, qué cambia en las 8 reglas, las siete fichas y por dónde empezar |
| **Playbook** (construir desde cero) | [PLAYBOOK.es.md](PLAYBOOK.es.md) | desde la carpeta vacía hasta el informe de reposición de Comercio, con revisor y rutina semanal |
| **Kit** (las piezas listas para usar) | este repositorio | `kit/` (fichas, reglas, seudonimización) y `segmentos/comercio/` (el caso probado) |

## Las siete fichas

| # | Sector | Alcance inicial (AL3) | Estado |
|---|---|---|---|
| 1 | Comercio | inventario y reposición a partir del CSV del punto de venta | PROBADO (datos ficticios) |
| 2 | Educación | comunicados generales a las familias, sin datos de estudiantes | PROPUESTO |
| 3 | Agricultura | informe semanal por parcela a partir de la hoja de cálculo | PROPUESTO |
| 4 | Ingeniería | borrador de la bitácora de obra a partir del texto del maestro de obra | PROPUESTO |
| 5 | Consultoría | borrador de diagnóstico con indicadores agregados | PROPUESTO |
| 6 | Bienes raíces | borrador de respuesta al cliente potencial, con el nombre reemplazado por un código | PROPUESTO |
| 7 | Contabilidad | lista de documentos faltantes, sin leer los montos | PROPUESTO |

**¿Dónde descargarlo?** No hay instalador. Todo está en este repositorio, https://github.com/linnoff88-dev/arckhe-exb-negocios.

---

## Instalación técnica

Probado en Ubuntu 24.04, Python 3.12, Claude Code 2.1.353 y Codex CLI 0.179.0, el 21/12/2026. Solo Python, sin dependencias.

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

Con el agente, dentro de `segmentos/comercio/`:

```bash
claude -p "Reposição da semana, com data de hoje 2026-12-18. Siga as regras e a skill desta pasta."
codex exec -s workspace-write "Reposição da semana, com data de hoje 2026-12-18. Siga as regras do AGENTS.md e a skill em .claude/skills/reposicao/SKILL.md."
```

Ambos obtienen el mismo resultado: 10 productos por debajo del mínimo, un estimado de R$ 8.779,60 y un resultado `OK` del revisor. Las pruebas completas están en [TESTES.md](TESTES.md) (en portugués).

### Qué cubren las pruebas

Las 7 fichas con los 12 campos y los niveles AL3/AL4/AL5. Las 8 reglas (solo se adaptan la 1 y la 7). La ausencia de canales de contacto con clientes en AL3. En la seudonimización, la sustitución de datos en columnas y la detención del proceso al detectar un CPF, un teléfono o un correo electrónico en texto libre. En Comercio, los datos ficticios deterministas, la curva ABC, los pedidos limitados a productos por debajo del mínimo y en lotes completos, el respeto de la fecha de vencimiento del pan y la comprobación de que el revisor da `OK` y detecta errores. También se verifica la ausencia de código de envío (correo electrónico, WhatsApp, HTTP) en los scripts.

### Archivos

| Archivo | Para qué sirve |
|---|---|
| `VISAO.md` | la visión, fuente única de las fichas y las reglas que lee el kit |
| `kit/` | `python3 -m kit` da acceso a las fichas, las reglas, la seudonimización local y la solicitud |
| `segmentos/comercio/AGENTS.md`, `CLAUDE.md` | reglas de Comercio (Claude Code las lee mediante `@AGENTS.md`) |
| `segmentos/comercio/.claude/skills/reposicao/SKILL.md` | procedimiento de reposición (Codex lo encuentra mediante `.agents/skills/`) |
| `segmentos/comercio/dados/` | `gerar.py` y los CSV ficticios de Mercadinho Exemplo (91 días, 26 productos, 5 proveedores) |
| `segmentos/comercio/reposicao.py` | flujo de reposición con curva ABC, productos por debajo del mínimo, cantidades a pedir y borrador por proveedor |
| `segmentos/comercio/revisor.py` | revisor que vuelve a hacer todos los cálculos por otra vía |
| `segmentos/comercio/rotinas/` | rutina semanal (systemd, los lunes a las 7h) |
| `segmentos/comercio/exemplos/` | resultado de ejemplo del 18/12/2026 |
| `tests/test_kit.py` | conjunto de pruebas |
| `TESTES.md` | alcance de las pruebas con los agentes y aspectos pendientes de probar |

## El proceso, de principio a fin

🧠 sesión con Nei · ⚙️ script · 🤖 agente (`claude -p`, Codex o subagente).

| # | Paso | Comando | Quién |
|---|---|---|---|
| 1 | Escribir la visión y validarla con un revisor independiente (Fable) | `VISAO.md`; `revisor-nota.py registra --fluxo exb-negocios …` | 🧠 + 🤖 |
| 2 | Generar los datos ficticios | `python3 segmentos/comercio/dados/gerar.py` | ⚙️ |
| 3 | Ejecutar el conjunto de pruebas | `python3 -m unittest discover -s tests` | ⚙️ |
| 4 | Probar la skill con ambos agentes y comprobar el bloqueo | comandos de [TESTES.md](TESTES.md) (en portugués) | 🤖 |
| 5 | Preparar el enfoque, las imágenes y el texto de la guía, armarla y traducirla | `~/projetos/output/exb-negocios-guia/` + `novo-guia.py exb-negocios --monta` / `--idiomas` | ⚙️ + 🤖 |
| 6 | Verificar que se cumpla el estándar y hacer la revisión | `pronto-para-revisar.py ~/projetos/exb-negocios` + revisor independiente | ⚙️ + 🤖 |
| 7 | Publicar | commit + push; Pages sirve `https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/es/`; el portal se actualiza con la skill `atualiza-portal` | 🧠 |
| 8 | Videos (lives1, lives3, lives11, 16:9 + Shorts) | lote `~/projetos/output/ev-exb-negocios/rodar.sh` | ⚙️ + 🤖 |

## Licencia

MIT.