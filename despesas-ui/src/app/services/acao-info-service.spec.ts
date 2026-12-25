import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { AcaoinfoService } from './acao-info-service';
import { APP_CONFIG } from '../app-config';

describe('AcaoinfoService', () => {
  let service: AcaoinfoService;
  let httpTestingController: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: APP_CONFIG, useValue: { apiUrl: 'http://localhost:8080/services' } },
      ],
    });
    service = TestBed.inject(AcaoinfoService);
    httpTestingController = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpTestingController.verify();
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should include ticker and month range as query parameters', () => {
    service.fetch({ ticker: 'KNCR11', mesInicio: '2026-01', mesFim: '2026-12' }).subscribe();

    const request = httpTestingController.expectOne(
      'http://localhost:8080/services/acao-info?ticker=KNCR11&mes_inicio=2026-01&mes_fim=2026-12'
    );
    expect(request.request.method).toBe('GET');
    request.flush({ ticker: 'KNCR11', meses: [], cor: 'original' });
  });

  it('should assign colors from the service palette to fetched stocks in sequence', () => {
    const cores: string[] = [];

    service.fetch({ ticker: 'KNCR11', mesInicio: '2026-01', mesFim: '2026-12' })
      .subscribe((acao) => cores.push(acao.cor));
    httpTestingController.expectOne((request) => request.params.get('ticker') === 'KNCR11')
      .flush({ ticker: 'KNCR11', meses: [], cor: 'original' });

    service.fetch({ ticker: 'HGLG11', mesInicio: '2026-01', mesFim: '2026-12' })
      .subscribe((acao) => cores.push(acao.cor));
    httpTestingController.expectOne((request) => request.params.get('ticker') === 'HGLG11')
      .flush({ ticker: 'HGLG11', meses: [], cor: 'original' });

    expect(cores).toEqual(['#3366CC80', '#DC391280']);
  });
});
