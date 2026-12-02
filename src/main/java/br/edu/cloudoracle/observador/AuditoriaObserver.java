package br.edu.cloudoracle.observador;

import br.edu.cloudoracle.dominio.EventoTransicao;
import java.util.ArrayList;
import java.util.List;

/** Historico da sessao; uma implementacao futura pode persistir em banco. */
public final class AuditoriaObserver implements InstanciaObserver {
    private final List<EventoTransicao> historico = new ArrayList<>();

    @Override
    public void aoMudarEstado(EventoTransicao evento) {
        historico.add(evento);
    }

    public List<EventoTransicao> historico() {
        return List.copyOf(historico);
    }
}
