package br.edu.cloudoracle.dominio;

import java.time.Clock;
import java.util.Objects;
import java.util.UUID;

public final class Instancia {
    private final String id;
    private final String nome;
    private final ProvedorNuvem provedor;
    private final PublicadorEventos eventos;
    private final Clock relogio;
    private EstadoInstancia estado = new ProvisionandoState();

    public Instancia(String id, String nome, ProvedorNuvem provedor,
                    PublicadorEventos eventos, Clock relogio) {
        this.id = textoObrigatorio(id, "Identificador");
        this.nome = textoObrigatorio(nome, "Nome");
        this.provedor = Objects.requireNonNull(provedor);
        this.eventos = Objects.requireNonNull(eventos);
        this.relogio = Objects.requireNonNull(relogio);
    }

    public void executar(Acao acao) {
        Objects.requireNonNull(acao, "Acao obrigatoria");
        EstadoInstancia destino = estado.proximo(acao);
        provedor.executar(id, acao);
        String anterior = estado.nome();
        estado = destino;
        eventos.publicar(new EventoTransicao(UUID.randomUUID(), id, nome, acao,
                anterior, estado.nome(), relogio.instant()));
    }

    public ResumoInstancia resumo() {
        return new ResumoInstancia(id, nome, estado.nome());
    }

    private static String textoObrigatorio(String valor, String campo) {
        if (valor == null || valor.isBlank()) {
            throw new IllegalArgumentException(campo + " obrigatorio.");
        }
        return valor.strip();
    }
}
