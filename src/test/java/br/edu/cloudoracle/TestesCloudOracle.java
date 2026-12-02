package br.edu.cloudoracle;

import br.edu.cloudoracle.aplicacao.GerenciadorInstancias;
import br.edu.cloudoracle.dominio.Acao;
import br.edu.cloudoracle.dominio.EventoTransicao;
import br.edu.cloudoracle.dominio.Instancia;
import br.edu.cloudoracle.dominio.OperacaoInvalidaException;
import br.edu.cloudoracle.dominio.ProvedorNuvem;
import br.edu.cloudoracle.infraestrutura.ProvedorOracleSimulado;
import br.edu.cloudoracle.observador.AuditoriaObserver;
import br.edu.cloudoracle.observador.BarramentoEventos;
import br.edu.cloudoracle.observador.InstanciaObserver;
import br.edu.cloudoracle.observador.NotificacaoObserver;
import br.edu.cloudoracle.observador.PainelObserver;
import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;

/** Testes de aceitacao sem dependencias externas; AssertionError gera codigo de saida nao zero. */
public final class TestesCloudOracle {
    private static final Clock RELOGIO = Clock.fixed(Instant.parse("2026-12-02T15:00:00Z"), ZoneOffset.UTC);
    private static int aprovados;

    private TestesCloudOracle() { }

    public static void main(String[] args) {
        testar("Cadastro inicia em PROVISIONANDO", TestesCloudOracle::estadoInicial);
        testar("Matriz completa: 16 combinacoes de estado e acao", TestesCloudOracle::matrizDeTransicoes);
        testar("Ciclo de vida publica quatro eventos consistentes", TestesCloudOracle::cicloCompleto);
        testar("Operacao invalida nao chama provedor nem publica", TestesCloudOracle::bloqueioSemEfeitos);
        testar("Falha do provedor preserva estado e permite nova tentativa", TestesCloudOracle::falhaDoProvedor);
        testar("Um observer com falha nao interrompe os demais", TestesCloudOracle::falhaIsolada);
        testar("Falha de observer preserva transicao ja concluida", TestesCloudOracle::falhaAposConfirmacao);
        testar("Inscricao duplicada entrega uma unica vez", TestesCloudOracle::inscricaoDuplicada);
        testar("Observer removido deixa de receber", TestesCloudOracle::remocao);
        testar("Alteracao de inscricoes nao quebra distribuicao em curso", TestesCloudOracle::snapshotInscricoes);
        testar("Painel acompanha a ultima transicao", TestesCloudOracle::painelAtualizado);
        testar("Notificacao identifica maquina e transicao", TestesCloudOracle::conteudoNotificacao);
        testar("Historico e painel nao expõem colecoes mutaveis", TestesCloudOracle::colecoesProtegidas);
        testar("Cadastro valida nomes e identificadores", TestesCloudOracle::validacao);
        testar("Consulta inexistente retorna erro claro", TestesCloudOracle::instanciaInexistente);
        testar("Maquinas mantem estados e historicos independentes", TestesCloudOracle::isolamentoInstancias);
        testar("Acao nula e rejeitada sem efeitos externos", TestesCloudOracle::acaoNula);
        testar("Provedor simulado falha somente na proxima chamada", TestesCloudOracle::falhaUnicaSimulador);
        System.out.println("RESULTADO: " + aprovados + " testes aprovados; 0 falhas.");
    }

    private static void testar(String nome, Runnable teste) {
        teste.run();
        aprovados++;
        System.out.println("[OK] " + nome);
    }

    private static void estadoInicial() {
        List<EventoTransicao> eventos = new ArrayList<>();
        Instancia vm = novaInstancia((id, acao) -> { }, eventos);
        igual("PROVISIONANDO", vm.resumo().estado());
        igual(0, eventos.size());
    }

