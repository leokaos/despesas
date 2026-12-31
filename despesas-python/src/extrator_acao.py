import requests


def extrair_dados(session: requests.Session, ticker_info: dict[str, str]) -> dict:
    ticker = ticker_info["ticker"]
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": ticker_info["url"],
    }

    resposta_proventos = session.get(
        "https://statusinvest.com.br/acao/companytickerprovents",
        params={
            "companyName": ticker_info["ticker_name"],
            "ticker": ticker,
            "chartProventsType": 1,
        },
        headers=headers,
        timeout=15,
    )
    resposta_proventos.raise_for_status()

    resposta_precos = session.post(
        "https://statusinvest.com.br/acao/tickerprice",
        data={"ticker": ticker, "type": "4", "currences[]": "1"},
        headers={
            **headers,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        },
        timeout=15,
    )
    resposta_precos.raise_for_status()

    return {
        "proventos": resposta_proventos.json(),
        "precos": resposta_precos.json(),
    }
