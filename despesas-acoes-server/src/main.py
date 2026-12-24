import io
from datetime import datetime
import pandas as pd
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def buscar_cotacoes_mensais_yahoo(ticker: str, mes_inicio: str, mes_fim: str) -> dict[str, float]:

    dt_ini = pd.to_datetime(mes_inicio + "-01")
    dt_fim = pd.to_datetime(mes_fim + "-01") + pd.offsets.MonthEnd(1) + pd.Timedelta(days=2)

    params = {
        "period1": int(dt_ini.timestamp()),
        "period2": int(dt_fim.timestamp()),
        "interval": "1mo",
        "events": "history",
    }

    subdominio = "query1.finance"
    dominio = "yahoo.com"
    url = f"https://{subdominio}.{dominio}/v8/finance/chart/{ticker.upper()}.SA"

    resposta = requests.get(url, params=params, headers=HEADERS, timeout=15)
    if resposta.status_code == 404:
        raise HTTPException(status_code=404, detail=f"Ticker {ticker.upper()} não encontrado.")
    resposta.raise_for_status()
    dados = resposta.json()

    resultados = dados.get("chart", {}).get("result")
    if not resultados:
        raise HTTPException(status_code=404, detail=f"Sem dados de cotação para {ticker.upper()}.")

    resultado = resultados[0]
    timestamps = resultado.get("timestamp", [])
    fechamentos = resultado.get("indicators", {}).get("quote", [{}])[0].get("close", [])

    cotacoes = {}
    for ts, preco in zip(timestamps, fechamentos):
        if preco is not None:
            mes_str = pd.to_datetime(ts, unit="s", utc=True).strftime("%Y-%m")
            cotacoes[mes_str] = round(float(preco), 2)

    return cotacoes


def buscar_dividendos_mensais_fundamentus(ticker: str) -> dict[str, float]:
    ticker_up = ticker.upper()
    urls = []

    if ticker_up.endswith("11"):
        urls.append(f"https://statusinvest.com.br/fundos-imobiliarios/{ticker_up.lower()}")
        urls.append(f"https://investidor10.com.br/fiis/{ticker_up.lower()}/")

    urls.append("https://www.fundamentus.com.br/proventos.php")

    for url in urls:
        resposta = requests.get(
            url,
            params={"papel": ticker_up, "tipo": 2} if "fundamentus.com.br" in url else None,
            headers=HEADERS,
            timeout=15,
        )
        if resposta.status_code != 200:
            continue

        try:
            tabelas = pd.read_html(io.StringIO(resposta.text), decimal=",", thousands=".", flavor="lxml")
        except ValueError:
            continue

        for tabela in tabelas:
            df = tabela.copy()
            colunas_normalizadas = {
                str(coluna).strip().lower(): coluna
                for coluna in df.columns
            }

            coluna_data = (
                colunas_normalizadas.get("data com")
                or colunas_normalizadas.get("data")
                or colunas_normalizadas.get("data ex")
            )
            coluna_valor = (
                colunas_normalizadas.get("valor")
                or colunas_normalizadas.get("valor (r$)")
                or colunas_normalizadas.get("valor por ação")
            )

            if coluna_data is None or coluna_valor is None:
                continue

            datas = pd.to_datetime(df[coluna_data], format="%d/%m/%Y", errors="coerce")
            valores_texto = df[coluna_valor].astype(str).str.replace("R$", "", regex=False).str.strip()
            usa_milhar_brasileiro = valores_texto.str.contains(",", regex=False).any()
            if usa_milhar_brasileiro:
                valores_texto = valores_texto.str.replace(".", "", regex=False)
            valores_texto = valores_texto.str.replace(",", ".", regex=False)
            valores = pd.to_numeric(valores_texto, errors="coerce").fillna(0.0)

            coluna_qtd = next(
                (
                    coluna
                    for nome, coluna in colunas_normalizadas.items()
                    if "por quantas ações" in nome
                ),
                None,
            )
            if coluna_qtd is not None:
                qtd = pd.to_numeric(df[coluna_qtd], errors="coerce").fillna(1.0)
                valores = valores / qtd

            df_limpo = pd.DataFrame({"Data_dt": datas, "Valor": valores}).dropna(subset=["Data_dt"])
            if df_limpo.empty:
                continue

            df_limpo["mes"] = df_limpo["Data_dt"].dt.strftime("%Y-%m")
            soma_mes = df_limpo.groupby("mes")["Valor"].sum()

            dividendos = {mes: round(float(val), 6) for mes, val in soma_mes.items()}
            if dividendos:
                return dividendos

    return {}


def gerar_dados_ticker(ticker: str, mes_inicio: str, mes_fim: str) -> dict:
    cotacoes = buscar_cotacoes_mensais_yahoo(ticker, mes_inicio, mes_fim)
    dividendos = buscar_dividendos_mensais_fundamentus(ticker)

    periodo_meses = pd.period_range(start=mes_inicio, end=mes_fim, freq="M")

    lista_meses = []
    for periodo in periodo_meses:
        mes_str = str(periodo)
        lista_meses.append({
            "mes": mes_str,
            "valor_acao": cotacoes.get(mes_str, 0.0),
            "dividendos": dividendos.get(mes_str, 0.0),
        })

    return {
        "ticker": ticker.upper(),
        "meses": lista_meses,
    }


@app.get("/acao/{ticker}")
def obter_acao(
    ticker: str,
    mes_inicio: str | None = Query(default=None),
    mes_fim: str | None = Query(default=None),
):
    fim_periodo = pd.Period(datetime.now().strftime("%Y-%m"), freq="M")
    ini_periodo = fim_periodo - 11

    inicio = mes_inicio or str(ini_periodo)
    fim = mes_fim or str(fim_periodo)

    try:
        return gerar_dados_ticker(ticker, inicio, fim)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
