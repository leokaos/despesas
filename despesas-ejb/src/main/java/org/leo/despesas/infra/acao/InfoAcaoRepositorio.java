package org.leo.despesas.infra.acao;

import javax.ejb.EJB;
import javax.enterprise.context.ApplicationScoped;
import javax.ws.rs.client.Client;
import javax.ws.rs.client.ClientBuilder;
import javax.ws.rs.client.WebTarget;
import javax.ws.rs.core.MediaType;
import javax.ws.rs.core.Response;

import org.leo.despesas.aplicacao.parametro.ParametroFacade;
import org.leo.despesas.infra.exception.DespesasException;

import com.fasterxml.jackson.databind.ObjectMapper;

import lombok.extern.slf4j.Slf4j;

@ApplicationScoped
@Slf4j
public class InfoAcaoRepositorio {

	@EJB
	private ParametroFacade parametroFacade;

	private Client client = ClientBuilder.newClient();

	private ObjectMapper mapper = new ObjectMapper();

	public InfoAcaoVO getInfoAcao(String ticker, String mesInicio, String mesFim) throws DespesasException {

		WebTarget template = client
				.target(parametroFacade.getUrlParaAcao())
				.path("/acao/{ticker}")
				.resolveTemplate("ticker", ticker)
				.queryParam("mes_inicio", mesInicio)
				.queryParam("mes_fim", mesFim);

		Response response = null;

		try {

			response = template.request(MediaType.APPLICATION_JSON).get();

			if (response.getStatus() != 200) {
				throw new DespesasException("Erro ao buscar informações da ação " + ticker + ". Status: " + response.getStatus());
			}

			String entity = response.readEntity(String.class);
			return mapper.readValue(entity, InfoAcaoVO.class);

		} catch (Exception e) {
			log.error("Erro ao buscar informações da ação " + ticker, e);
			throw new DespesasException("Erro ao buscar informações da ação " + ticker, e);
		} finally {

			if (response != null) {
				response.close();
			}
		}
	}

}