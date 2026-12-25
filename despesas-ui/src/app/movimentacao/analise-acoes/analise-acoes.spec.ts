import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnaliseAcoes } from './analise-acoes';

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
});
