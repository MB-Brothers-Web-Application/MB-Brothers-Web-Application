import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import catalogo
from main import app


class CatalogoTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)
        ajuste = patch.object(catalogo, "PASTA_DADOS", self.pasta)
        ajuste.start()
        self.addCleanup(ajuste.stop)
        self.turmas = self.pasta / "turmas.csv"
        self.turmas.write_text(
            "nome,modalidade,dias,horario,instrutor,nivel,ativa\n"
            "Boxe A,boxe,Segunda,09h,Rita,Iniciante,sim\n"
            "Boxe Arquivado,boxe,Terça,09h,Rita,Iniciante,não\n"
            "Jiu-jitsu A,jiu-jitsu,Quarta,10h,Rita,Adulto,sim\n",
            encoding="utf-8",
        )
        self.planos = self.pasta / "planos.csv"
        self.planos.write_text("nome,descricao,valor\n", encoding="utf-8")

    def test_paginas_publicas_e_redirecionamento(self):
        for caminho in ("/", "/planos", "/turmas", "/static/css/style.css"):
            with self.subTest(caminho=caminho):
                resposta = self.client.get(caminho)
                self.addCleanup(resposta.close)
                self.assertEqual(resposta.status_code, 200)
        self.assertEqual(self.client.get("/servicos").location, "/planos")

    def test_catalogo_vazio_e_preenchido(self):
        pagina = self.client.get("/planos").get_data(as_text=True)
        self.assertIn("Os planos ainda não foram divulgados", pagina)
        for servico in ("FISIOTERAPIA", "NUTRICIONISTA", "AVALIAÇÃO"):
            self.assertIn(servico, pagina)
        self.planos.write_text(
            "nome,descricao,valor\nPlano de teste,Descrição do plano,R$ 123\n",
            encoding="utf-8",
        )
        pagina = self.client.get("/planos").get_data(as_text=True)
        self.assertIn("Plano de teste", pagina)
        self.assertIn("R$ 123", pagina)

    def test_filtro_e_turmas_inativas(self):
        todos = self.client.get("/turmas").get_data(as_text=True)
        self.assertIn("Boxe A", todos)
        self.assertIn("Jiu-jitsu A", todos)
        self.assertNotIn("Boxe Arquivado", todos)
        boxe = self.client.get("/turmas?modalidade=boxe").get_data(as_text=True)
        self.assertIn("Boxe A", boxe)
        self.assertIn("Rita", boxe)
        self.assertNotIn("Jiu-jitsu A", boxe)
        self.assertIn('value="boxe" selected', boxe)

    def test_consulta_vazia_e_filtro_desconhecido(self):
        sem_turmas = self.client.get("/turmas?modalidade=musculacao").get_data(as_text=True)
        self.assertIn("Não há turmas ativas", sem_turmas)
        invalido = self.client.get("/turmas?modalidade=outra").get_data(as_text=True)
        self.assertIn("Escolha uma modalidade disponível", invalido)

    def test_alteracao_do_csv_aparece_na_proxima_consulta(self):
        self.assertIn("Boxe A", self.client.get("/turmas").get_data(as_text=True))
        conteudo = self.turmas.read_text(encoding="utf-8").replace("09h,Rita,Iniciante,sim", "09h,Rita,Iniciante,não")
        self.turmas.write_text(conteudo, encoding="utf-8")
        self.assertNotIn("Boxe A", self.client.get("/turmas").get_data(as_text=True))

    def test_falha_de_leitura(self):
        for caminho, arquivo in (("/turmas", self.turmas), ("/planos", self.planos)):
            with self.subTest(caminho=caminho), self.assertLogs(app.logger, "ERROR"):
                arquivo.unlink()
                resposta = self.client.get(caminho)
                self.assertEqual(resposta.status_code, 200)
                self.assertIn("Não foi possível carregar", resposta.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
