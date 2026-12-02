package br.edu.cloudoracle.dominio;

public final class ProvisionandoState implements EstadoInstancia {
    @Override
    public String nome() {
        return "PROVISIONANDO";
    }

    @Override
    public EstadoInstancia proximo(Acao acao) {
        return switch (acao) {
            case CONCLUIR_PROVISIONAMENTO -> new AtivaState();
            default -> throw new OperacaoInvalidaException(nome(), acao);
        };
    }
}
