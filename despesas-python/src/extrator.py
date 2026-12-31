import re
import unicodedata
from html import unescape

import requests


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def criar_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    return session


def _extrair_ticker_name(html: str, ticker: str) -> str:
    cabecalho = re.search(
        r'<h1\b(?=[^>]*\bclass=["\'][^"\']*\blh-4\b[^"\']*["\'])[^>]*>(.*?)</h1>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if cabecalho is None:
        return ""

    texto = unescape(re.sub(r"<[^>]+>", "", cabecalho.group(1))).strip()
    match = re.fullmatch(
        rf"\s*{re.escape(ticker)}\s*-\s*(.+?)\s*",
        texto,
        flags=re.IGNORECASE,
    )
    if match is None:
        return ""

    nome = match.group(1)
    nome = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")


def _identificar_ticker(ticker: str, session: requests.Session) -> dict[str, str]:
    ticker = ticker.strip().upper()
    if not ticker or re.fullmatch(r"[A-Z0-9]+", ticker) is None:
        raise ValueError("Ticker inválido.")

    for tipo, caminho in (("acao", "acoes"), ("fii", "fundos-imobiliarios")):
        url = f"https://statusinvest.com.br/{caminho}/{ticker.lower()}"
        resposta = session.get(url, timeout=15)
        if resposta.status_code == 404:
            continue
        resposta.raise_for_status()
        ticker_name = _extrair_ticker_name(resposta.text, ticker)
        if ticker_name:
            return {
                "ticker": ticker,
                "tipo": tipo,
                "ticker_name": ticker_name,
                "url": url,
            }

    raise LookupError(f"Ticker {ticker} não encontrado no StatusInvest.")


def identificar_ticker(ticker: str) -> dict[str, str]:
    with criar_session() as session:
        return _identificar_ticker(ticker, session)


def extrair_dados_ticker(ticker: str) -> dict:
    with criar_session() as session:
        info_ticker = _identificar_ticker(ticker, session)
        if info_ticker["tipo"] == "fii":
            from src.extrator_fii import extrair_dados
        else:
            from src.extrator_acao import extrair_dados

        return {**info_ticker, **extrair_dados(session, info_ticker)}