    private static void matrizDeTransicoes() {
        Map<String, Map<Acao, String>> permitidas = Map.of(
                "PROVISIONANDO", Map.of(Acao.CONCLUIR_PROVISIONAMENTO, "ATIVA"),
                "ATIVA", Map.of(Acao.PARAR, "PARADA", Acao.ENCERRAR, "ENCERRADA"),
                "PARADA", Map.of(Acao.INICIAR, "ATIVA", Acao.ENCERRAR, "ENCERRADA"),
                "ENCERRADA", Map.of());
        for (String origem : permitidas.keySet()) {
            for (Acao acao : Acao.values()) {
                AtomicInteger chamadas = new AtomicInteger();
                List<EventoTransicao> eventos = new ArrayList<>();
                Instancia vm = novaInstancia((id, comando) -> chamadas.incrementAndGet(), eventos);
                levarAoEstado(vm, origem);
                int chamadasAntes = chamadas.get();
                int eventosAntes = eventos.size();
                String destino = permitidas.get(origem).get(acao);
                if (destino == null) {
                    esperar(OperacaoInvalidaException.class, () -> vm.executar(acao));
                    igual(origem, vm.resumo().estado());
                    igual(chamadasAntes, chamadas.get());
                    igual(eventosAntes, eventos.size());
                } else {
                    vm.executar(acao);
                    igual(destino, vm.resumo().estado());
                    igual(chamadasAntes + 1, chamadas.get());
                    igual(eventosAntes + 1, eventos.size());
                    EventoTransicao evento = eventos.get(eventosAntes);
                    igual(origem, evento.estadoAnterior());
                    igual(destino, evento.novoEstado());
                    igual(acao, evento.acao());
                }
            }
        }
    }

    private static void cicloCompleto() {
        List<EventoTransicao> eventos = new ArrayList<>();
        Instancia vm = novaInstancia((id, acao) -> { }, eventos);
        vm.executar(Acao.CONCLUIR_PROVISIONAMENTO);
        vm.executar(Acao.PARAR);
        vm.executar(Acao.INICIAR);
        vm.executar(Acao.ENCERRAR);
        igual("ENCERRADA", vm.resumo().estado());
        igual(List.of("ATIVA", "PARADA", "ATIVA", "ENCERRADA"),
                eventos.stream().map(EventoTransicao::novoEstado).toList());
        igual(4L, eventos.stream().map(EventoTransicao::eventoId).distinct().count());
        for (EventoTransicao evento : eventos) {
            igual("vm-teste", evento.instanciaId());
            igual("Servidor de teste", evento.nomeInstancia());
            igual(RELOGIO.instant(), evento.ocorridoEm());
        }
    }

    private static void bloqueioSemEfeitos() {
        AtomicInteger chamadas = new AtomicInteger();
        List<EventoTransicao> eventos = new ArrayList<>();
        Instancia vm = novaInstancia((id, acao) -> chamadas.incrementAndGet(), eventos);
        esperar(OperacaoInvalidaException.class, () -> vm.executar(Acao.PARAR));
        igual(0, chamadas.get());
        igual(0, eventos.size());
    }

    private static void falhaDoProvedor() {
        boolean[] falhar = {false};
        List<EventoTransicao> eventos = new ArrayList<>();
        Instancia vm = novaInstancia((id, acao) -> {
            if (falhar[0]) { throw new IllegalStateException("Sem conexao"); }
        }, eventos);
        vm.executar(Acao.CONCLUIR_PROVISIONAMENTO);
        falhar[0] = true;
        esperar(IllegalStateException.class, () -> vm.executar(Acao.PARAR));
        igual("ATIVA", vm.resumo().estado());
        igual(1, eventos.size());
        falhar[0] = false;
        vm.executar(Acao.PARAR);
        igual("PARADA", vm.resumo().estado());
        igual(2, eventos.size());
    }

    private static void falhaIsolada() {
        BarramentoEventos bus = new BarramentoEventos();
        AuditoriaObserver auditoria = new AuditoriaObserver();
        bus.inscrever(evento -> { throw new IllegalStateException("Falha intencional do teste"); });
        bus.inscrever(auditoria);
        EventoTransicao evento = eventoExemplo();
        bus.publicar(evento);
        igual(List.of(evento), auditoria.historico());
        igual(1, bus.falhas().size());
        igual(evento.eventoId(), bus.falhas().get(0).eventoId());
        igual(evento.instanciaId(), bus.falhas().get(0).instanciaId());
    }

