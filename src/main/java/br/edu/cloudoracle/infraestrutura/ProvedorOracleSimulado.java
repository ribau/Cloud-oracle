package br.edu.cloudoracle.infraestrutura;

import br.edu.cloudoracle.dominio.Acao;
import br.edu.cloudoracle.dominio.ProvedorNuvem;
import java.io.PrintStream;
import java.util.Objects;

/** Simulacao didatica: nenhuma chamada ao SDK ou a uma conta OCI. */
public final class ProvedorOracleSimulado implements ProvedorNuvem {
    private final PrintStream saida;
    private boolean falharNaProximaOperacao;

    public ProvedorOracleSimulado(PrintStream saida) {
        this.saida = Objects.requireNonNull(saida);
    }

    public void simularFalhaNaProximaOperacao() {
        falharNaProximaOperacao = true;
    }

    @Override
    public void executar(String instanciaId, Acao acao) {
        if (falharNaProximaOperacao) {
            falharNaProximaOperacao = false;
            throw new IllegalStateException("Provedor simulado indisponivel. Tente novamente.");
        }
        saida.println("[OCI SIMULADA] " + acao + " concluida para " + instanciaId);
    }
}
