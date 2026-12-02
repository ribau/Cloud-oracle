package br.edu.cloudoracle.dominio;

/** Retorno normal significa operacao concluida; falha deve lancar excecao. */
@FunctionalInterface
public interface ProvedorNuvem {
    void executar(String instanciaId, Acao acao);
}
