package br.edu.cloudoracle.dominio;

/** Acoes nao aceitas pelo estado devem falhar antes de produzir efeitos externos. */
public interface EstadoInstancia {
    String nome();

    EstadoInstancia proximo(Acao acao);
}
