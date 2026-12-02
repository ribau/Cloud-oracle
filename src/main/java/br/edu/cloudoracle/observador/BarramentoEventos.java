package br.edu.cloudoracle.observador;

import br.edu.cloudoracle.dominio.EventoTransicao;
import br.edu.cloudoracle.dominio.PublicadorEventos;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

/** Observer sincrono, em uma unica thread; cada consumidor recebe o mesmo snapshot. */
public final class BarramentoEventos implements PublicadorEventos {
    private static final System.Logger LOG = System.getLogger(BarramentoEventos.class.getName());
    private final Set<InstanciaObserver> observadores = new LinkedHashSet<>();
    private final List<FalhaObservador> falhas = new ArrayList<>();

    public void inscrever(InstanciaObserver observador) {
        observadores.add(Objects.requireNonNull(observador));
    }

    public void remover(InstanciaObserver observador) {
        observadores.remove(observador);
    }

    @Override
    public void publicar(EventoTransicao evento) {
        Objects.requireNonNull(evento);
        for (InstanciaObserver observador : List.copyOf(observadores)) {
            try {
                observador.aoMudarEstado(evento);
            } catch (RuntimeException erro) {
                FalhaObservador falha = new FalhaObservador(evento.eventoId(),
                        evento.instanciaId(), observador.getClass().getSimpleName(),
                        erro.toString());
                falhas.add(falha);
                LOG.log(System.Logger.Level.WARNING,
                        "Observer falhou; evento={0}; instancia={1}; consumidor={2}; motivo={3}",
                        falha.eventoId(), falha.instanciaId(), falha.observador(), falha.motivo());
            }
        }
    }

    public List<FalhaObservador> falhas() {
        return List.copyOf(falhas);
    }
}
