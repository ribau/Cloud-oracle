"""Gera as entregas academicas. Nao e necessario para executar o programa Java."""
from __future__ import annotations

from html import escape
from pathlib import Path
import math
import re

import pymupdf
from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon, PolyLine
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    Preformatted,
)
from reportlab.pdfgen import canvas
from docx import Document
from docx.shared import Inches as DocInches, Pt as DocPt, RGBColor as DocRGB
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from lxml.etree import SubElement

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "documentos"
DIAGRAMS = OUT / "diagramas"
OUT.mkdir(exist_ok=True)
DIAGRAMS.mkdir(exist_ok=True)
NAVY = "172B3A"
ACCENT = "C74634"
TEAL = "087E8B"
INK = "223846"
MUTED = "576A78"
PALE = "EFF4F6"
WHITE = "FFFFFF"
GROUP = "Grupo 06"
MEMBERS = "Naiara Pazzola • Vinícius Trigueiro Ribau Fernandes"
VERSION_DATE = "02 de dezembro de 2026"


def c(value: str):
    return colors.HexColor("#" + value)


font_dir = Path("C:/Windows/Fonts")
if (font_dir / "arial.ttf").exists():
    for name, filename in [("Arial", "arial.ttf"), ("ArialBold", "arialbd.ttf"),
                           ("Mono", "consola.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
else:
    from reportlab.pdfbase.pdfmetrics import Font
    for name, base in [("Arial", "Helvetica"), ("ArialBold", "Helvetica-Bold"), ("Mono", "Courier")]:
        pdfmetrics.registerFont(Font(name, base, "WinAnsiEncoding"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="ArialBold", italic="Arial", boldItalic="ArialBold")


def label(d: Drawing, x, y, text, size=17, color=INK, bold=False, anchor="middle"):
    d.add(String(x, y, text, fontName="ArialBold" if bold else "Arial",
                 fontSize=size, fillColor=c(color), textAnchor=anchor))


def box(d, x, y, w, h, lines, fill=PALE, border=TEAL):
    d.add(Rect(x, y, w, h, rx=12, ry=12, fillColor=c(fill), strokeColor=c(border), strokeWidth=1.8))
    start = y + h / 2 + (len(lines) - 1) * 12 - 5
    for i, line in enumerate(lines):
        label(d, x + w / 2, start - i * 24, line, size=17 if i == 0 else 15, bold=i == 0)


def arrow(d, points, color=TEAL, text=None, tx=None, ty=None, dashed=False):
    coords = [coord for p in points for coord in p]
    line = PolyLine(coords, strokeColor=c(color), strokeWidth=2.2, fillColor=None)
    if dashed:
        line.strokeDashArray = [6, 5]
    d.add(line)
    x0, y0 = points[-2]
    x1, y1 = points[-1]
    angle = math.atan2(y1 - y0, x1 - x0)
    left = (x1 - 11 * math.cos(angle - .4), y1 - 11 * math.sin(angle - .4))
    right = (x1 - 11 * math.cos(angle + .4), y1 - 11 * math.sin(angle + .4))
    d.add(Polygon([x1, y1, *left, *right], fillColor=c(color), strokeColor=c(color)))
    if text:
        label(d, tx, ty, text, size=15, color=color)


def state_diagram():
    d = Drawing(900, 430)
    box(d, 20, 240, 235, 90, ["PROVISIONANDO", "Cadastro local criado"])
    box(d, 335, 240, 230, 90, ["ATIVA", "Pode parar ou encerrar"])
    box(d, 645, 240, 235, 90, ["PARADA", "Pode iniciar ou encerrar"])
    box(d, 335, 65, 230, 90, ["ENCERRADA", "Nenhuma nova operação"], fill="FBEDE9", border=ACCENT)
    arrow(d, [(255, 285), (335, 285)], text="concluir", tx=295, ty=300)
    arrow(d, [(565, 285), (645, 285)], text="parar", tx=605, ty=300)
    arrow(d, [(760, 330), (760, 385), (450, 385), (450, 330)], text="iniciar", tx=605, ty=395)
    arrow(d, [(450, 240), (450, 155)], color=ACCENT, text="encerrar", tx=505, ty=195)
    arrow(d, [(760, 240), (760, 110), (565, 110)], color=ACCENT, text="encerrar", tx=695, ty=130)
    label(d, 450, 20, "Transições didáticas do projeto • operações não desenhadas são bloqueadas", size=15, color=MUTED)
    return d


def architecture_diagram():
    d = Drawing(900, 540)
    box(d, 25, 395, 200, 95, ["Main", "Menu e composição"])
    box(d, 300, 395, 270, 95, ["GerenciadorInstancias", "Casos de uso / memória"])
    box(d, 655, 395, 220, 95, ["Instancia", "Contexto do State"])
    arrow(d, [(225, 442), (300, 442)])
    arrow(d, [(570, 442), (655, 442)])
    box(d, 655, 175, 220, 155, ["EstadoInstancia", "ProvisionandoState", "AtivaState / ParadaState", "EncerradaState"])
    arrow(d, [(765, 395), (765, 330)], text="delega", tx=807, ty=355)
    box(d, 305, 175, 270, 110, ["ProvedorNuvem", "Contrato interno", "executar(id, acao)"])
    arrow(d, [(655, 405), (610, 405), (610, 230), (575, 230)])
    box(d, 305, 20, 270, 95, ["ProvedorOracleSimulado", "Sem rede / sem SDK"])
    arrow(d, [(440, 175), (440, 115)], text="implementado por", tx=525, ty=140)
    box(d, 25, 175, 205, 110, ["BarramentoEventos", "PublicadorEventos", "Subject do Observer"])
    arrow(d, [(680, 395), (680, 350), (128, 350), (128, 285)], text="publica evento", tx=412, ty=359)
    box(d, 25, 20, 205, 95, ["InstanciaObserver", "Painel / Notificação", "Auditoria"])
    arrow(d, [(128, 175), (128, 115)], text="notifica", tx=170, ty=139)
    label(d, 450, 515, "Classes principais e dependências", size=20, bold=True)
    return d


def sequence_diagram():
    d = Drawing(900, 520)
    names = ["Main", "Instancia", "State", "Provedor", "Barramento", "Observers"]
    xs = [65, 212, 360, 508, 657, 815]
    for x, name in zip(xs, names):
        box(d, x - 60, 425, 120, 55, [name])
        line = Line(x, 425, x, 35, strokeColor=c("A5B3BD"), strokeWidth=1)
        line.strokeDashArray = [5, 5]
        d.add(line)
    arrow(d, [(xs[0], 390), (xs[1], 390)], text="1. executar", tx=135, ty=402)
    arrow(d, [(xs[1], 335), (xs[2], 335)], text="2. proximo", tx=286, ty=347)
    arrow(d, [(xs[1], 280), (xs[3], 280)], text="3. executar operação válida", tx=360, ty=292)
    arrow(d, [(xs[1], 235), (260, 235), (260, 200), (xs[1], 200)], text="4. confirmar estado", tx=360, ty=214)
    arrow(d, [(xs[1], 155), (xs[4], 155)], text="5. publicar EventoTransicao", tx=440, ty=168)
    arrow(d, [(xs[4], 100), (xs[5], 100)], text="6. notificar", tx=737, ty=114)
    label(d, 450, 12, "Observer reage depois da confirmação • falha de um consumidor é registrada e isolada", size=15, color=MUTED)
    return d


def slide_box(d, x, y, w, h, title, detail, fill=PALE, border=TEAL):
    d.add(Rect(x, y, w, h, rx=12, ry=12, fillColor=c(fill), strokeColor=c(border), strokeWidth=2))
    label(d, x + w / 2, y + h / 2 + 7, title, size=26, bold=True)
    label(d, x + w / 2, y + h / 2 - 23, detail, size=21)


def slide_states():
    d = Drawing(1200, 370)
    slide_box(d, 10, 210, 300, 80, "PROVISIONANDO", "Aguardando confirmação")
    slide_box(d, 450, 210, 300, 80, "ATIVA", "Pode parar ou encerrar")
    slide_box(d, 890, 210, 300, 80, "PARADA", "Pode iniciar ou encerrar")
    slide_box(d, 450, 35, 300, 80, "ENCERRADA", "Estado terminal", fill="FBEDE9", border=ACCENT)
    arrow(d, [(310, 250), (450, 250)])
    label(d, 380, 267, "concluir", size=22, color=TEAL)
    arrow(d, [(750, 250), (890, 250)])
    label(d, 820, 267, "parar", size=22, color=TEAL)
    arrow(d, [(1040, 290), (1040, 335), (600, 335), (600, 290)])
    label(d, 820, 346, "iniciar", size=22, color=TEAL)
    arrow(d, [(600, 210), (600, 115)], color=ACCENT)
    label(d, 668, 158, "encerrar", size=22, color=ACCENT)
    arrow(d, [(1040, 210), (1040, 75), (750, 75)], color=ACCENT)
    label(d, 915, 94, "encerrar", size=22, color=ACCENT)
    return d


def slide_architecture():
    d = Drawing(1200, 370)
    slide_box(d, 10, 240, 250, 85, "Main", "Menu e composição")
    slide_box(d, 320, 240, 250, 85, "Gerenciador", "Casos de uso")
    slide_box(d, 630, 240, 250, 85, "Instancia", "Contexto")
    slide_box(d, 940, 240, 250, 85, "State", "Quatro estados")
    arrow(d, [(260, 282), (320, 282)])
    arrow(d, [(570, 282), (630, 282)])
    arrow(d, [(880, 282), (940, 282)])
    slide_box(d, 300, 35, 280, 95, "ProvedorNuvem", "Simulador local")
    slide_box(d, 620, 35, 260, 95, "Barramento", "PublicadorEventos")
    slide_box(d, 930, 35, 260, 95, "Observers", "Painel / aviso / log")
    arrow(d, [(700, 240), (700, 180), (440, 180), (440, 130)])
    arrow(d, [(790, 240), (790, 130)])
    arrow(d, [(880, 82), (930, 82)])
    label(d, 430, 195, "executa", size=22, color=TEAL)
    label(d, 875, 185, "publica", size=22, color=TEAL)
    return d


def slide_observer_flow():
    d = Drawing(1200, 370)
    for x, title, detail in [(10, "1. State", "Valida a ação"),
                             (320, "2. Provedor", "Executa a operação"),
                             (630, "3. Instancia", "Confirma o estado"),
                             (940, "4. Barramento", "Publica o evento")]:
        slide_box(d, x, 245, 250, 85, title, detail)
    for x in [260, 570, 880]:
        arrow(d, [(x, 287), (x + 60, 287)])
    for x, title, detail in [(140, "Painel", "Atualiza a situação"),
                             (530, "Aviso local", "Informa a mudança"),
                             (920, "Auditoria", "Guarda o histórico")]:
        slide_box(d, x, 35, 270, 95, title, detail)
        center = x + 135
        arrow(d, [(1065, 245), (1065, 185), (center, 185), (center, 130)])
    label(d, 600, 202, "Mesmo evento imutável para os três consumidores", size=22, color=TEAL)
    return d


DRAWINGS = {"estados": state_diagram(), "arquitetura": architecture_diagram(),
            "sequencia": sequence_diagram(), "estados_slides": slide_states(),
            "arquitetura_slides": slide_architecture(), "observer_slides": slide_observer_flow()}
for filename, drawing in DRAWINGS.items():
    renderSVG.drawToFile(drawing, str(DIAGRAMS / f"{filename}.svg"))
    pdf = renderPDF.drawToString(drawing)
    with pymupdf.open(stream=pdf, filetype="pdf") as document:
        document[0].get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False).save(DIAGRAMS / f"{filename}.png")


# Uma unica fonte de conteudo alimenta PDF e DOCX.
PAGES = []


def page(title, *blocks):
    PAGES.append((title, blocks))


def p(text): return ("p", text)
def h(text): return ("h", text)
def table(headers, rows): return ("table", headers, rows)
def code(text): return ("code", text)
def diagram(name): return ("diagram", name)


page("01 / Leitura dos materiais e recorte do projeto",
     p("Os dois PDFs tratam de padrões de projeto, SOLID e Clean Code em Java. Eles fornecem a base conceitual desta proposta. Conforme informado pelo aluno, o professor publicou os materiais como conteúdo da aula de 19/10, sem enunciado adicional. Não foram informados rubrica, formato obrigatório, prazo ou requisito de implantação na nuvem."),
     table(["Material fornecido", "Conteúdo considerado"], [
         ["5-Aula_PadroesProjeto_SOLID_CleanCode.pptx (3).pdf — 97 páginas", "Padrões e seus custos: pp. 6–24; Observer: pp. 27–32; State: pp. 33–38; SOLID: pp. 49–64; Clean Code: pp. 66–77."],
         ["5.2-Observer_State_Juntos_Jogo_Java.pptx (1).pdf — 12 páginas", "Integração State + Observer: pp. 2–5; contratos e implementação: pp. 6–8; execução e sequência: pp. 9–11; critérios de aplicação: p. 12."],
     ]),
     p("As páginas indicadas são posições físicas no PDF. A numeração impressa do primeiro arquivo contém repetições. As páginas com exemplos visuais de Adapter também foram consideradas; não apresentam um enunciado específico para Cloud-Oracle."),
     h("Interpretação adotada"),
     p("Cloud-Oracle foi interpretado como um sistema acadêmico de gerenciamento de máquinas virtuais no contexto de Oracle Cloud Infrastructure (OCI). Esse escopo é uma proposta do grupo baseada no tema e nos conceitos dos materiais da aula."),
     h("Transferência do exemplo da aula"),
     table(["Exemplo do jogo", "Aplicação em Cloud-Oracle"], [
         ["Jogador e estados de combate", "Instancia e estados do ciclo de vida"],
         ["Ação de atacar depende do estado", "Iniciar, parar e encerrar dependem do estado"],
         ["HUD, som e conquistas reagem", "Painel, notificação local e auditoria reagem"],
     ]),
     p("A implementação prioriza State e Observer porque a mudança de fase altera operações permitidas e interessa a vários módulos. Não se aplicaram todos os padrões mencionados na aula: cada abstração deve resolver um problema concreto."))

page("02 / Problema, objetivos e requisitos",
     h("Problema e objetivo"),
     p("Uma classe que valida estados, simula operações, atualiza painel, emite avisos e mantém histórico tende a concentrar motivos diferentes para mudar. O objetivo é separar essas responsabilidades e demonstrar, em Java, como uma operação válida altera o ciclo de vida e gera reações desacopladas."),
     p("O usuário do protótipo é um operador acadêmico. Ele cadastra máquinas na sessão, consulta seus estados e solicita operações. O domínio contém Instancia, EstadoInstancia, Acao e EventoTransicao. Os IDs vm-demo identificam registros locais, sem representar OCIDs reais."),
     table(["ID", "Requisito funcional e aceite"], [
         ["RF01", "Cadastrar máquina com nome obrigatório e ID único; começar em PROVISIONANDO."],
         ["RF02", "Listar e consultar máquinas da sessão, com nome, ID e estado."],
         ["RF03", "Concluir provisionamento, iniciar, parar e encerrar conforme a tabela de transições."],
         ["RF04", "Bloquear ação inválida antes de chamar o provedor e sem evento de sucesso."],
         ["RF05", "Atualizar painel, aviso local e auditoria a cada transição confirmada."],
         ["RF06", "Consultar histórico com ação, estados, instante, ID da instância e ID do evento."],
         ["RF07", "Simular falha do provedor, preservando estado e permitindo nova tentativa manual."],
         ["RF08", "Registrar falha de um observador e continuar a entrega aos demais."],
     ]),
     table(["Qualidade esperada", "Decisão verificável"], [
         ["Manutenibilidade", "Classes coesas, contratos pequenos e dependências por construtor."],
         ["Testabilidade", "Java 17 sem bibliotecas externas; relógio e provedor substituíveis."],
         ["Rastreabilidade", "Evento imutável, UUID de correlação e histórico da sessão."],
         ["Execução previsível", "Operações síncronas em uma única thread, sem rede."],
     ]),
     p("A entrega não define meta de desempenho, disponibilidade ou segurança de produção. Autenticação, persistência e integração com a OCI são possibilidades de evolução, fora do escopo implementado."))

page("03 / State: comportamento por fase",
     p("Instancia é o contexto e mantém um EstadoInstancia. Cada implementação define as ações válidas e o próximo estado. Uma operação proibida lança OperacaoInvalidaException, sem alterar a instância ou produzir efeitos no provedor."),
     diagram("estados"),
     table(["Estado atual", "Concluir", "Iniciar", "Parar", "Encerrar"], [
         ["PROVISIONANDO", "ATIVA", "Bloqueado", "Bloqueado", "Bloqueado"],
         ["ATIVA", "Bloqueado", "Bloqueado", "PARADA", "ENCERRADA"],
         ["PARADA", "Bloqueado", "ATIVA", "Bloqueado", "ENCERRADA"],
         ["ENCERRADA", "Bloqueado", "Bloqueado", "Bloqueado", "Bloqueado"],
     ]),
     p("Essas são regras didáticas do projeto. PROVISIONANDO significa cadastro local aguardando confirmação; não há provisionamento remoto iniciado. CONCLUIR_PROVISIONAMENTO confirma a simulação e não é uma operação oficial da API OCI. Encerrar enquanto provisiona foi bloqueado para manter o recorte simples."),
     p("Os pequenos switch de cada State são locais à fase e tratam ações, sem um switch central que interprete todos os estados. O switch do menu seleciona comandos da interface. Nenhum deles substitui a delegação polimórfica do contexto."))

page("04 / Arquitetura e responsabilidades",
     diagram("arquitetura"),
     table(["Pacote", "Responsabilidade"], [
         ["br.edu.cloudoracle", "Main monta dependências, apresenta menu e conduz a demonstração."],
         ["aplicacao", "GerenciadorInstancias oferece cadastro, consulta, listagem e execução; armazena registros da sessão."],
         ["dominio", "Instancia, estados, ações, eventos e contratos de provedor/publicação. Não importa classes da infraestrutura."],
         ["observador", "Barramento e consumidores do evento; painel e notificações recebem PrintStream para facilitar testes."],
         ["infraestrutura", "ProvedorOracleSimulado oferece sucesso local e falha programável."],
     ]),
     p("O armazenamento em memória fica no caso de uso para evitar uma camada de persistência sem necessidade no protótipo. Uma implementação com banco justificaria extrair um repositório. GerenciadorInstancias oferece uma entrada simples aos casos de uso; os padrões centrais demonstrados são State e Observer."),
     p("Main é o ponto de composição: conhece as implementações concretas para conectá-las. Instancia recebe ProvedorNuvem, PublicadorEventos e Clock. Assim, regras de ciclo de vida não dependem de SDK, console ou relógio global."))

page("05 / Observer: distribuição e política de falhas",
     diagram("sequencia"),
     p("BarramentoEventos é o Subject. InstanciaObserver define aoMudarEstado(evento). PainelObserver atualiza a última situação conhecida, NotificacaoObserver escreve um aviso local e AuditoriaObserver guarda a transição na memória. Cadastrar não publica uma transição; o painel de eventos passa a conhecer a máquina após a primeira mudança."),
     table(["Situação", "Comportamento implementado"], [
         ["Ação rejeitada pelo State", "Não chama o provedor; não altera estado; não publica evento."],
         ["Provedor lança exceção", "Mantém o estado anterior; mostra falha; nova tentativa é manual."],
         ["Operação concluída", "Confirma o estado e publica um evento imutável para os inscritos."],
         ["Observer lança RuntimeException", "Registra evento, instância, consumidor e motivo; continua com os demais."],
     ]),
     p("O evento contém eventoId, instanciaId, nomeInstancia, acao, estadoAnterior, novoEstado e ocorridoEm em UTC. O mesmo snapshot é entregue aos consumidores. Inscrever duas vezes o mesmo objeto não duplica a entrega; remover vale para publicações seguintes. O snapshot de inscrições evita alteração da iteração em curso."),
     p("A distribuição é síncrona, sem retry ou entrega durável. Falha de consumidor não desfaz uma transição. Auditoria obrigatória em produção exigiria persistência e entrega confiável. Observers não devem disparar operações reentrantes."))

page("06 / Aplicação dos princípios SOLID",
     table(["Princípio", "Aplicação concreta", "Limite ou custo"], [
         ["S — SRP", "Estados decidem transições; provedor simula a operação; cada observer tem uma reação; Main trata interação.", "A separação aumenta o número de classes, mas torna motivos de mudança identificáveis."],
         ["O — OCP", "Um novo observer implementa InstanciaObserver e é inscrito em Main; Instancia não muda.", "Adicionar um novo estado pode exigir atualizar predecessores e o grafo. OCP não significa proibir toda alteração."],
         ["L — LSP", "Todo EstadoInstancia devolve um destino ou rejeita a ação conforme o contrato; ProvedorNuvem só retorna normalmente após concluir.", "Ações inválidas são previstas pelo contrato. Um futuro provedor que só confirme recebimento quebraria a promessa de conclusão."],
         ["I — ISP", "InstanciaObserver tem uma reação; PublicadorEventos tem publicar; ProvedorNuvem tem executar.", "Não há interface única misturando banco, painel, mensagem e nuvem."],
         ["D — DIP", "Instancia recebe abstrações de provedor e publicação; Clock permite tempo determinístico nos testes.", "As implementações são escolhidas em Main. Injeção por construtor dispensa framework."],
     ]),
     h("Exemplo de extensão"),
     p("Para acrescentar métricas, criar MetricasObserver implements InstanciaObserver, implementar aoMudarEstado e registrar a instância no barramento em Main. A classe Instancia e os quatro States continuam iguais. O ponto de composição muda porque é ali que se escolhem os consumidores."),
     h("Decisões sobre outros padrões da aula"),
     p("Não foi adicionado Singleton: uma instância de serviço criada em Main é suficiente e evita estado global. Não foi criada Factory para uma construção sem variação. Não se usou Strategy sem algoritmos alternativos reais. Um Adapter para o SDK OCI faz sentido como evolução; o provedor simulado não adapta uma interface externa existente."),
     p("O objetivo é demonstrar uma ligação entre problema, decisão, benefício e custo, conforme a orientação conceitual dos PDFs, sem tratar quantidade de padrões como critério de qualidade."))

page("07 / Clean Code e trecho central",
     h("Comparação didática"),
     p("Sem a separação, executar uma operação poderia juntar testes de status, chamada da nuvem, atualização de tela, aviso e gravação do histórico. Uma nova reação exigiria editar a classe de domínio. No projeto, o contexto delega a decisão, confirma a operação e publica o fato ocorrido."),
     code("// Trecho real de Instancia.executar(Acao acao)\nObjects.requireNonNull(acao, \"Acao obrigatoria\");\nEstadoInstancia destino = estado.proximo(acao);\nprovedor.executar(id, acao);\nString anterior = estado.nome();\nestado = destino;\neventos.publicar(new EventoTransicao(\n    UUID.randomUUID(), id, nome, acao,\n    anterior, estado.nome(), relogio.instant()));"),
     table(["Prática", "Evidência no código"], [
         ["Nomes com intenção", "concluir provisionamento, estadoAnterior, novoEstado, historico e simularFalhaNaProximaOperacao."],
         ["Coesão dos métodos", "Instancia executa a transição; PainelObserver atualiza painel; AuditoriaObserver mantém histórico."],
         ["Regras centralizadas", "Permissões pertencem aos States. A interface não repete validação de status."],
         ["Erros explícitos", "OperacaoInvalidaException informa ação e estado. Barramento registra falhas, sem catch vazio."],
         ["Dados protegidos", "Eventos e resumos são records; coleções retornam cópias imutáveis."],
         ["Comentários úteis", "Descrevem simulação, sincronismo e contratos, em vez de repetir cada instrução."],
     ]),
     p("O snapshot de estado é aplicado depois do sucesso do provedor. Os testes verificam esse requisito, incluindo a ausência de evento em falhas. A camada de console apresenta erros conhecidos; consumidores de eventos não executam a operação principal."),
     p("As mensagens do programa priorizam caracteres simples para uso em terminais Windows. A documentação e os identificadores conceituais usam português. Os códigos-fonte são gravados em UTF-8 e compilados explicitamente com essa codificação."))

page("08 / Execução e demonstração",
     p("Requisito: JDK 17 ou superior para compilar; Java 17 ou superior para executar o JAR já gerado. A aplicação Java não usa Maven, bibliotecas externas ou rede. O executável de apoio localizará JAVA_HOME, javac no PATH ou o JDK portátil disponível nesta máquina."),
     code("# Terminal na pasta Cloud-Oracle\n.\\executar.bat                     # menu interativo\n.\\executar.bat -Modo Demo          # demonstracao automatica\n.\\executar.bat -Modo Testes        # verificacao automatizada\n.\\executar.bat -Modo Compilar      # gera o JAR\n\n# Se o Java estiver no PATH:\njava -jar build/cloud-oracle.jar --demo"),
     table(["Passo", "Ação na demonstração", "Resultado esperado"], [
         ["1", "Cadastrar servidor-academico-06", "PROVISIONANDO; sem evento de mudança."],
         ["2", "Solicitar INICIAR", "Bloqueio: provisionamento não concluído."],
         ["3", "Concluir provisionamento", "ATIVA; três observers recebem a transição."],
         ["4", "Parar", "PARADA; painel e histórico atualizados."],
         ["5", "Simular falha e iniciar", "Falha; permanece PARADA; sem novo evento."],
         ["6", "Iniciar novamente e encerrar", "ATIVA e depois ENCERRADA."],
         ["7", "Tentar iniciar a encerrada", "Bloqueio: ENCERRADA é terminal."],
         ["8", "Consultar histórico", "Quatro transições confirmadas, com IDs e instantes."],
     ]),
     p("No menu, copiar o ID completo exibido na listagem para operar a máquina. A opção 8 arma uma falha na próxima ação válida; uma ação bloqueada não consome essa falha. A opção 7 mostra o histórico e a opção 9 mostra falhas dos observadores."),
     p("executar.bat limita a liberação de scripts ao processo PowerShell que inicia, sem alterar a política permanente do Windows. A pasta .tools não integra o ZIP de entrega; em outra máquina, instalar ou disponibilizar um JDK compatível."))

page("09 / Verificação e evidências",
     p("A compilação foi executada com --release 17, -encoding UTF-8, -Xlint:all e -Werror. A suíte executável terminou com 18 testes aprovados e zero falhas. Também foram executados o cenário automático e um fluxo de menu com cadastro, listagem e consultas, todos com código de saída 0."),
     table(["Grupo de verificação", "Cenários cobertos"], [
         ["Ciclo de vida — testes 1 a 4", "Estado inicial; todas as 16 combinações de estado/ação; quatro eventos do ciclo; bloqueio antes de efeitos externos."],
         ["Falhas — testes 5 a 7", "Provedor falha sem confirmar transição; observer falha sem interromper os demais; estado permanece confirmado após falha de consumidor."],
         ["Inscrições — testes 8 a 10", "Mesmo objeto inscrito duas vezes; remoção; mudança de inscrição durante distribuição."],
         ["Consumidores — testes 11 a 13", "Painel recebe último estado; aviso identifica máquina e transição; histórico e mapas não podem ser alterados externamente."],
         ["Validação e isolamento — testes 14 a 18", "Nome e ID obrigatórios; máquina inexistente; duas máquinas independentes; ação nula; falha única do simulador."],
     ]),
     h("Arquivos de evidência"),
     table(["Arquivo", "Conteúdo"], [
         ["evidencias/testes.txt", "Saída integral dos 18 testes e avisos das duas falhas de observer provocadas intencionalmente."],
         ["evidencias/demonstracao.txt", "Cenário automático real com bloqueios, falha do provedor e histórico."],
         ["evidencias/menu.txt", "Saída do fluxo de menu verificado."],
         ["evidencias/verificacao.json", "Comandos, códigos de saída e instante da execução."],
     ]),
     code("RESULTADO: 18 testes aprovados; 0 falhas.\n\n[FALHA] Provedor simulado indisponivel. Tente novamente.\nEstado preservado: PARADA\n\n[BLOQUEADO] Operacao INICIAR nao permitida no estado ENCERRADA."),
     p("Esses testes comprovam o comportamento local previsto. Não comprovam integração, autenticação, latência ou disponibilidade da OCI. As evidências contêm IDs e instantes reais da execução; novas execuções geram outros valores."))

page("10 / Relação com Oracle Cloud e limites",
     p("A documentação oficial da Oracle apresenta instâncias como recursos de computação gerenciáveis e documenta operações de iniciar, parar e encerrar. Esse domínio motivou o recorte do projeto [R3–R6]. Os nomes e a tabela de transições do protótipo são uma simplificação acadêmica, sem pretensão de reproduzir o ciclo de vida completo da OCI."),
     h("O que está implementado"),
     p("Cadastro e armazenamento em memória; quatro States; distribuição síncrona de eventos; três observadores; histórico de transições confirmadas; registro de falhas de consumidores; provedor local com erro programável; interface de console, JAR e testes."),
     h("Fronteiras assumidas"),
     p("Nenhuma operação cria, altera ou encerra recursos de uma conta Oracle. Não há envio de mensagens externas, autenticação, banco de dados, cobrança ou cálculo de preços. Os dados se perdem ao sair. O modelo opera em uma única thread; não oferece consistência distribuída, deduplicação de eventos, concorrência ou retomada após reinício."),
     h("Caminho de evolução"),
     table(["Evolução", "Trabalho necessário"], [
         ["Adapter OCI", "Implementar ProvedorNuvem com SDK oficial; traduzir ações, identificadores, estados e erros. CONCLUIR_PROVISIONAMENTO seria ligado à confirmação de conclusão remota."],
         ["Operações remotas assíncronas", "Representar etapas intermediárias e reconciliação; aguardar o estado esperado antes de confirmar sucesso local."],
         ["Persistência", "Extrair repositório para instâncias; guardar histórico e falhas; recuperar informações após reinício."],
         ["Entrega confiável", "Persistir eventos e definir política de novas tentativas e deduplicação se auditoria e notificações forem obrigatórias."],
         ["Uso por várias pessoas", "Definir identidade, autorização, proteção de credenciais e controle de concorrência antes de disponibilizar acesso."],
     ]),
     p("ProvedorNuvem promete conclusão quando retorna normalmente. Um adaptador real não deve retornar sucesso apenas porque a OCI aceitou a solicitação. O contrato ou o modelo de estados deve evoluir se a execução passar a ser assíncrona."),
     p("Não foi estimado custo de hospedagem: não há implantação nesta entrega, e preços e condições dependem da configuração contratada."))

page("11 / Roteiro sugerido para a apresentação",
     p("Duração sugerida: 8 a 10 minutos, incluindo a demonstração. A divisão abaixo é uma sugestão de apresentação e não registra autoria de tarefas já realizadas. Os slides editáveis contêm notas para orientar a fala."),
     table(["Momento", "Fala e evidência a mostrar"], [
         ["Abertura — 45 s", "Apresentar Grupo 06 e o tema. Explicar que o escopo é uma proposta acadêmica baseada nos conceitos dos dois PDFs da aula."],
         ["Problema — 45 s", "Mostrar como uma classe única acumularia estados, painel, avisos e histórico. Situar o operador de máquinas virtuais."],
         ["State — 1 min", "Usar o diagrama para explicar operações distintas por fase. Mostrar uma ação bloqueada e identificar Instancia como contexto."],
         ["Observer — 1 min", "Explicar que uma transição produz um fato e três consumidores reagem. Identificar Subject, contrato e observadores concretos."],
         ["SOLID e código — 1 min 30 s", "Destacar SRP e DIP no trecho central. Explicar a extensão com um novo observer e o contrato previsto para ações inválidas."],
         ["Demonstração — 2 min", "Executar executar.bat -Modo Demo. Mostrar bloqueio inicial, sucesso, falha preservando PARADA, nova tentativa e histórico."],
         ["Testes e limites — 1 min", "Mostrar a evidência dos 18 testes. Distinguir simulação local de uma futura integração OCI."],
         ["Fechamento — 30 s", "Retomar o resultado: State organiza o comportamento por fase e Observer distribui a mudança para módulos independentes."],
     ]),
     h("Perguntas prováveis"),
     p("Por que usar os dois padrões? Porque as permissões mudam por fase e vários interessados reagem à mesma transição. Por que não usar só um enum? Um enum indicaria o nome; os States organizam também as decisões de comportamento."),
     p("O que acontece se um consumidor falhar? A transição confirmada permanece, a falha é registrada e os demais consumidores continuam. E se a nuvem falhar? Neste simulador, o estado não muda e nenhum evento de sucesso é publicado."),
     p("O projeto usa Oracle de verdade? Usa o contexto de instâncias Oracle como domínio, mas executa operações locais simuladas. O acesso à OCI exigiria o adaptador e as decisões de integração descritas na seção anterior."))

page("12 / Cadastro da equipe e referências",
     table(["Campo do cadastro", "Preenchimento proposto"], [
         ["Grupo", "06"],
         ["Participante 1", "Naiara Pazzola"],
         ["Participante 2", "Vinícius Trigueiro Ribau Fernandes"],
         ["Área de negócio", "Computação em nuvem / infraestrutura de TI — sugestão sujeita às opções da lista da planilha."],
         ["Tema / sistema", "Cloud-Oracle — gerenciamento acadêmico do ciclo de vida de máquinas virtuais."],
         ["Observação", "Protótipo Java com State e Observer, SOLID e Clean Code. Escopo proposto; execução local simulada, sem integração OCI."],
     ]),
     h("Fontes fornecidas"),
     p("[R1] Material de aula: 5-Aula_PadroesProjeto_SOLID_CleanCode.pptx (3).pdf. Arquitetura de Sistemas e Cloud, Unidade II. 97 páginas físicas. Autoria e ano não identificados de forma suficiente para uma atribuição adicional. Arquivo fornecido pelo aluno."),
     p("[R2] Material de aula: 5.2-Observer_State_Juntos_Jogo_Java.pptx (1).pdf. Observer + State em um jogo Java. 12 páginas físicas. Arquivo fornecido pelo aluno."),
     h("Contexto técnico oficial"),
     p('[R3] ORACLE. Working with Instances. <link href="https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/instances.htm" color="#087E8B">Documentação de instâncias OCI</link>. Acesso em 02 dez. 2026.'),
     p('[R4] ORACLE. Starting an Instance. <link href="https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/restartinginstance-start-instance.htm" color="#087E8B">Inicialização de uma instância</link>. Acesso em 02 dez. 2026.'),
     p('[R5] ORACLE. Stopping an Instance. <link href="https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/restartinginstance-stop-instance.htm" color="#087E8B">Parada de uma instância</link>. Acesso em 02 dez. 2026.'),
     p('[R6] ORACLE. Terminating an Instance. <link href="https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/terminatinginstance.htm" color="#087E8B">Encerramento de uma instância</link>. Acesso em 02 dez. 2026.'),
     p("O texto, os diagramas e a implementação desta entrega adaptam conceitos dos materiais ao recorte proposto. O exemplo do jogo não foi apresentado como um requisito de que o projeto Cloud-Oracle fosse um jogo."))


styles = {
    "body": ParagraphStyle("Body", fontName="Arial", fontSize=10.1, leading=15, textColor=c(INK), spaceAfter=10),
    "heading": ParagraphStyle("Heading", fontName="ArialBold", fontSize=13, leading=17, textColor=c(TEAL), spaceBefore=9, spaceAfter=7),
    "title": ParagraphStyle("Title", fontName="ArialBold", fontSize=22, leading=28, textColor=c(NAVY), spaceAfter=19),
    "cell": ParagraphStyle("Cell", fontName="Arial", fontSize=8.8, leading=12.5, textColor=c(INK)),
    "headcell": ParagraphStyle("Headcell", fontName="ArialBold", fontSize=8.8, leading=12.5, textColor=colors.white),
    "code": ParagraphStyle("Code", fontName="Mono", fontSize=8.4, leading=12, textColor=c(INK),
                           backColor=c(PALE), borderPadding=10, spaceBefore=8, spaceAfter=14),
}


def styled_table(headers, rows, width):
    if len(headers) == 2:
        widths = [width * .29, width * .71]
    elif len(headers) == 3:
        widths = [width * .22, width * .41, width * .37]
    else:
        widths = [width * .26] + [width * .74 / (len(headers) - 1)] * (len(headers) - 1)
    values = [[Paragraph(escape(str(x)), styles["headcell"]) for x in headers]]
    values += [[Paragraph(escape(str(x)), styles["cell"]) for x in row] for row in rows]
    result = Table(values, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c(NAVY)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [c(PALE), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, -1), (-1, -1), .5, c("D6E0E5")),
    ]))
    return result


