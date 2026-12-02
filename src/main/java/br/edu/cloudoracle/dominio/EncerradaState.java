package br.edu.cloudoracle.dominio;

public final class EncerradaState implements EstadoInstancia {
    @Override
    public String nome() {
        return "ENCERRADA";
    }

    @Override
    public EstadoInstancia proximo(Acao acao) {
        throw new OperacaoInvalidaException(nome(), acao);
    }
}
