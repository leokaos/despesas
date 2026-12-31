import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnaliseAcoes } from './analise-acoes';
import { ItemCarteira } from '../../models/acao-info.model';

describe('AnaliseAcoes', () => {
  let component: AnaliseAcoes;
  let fixture: ComponentFixture<AnaliseAcoes>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AnaliseAcoes]
    })
    .compileComponents();

    fixture = TestBed.createComponent(AnaliseAcoes);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should update total dividends when the invested amount changes', () => {
    const item: ItemCarteira = {
      acao: {
        ticker: 'TEST',
        cor: '',
        meses: [{ mes: '2026-01', valor_acao: 10, dividendos: 2 }],
      },
      valorInvestir: 50,
    };
    component.carteira.set([item]);

    expect(component.totalProventos()).toBe(10);

    component.atualizarValorInvestir(item, 100);

    expect(component.totalProventos()).toBe(20);
  });
});
