package br.edu.cloudoracle.dominio;

public final class OperacaoInvalidaException extends IllegalStateException {
    private static final long serialVersionUID = 1L;

    public OperacaoInvalidaException(String estado, Acao acao) {
        super("Operacao " + acao + " nao permitida no estado " + estado + ".");
    }
}
