package br.edu.cloudoracle.observador;

import br.edu.cloudoracle.dominio.EventoTransicao;
import java.io.PrintStream;
import java.util.Objects;

/** Representa uma notificacao local; nao envia e-mail ou mensagem externa. */
public final class NotificacaoObserver implements InstanciaObserver {
    private final PrintStream saida;

    public NotificacaoObserver(PrintStream saida) {
        this.saida = Objects.requireNonNull(saida);
    }

    @Override
    public void aoMudarEstado(EventoTransicao evento) {
        saida.println("[AVISO LOCAL] " + evento.nomeInstancia() + ": "
                + evento.estadoAnterior() + " -> " + evento.novoEstado());
    }
}
