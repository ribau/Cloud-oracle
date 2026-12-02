package br.edu.cloudoracle.observador;

import br.edu.cloudoracle.dominio.EventoTransicao;

@FunctionalInterface
public interface InstanciaObserver {
    void aoMudarEstado(EventoTransicao evento);
}
