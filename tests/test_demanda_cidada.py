import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from demanda_cidada import (
    atualizar_status,
    buscar,
    carregar,
    criar_demanda,
    gerar_relatorio,
    listar,
    salvar,
)
from demanda_cidada.cli import main

INICIO = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)


def nova(demandas, **kw):
    padrao = dict(
        categoria="iluminacao",
        bairro="Centro",
        descricao="Poste apagado na esquina da praça há três noites.",
        urgencia="alta",
        quando=INICIO,
    )
    padrao.update(kw)
    return criar_demanda(demandas, **padrao)


class TestCriacao(unittest.TestCase):
    def test_protocolo_sequencial_e_status_inicial(self):
        demandas = []
        d1 = nova(demandas)
        d2 = nova(demandas, bairro="Jatobá")
        self.assertEqual(d1["protocolo"], "DC-2026-000001")
        self.assertEqual(d2["protocolo"], "DC-2026-000002")
        self.assertEqual(d1["status"], "recebida")
        self.assertEqual(len(d1["historico"]), 1)

    def test_aceita_acentos_e_aliases(self):
        d = nova([], categoria="iluminação", urgencia="média")
        self.assertEqual(d["categoria"], "iluminacao")
        self.assertEqual(d["urgencia"], "media")

    def test_rejeita_categoria_invalida_e_descricao_curta(self):
        with self.assertRaises(ValueError):
            nova([], categoria="planeta")
        with self.assertRaises(ValueError):
            nova([], descricao="oi")

    def test_nome_opcional_e_sem_cpf(self):
        d = nova([])
        self.assertIsNone(d["nome"])
        self.assertNotIn("cpf", d)


class TestFiltrosEStatus(unittest.TestCase):
    def setUp(self):
        self.demandas = []
        nova(self.demandas)
        nova(self.demandas, bairro="Jatobá", categoria="buraco", urgencia="baixa",
             descricao="Buraco grande em frente ao ponto de ônibus.")
        nova(self.demandas, bairro="Jatobá", categoria="lixo", urgencia="critica",
             descricao="Lixo acumulado atraindo animais na rua principal.")

    def test_filtra_por_bairro_tema_status_e_urgencia(self):
        self.assertEqual(len(listar(self.demandas, bairro="jatoba")), 2)
        self.assertEqual(len(listar(self.demandas, categoria="buraco")), 1)
        self.assertEqual(len(listar(self.demandas, status="recebida")), 3)
        self.assertEqual(len(listar(self.demandas, urgencia="critica")), 1)
        self.assertEqual(len(listar(self.demandas, bairro="Jatobá", urgencia="baixa")), 1)

    def test_listar_ordena_por_urgencia(self):
        ordenadas = listar(self.demandas)
        self.assertEqual(ordenadas[0]["urgencia"], "critica")

    def test_atualiza_status_com_historico_e_resolucao(self):
        protocolo = self.demandas[0]["protocolo"]
        atualizar_status(self.demandas, protocolo, "em análise",
                         observacao="Equipe acionada.", quando=INICIO + timedelta(hours=2))
        d = atualizar_status(self.demandas, protocolo, "resolvida",
                             quando=INICIO + timedelta(hours=26))
        self.assertEqual(d["status"], "resolvida")
        self.assertIsNotNone(d["resolvido_em"])
        self.assertEqual([h["status"] for h in d["historico"]],
                         ["recebida", "em_analise", "resolvida"])

    def test_protocolo_inexistente(self):
        with self.assertRaises(KeyError):
            buscar(self.demandas, "DC-2026-999999")


class TestRelatorioEPersistencia(unittest.TestCase):
    def test_relatorio_por_bairro_tema_e_tempo_medio(self):
        demandas = []
        d1 = nova(demandas)
        nova(demandas, bairro="Jatobá", categoria="agua",
             descricao="Vazamento de água limpa na calçada há dias.")
        atualizar_status(demandas, d1["protocolo"], "resolvida",
                         quando=INICIO + timedelta(hours=48))
        rel = gerar_relatorio(demandas)
        self.assertEqual(rel["total"], 2)
        self.assertEqual(rel["abertas"], 1)
        self.assertEqual(rel["por_bairro"], {"Centro": 1, "Jatobá": 1})
        self.assertEqual(rel["por_tema"]["iluminacao"], 1)
        self.assertEqual(rel["tempo_medio_resolucao_horas"], 48.0)

    def test_salvar_e_carregar_json(self):
        demandas = []
        nova(demandas, nome="Maria Exemplo")
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "demandas.json"
            salvar(caminho, demandas)
            self.assertEqual(carregar(caminho), demandas)
            dados = json.loads(caminho.read_text(encoding="utf-8"))
            self.assertIn("demandas", dados)
            self.assertEqual(carregar(Path(tmp) / "nao-existe.json"), [])


class TestCLI(unittest.TestCase):
    def test_fluxo_completo_na_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = str(Path(tmp) / "demandas.json")
            self.assertEqual(main(["--arquivo", arquivo, "nova", "--categoria", "lixo",
                                   "--bairro", "Centro", "--urgencia", "alta",
                                   "--descricao", "Entulho acumulado na esquina da escola."]), 0)
            self.assertEqual(main(["--arquivo", arquivo, "listar", "--bairro", "Centro"]), 0)
            protocolo = carregar(arquivo)[0]["protocolo"]
            self.assertEqual(main(["--arquivo", arquivo, "status", protocolo,
                                   "encaminhada", "--observacao", "Ofício enviado."]), 0)
            self.assertEqual(main(["--arquivo", arquivo, "relatorio"]), 0)
            self.assertEqual(carregar(arquivo)[0]["status"], "encaminhada")


if __name__ == "__main__":
    unittest.main()