def footer(canv, doc):
    w, height = A4
    canv.setFillColor(c(ACCENT))
    canv.rect(0, height - 8, w, 8, fill=1, stroke=0)
    if doc.page > 1:
        canv.setFont("Arial", 8)
        canv.setFillColor(c(MUTED))
        canv.drawString(44, height - 31, "CLOUD-ORACLE  /  ARQUITETURA DE SISTEMAS E CLOUD")
    canv.setStrokeColor(c("D6E0E5"))
    canv.line(44, 39, w - 44, 39)
    canv.setFillColor(c(MUTED))
    canv.setFont("Arial", 8)
    canv.drawString(44, 25, "Grupo 06 • Proposta acadêmica • " + VERSION_DATE)
    canv.drawRightString(w - 44, 25, str(doc.page))


doc = SimpleDocTemplate(str(OUT / "Projeto_Cloud_Oracle_Grupo_06.pdf"), pagesize=A4,
                        rightMargin=44, leftMargin=44, topMargin=57, bottomMargin=55,
                        title="Cloud-Oracle — Projeto acadêmico do Grupo 06", author=MEMBERS)
width = A4[0] - 88
story = [Spacer(1, 50), Paragraph("ARQUITETURA DE SISTEMAS E CLOUD", styles["heading"]),
         Spacer(1, 24), Paragraph("CLOUD-ORACLE", ParagraphStyle("Cover", fontName="ArialBold", fontSize=39,
                    leading=46, textColor=c(NAVY))),
         Spacer(1, 13), Paragraph("Gerenciamento acadêmico do ciclo de vida de máquinas virtuais", styles["title"]),
         Paragraph("State + Observer · SOLID · Clean Code · Java 17", styles["heading"]), Spacer(1, 40),
         styled_table(["Identificação", "Dados da equipe"], [["Grupo", "06"],
             ["Participantes", "Naiara Pazzola\nVinícius Trigueiro Ribau Fernandes"],
             ["Tema informado", "Cloud-Oracle"]], width),
         Spacer(1, 25), Paragraph("Relatório técnico e implementação demonstrável", styles["heading"]),
         Paragraph("Escopo proposto a partir dos dois PDFs da aula. Execução local simulada, sem dependência de conta ou serviços Oracle.", styles["body"]),
         Spacer(1, 20), Paragraph(VERSION_DATE, styles["body"])]

