package br.edu.cloudoracle.dominio;

public final class AtivaState implements EstadoInstancia {
    @Override
    public String nome() {
        return "ATIVA";
    }

    @Override
    public EstadoInstancia proximo(Acao acao) {
        return switch (acao) {
            case PARAR -> new ParadaState();
            case ENCERRAR -> new EncerradaState();
            default -> throw new OperacaoInvalidaException(nome(), acao);
        };
    }
}
