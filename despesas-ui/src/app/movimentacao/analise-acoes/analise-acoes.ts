import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { AcaoInfoFiltro, AcaoinfoService } from '../../services/acao-info-service';
import { InfoAcao, ItemCarteira } from '../../models/acao-info.model';
import { ButtonModule } from 'primeng/button';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { InputNumberModule } from 'primeng/inputnumber';
import { InputTextModule } from 'primeng/inputtext';
import { TableModule } from 'primeng/table';
import { TooltipModule } from 'primeng/tooltip';

@Component({
  selector: 'app-analise-acoes',
  imports: [
    CommonModule,
    FormsModule,
    TableModule,
    InputNumberModule,
    ButtonModule,
    InputTextModule,
    TooltipModule,
  ],
  templateUrl: './analise-acoes.html',
  styleUrl: './analise-acoes.scss',
})
export class AnaliseAcoes {

  tickerAcao = '';

  carteira = signal<ItemCarteira[]>([]);
  acaoDestacada = signal<string | null>(null);

  mesesHistorico = computed(() =>
    Array.from(new Set(this.carteira().flatMap((item) => item.acao.meses.map((mes) => mes.mes)))).sort()
  );

  private infoAcaoService = inject(AcaoinfoService);

  constructor() { }

  adicionarAcao() {

    let filtro: AcaoInfoFiltro = {
      ticker: this.tickerAcao,
      mesInicio: '2026-01',
      mesFim: '2026-12',
    };

    this.infoAcaoService.fetch(filtro).subscribe((acao) => {

      let newItemCarteira: ItemCarteira = {
        acao: acao,
        valorInvestir: 50000,
      };

      this.carteira.update((carteira) => [...carteira, newItemCarteira]);
      this.tickerAcao = '';
    });
  }

  removerItem(item: ItemCarteira): void {
    this.carteira.update((carteira) => carteira.filter((i) => i.acao.ticker !== item.acao.ticker));
    if (this.acaoDestacada() === item.acao.ticker) {
      this.acaoDestacada.set(null);
    }
  }

  atualizarValorInvestir(item: ItemCarteira, valor: number | null): void {
    this.carteira.update((carteira) =>
      carteira.map((i) =>
        i.acao.ticker === item.acao.ticker ? { ...i, valorInvestir: valor ?? 0 } : i
      )
    );
  }

  selecionarAcao(ticker: string): void {
    this.acaoDestacada.update((selecionado) => (selecionado === ticker ? null : ticker));
  }

  valorInicial(acao: InfoAcao): number {
    return acao.meses[0]?.valor_acao ?? 0;
  }

  valorAtual(acao: InfoAcao): number {
    return acao.meses[acao.meses.length - 1]?.valor_acao ?? 0;
  }

  valorAcaoNoMes(item: ItemCarteira, mes: string): number {
    return item.acao.meses.find((historico) => historico.mes === mes)?.valor_acao ?? 0;
  }

  dividendosPorCotaNoMes(item: ItemCarteira, mes: string): number {
    return item.acao.meses.find((historico) => historico.mes === mes)?.dividendos ?? 0;
  }

  qtdCotas(item: ItemCarteira): number {
    const valorInicial = this.valorInicial(item.acao);
    return valorInicial > 0 ? Math.floor(item.valorInvestir / valorInicial) : 0;
  }

  subtotalMensal(mes: string): number {
    return this.carteira().reduce((total, item) => total + this.recebidoNoMes(item, mes), 0);
  }

  recebidoNoMes(item: ItemCarteira, mes: string): number {
    return this.dividendosPorCotaNoMes(item, mes) * this.qtdCotas(item);
  }

  valorInvestido(item: ItemCarteira): number {
    return this.qtdCotas(item) * this.valorInicial(item.acao);
  }

  valorAtualTotal(item: ItemCarteira): number {
    return this.qtdCotas(item) * this.valorAtual(item.acao);
  }

  troco(item: ItemCarteira): number {
    return item.valorInvestir - this.valorInvestido(item);
  }

  proventosRecebidos(item: ItemCarteira): number {
    const dividendosPorCota = item.acao.meses.reduce((total, mes) => total + mes.dividendos, 0);
    return dividendosPorCota * this.qtdCotas(item);
  }

  variacaoTotal(item: ItemCarteira): number {
    return this.qtdCotas(item) * this.variacaoUnitaria(item);
  }

  variacaoUnitaria(item: ItemCarteira): number {
    return this.valorAtual(item.acao) - this.valorInicial(item.acao);
  }

  ganhoLiquido(item: ItemCarteira): number {
    return this.proventosRecebidos(item) + this.variacaoTotal(item);
  }

  rendimentoMedioMensal(item: ItemCarteira): number {
    const quantidadeMeses = item.acao.meses.length;
    return quantidadeMeses > 0 ? this.proventosRecebidos(item) / quantidadeMeses : 0;
  }

  retornoPercent(item: ItemCarteira): number {
    const base = this.valorInvestido(item);
    return base > 0 ? (this.ganhoLiquido(item) / base) * 100 : 0;
  }

  composicao(item: ItemCarteira): string {
    if (this.valorInvestido(item) === 0) return 'Sem aporte';
    if (this.variacaoTotal(item) >= 0) return 'Dividendos + valorização da ação';
    return this.proventosRecebidos(item) >= Math.abs(this.variacaoTotal(item))
      ? 'Dividendos superam a desvalorização'
      : 'Desvalorização supera os dividendos';
  }

  totalInvestir = computed(() => this.carteira().reduce((total, item) => total + item.valorInvestir, 0));
  totalCotas = computed(() => this.carteira().reduce((total, item) => total + this.qtdCotas(item), 0));
  totalCapitalInvestido = computed(() => this.carteira().reduce((total, item) => total + this.valorInvestido(item), 0));
  totalValorAtual = computed(() => this.carteira().reduce((total, item) => total + this.valorAtualTotal(item), 0));
  totalTroco = computed(() => this.carteira().reduce((total, item) => total + this.troco(item), 0));
  totalProventos = computed(() => this.carteira().reduce((total, item) => total + this.proventosRecebidos(item), 0));
  totalVariacao = computed(() => this.carteira().reduce((total, item) => total + this.variacaoTotal(item), 0));
  totalGanho = computed(() => this.carteira().reduce((total, item) => total + this.ganhoLiquido(item), 0));
  totalRetorno = computed(() => this.totalCapitalInvestido() > 0 ? (this.totalGanho() / this.totalCapitalInvestido()) * 100 : 0);

  rendimentoMedioMensalTotal = computed(() => {
    const quantidadeMeses = this.mesesHistorico().length;
    return quantidadeMeses > 0 ? this.totalProventos() / quantidadeMeses : 0;
  });

}
