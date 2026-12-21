"""Interface de linha de comando do Demanda Cidadã."""

from __future__ import annotations

import argparse
import sys

from .core import (
    ROTULOS_CATEGORIA,
    ROTULOS_STATUS,
    ROTULOS_URGENCIA,
    atualizar_status,
    buscar,
    carregar,
    criar_demanda,
    gerar_relatorio,
    listar,
    salvar,
)

ARQUIVO_PADRAO = "demandas.json"


def _linha(d: dict) -> str:
    return (
        f"{d['protocolo']}  [{ROTULOS_URGENCIA[d['urgencia']]:>7}]  "
        f"{ROTULOS_CATEGORIA[d['categoria']]:<16}  {d['bairro']:<20}  "
        f"{ROTULOS_STATUS[d['status']]:<12}  {d['descricao']}"
    )


def _cmd_nova(args: argparse.Namespace) -> int:
    demandas = carregar(args.arquivo)
    demanda = criar_demanda(
        demandas,
        categoria=args.categoria,
        bairro=args.bairro,
        descricao=args.descricao,
        urgencia=args.urgencia,
        nome=args.nome,
    )
    salvar(args.arquivo, demandas)
    print(f"Demanda registrada com sucesso!")
    print(f"Protocolo: {demanda['protocolo']}")
    print(f"Categoria: {ROTULOS_CATEGORIA[demanda['categoria']]} | Bairro: {demanda['bairro']} "
          f"| Urgência: {ROTULOS_URGENCIA[demanda['urgencia']]} | Status: Recebida")
    print("Guarde o número do protocolo para acompanhar o andamento.")
    return 0


def _cmd_listar(args: argparse.Namespace) -> int:
    demandas = listar(
        carregar(args.arquivo),
        bairro=args.bairro,
        categoria=args.categoria,
        status=args.status,
        urgencia=args.urgencia,
    )
    if not demandas:
        print("Nenhuma demanda encontrada com esses filtros.")
        return 0
    print(f"{len(demandas)} demanda(s) encontrada(s):\n")
    for demanda in demandas:
        print(_linha(demanda))
    return 0


def _cmd_mostrar(args: argparse.Namespace) -> int:
    d = buscar(carregar(args.arquivo), args.protocolo)
    print(f"Protocolo : {d['protocolo']}")
    print(f"Categoria : {ROTULOS_CATEGORIA[d['categoria']]}")
    print(f"Bairro    : {d['bairro']}")
    print(f"Descrição : {d['descricao']}")
    print(f"Urgência  : {ROTULOS_URGENCIA[d['urgencia']]}")
    print(f"Status    : {ROTULOS_STATUS[d['status']]}")
    print(f"Nome      : {d['nome'] or '(não informado)'}")
    print(f"Criada em : {d['criado_em']}")
    print("\nHistórico:")
    for item in d.get("historico", []):
        obs = f" — {item['observacao']}" if item.get("observacao") else ""
        print(f"  {item['data']}  {ROTULOS_STATUS[item['status']]}{obs}")
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    demandas = carregar(args.arquivo)
    d = atualizar_status(demandas, args.protocolo, args.novo_status, observacao=args.observacao or "")
    salvar(args.arquivo, demandas)
    print(f"{d['protocolo']}: status atualizado para {ROTULOS_STATUS[d['status']]}.")
    return 0


def _cmd_relatorio(args: argparse.Namespace) -> int:
    rel = gerar_relatorio(carregar(args.arquivo))
    print("RELATÓRIO DE DEMANDAS")
    print("=" * 40)
    print(f"Total: {rel['total']} | Abertas: {rel['abertas']} | Resolvidas: {rel['resolvidas']}")
    tempo = rel["tempo_medio_resolucao_horas"]
    print(f"Tempo médio de resolução: {f'{tempo:.1f} h' if tempo is not None else '— (nenhuma resolvida ainda)'}")
    print("\nPor bairro:")
    for bairro, qtd in rel["por_bairro"].items():
        print(f"  {bairro}: {qtd} (abertas: {rel['abertas_por_bairro'].get(bairro, 0)})")
    print("\nPor tema:")
    for tema, qtd in rel["por_tema"].items():
        print(f"  {ROTULOS_CATEGORIA[tema]}: {qtd}")
    print("\nPor status:")
    for status, qtd in rel["por_status"].items():
        print(f"  {ROTULOS_STATUS[status]}: {qtd}")
    return 0


def montar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="demanda-cidada",
        description="Registre e acompanhe demandas do bairro junto ao gabinete.",
    )
    parser.add_argument("--arquivo", default=ARQUIVO_PADRAO,
                        help=f"arquivo JSON de dados (padrão: {ARQUIVO_PADRAO})")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("nova", help="registrar uma nova demanda")
    p.add_argument("--categoria", required=True,
                   help="iluminacao, buraco, lixo, agua, saude, transporte ou outro")
    p.add_argument("--bairro", required=True)
    p.add_argument("--descricao", required=True)
    p.add_argument("--urgencia", default="media", help="baixa, media, alta ou critica")
    p.add_argument("--nome", default=None, help="opcional — nenhum documento é pedido")
    p.set_defaults(func=_cmd_nova)

    p = sub.add_parser("listar", help="listar demandas com filtros")
    p.add_argument("--bairro")
    p.add_argument("--categoria", "--tema", dest="categoria")
    p.add_argument("--status")
    p.add_argument("--urgencia")
    p.set_defaults(func=_cmd_listar)

    p = sub.add_parser("mostrar", help="ver uma demanda e seu histórico")
    p.add_argument("protocolo")
    p.set_defaults(func=_cmd_mostrar)

    p = sub.add_parser("status", help="atualizar o status de uma demanda")
    p.add_argument("protocolo")
    p.add_argument("novo_status", help="recebida, em_analise, encaminhada ou resolvida")
    p.add_argument("--observacao", default="")
    p.set_defaults(func=_cmd_status)

    p = sub.add_parser("relatorio", help="relatório por bairro e tema")
    p.set_defaults(func=_cmd_relatorio)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = montar_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError) as erro:
        print(f"Erro: {erro.args[0] if erro.args else erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
