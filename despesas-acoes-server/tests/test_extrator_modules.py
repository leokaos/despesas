import unittest
from unittest.mock import Mock

from src.extrator_acao import extrair_dados as extrair_acao
from src.extrator_fii import extrair_dados as extrair_fii


class ExtrairDadosTests(unittest.TestCase):
    def setUp(self):
        self.session = Mock()
        self.session.get.return_value.json.return_value = {"assetEarningsModels": []}
        self.session.post.return_value.json.return_value = []

    def test_fii_uses_shared_session_for_provents_and_prices(self):
        info = {
            "ticker": "KNCR11",
            "ticker_name": "kinea-rendimentos-imobiliarios",
            "url": "https://statusinvest.com.br/fundos-imobiliarios/kncr11",
        }

        resultado = extrair_fii(self.session, info)

        self.assertIn("proventos", resultado)
        self.assertIn("precos", resultado)
        self.assertIn("/fii/companytickerprovents", self.session.get.call_args.args[0])
        self.assertIn("/fii/tickerprice", self.session.post.call_args.args[0])

    def test_stock_uses_shared_session_for_provents_and_prices(self):
        info = {
            "ticker": "PETR4",
            "ticker_name": "petrobras",
            "url": "https://statusinvest.com.br/acoes/petr4",
        }

        resultado = extrair_acao(self.session, info)

        self.assertIn("proventos", resultado)
        self.assertIn("precos", resultado)
        self.assertIn("/acao/companytickerprovents", self.session.get.call_args.args[0])
        self.assertIn("/acao/tickerprice", self.session.post.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
