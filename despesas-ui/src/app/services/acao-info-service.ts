import { HttpClient, HttpParams } from '@angular/common/http';
import { Inject, Injectable } from '@angular/core';
import { APP_CONFIG, AppConfig } from '../app-config';
import { InfoAcao } from '../models/acao-info.model';
import { map, Observable } from 'rxjs';

export interface AcaoInfoFiltro {
  ticker: string;
  mesInicio: string;
  mesFim: string;
}

@Injectable({
  providedIn: 'root',
})
export class AcaoinfoService {

  private readonly path: string = 'acao-info';

  private readonly cores = [
    '#3366CC', '#DC3912', '#FF9900', '#109618', '#990099',
    '#1F77B4', '#FF7F0E', '#2CA02C', '#D62728', '#9467BD',
    '#8C564B', '#E377C2', '#7F7F7F', '#BCBD22', '#17BECF',
    '#4E79A7', '#F28E2B', '#E15759', '#76B7B2', '#59A14F',
    '#EDC948', '#B07AA1', '#FF9DA7', '#9C755F', '#BAB0AC',
    '#003F5C', '#58508D', '#BC5090', '#FF6361',
  ];
  private proximaCor = 0;

  constructor(@Inject(APP_CONFIG) private config: AppConfig, private http: HttpClient) { }

  fetch(filtro: AcaoInfoFiltro): Observable<InfoAcao> {

    const params = new HttpParams()
      .set('ticker', filtro.ticker)
      .set('mes_inicio', filtro.mesInicio)
      .set('mes_fim', filtro.mesFim);

    return this.http.get<InfoAcao>(`${this.config.apiUrl}/${this.path}`, { params }).pipe(
      map((acao) => {
        const cor = `${this.cores[this.proximaCor]}20`;
        this.proximaCor = (this.proximaCor + 1) % this.cores.length;
        return { ...acao, cor };
      })
    );
  }

}