for title, blocks in PAGES:
    story += [PageBreak(), Paragraph(title, styles["title"])]
    for block in blocks:
        kind, *data = block
        if kind == "p": story.append(Paragraph(data[0], styles["body"]))
        elif kind == "h": story.append(Paragraph(data[0], styles["heading"]))
        elif kind == "table":
            story += [styled_table(*data, width), Spacer(1, 13)]
        elif kind == "code": story.append(Preformatted(data[0], styles["code"]))
        elif kind == "diagram":
            drawing = DRAWINGS[data[0]]
            factor = width / drawing.width
            wrapper = Drawing(width, drawing.height * factor)
            from reportlab.graphics.shapes import Group
            group = Group(drawing)
            group.scale(factor, factor)
            wrapper.add(group)
            story += [wrapper, Spacer(1, 12)]
doc.build(story, onFirstPage=footer, onLaterPages=footer)


def plain(text):
    return re.sub(r"<[^>]+>", "", text)


word = Document()
section = word.sections[0]
section.page_width = DocInches(8.2677)
section.page_height = DocInches(11.6929)
section.top_margin = section.bottom_margin = DocInches(.7)
section.left_margin = section.right_margin = DocInches(.65)
normal = word.styles["Normal"]
normal.font.name = "Arial"
normal.font.size = DocPt(10)
normal.paragraph_format.space_after = DocPt(7)
for name in ["Title", "Heading 1", "Heading 2"]:
    word.styles[name].font.name = "Arial"
    word.styles[name].font.color.rgb = DocRGB.from_string(NAVY)
