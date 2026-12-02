package br.edu.cloudoracle.dominio;

public final class ParadaState implements EstadoInstancia {
    @Override
    public String nome() {
        return "PARADA";
    }

    @Override
    public EstadoInstancia proximo(Acao acao) {
        return switch (acao) {
            case INICIAR -> new AtivaState();
            case ENCERRAR -> new EncerradaState();
            default -> throw new OperacaoInvalidaException(nome(), acao);
        };
    }
}
