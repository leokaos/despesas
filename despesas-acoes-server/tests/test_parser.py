import unittest

from src.parser import criar_json_final


class CriarJsonFinalTests(unittest.TestCase):
    def test_builds_monthly_output_from_extracted_data(self):
        dados = {
            "ticker": "KNCR11",
            "proventos": {
                "assetEarningsModels": [
                    {"ed": "15/01/2024", "v": 0.75},
                    {"ed": "31/01/2024", "v": 0.25},
                    {"ed": "29/02/2024", "v": 1.1},
                ]
            },
            "precos": [
                {
                    "currencyType": 1,
                    "prices": [
                        {"date": "02/01/24 00:00", "price": 100.25},
                        {"date": "31/01/24 00:00", "price": 101.75},
                        {"date": "01/02/24 00:00", "price": 102.0},
                    ],
                }
            ],
        }

        resultado = criar_json_final(dados, "2024-01", "2024-02")

        self.assertEqual(resultado, {
            "ticker": "KNCR11",
            "meses": [
                {"mes": "2024-01", "valor_acao": 101.75, "dividendos": 1.0},
                {"mes": "2024-02", "valor_acao": 102.0, "dividendos": 1.1},
            ],
        })

    def test_defaults_start_to_oldest_dividend_month(self):
        dados = {
            "ticker": "KNCR11",
            "proventos": {"assetEarningsModels": [{"ed": "31/01/2020", "v": 1.25}]},
            "precos": [],
        }

        resultado = criar_json_final(dados, mes_fim="2020-02")

        self.assertEqual(
            [mes["mes"] for mes in resultado["meses"]],
            ["2020-01", "2020-02"],
        )

    def test_rejects_reversed_period(self):
        with self.assertRaises(ValueError):
            criar_json_final(
                {"ticker": "KNCR11", "proventos": {}, "precos": []},
                "2024-03",
                "2024-01",
            )


if __name__ == "__main__":
    unittest.main()
