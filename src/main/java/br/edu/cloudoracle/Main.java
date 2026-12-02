package br.edu.cloudoracle;

import br.edu.cloudoracle.aplicacao.GerenciadorInstancias;
import br.edu.cloudoracle.dominio.Acao;
import br.edu.cloudoracle.dominio.EventoTransicao;
import br.edu.cloudoracle.dominio.OperacaoInvalidaException;
import br.edu.cloudoracle.dominio.ResumoInstancia;
import br.edu.cloudoracle.infraestrutura.ProvedorOracleSimulado;
import br.edu.cloudoracle.observador.AuditoriaObserver;
import br.edu.cloudoracle.observador.BarramentoEventos;
import br.edu.cloudoracle.observador.NotificacaoObserver;
import br.edu.cloudoracle.observador.PainelObserver;
import java.time.Clock;
import java.util.List;
import java.util.Scanner;

public final class Main {
    private final BarramentoEventos eventos = new BarramentoEventos();
    private final AuditoriaObserver auditoria = new AuditoriaObserver();
    private final ProvedorOracleSimulado provedor = new ProvedorOracleSimulado(System.out);
    private final GerenciadorInstancias gerenciador =
            new GerenciadorInstancias(provedor, eventos, Clock.systemUTC());

    private Main() {
        eventos.inscrever(new PainelObserver(System.out));
        eventos.inscrever(new NotificacaoObserver(System.out));
        eventos.inscrever(auditoria);
    }

    public static void main(String[] args) {
        Main programa = new Main();
        System.out.println("CLOUD-ORACLE | Grupo 06 | Simulacao academica local");
        if (args.length == 1 && args[0].equals("--demo")) {
            programa.demonstrar();
        } else if (args.length == 0) {
            programa.menu();
        } else {
            System.err.println("Uso: java -jar build/cloud-oracle.jar [--demo]");
            System.exit(2);
        }
    }

    private void demonstrar() {
        ResumoInstancia vm = gerenciador.cadastrar("servidor-academico-06");
        System.out.println("\n1. Cadastro local: " + vm.nome() + " / " + vm.estado());
        System.out.println("\n2. Bloquear inicio antes de concluir o provisionamento:");
        tentar(vm.id(), Acao.INICIAR);
        System.out.println("\n3. Concluir provisionamento e notificar tres observadores:");
        tentar(vm.id(), Acao.CONCLUIR_PROVISIONAMENTO);
        System.out.println("\n4. Parar a maquina:");
        tentar(vm.id(), Acao.PARAR);
        System.out.println("\n5. Simular falha ao iniciar; estado deve continuar PARADA:");
        provedor.simularFalhaNaProximaOperacao();
        tentar(vm.id(), Acao.INICIAR);
        System.out.println("Estado preservado: " + gerenciador.consultar(vm.id()).estado());
        System.out.println("\n6. Tentar novamente e encerrar:");
        tentar(vm.id(), Acao.INICIAR);
        tentar(vm.id(), Acao.ENCERRAR);
        System.out.println("\n7. Bloquear inicio de maquina encerrada:");
        tentar(vm.id(), Acao.INICIAR);
        System.out.println("\n8. Historico: quatro transicoes confirmadas:");
        exibirHistorico();
        System.out.println("Falhas de observadores: " + eventos.falhas().size());
    }

    private void menu() {
        try (Scanner entrada = new Scanner(System.in)) {
            while (true) {
                System.out.println("\n1 Cadastrar | 2 Listar | 3 Concluir provisionamento | 4 Iniciar");
                System.out.println("5 Parar | 6 Encerrar | 7 Historico | 8 Simular falha | 9 Falhas de observers | 0 Sair");
                System.out.print("Opcao: ");
                if (!entrada.hasNextLine()) {
                    return;
                }
                String opcao = entrada.nextLine().strip();
                try {
                    switch (opcao) {
                        case "0" -> { return; }
                        case "1" -> {
                            System.out.print("Nome da maquina: ");
                            if (!entrada.hasNextLine()) { return; }
                            System.out.println("Cadastrada: " + gerenciador.cadastrar(entrada.nextLine()));
                        }
                        case "2" -> exibirInstancias();
                        case "3", "4", "5", "6" -> {
                            exibirInstancias();
                            System.out.print("ID completo da maquina (vm-demo-...): ");
                            if (!entrada.hasNextLine()) { return; }
                            tentar(entrada.nextLine().strip(), acaoDoMenu(opcao));
                        }
                        case "7" -> exibirHistorico();
                        case "8" -> {
                            provedor.simularFalhaNaProximaOperacao();
                            System.out.println("A proxima operacao VALIDA falhara antes da transicao.");
                        }
                        case "9" -> {
                            if (eventos.falhas().isEmpty()) {
                                System.out.println("Nenhuma falha de observador registrada.");
                            }
                            eventos.falhas().forEach(System.out::println);
                        }
                        default -> System.out.println("Opcao invalida.");
                    }
                } catch (IllegalArgumentException erro) {
                    System.out.println("[VALIDACAO] " + erro.getMessage());
                }
            }
        }
    }

    private static Acao acaoDoMenu(String opcao) {
        return switch (opcao) {
            case "3" -> Acao.CONCLUIR_PROVISIONAMENTO;
            case "4" -> Acao.INICIAR;
            case "5" -> Acao.PARAR;
            case "6" -> Acao.ENCERRAR;
            default -> throw new IllegalArgumentException("Opcao sem acao.");
        };
    }

    private void tentar(String id, Acao acao) {
        try {
            System.out.println("[SUCESSO] " + gerenciador.executar(id, acao).estado());
        } catch (OperacaoInvalidaException erro) {
            System.out.println("[BLOQUEADO] " + erro.getMessage());
        } catch (IllegalStateException erro) {
            System.out.println("[FALHA] " + erro.getMessage());
        }
    }

    private void exibirInstancias() {
        List<ResumoInstancia> instancias = gerenciador.listar();
        if (instancias.isEmpty()) {
            System.out.println("Nenhuma maquina cadastrada nesta sessao.");
        }
        instancias.forEach(vm -> System.out.println(vm.id() + " | " + vm.nome() + " | " + vm.estado()));
    }

    private void exibirHistorico() {
        if (auditoria.historico().isEmpty()) {
            System.out.println("Nenhuma transicao confirmada nesta sessao.");
        }
        for (EventoTransicao evento : auditoria.historico()) {
            System.out.println(evento.ocorridoEm() + " | evento=" + evento.eventoId()
                    + " | instancia=" + evento.instanciaId() + " | " + evento.acao()
                    + " | " + evento.estadoAnterior() + " -> " + evento.novoEstado());
        }
    }
}