word.add_paragraph("ARQUITETURA DE SISTEMAS E CLOUD", "Subtitle")
word.add_paragraph("CLOUD-ORACLE", "Title")
word.add_paragraph("Gerenciamento acadêmico do ciclo de vida de máquinas virtuais", "Subtitle")
word.add_paragraph("State + Observer · SOLID · Clean Code · Java 17")
word.add_paragraph("Grupo 06", "Heading 1")
word.add_paragraph("Naiara Pazzola\nVinícius Trigueiro Ribau Fernandes")
word.add_paragraph("Escopo proposto a partir dos dois PDFs da aula. Execução local simulada.")
word.add_paragraph(VERSION_DATE)
for title, blocks in PAGES:
    word.add_page_break()
    word.add_heading(title, 1)
    for block in blocks:
        kind, *data = block
        if kind == "p":
            word.add_paragraph(plain(data[0]))
            for url in re.findall(r'href="([^"]+)"', data[0]):
                word.add_paragraph(url)
        elif kind == "h": word.add_heading(data[0], 2)
        elif kind == "code":
            paragraph = word.add_paragraph()
            run = paragraph.add_run(data[0])
            run.font.name = "Consolas"
            run.font.size = DocPt(8)
        elif kind == "diagram": word.add_picture(str(DIAGRAMS / f"{data[0]}.png"), width=DocInches(6.8))
        elif kind == "table":
            headers, rows = data
            t = word.add_table(rows=1, cols=len(headers))
            t.style = "Light Shading Accent 1"
            for cell, text in zip(t.rows[0].cells, headers): cell.text = text
            for row in rows:
                for cell, text in zip(t.add_row().cells, row): cell.text = str(text)
            for row in t.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs: run.font.size = DocPt(9)
