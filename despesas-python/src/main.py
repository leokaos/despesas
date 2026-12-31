from datetime import datetime

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from src.extrator import extrair_dados_ticker
from src.parser import criar_json_final


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/acao/{ticker}")
def obter_acao(
    ticker: str,
    mes_inicio: str | None = Query(default=None),
    mes_fim: str | None = Query(default=None),
):
    fim = mes_fim or datetime.now().strftime("%Y-%m")

    try:
        dados_extraidos = extrair_dados_ticker(ticker)
        return criar_json_final(dados_extraidos, mes_inicio, fim)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
