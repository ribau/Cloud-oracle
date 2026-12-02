package br.edu.cloudoracle.observador;

import java.util.UUID;

public record FalhaObservador(UUID eventoId, String instanciaId,
                             String observador, String motivo) {
}
