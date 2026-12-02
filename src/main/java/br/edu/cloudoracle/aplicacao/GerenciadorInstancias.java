package br.edu.cloudoracle.aplicacao;

import br.edu.cloudoracle.dominio.Acao;
import br.edu.cloudoracle.dominio.Instancia;
import br.edu.cloudoracle.dominio.ProvedorNuvem;
import br.edu.cloudoracle.dominio.PublicadorEventos;
import br.edu.cloudoracle.dominio.ResumoInstancia;
import java.time.Clock;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/** Casos de uso e armazenamento da sessao, sem logica de transicao por status. */
public final class GerenciadorInstancias {
    private final Map<String, Instancia> instancias = new LinkedHashMap<>();
    private final ProvedorNuvem provedor;
    private final PublicadorEventos eventos;
    private final Clock relogio;

    public GerenciadorInstancias(ProvedorNuvem provedor, PublicadorEventos eventos, Clock relogio) {
        this.provedor = Objects.requireNonNull(provedor);
        this.eventos = Objects.requireNonNull(eventos);
        this.relogio = Objects.requireNonNull(relogio);
    }

    public ResumoInstancia cadastrar(String nome) {
        String id = "vm-demo-" + UUID.randomUUID();
        Instancia instancia = new Instancia(id, nome, provedor, eventos, relogio);
        instancias.put(id, instancia);
        return instancia.resumo();
    }

    public ResumoInstancia executar(String id, Acao acao) {
        Instancia instancia = buscar(id);
        instancia.executar(acao);
        return instancia.resumo();
    }

    public ResumoInstancia consultar(String id) {
        return buscar(id).resumo();
    }

    public List<ResumoInstancia> listar() {
        return instancias.values().stream().map(Instancia::resumo).toList();
    }

    private Instancia buscar(String id) {
        Instancia instancia = instancias.get(id);
        if (instancia == null) {
            throw new IllegalArgumentException("Instancia nao encontrada: " + id);
        }
        return instancia;
    }
}
