package org.leo.despesas.infra.acao;

import java.math.BigDecimal;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@NoArgsConstructor
@JsonIgnoreProperties(ignoreUnknown = true)
public class InfoAcaoMesVO {

	private String mes;

	@JsonProperty("valor_acao")
	private BigDecimal valorAcao;

	private BigDecimal dividendos;

}
