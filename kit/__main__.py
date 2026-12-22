"""python3 -m kit <fichas|regras|comercio|pseudonimiza|pedido>"""
import argparse
import subprocess
import sys
from pathlib import Path

from . import fichas as F
from . import pseudonimiza as P

RAIZ = Path(__file__).resolve().parent.parent
COMERCIO = RAIZ / "segmentos" / "comercio"

PEDIDO = """Leia o guia https://linnoff88-dev.github.io/arckhe-exb-negocios/guia/ e o repositório https://github.com/linnoff88-dev/arckhe-exb-negocios (README, VISAO e PLAYBOOK).
Me faça até cinco perguntas sobre o meu negócio: o que eu repito toda semana, de onde vêm os dados (planilha, sistema, papel), quem aprova e se há dado de cliente.
Depois diga qual das sete fichas é a mais parecida com o meu caso, qual é o meu recorte no AL3 (terminal + arquivo exportado + rascunho) e o que fica reservado a mim ou ao profissional do setor.
Não instale nem mude nada antes do meu sim, não leia arquivo com dado de cliente e não envie nada a ninguém."""


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m kit", description="exb-negocios: a Estrutura ARCKHÉ AI em 7 negócios")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fichas", help="as 7 fichas (ou uma, com --segmento)")
    f.add_argument("--segmento", help="ex.: comercio, escola, agricultura, engenharia, consultoria, imobiliaria, contabilidade")
    sub.add_parser("regras", help="o que muda nas 8 regras do exb-pub")
    c = sub.add_parser("comercio", help="roda a reposição do Comércio (dados fictícios) e o revisor")
    c.add_argument("--data", default="2026-12-18")
    s = sub.add_parser("pseudonimiza", help="troca colunas de dado pessoal por código, localmente, sem IA")
    s.add_argument("entrada")
    s.add_argument("--colunas", required=True, help="colunas a trocar, separadas por vírgula")
    s.add_argument("--saida", required=True)
    s.add_argument("--chave", required=True, help="arquivo código → valor; fica só com você")
    sub.add_parser("pedido", help="o pedido para colar no Claude Code ou no Codex")
    a = p.parse_args(argv)

    if a.cmd == "fichas":
        fs = F.fichas()
        if a.segmento:
            alvo = [x for x in fs if x["slug"].startswith(a.segmento.lower())]
            if not alvo:
                print(f"segmento desconhecido: {a.segmento}. Opções: {', '.join(x['slug'] for x in fs)}", file=sys.stderr)
                return 2
            print(F.texto_ficha(alvo[0]))
        else:
            print(F.texto_resumo(fs))
    elif a.cmd == "regras":
        for i, r in enumerate(F.regras(), 1):
            print(f"{r['regra']}\n   → {F._limpa(r['nos_negocios'])}\n")
    elif a.cmd == "comercio":
        saida = COMERCIO / "saida" / f"{a.data}-reposicao.csv"
        r1 = subprocess.run([sys.executable, str(COMERCIO / "reposicao.py"), "--data", a.data])
        if r1.returncode:
            return r1.returncode
        return subprocess.run([sys.executable, str(COMERCIO / "revisor.py"), str(saida)]).returncode
    elif a.cmd == "pseudonimiza":
        cols = [x.strip() for x in a.colunas.split(",") if x.strip()]
        n, k = P.arquivo(a.entrada, a.saida, a.chave, cols)
        print(f"{n} linhas gravadas em {a.saida}; {k} códigos na chave {a.chave} (não envie a chave à IA)")
    elif a.cmd == "pedido":
        print(PEDIDO)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
