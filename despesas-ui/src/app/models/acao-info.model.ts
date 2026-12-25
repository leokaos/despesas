export interface HistoricoMensal {
    mes: string;
    valor_acao: number;
    dividendos: number;
}

export interface InfoAcao {
    ticker: string;
    meses: HistoricoMensal[];
    cor: string;
}

export interface ItemCarteira {
    acao: InfoAcao;
    valorInvestir: number;
}