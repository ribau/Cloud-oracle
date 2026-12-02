package br.edu.cloudoracle.observador;

import br.edu.cloudoracle.dominio.EventoTransicao;
import java.io.PrintStream;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;

public final class PainelObserver implements InstanciaObserver {
    private final Map<String, String> estados = new LinkedHashMap<>();
    private final PrintStream saida;

    public PainelObserver(PrintStream saida) {
        this.saida = Objects.requireNonNull(saida);
    }

    @Override
    public void aoMudarEstado(EventoTransicao evento) {
        estados.put(evento.instanciaId(), evento.novoEstado());
        saida.println("[PAINEL] " + evento.nomeInstancia() + ": " + evento.novoEstado());
    }

    public Map<String, String> estados() {
        return Map.copyOf(estados);
    }
}