    private static void falhaAposConfirmacao() {
        BarramentoEventos bus = new BarramentoEventos();
        bus.inscrever(evento -> { throw new IllegalStateException("Falha intencional do teste"); });
        Instancia vm = new Instancia("vm-1", "Servidor", (id, acao) -> { }, bus, RELOGIO);
        vm.executar(Acao.CONCLUIR_PROVISIONAMENTO);
        igual("ATIVA", vm.resumo().estado());
        igual(1, bus.falhas().size());
    }

    private static void inscricaoDuplicada() {
        BarramentoEventos bus = new BarramentoEventos();
        AtomicInteger recebidos = new AtomicInteger();
        InstanciaObserver observer = evento -> recebidos.incrementAndGet();
        bus.inscrever(observer);
        bus.inscrever(observer);
        bus.publicar(eventoExemplo());
        igual(1, recebidos.get());
    }

    private static void remocao() {
        BarramentoEventos bus = new BarramentoEventos();
        AuditoriaObserver auditoria = new AuditoriaObserver();
        bus.inscrever(auditoria);
        bus.remover(auditoria);
        bus.publicar(eventoExemplo());
        igual(0, auditoria.historico().size());
    }

    private static void snapshotInscricoes() {
        BarramentoEventos bus = new BarramentoEventos();
        AuditoriaObserver segundo = new AuditoriaObserver();
        bus.inscrever(evento -> bus.remover(segundo));
        bus.inscrever(segundo);
        bus.publicar(eventoExemplo());
        bus.publicar(eventoExemplo());
        igual(1, segundo.historico().size());
    }

    private static void painelAtualizado() {
        PainelObserver painel = new PainelObserver(saidaSilenciosa());
        BarramentoEventos bus = new BarramentoEventos();
        bus.inscrever(painel);
        Instancia vm = new Instancia("vm-1", "Servidor", (id, acao) -> { }, bus, RELOGIO);
        vm.executar(Acao.CONCLUIR_PROVISIONAMENTO);
        vm.executar(Acao.PARAR);
        igual("PARADA", painel.estados().get("vm-1"));
    }

    private static void conteudoNotificacao() {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        NotificacaoObserver observer = new NotificacaoObserver(new PrintStream(bytes, true, StandardCharsets.UTF_8));
        observer.aoMudarEstado(eventoExemplo());
        String mensagem = bytes.toString(StandardCharsets.UTF_8);
        verificar(mensagem.contains("Servidor"), "Notificacao sem nome");
        verificar(mensagem.contains("ATIVA -> PARADA"), "Notificacao sem transicao");
    }

    private static void colecoesProtegidas() {
        AuditoriaObserver auditoria = new AuditoriaObserver();
        auditoria.aoMudarEstado(eventoExemplo());
        esperar(UnsupportedOperationException.class, () -> auditoria.historico().clear());
        PainelObserver painel = new PainelObserver(saidaSilenciosa());
        painel.aoMudarEstado(eventoExemplo());
        esperar(UnsupportedOperationException.class, () -> painel.estados().clear());
        BarramentoEventos bus = new BarramentoEventos();
        esperar(UnsupportedOperationException.class, () -> bus.falhas().clear());
    }

    private static void validacao() {
        GerenciadorInstancias gerenciador = novoGerenciador();
        esperar(IllegalArgumentException.class, () -> gerenciador.cadastrar("  "));
        esperar(IllegalArgumentException.class, () -> gerenciador.cadastrar(null));
        esperar(IllegalArgumentException.class,
                () -> new Instancia(" ", "Servidor", (id, acao) -> { }, evento -> { }, RELOGIO));
        igual(0, gerenciador.listar().size());
        igual("Servidor", gerenciador.cadastrar(" Servidor ").nome());
    }

