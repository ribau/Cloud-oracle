package br.edu.cloudoracle.dominio;

/** Distribui eventos sem propagar falhas individuais dos observadores ao dominio. */
@FunctionalInterface
public interface PublicadorEventos {
    void publicar(EventoTransicao evento);
}
