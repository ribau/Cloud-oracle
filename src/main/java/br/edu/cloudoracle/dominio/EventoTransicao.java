package br.edu.cloudoracle.dominio;

import java.time.Instant;
import java.util.UUID;

public record EventoTransicao(
        UUID eventoId,
        String instanciaId,
        String nomeInstancia,
        Acao acao,
        String estadoAnterior,
        String novoEstado,
        Instant ocorridoEm) {
}
