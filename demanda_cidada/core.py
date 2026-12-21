"""Núcleo do Demanda Cidadã.

Somente biblioteca padrão. Dados locais em JSON, sem CPF e com nome
opcional: o mínimo necessário para o gabinete acompanhar a demanda.
"""

from __future__ import annotations

import json
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

CATEGORIAS = ("iluminacao", "buraco", "lixo", "agua", "saude", "transporte", "outro")
STATUS = ("recebida", "em_analise", "encaminhada", "resolvida")
URGENCIAS = ("baixa", "media", "alta", "critica")

ROTULOS_CATEGORIA = {
    "iluminacao": "Iluminação",
    "buraco": "Buraco / via",
    "lixo": "Lixo / limpeza",
    "agua": "Água / esgoto",
    "saude": "Saúde",
    "transporte": "Transporte",
    "outro": "Outro",
}
ROTULOS_STATUS = {
    "recebida": "Recebida",
    "em_analise": "Em análise",
    "encaminhada": "Encaminhada",
    "resolvida": "Resolvida",
}
ROTULOS_URGENCIA = {
    "baixa": "Baixa",
    "media": "Média",
    "alta": "Alta",
    "critica": "Crítica",
}

# Aceita o que a pessoa digita no dia a dia ("iluminação", "em análise"...).
_ALIASES = {
    "iluminacao": "iluminacao",
    "buraco": "buraco",
    "via": "buraco",
    "lixo": "lixo",
    "limpeza": "lixo",
    "agua": "agua",
    "esgoto": "agua",
    "saude": "saude",
    "transporte": "transporte",
    "onibus": "transporte",
    "outro": "outro",
    "recebida": "recebida",
    "em_analise": "em_analise",
    "analise": "em_analise",
    "encaminhada": "encaminhada",
    "resolvida": "resolvida",
    "baixa": "baixa",
    "media": "media",
    "alta": "alta",
    "critica": "critica",
}