section.footer.paragraphs[0].text = "Cloud-Oracle • Grupo 06 • Proposta acadêmica"
word.save(OUT / "Projeto_Cloud_Oracle_Grupo_06.docx")


SLIDES = [
    dict(kicker="GRUPO 06 · ARQUITETURA DE SISTEMAS E CLOUD", title="CLOUD-ORACLE",
         subtitle="Máquinas virtuais, estados bem definidos\ne reações independentes.",
         bullets=["State + Observer", "Java 17 · SOLID · Clean Code", "Naiara Pazzola", "Vinícius Trigueiro Ribau Fernandes"],
         note="Apresentar a equipe e o tema. Explicar que o professor forneceu os dois PDFs sem um enunciado adicional. O recorte de gerenciamento de máquinas virtuais é uma proposta acadêmica baseada nos conceitos da aula. Duração sugerida da defesa completa: 8 a 10 minutos; esse tempo não é uma exigência informada pelo professor."),
    dict(kicker="01 / CONTEXTO", title="Uma operação pode gerar várias mudanças",
         subtitle="O operador precisa de regras claras e visibilidade.",
         bullets=["Cadastrar e consultar máquinas da sessão.", "Iniciar, parar e encerrar apenas nas fases permitidas.", "Atualizar painel, aviso e histórico após uma transição.", "Evitar uma classe que concentre todas essas tarefas."],
         callout="Recorte proposto: simulação local do domínio de instâncias Oracle.",
         note="Contextualizar o operador acadêmico. Uma classe única tenderia a misturar validação, operação, tela, mensagens e histórico. O tema Oracle orienta o domínio, mas não há uso de conta ou recursos remotos."),
    dict(kicker="02 / BASE DA AULA", title="Do jogo Java para o ciclo de vida da nuvem",
         subtitle="A mesma intenção dos padrões em outro domínio.",
         bullets=["Jogador → Instancia.", "Normal / Fortalecido / Derrotado → fases da máquina.", "Ação de ataque → operações iniciar, parar e encerrar.", "HUD / som / conquista → painel, aviso e auditoria."],
         callout="State decide o comportamento. Observer distribui a mudança.",
         note="Citar os dois PDFs. No exemplo do jogo, estado controla o ataque e observers reagem. O projeto adapta essa divisão de responsabilidades sem copiar o domínio de combate. A análise detalhada, com páginas físicas, está no relatório."),
    dict(kicker="03 / STATE", title="Cada fase define as ações permitidas",
         subtitle="Instancia delega a decisão ao EstadoInstancia atual.", diagram="estados_slides",
         note="Seguir o diagrama: cadastro começa em PROVISIONANDO. Confirmar leva a ATIVA; parar leva a PARADA; iniciar retorna a ATIVA. ATIVA e PARADA podem encerrar. ENCERRADA é terminal. Ações não desenhadas são bloqueadas antes de chamar o provedor. As regras são didáticas e não representam todo o ciclo OCI."),
    dict(kicker="04 / ARQUITETURA", title="Responsabilidades conectadas por contratos",
         subtitle="A composição fica em Main; as regras ficam no domínio.", diagram="arquitetura_slides",
         note="Identificar Main, GerenciadorInstancias, Instancia e os States. Apontar ProvedorNuvem e PublicadorEventos como contratos. Main escolhe as implementações. Gerenciador armazena registros em memória para manter o protótipo simples. Não há SDK Oracle dentro do domínio."),
    dict(kicker="05 / OBSERVER", title="Uma transição confirmada, três reações",
         subtitle="Painel · notificação local · auditoria da sessão.", diagram="observer_slides",
         note="Descrever a ordem: validar no State, executar provedor, confirmar estado, publicar evento, distribuir aos observers. O evento é imutável e inclui IDs, ação, estados e instante UTC. O cadastro não é uma transição. A auditoria guarda o evento, mesmo sem imprimir uma linha imediata no console."),
    dict(kicker="06 / CONFIABILIDADE", title="O ponto da falha determina a reação",
         subtitle="As regras de erro fazem parte da arquitetura.",
         bullets=["Ação inválida: bloqueia antes de qualquer operação.", "Provedor falha: mantém estado e não publica sucesso.", "Observer falha: registra o erro e continua com os demais.", "Sem retry automático; novas tentativas do operador são manuais."],
         callout="Evento e instância têm IDs para permitir rastreamento.",
         note="Mostrar a diferença entre uma operação principal que falha e uma reação que falha depois do sucesso. O protótipo opta por não desfazer uma transição confirmada. Para auditoria obrigatória em produção seria necessária persistência e entrega confiável. Os testes forçam duas falhas de consumidor para verificar esse comportamento."),
    dict(kicker="07 / SOLID", title="Princípios com evidência no código",
         subtitle="As decisões reduzem o impacto das mudanças.",
         bullets=["SRP: estado, provedor e reações têm papéis separados.", "OCP: novo observer entra por implementação e inscrição.", "LSP: estados e provedores respeitam contratos explícitos.", "ISP: interfaces pequenas para cada responsabilidade.", "DIP: provedor, publicação e relógio são injetados."],
         note="Explicar que OCP não significa que nenhuma linha possa mudar: adicionar um State pode alterar predecessores. LSP permite ações inválidas porque o contrato já prevê rejeição; um provedor não pode retornar sucesso antes da conclusão prometida. A ligação concreta é feita em Main, sem framework de injeção."),
    dict(kicker="08 / CLEAN CODE", title="O fluxo central revela a intenção",
         subtitle="Validar → executar → confirmar → publicar.",
         code="EstadoInstancia destino = estado.proximo(acao);\nprovedor.executar(id, acao);\nString anterior = estado.nome();\nestado = destino;\neventos.publicar(new EventoTransicao(\n    UUID.randomUUID(), id, nome, acao,\n    anterior, estado.nome(), relogio.instant()));",
         callout="Trecho de Instancia.executar; métodos coesos e sem regra de status no menu.",
         note="Apontar a linha que delega ao State, a chamada do provedor e o evento depois do estado confirmado. O método completo também valida ação nula. Mostrar que não há chamadas diretas do domínio para painel, aviso e auditoria. Records e cópias imutáveis protegem dados expostos."),
    dict(kicker="09 / DEMONSTRAÇÃO", title="Um ciclo completo, incluindo uma falha",
         subtitle="Executar: .\\executar.bat -Modo Demo",
         bullets=["Bloquear início antes da confirmação do provisionamento.", "Confirmar, parar e observar as reações automáticas.", "Simular falha ao iniciar: a máquina continua PARADA.", "Tentar novamente, encerrar e bloquear novo início.", "Consultar as quatro transições confirmadas no histórico."],
         note="Executar a demonstração e acompanhar o console. O aviso local não envia e-mail. Mostrar o estado preservado após erro e os quatro registros da auditoria. Se o terminal não estiver aberto na pasta do projeto, navegar antes. O script encontra o JDK portátil nesta máquina; em outra máquina, exige JDK 17 ou superior."),
    dict(kicker="10 / VERIFICAÇÃO", title="18 testes aprovados. Zero falhas.",
         subtitle="Compilação com Java 17, avisos tratados como erro.",
         bullets=["Matriz completa com 16 combinações de estado e ação.", "Operações inválidas sem efeitos externos.", "Falha de provedor e isolamento de falhas dos observers.", "Inscrição, remoção e proteção das coleções.", "Ciclo automático e fluxo de menu verificados."],
         callout="Evidências reais disponíveis na pasta evidencias/.",
         note="Mostrar testes.txt e, se houver tempo, executar -Modo Testes. Os avisos de falha de observer são intencionais e fazem parte dos testes; não são falhas da suíte. A suíte executável usa apenas Java e gera saída não zero se uma verificação falhar. Nenhum teste usa uma conta Oracle."),
    dict(kicker="11 / LIMITES E EVOLUÇÃO", title="Um protótipo demonstrável e um próximo passo claro",
         subtitle="O domínio está organizado para evoluir com decisões explícitas.",
         bullets=["Hoje: console, simulação síncrona e dados em memória.", "Próximo passo: Adapter OCI com confirmação remota.", "Depois: persistência, autorização e entrega confiável de eventos.", "Entrega: código, demonstração, testes e documentação."],
         callout="State organiza o comportamento. Observer comunica a mudança.",
         note="Concluir reforçando a separação de responsabilidades. Não há implantação, cobrança, SDK ou credenciais nesta entrega. Uma chamada real assíncrona exige adaptar o contrato e incluir estados intermediários/reconciliação; não basta substituir uma impressão por HTTP. Referências: os dois PDFs fornecidos e documentação Oracle oficial de instâncias, início, parada e encerramento, listada no relatório."),
    dict(kicker="12 / REFERÊNCIAS", title="Materiais que fundamentam a proposta",
         subtitle="Conceitos da aula e contexto técnico oficial.",
         bullets=["PDF: Padrões de Projeto, SOLID e Clean Code — 97 páginas.", "PDF: Observer + State em um jogo Java — 12 páginas.", "Oracle: Working with Instances; Starting; Stopping; Terminating an Instance.", "Links e mapeamento de páginas estão no relatório técnico."],
         callout="Documentação Oracle consultada em 02 de dezembro de 2026.",
         note="Referências completas: https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/instances.htm ; https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/restartinginstance-start-instance.htm ; https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/restartinginstance-stop-instance.htm ; https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/terminatinginstance.htm . As fontes Oracle sustentam o contexto do domínio; o ciclo simplificado é decisão do projeto."),
]