    private static void instanciaInexistente() {
        GerenciadorInstancias gerenciador = novoGerenciador();
        esperar(IllegalArgumentException.class, () -> gerenciador.consultar("inexistente"));
        esperar(IllegalArgumentException.class, () -> gerenciador.executar("inexistente", Acao.INICIAR));
    }

    private static void isolamentoInstancias() {
        AuditoriaObserver auditoria = new AuditoriaObserver();
        BarramentoEventos bus = new BarramentoEventos();
        bus.inscrever(auditoria);
        GerenciadorInstancias gerenciador = new GerenciadorInstancias((id, acao) -> { }, bus, RELOGIO);
        String primeira = gerenciador.cadastrar("A").id();
        String segunda = gerenciador.cadastrar("B").id();
        verificar(!primeira.equals(segunda), "IDs duplicados");
        gerenciador.executar(primeira, Acao.CONCLUIR_PROVISIONAMENTO);
        igual("ATIVA", gerenciador.consultar(primeira).estado());
        igual("PROVISIONANDO", gerenciador.consultar(segunda).estado());
        igual(primeira, auditoria.historico().get(0).instanciaId());
        esperar(UnsupportedOperationException.class, () -> gerenciador.listar().clear());
    }

    private static void acaoNula() {
        AtomicInteger chamadas = new AtomicInteger();
        List<EventoTransicao> eventos = new ArrayList<>();
        Instancia vm = novaInstancia((id, acao) -> chamadas.incrementAndGet(), eventos);
        esperar(NullPointerException.class, () -> vm.executar(null));
        igual(0, chamadas.get());
        igual(0, eventos.size());
    }

    private static void falhaUnicaSimulador() {
        ProvedorOracleSimulado provedor = new ProvedorOracleSimulado(saidaSilenciosa());
        provedor.simularFalhaNaProximaOperacao();
        esperar(IllegalStateException.class, () -> provedor.executar("vm-1", Acao.INICIAR));
        provedor.executar("vm-1", Acao.INICIAR);
    }

    private static Instancia novaInstancia(ProvedorNuvem provedor, List<EventoTransicao> eventos) {
        return new Instancia("vm-teste", "Servidor de teste", provedor, eventos::add, RELOGIO);
    }

    private static GerenciadorInstancias novoGerenciador() {
        return new GerenciadorInstancias((id, acao) -> { }, evento -> { }, RELOGIO);
    }

    private static void levarAoEstado(Instancia vm, String estado) {
        if (estado.equals("PROVISIONANDO")) { return; }
        vm.executar(Acao.CONCLUIR_PROVISIONAMENTO);
        if (estado.equals("PARADA")) { vm.executar(Acao.PARAR); }
        if (estado.equals("ENCERRADA")) { vm.executar(Acao.ENCERRAR); }
    }

    private static EventoTransicao eventoExemplo() {
        return new EventoTransicao(UUID.randomUUID(), "vm-1", "Servidor", Acao.PARAR,
                "ATIVA", "PARADA", RELOGIO.instant());
    }

    private static PrintStream saidaSilenciosa() {
        return new PrintStream(new ByteArrayOutputStream(), true, StandardCharsets.UTF_8);
    }

    private static void igual(Object esperado, Object recebido) {
        verificar(java.util.Objects.equals(esperado, recebido),
                "Esperado: " + esperado + "; recebido: " + recebido);
    }

    private static void verificar(boolean condicao, String mensagem) {
        if (!condicao) { throw new AssertionError(mensagem); }
    }

    private static <T extends Throwable> void esperar(Class<T> tipo, Runnable operacao) {
        try {
            operacao.run();
        } catch (Throwable erro) {
            if (tipo.isInstance(erro)) { return; }
            throw new AssertionError("Excecao esperada: " + tipo.getSimpleName(), erro);
        }
        throw new AssertionError("Excecao nao lancada: " + tipo.getSimpleName());
    }
}
