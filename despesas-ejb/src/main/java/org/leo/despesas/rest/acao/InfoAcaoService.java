package org.leo.despesas.rest.acao;

import javax.enterprise.context.RequestScoped;
import javax.inject.Inject;
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.Produces;
import javax.ws.rs.QueryParam;
import javax.ws.rs.core.MediaType;

import org.leo.despesas.infra.acao.InfoAcaoRepositorio;
import org.leo.despesas.infra.acao.InfoAcaoVO;
import org.leo.despesas.infra.exception.DespesasException;

@Path("/acao-info")
@RequestScoped
public class InfoAcaoService {

	@Inject
	private InfoAcaoRepositorio infoAcaoRepositorio;

	@GET
	@Produces(value = MediaType.APPLICATION_JSON)
	public InfoAcaoVO listar(@QueryParam(value = "ticker") String ticker, @QueryParam(value = "mes_inicio") String mesInicio, @QueryParam(value = "mes_fim") String mesFim) throws DespesasException {
		return infoAcaoRepositorio.getInfoAcao(ticker, mesInicio, mesFim);
	}

}
