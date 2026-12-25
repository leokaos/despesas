import pandas as pd


def _parsear_dividendos(dados: dict) -> dict[str, float]:
    proventos = dados.get("proventos", {}).get("assetEarningsModels", [])
    dividendos: dict[str, float] = {}

    for provento in proventos:
        if not isinstance(provento, dict) or not provento.get("ed") or provento.get("v") is None:
            continue
        data = pd.to_datetime(provento["ed"], format="%d/%m/%Y", errors="coerce")
        valor = pd.to_numeric(provento["v"], errors="coerce")
        if pd.isna(data) or pd.isna(valor):
            continue

        mes = data.strftime("%Y-%m")
        dividendos[mes] = dividendos.get(mes, 0.0) + float(valor)

    return {mes: round(valor, 6) for mes, valor in dividendos.items()}


def _parsear_cotacoes(dados: dict) -> dict[str, float]:
    precos = dados.get("precos", [])
    cotacoes: dict[str, tuple[pd.Timestamp, float]] = {}

    for moeda in precos:
        if not isinstance(moeda, dict) or moeda.get("currencyType") != 1:
            continue
        for preco in moeda.get("prices", []):
            if not isinstance(preco, dict) or not preco.get("date") or preco.get("price") is None:
                continue
            data = pd.to_datetime(preco["date"], format="%d/%m/%y %H:%M", errors="coerce")
            valor = pd.to_numeric(preco["price"], errors="coerce")
            if pd.isna(data) or pd.isna(valor):
                continue

            mes = data.strftime("%Y-%m")
            if mes not in cotacoes or data > cotacoes[mes][0]:
                cotacoes[mes] = (data, float(valor))

    return {mes: round(valor, 2) for mes, (_, valor) in cotacoes.items()}


def criar_json_final(
    dados: dict,
    mes_inicio: str | None = None,
    mes_fim: str | None = None,
) -> dict:
    dividendos = _parsear_dividendos(dados)
    cotacoes = _parsear_cotacoes(dados)

    fim = pd.Period(mes_fim or pd.Timestamp.now().strftime("%Y-%m"), freq="M")
    inicio = pd.Period(mes_inicio, freq="M") if mes_inicio else (
        pd.Period(min(dividendos), freq="M") if dividendos else fim - 11
    )
    if inicio > fim:
        raise ValueError("mes_inicio não pode ser posterior a mes_fim.")

    meses = []
    for periodo in pd.period_range(start=inicio, end=fim, freq="M"):
        mes = str(periodo)
        meses.append({
            "mes": mes,
            "valor_acao": cotacoes.get(mes, 0.0),
            "dividendos": dividendos.get(mes, 0.0),
        })

    return {
        "ticker": dados["ticker"].upper(),
        "meses": meses,
    }