prs = Presentation()
prs.slide_width = Inches(13.3333)
prs.slide_height = Inches(7.5)
prs.core_properties.title = "Cloud-Oracle — Grupo 06"
prs.core_properties.author = "Naiara Pazzola; Vinícius Trigueiro Ribau Fernandes"


def ppt_rect(slide, x, y, w, h, color):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor.from_string(color)
    s.line.fill.background()
    SubElement(s._element.spPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst")
    return s


def ppt_text(slide, text, x, y, w, h, size=24, color=INK, bold=False, font="Arial"):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(text.split("\n")):
        paragraph = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        paragraph.text = line
        paragraph.font.name = font
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = RGBColor.from_string(color)
        paragraph.space_after = Pt(8)
    return shape


slides_pdf = canvas.Canvas(str(OUT / "Apresentacao_Cloud_Oracle_Grupo_06.pdf"), pagesize=(960, 540))
slides_pdf.setTitle("Cloud-Oracle — Apresentação do Grupo 06")
slides_pdf.setAuthor(MEMBERS)


def pdf_text(text, x, y, w, size=24, color=INK, bold=False, font=None):
    style = ParagraphStyle("Slide", fontName=font or ("ArialBold" if bold else "Arial"),
                           fontSize=size, leading=size * 1.28, textColor=c(color))
    par = Paragraph(escape(text).replace("\n", "<br/>"), style)
    _, height = par.wrap(w, 500)
    par.drawOn(slides_pdf, x, 540 - y - height)
    return height


for index, spec in enumerate(SLIDES):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    cover = index == 0
    background = NAVY if cover else WHITE
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(background)
    slides_pdf.setFillColor(c(background))
    slides_pdf.rect(0, 0, 960, 540, fill=1, stroke=0)
    ppt_rect(slide, 0, 0, 13.3333, .1, ACCENT)
    slides_pdf.setFillColor(c(ACCENT))
    slides_pdf.rect(0, 533, 960, 7, fill=1, stroke=0)
    fore = WHITE if cover else NAVY
    ppt_text(slide, spec["kicker"], .65, .42, 12, .35, 12, "F1A595" if cover else TEAL, True)
    pdf_text(spec["kicker"], 47, 30, 865, 10, "F1A595" if cover else TEAL, True)
    ppt_text(slide, spec["title"], .65, .95, 12.1, .95, 43 if cover else 30, fore, True)
    pdf_text(spec["title"], 47, 70, 868, 35 if cover else 25, fore, True)
    ppt_text(slide, spec["subtitle"], .65, 1.85, 12, .82, 25 if cover else 19, "D1E1E8" if cover else MUTED)
    pdf_text(spec["subtitle"], 47, 136, 860, 20 if cover else 16, "D1E1E8" if cover else MUTED)
    if "diagram" in spec:
        drawing = DRAWINGS[spec["diagram"]]
        max_w, max_h = 11.95, 3.9
        scale = min(max_w / drawing.width, max_h / drawing.height)
        iw, ih = drawing.width * scale, drawing.height * scale
        left = (13.3333 - iw) / 2
        slide.shapes.add_picture(str(DIAGRAMS / (spec["diagram"] + ".png")), Inches(left), Inches(2.57),
                                 width=Inches(iw), height=Inches(ih))
        pdf_scale = min(860 / drawing.width, 280 / drawing.height)
        slides_pdf.saveState()
        slides_pdf.translate((960 - drawing.width * pdf_scale) / 2, 68)
        slides_pdf.scale(pdf_scale, pdf_scale)
        renderPDF.draw(drawing, slides_pdf, 0, 0)
        slides_pdf.restoreState()
    elif "code" in spec:
        ppt_rect(slide, .65, 2.7, 12, 3.35, PALE)
        ppt_text(slide, spec["code"], .95, 2.95, 11.4, 2.9, 19, INK, font="Consolas")
        slides_pdf.setFillColor(c(PALE))
        slides_pdf.rect(47, 104, 865, 231, fill=1, stroke=0)
        slides_pdf.setFillColor(c(INK))
        slides_pdf.setFont("Mono", 15)
        for line_number, line in enumerate(spec["code"].splitlines()):
            slides_pdf.drawString(68, 308 - line_number * 25, line)
    else:
        bullets = spec["bullets"]
        for i, text in enumerate(bullets):
            y = 3.1 + i * .62 if cover else 2.9 + i * .61
            ppt_rect(slide, .69, y + .12, .08, .08, "F1A595" if cover else ACCENT)
            ppt_text(slide, text, .98, y, 11.6, .55, 21 if cover else 21,
                     WHITE if cover else INK)
            pdf_y = y * 72
            slides_pdf.setFillColor(c("F1A595" if cover else ACCENT))
            slides_pdf.rect(50, 540 - pdf_y - 14, 5, 5, fill=1, stroke=0)
            pdf_text(text, 71, pdf_y, 830, 17, WHITE if cover else INK)
    if "callout" in spec:
        ppt_rect(slide, .65, 6.35, 12, .48, PALE)
        ppt_text(slide, spec["callout"], .85, 6.43, 11.6, .3, 13, TEAL, True)
        slides_pdf.setFillColor(c(PALE))
        slides_pdf.rect(47, 48, 865, 35, fill=1, stroke=0)
        pdf_text(spec["callout"], 61, 465, 835, 11, TEAL, True)
    ppt_text(slide, "CLOUD-ORACLE · GRUPO 06 · PROPOSTA ACADÊMICA", .65, 7.08, 11, .2, 9,
             "D1E1E8" if cover else MUTED)
    ppt_text(slide, f"{index + 1:02d}", 12.1, 7.08, .55, .2, 10, "D1E1E8" if cover else MUTED)
    pdf_text("CLOUD-ORACLE · GRUPO 06 · PROPOSTA ACADÊMICA", 47, 510, 820, 8,
             "D1E1E8" if cover else MUTED)
    pdf_text(f"{index + 1:02d}", 880, 510, 40, 9, "D1E1E8" if cover else MUTED)
    slide.notes_slide.notes_text_frame.text = spec["note"]
    slides_pdf.showPage()
slides_pdf.save()
prs.save(OUT / "Apresentacao_Cloud_Oracle_Grupo_06.pptx")

(OUT / "cadastro_grupo_06.csv").write_text(
    "Grupo;Participante 1;Participante 2;Área de negócio sugerida;Tema / Sistema;Observação\n"
    "06;Naiara Pazzola;Vinícius Trigueiro Ribau Fernandes;Computação em nuvem / infraestrutura de TI;"
    "Cloud-Oracle;Protótipo Java com State e Observer. Escopo proposto e simulação local. Área depende das opções da planilha.\n",
    encoding="utf-8-sig")

for path in sorted(OUT.glob("*.pdf")):
    with pymupdf.open(path) as document:
        print(path.name, "—", document.page_count, "páginas")
print("DOCX, PPTX, PDF, diagramas e cadastro gerados em", OUT)
