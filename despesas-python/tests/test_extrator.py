import unittest
from unittest.mock import Mock, patch

from src.extrator import _extrair_ticker_name, extrair_dados_ticker, identificar_ticker


class IdentificarTickerTests(unittest.TestCase):
    def test_extracts_name_from_h1_text(self):
        html = (
            '<h1 class="lh-4">KNCR11 -  '
            "<small>Kinea Rendimentos Imobili&#xE1;rios</small></h1>"
        )

        self.assertEqual(
            _extrair_ticker_name(html, "KNCR11"),
            "kinea-rendimentos-imobiliarios",
        )

    @patch("src.extrator.requests.Session")
    def test_identifies_fii_and_extracts_ticker_name(self, session_factory):
        session = session_factory.return_value.__enter__.return_value
        session.get.side_effect = [
            Mock(status_code=404),
            Mock(
                status_code=200,
                text=(
                    '<h1 class="lh-4" title="KNCR11 - Kinea Rendimentos Imobiliários">'
                    "KNCR11 - <small>Kinea Rendimentos Imobiliários</small></h1>"
                ),
            ),
        ]

        resultado = identificar_ticker("kncr11")

        self.assertEqual(resultado["tipo"], "fii")
        self.assertEqual(resultado["ticker_name"], "kinea-rendimentos-imobiliarios")
        self.assertTrue(resultado["url"].endswith("/fundos-imobiliarios/kncr11"))

    @patch("src.extrator.requests.Session")
    def test_identifies_stock(self, session_factory):
        session = session_factory.return_value.__enter__.return_value
        stock_page = Mock(
            status_code=200,
            text='<h1 class="lh-4" title="PETR4 - PETROBRAS">PETR4 - <small>PETROBRAS</small></h1>',
        )
        session.get.return_value = stock_page

        resultado = identificar_ticker("PETR4")

        self.assertEqual(resultado["tipo"], "acao")
        self.assertEqual(resultado["ticker_name"], "petrobras")
        self.assertTrue(resultado["url"].endswith("/acoes/petr4"))

    @patch("src.extrator_fii.extrair_dados", return_value={"proventos": {}, "precos": []})
    @patch("src.extrator.requests.Session")
    def test_extracts_data_with_the_identification_session(self, session_factory, extrair_fii):
        session = session_factory.return_value.__enter__.return_value
        session.get.side_effect = [
            Mock(status_code=404),
            Mock(
                status_code=200,
                text=(
                    '<h1 class="lh-4" title="KNCR11 - Kinea Rendimentos Imobiliários">'
                    "KNCR11 - <small>Kinea Rendimentos Imobiliários</small></h1>"
                ),
            ),
        ]

        resultado = extrair_dados_ticker("KNCR11")

        self.assertEqual(resultado["tipo"], "fii")
        self.assertIs(extrair_fii.call_args.args[0], session)


if __name__ == "__main__":
    unittest.main()