def _normalizar(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", str(valor).strip().lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.replace(" ", "_").replace("-", "_")


def _validar(valor: str, permitidos: Iterable[str], campo: str) -> str:
    chave = _ALIASES.get(_normalizar(valor), _normalizar(valor))
    if chave not in permitidos:
        opcoes = ", ".join(permitidos)
        raise ValueError(f"{campo} inválido: {valor!r}. Opções: {opcoes}")
    return chave


def _agora(quando: datetime | None = None) -> datetime:
    return quando or datetime.now(timezone.utc)


def _iso(momento: datetime) -> str:
    return momento.astimezone(timezone.utc).isoformat(timespec="seconds")


def carregar(caminho: str | Path) -> list[dict[str, Any]]:
    """Lê as demandas do arquivo JSON (lista vazia se ainda não existe)."""
    arquivo = Path(caminho)
    if not arquivo.exists():
        return []
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    if isinstance(dados, dict):
        return list(dados.get("demandas", []))
    if isinstance(dados, list):
        return dados
    raise ValueError(f"Formato inesperado em {arquivo}")


def salvar(caminho: str | Path, demandas: list[dict[str, Any]]) -> None:
    arquivo = Path(caminho)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    conteudo = json.dumps({"demandas": demandas}, ensure_ascii=False, indent=2)
    arquivo.write_text(conteudo + "\n", encoding="utf-8")


def _proximo_protocolo(demandas: list[dict[str, Any]], ano: int) -> str:
    prefixo = f"DC-{ano}-"
    numeros = [
        int(d["protocolo"].rsplit("-", 1)[-1])
        for d in demandas
        if str(d.get("protocolo", "")).startswith(prefixo)
        and str(d["protocolo"]).rsplit("-", 1)[-1].isdigit()
    ]
    return f"{prefixo}{(max(numeros, default=0) + 1):06d}"


def criar_demanda(
    demandas: list[dict[str, Any]],
    *,
    categoria: str,
    bairro: str,
    descricao: str,
    urgencia: str = "media",
    nome: str | None = None,
    quando: datetime | None = None,
) -> dict[str, Any]:
    """Cria uma demanda, gera o protocolo e a acrescenta à lista."""
    bairro = bairro.strip()
    descricao = descricao.strip()
    if not bairro:
        raise ValueError("bairro é obrigatório")
    if len(descricao) < 10:
        raise ValueError("descrição muito curta: conte o problema em pelo menos 10 caracteres")

    momento = _agora(quando)
    demanda = {
        "protocolo": _proximo_protocolo(demandas, momento.year),
        "categoria": _validar(categoria, CATEGORIAS, "categoria"),
        "bairro": bairro,
        "descricao": descricao,
        "urgencia": _validar(urgencia, URGENCIAS, "urgência"),
        "status": "recebida",
        # Nome é opcional e nenhum documento (CPF etc.) é coletado.
        "nome": (nome or "").strip() or None,
        "criado_em": _iso(momento),
        "atualizado_em": _iso(momento),
        "resolvido_em": None,
        "historico": [
            {"status": "recebida", "data": _iso(momento), "observacao": "Demanda registrada."}
        ],
    }
    demandas.append(demanda)
    return demanda


def buscar(demandas: list[dict[str, Any]], protocolo: str) -> dict[str, Any]:
    for demanda in demandas:
        if demanda.get("protocolo") == protocolo.strip().upper():
            return demanda
    raise KeyError(f"protocolo não encontrado: {protocolo}")


def listar(
    demandas: list[dict[str, Any]],
    *,
    bairro: str | None = None,
    categoria: str | None = None,
    status: str | None = None,
    urgencia: str | None = None,
) -> list[dict[str, Any]]:
    """Filtra por bairro, tema (categoria), status e/ou urgência."""
    resultado = list(demandas)
    if bairro:
        alvo = _normalizar(bairro)
        resultado = [d for d in resultado if _normalizar(d["bairro"]) == alvo]
    if categoria:
        alvo = _validar(categoria, CATEGORIAS, "categoria")
        resultado = [d for d in resultado if d["categoria"] == alvo]
    if status:
        alvo = _validar(status, STATUS, "status")
        resultado = [d for d in resultado if d["status"] == alvo]
    if urgencia:
        alvo = _validar(urgencia, URGENCIAS, "urgência")
        resultado = [d for d in resultado if d["urgencia"] == alvo]
    ordem = {u: i for i, u in enumerate(reversed(URGENCIAS))}
    return sorted(resultado, key=lambda d: (ordem[d["urgencia"]], d["criado_em"]))


def atualizar_status(
    demandas: list[dict[str, Any]],
    protocolo: str,
    novo_status: str,
    *,
    observacao: str = "",
    quando: datetime | None = None,
) -> dict[str, Any]:
    """Atualiza o status mantendo o histórico completo da demanda."""
    demanda = buscar(demandas, protocolo)
    status = _validar(novo_status, STATUS, "status")
    momento = _agora(quando)
    demanda["status"] = status
    demanda["atualizado_em"] = _iso(momento)
    demanda["resolvido_em"] = _iso(momento) if status == "resolvida" else None
    demanda.setdefault("historico", []).append(
        {"status": status, "data": _iso(momento), "observacao": observacao.strip()}
    )
    return demanda


def _tempo_resolucao_horas(demanda: dict[str, Any]) -> float | None:
    if not demanda.get("resolvido_em"):
        return None
    inicio = datetime.fromisoformat(demanda["criado_em"])
    fim = datetime.fromisoformat(demanda["resolvido_em"])
    return (fim - inicio).total_seconds() / 3600


def gerar_relatorio(demandas: list[dict[str, Any]]) -> dict[str, Any]:
    """Resumo por bairro e por tema, abertas e tempo médio de resolução."""
    abertas = [d for d in demandas if d["status"] != "resolvida"]
    tempos = [t for d in demandas if (t := _tempo_resolucao_horas(d)) is not None]
    return {
        "total": len(demandas),
        "abertas": len(abertas),
        "resolvidas": len(demandas) - len(abertas),
        "por_bairro": dict(Counter(d["bairro"] for d in demandas).most_common()),
        "por_tema": dict(Counter(d["categoria"] for d in demandas).most_common()),
        "por_status": dict(Counter(d["status"] for d in demandas).most_common()),
        "abertas_por_bairro": dict(Counter(d["bairro"] for d in abertas).most_common()),
        "tempo_medio_resolucao_horas": round(sum(tempos) / len(tempos), 1) if tempos else None,
    }
