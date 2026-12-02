# Cloud-Oracle — Grupo 06

**Naiara Pazzola · Vinícius Trigueiro Ribau Fernandes**  
Disciplina: Arquitetura de Sistemas e Cloud  
Tema: Cloud-Oracle — gerenciamento acadêmico de máquinas virtuais

Protótipo acadêmico em Java que demonstra **State e Observer trabalhando juntos** no gerenciamento do ciclo de vida de máquinas virtuais. O operador cadastra máquinas, solicita operações e acompanha as mudanças no painel, nos avisos locais e no histórico de auditoria. O escopo foi proposto a partir do tema e dos conceitos dos dois PDFs da aula.

![Arquitetura do projeto](documentos/diagramas/arquitetura_slides.png)

## Apresentação do trabalho

- [Slides editáveis em PowerPoint — 13 slides com notas de fala](documentos/Apresentacao_Cloud_Oracle_Grupo_06.pptx)
- [Slides em PDF](documentos/Apresentacao_Cloud_Oracle_Grupo_06.pdf)
- [Relatório técnico em PDF — 13 páginas](documentos/Projeto_Cloud_Oracle_Grupo_06.pdf)
- [Relatório editável em Word](documentos/Projeto_Cloud_Oracle_Grupo_06.docx)

Os PDFs fornecidos pelo professor não especificam duração, quantidade de slides ou formato obrigatório de apresentação. O roteiro de **8 a 10 minutos** do relatório é uma sugestão para organizar a fala e a demonstração.

Uma sequência útil é apresentar o problema, explicar State e Observer nos diagramas, mostrar o trecho central do código, executar o cenário automático e finalizar com os testes e as possibilidades de evolução.

### Demonstração para apresentar em sala

Execute `executar.bat -Modo Demo` e acompanhe o cenário:

| Etapa | Ação | Resultado |
|---|---|---|
| 1 | Cadastrar a máquina | Começa em PROVISIONANDO. |
| 2 | Tentar iniciar imediatamente | Operação bloqueada pelo State. |
| 3 | Concluir provisionamento | Passa para ATIVA; três observers recebem a transição. |
| 4 | Parar a máquina | Passa para PARADA. |
| 5 | Simular falha ao iniciar | Permanece PARADA, sem evento de sucesso. |
| 6 | Iniciar novamente e encerrar | Passa por ATIVA e chega a ENCERRADA. |
| 7 | Tentar iniciar após encerrar | Operação bloqueada. |
| 8 | Consultar o histórico | Quatro transições confirmadas, com IDs e instantes. |

## Entregas

- `documentos/Projeto_Cloud_Oracle_Grupo_06.pdf`: relatório com análise dos PDFs, requisitos, arquitetura, diagramas, SOLID, Clean Code, testes e referências.
- `documentos/Projeto_Cloud_Oracle_Grupo_06.docx`: versão editável do relatório.
- `documentos/Apresentacao_Cloud_Oracle_Grupo_06.pptx`: slides editáveis, com notas de apresentação.
- `documentos/Apresentacao_Cloud_Oracle_Grupo_06.pdf`: versão dos slides em PDF.
- `documentos/diagramas/`: diagramas em SVG e PNG.
- `src/`: implementação e testes em Java 17, sem bibliotecas externas.
- `build/cloud-oracle.jar`: aplicação compilada.
- `evidencias/`: saída real da demonstração, testes e verificação do menu.

## Executar no Windows

Pré-requisito para compilar: **JDK 17 ou superior**, com `JAVA_HOME` ou `javac` no `PATH`. Nesta máquina, o script também encontra o JDK portátil preparado na pasta `.tools` ao lado do projeto. O JDK não acompanha o ZIP de entrega.

Para baixar pelo Git:

```powershell
git clone https://github.com/ribau/Cloud-oracle.git
cd Cloud-oracle
.\executar.bat -Modo Demo
```

Também é possível usar **Code → Download ZIP** no GitHub e extrair o arquivo antes de executar.

Depois de clonar ou baixar o repositório, abra o terminal na pasta que contém `executar.bat` e `README.md`:

```powershell
# Menu interativo (também pode dar dois cliques em executar.bat)
.\executar.bat

# Demonstração automática
.\executar.bat -Modo Demo

# Executar os testes
.\executar.bat -Modo Testes

# Apenas compilar e gerar o JAR
.\executar.bat -Modo Compilar
```

O `.bat` executa o PowerShell com a liberação de scripts limitada ao processo. Não altera a política permanente do Windows. Não exige administrador. O script compila os fontes e gera `build/cloud-oracle.jar`, sem precisar de Maven ou bibliotecas Java adicionais. O JDK portátil é um recurso opcional do ambiente local e não acompanha o repositório.

Se o Java 17 ou superior já estiver no `PATH`, o JAR pronto funciona diretamente no Windows, Linux ou macOS:

```text
java -jar build/cloud-oracle.jar
java -jar build/cloud-oracle.jar --demo
```

No menu, cadastre uma máquina, liste os registros e copie seu ID completo para executar as operações. A opção 8 programa uma falha na próxima operação válida. A opção 7 mostra as transições confirmadas; a opção 9 mostra falhas dos observadores.

## Estados e operações

![Diagrama de estados](documentos/diagramas/estados_slides.png)

| Estado atual | Concluir provisionamento | Iniciar | Parar | Encerrar |
|---|---|---|---|---|
| PROVISIONANDO | ATIVA | Bloqueado | Bloqueado | Bloqueado |
| ATIVA | Bloqueado | Bloqueado | PARADA | ENCERRADA |
| PARADA | Bloqueado | ATIVA | Bloqueado | ENCERRADA |
| ENCERRADA | Bloqueado | Bloqueado | Bloqueado | Bloqueado |

