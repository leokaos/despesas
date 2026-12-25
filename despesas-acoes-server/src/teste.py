import json
import requests

ticker = "KNCR11"
company_name = "kinea-rendimentos-imobiliarios"
page_url = f"https://statusinvest.com.br/fundos-imobiliarios/{ticker.lower()}"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:162.0) Gecko/20100101 Firefox/162.0",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
}

with requests.Session() as session:
    page = session.get(page_url, headers=headers, timeout=20)
    print("PAGE", page.status_code, "cookies received:", len(session.cookies))
    page.raise_for_status()
    referer_headers = {**headers, "Referer": page_url}

    provents = session.get(
        "https://statusinvest.com.br/fii/companytickerprovents",
        params={"companyName": company_name, "ticker": ticker, "chartProventsType": 1},
        headers=referer_headers,
        timeout=20,
    )
    print("PROVENTS", provents.status_code)
    provents.raise_for_status()
    print(json.dumps(provents.json(), ensure_ascii=False, indent=2))

    prices = session.post(
        "https://statusinvest.com.br/fii/tickerprice",
        data={"ticker": ticker, "type": "4", "currences[]": "1"},
        headers={**referer_headers, "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
        timeout=20,
    )
    print("PRICES", prices.status_code)
    prices.raise_for_status()
    print(json.dumps(prices.json(), ensure_ascii=False, indent=2))
