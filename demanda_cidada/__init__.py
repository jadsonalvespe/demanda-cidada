"""Demanda Cidadã — ponte entre cidadão e gabinete parlamentar."""

from .core import (
    CATEGORIAS,
    STATUS,
    URGENCIAS,
    atualizar_status,
    buscar,
    carregar,
    criar_demanda,
    gerar_relatorio,
    listar,
    salvar,
)

__version__ = "0.1.0"

__all__ = [
    "CATEGORIAS",
    "STATUS",
    "URGENCIAS",
    "atualizar_status",
    "buscar",
    "carregar",
    "criar_demanda",
    "gerar_relatorio",
    "listar",
    "salvar",
    "__version__",
]