O cadastro local começa em `PROVISIONANDO` e não gera evento de transição. As regras da tabela são decisões didáticas do projeto. Elas não pretendem reproduzir todos os estados e permissões da OCI.

## Onde estão os padrões

![Fluxo de publicação e observadores](documentos/diagramas/observer_slides.png)

- **State:** `EstadoInstancia`, `ProvisionandoState`, `AtivaState`, `ParadaState`, `EncerradaState`. A classe `Instancia` delega a decisão ao estado atual. Não há setter público para forçar uma transição.
- **Observer:** `BarramentoEventos` distribui um `EventoTransicao` a `PainelObserver`, `NotificacaoObserver` e `AuditoriaObserver`. A instância depende do contrato `PublicadorEventos`.
- **DIP:** `Instancia` e `GerenciadorInstancias` recebem `ProvedorNuvem`, `PublicadorEventos` e `Clock` por construtor.

A ordem é: validar pelo State → executar o provedor → confirmar o novo estado → publicar evento. Se o provedor falhar, o estado anterior permanece e nenhum evento de sucesso é publicado. Se um observador lançar `RuntimeException`, a falha fica registrada e os demais continuam; a transição já confirmada permanece.

Os observadores recebem um evento imutável com UUID, ID da máquina, nome, ação, estado anterior, novo estado e instante UTC. O barramento impede inscrição duplicada do mesmo objeto e permite remoção. Isso não equivale a deduplicação de eventos em um sistema distribuído.

## Testes e evidências

A implementação passou em **18 testes**, incluindo a matriz completa de **16 combinações de estado e ação**, isolamento de falhas, inscrição e remoção de observadores, validação e proteção das coleções.

```powershell
.\executar.bat -Modo Testes
```

Resultado esperado:

```text
RESULTADO: 18 testes aprovados; 0 falhas.
```

Os avisos de falha de observer durante a suíte são provocados intencionalmente para verificar o isolamento de erros. A compilação utiliza `--release 17`, `-encoding UTF-8`, `-Xlint:all` e `-Werror`.

- [Saída dos testes](evidencias/testes.txt)
- [Saída da demonstração](evidencias/demonstracao.txt)
- [Verificação do menu](evidencias/menu.txt)
- [Comandos e resultados de execução](evidencias/verificacao.json)

## Estrutura do repositório

```text
.
├── README.md
├── executar.bat / executar.ps1
├── build/cloud-oracle.jar
├── src/
│   ├── main/java/br/edu/cloudoracle/
│   │   ├── Main.java
│   │   ├── aplicacao/
│   │   ├── dominio/
│   │   ├── infraestrutura/
│   │   └── observador/
│   └── test/java/br/edu/cloudoracle/TestesCloudOracle.java
├── documentos/                 # Relatório, slides, cadastro e diagramas
├── materiais/                  # Os dois PDFs fornecidos na aula
├── evidencias/                 # Saídas reais das verificações
└── ferramentas/                # Fonte de geração da documentação
```

## Regenerar a documentação

As versões editáveis podem ser alteradas diretamente no Word e no PowerPoint. Para regenerar os documentos a partir da fonte única em Python:

```text
python -m pip install -r ferramentas/requirements.txt
python ferramentas/gerar_documentos.py
```

As dependências Python servem apenas à geração dos documentos; não são necessárias para executar o programa Java. A geração substitui os arquivos pelos conteúdos definidos em `gerar_documentos.py`; edite esse arquivo para preservar mudanças em futuras gerações.

## Limites da entrega

- Simulação local: sem conta Oracle, SDK OCI, rede, provisionamento real, custos ou envio de mensagens externas.
- Cadastro, painel, auditoria e falhas ficam na memória da sessão; são perdidos ao sair.
- Processamento síncrono em uma única thread, sem fila, retry automático ou entrega durável.
- A auditoria cobre transições confirmadas. Tentativas inválidas e falhas do provedor aparecem no console.
- `CONCLUIR_PROVISIONAMENTO` é um comando didático de confirmação; não é o nome de uma operação da API Oracle.
- Para integrar a OCI, seria necessário um adaptador que esperasse a conclusão remota e traduzisse estados e erros para o contrato interno. Não basta trocar a simulação por uma chamada assíncrona que retorne imediatamente.

## Base da proposta

1. [Padrões de Projeto, SOLID e Clean Code](materiais/Aula_Padroes_Projeto_SOLID_Clean_Code.pdf) — 97 páginas físicas. Arquivo original: `5-Aula_PadroesProjeto_SOLID_CleanCode.pptx (3).pdf`.
2. [Observer + State em um jogo Java](materiais/Observer_State_Juntos_Jogo_Java.pdf) — 12 páginas físicas. Arquivo original: `5.2-Observer_State_Juntos_Jogo_Java.pptx (1).pdf`.

As referências de página no relatório usam a posição física no PDF. A numeração impressa do primeiro material tem repetições. Os materiais da aula são referências fornecidas pelo aluno; sua autoria permanece com os respectivos autores.

O contexto de máquinas virtuais foi conferido na documentação oficial [Working with Instances](https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/instances.htm), [Starting an Instance](https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/restartinginstance-start-instance.htm) e [Terminating an Instance](https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/terminatinginstance.htm). A descrição detalhada das decisões e limitações está no relatório.
