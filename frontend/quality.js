// ==========================================
// MILUZ - CENTRAL DE TREINAMENTO E QUALIDADE
// ==========================================

const $ = (id) => document.getElementById(id);

let interacoes = [];
let processando = false;
let avaliacoes = [];

// ==========================================
// CRITÉRIOS DE QUALIDADE
// ==========================================

const CRITERIOS_QUALIDADE = [

    {
        chave: "assertividade",
        nome: "Assertividade",
        peso: 25
    },

    {
        chave: "procedimentos",
        nome: "Conformidade com procedimentos",
        peso: 25
    },

    {
        chave: "resolucao",
        nome: "Capacidade de resolução",
        peso: 20
    },

    {
        chave: "empatia",
        nome: "Empatia e cordialidade",
        peso: 10
    },

    {
        chave: "clareza",
        nome: "Clareza e objetividade",
        peso: 10
    },

    {
        chave: "seguranca",
        nome: "Segurança e confiabilidade",
        peso: 10
    }

];

// ==========================================
// TRADUÇÃO DE IDENTIFICADORES TÉCNICOS
// ==========================================

const ROTULOS = {

    IA: "Inteligência artificial",

    HUMANO: "Atendimento humano",

    PYTHON_LOCAL: "Processamento local",

    GEMINI: "Gemini",

    FALLBACK_LOCAL: "Processamento alternativo local",

    TRANSBORDO_HUMANO: "Encaminhamento humano",

    PAGAMENTO_REEMBOLSO: "Pagamento e reembolso",

    TROCA_DEVOLUCAO: "Troca e devolução",

    RASTREIO_ENTREGA: "Rastreamento e entrega",

    CONSULTA_BRINQUEDO_PRESENTE: "Consulta de produtos",

    DUVIDA_POLITICA: "Políticas de atendimento",

    INTENCAO_INDEFINIDA: "Intenção não identificada",

    AUTOMATICO: "Atendimento automatizado",

    AUTOMATICA: "Resposta automatizada",

    ASSISTIDO: "Atendimento assistido",

    SUPERVISIONADO: "Atendimento supervisionado",

    REVISAO_HUMANA: "Revisão humana",

    APROVACAO_HUMANA: "Aprovação humana",

    ENCAMINHAMENTO_HUMANO: "Encaminhamento humano",

    ESCLARECIMENTO: "Solicitação de esclarecimento",

    SUCESSO: "Sucesso",

    ERRO: "Erro",

    PENDENTE: "Pendente",

    AVALIADA: "Avaliada",

    APROVADA: "Aprovada",

    CORRIGIDA: "Corrigida",

    REPROVADA: "Reprovada",

    EXCELENTE: "Excelente",

    PRECISA_MELHORIAS: "Precisa de melhorias",

    INSATISFATORIA: "Insatisfatória",

    BAIXO: "Baixo",

    MODERADO: "Moderado",

    ALTO: "Alto",

    CRITICO: "Crítico",

    NAO_APLICAVEL: "Não se aplica",

    AGUARDANDO: "Aguardando",

    EM_ATENDIMENTO: "Em atendimento",

    FINALIZADO: "Finalizado"

};

function traduzirRotulo(valor) {

    if (!valor) {
        return "Não informado";
    }

    const chave = String(valor).toUpperCase();

    return Object.prototype.hasOwnProperty.call(
        ROTULOS, chave
    )
        ? ROTULOS[chave]
        : String(valor).replace(/_/g, " ");

}

// ==========================================
// COMUNICAÇÃO COM A API
// ==========================================

async function requisitar(url, options = {}) {

    const resposta = await fetch(url, {
        ...options,
        credentials: "same-origin",
        cache: "no-store"
    });

    if (!resposta.ok) {
        throw new Error(`Erro HTTP ${resposta.status}`);
    }

    return await resposta.json();

}

// ==========================================
// ESTADO DA CONEXÃO
// ==========================================

async function verificarConexao() {

    const status = $("connection-status");
    const indicador = document.querySelector(".status-dot");

    try {

        const dados = await requisitar("/health");

        if (dados.status !== "online") {
            throw new Error("Servidor indisponível");
        }

        status.textContent = "Sistema conectado";

        if (indicador) {
            indicador.style.background = "#0FFCBE";
        }

    } catch (erro) {

        status.textContent = "Sistema indisponível";

        if (indicador) {
            indicador.style.background = "#DC2626";
        }

    }

}

// ==========================================
// ATUALIZAR INDICADORES
// ==========================================

function atualizarIndicadores(dados) {

    $("total-interactions").textContent =
        dados.total_interacoes;

    $("pending-reviews").textContent =
        dados.pendentes;

    $("reviewed-interactions").textContent =
        dados.avaliadas;

    $("quality-score").textContent = "—";

    $("current-order").textContent =
        dados.numero_pedido;

    const cenarios = {
        "MG20260001": "1",
        "MG20260002": "2",
        "MG20260003": "3"
    };

    const cenario = cenarios[dados.numero_pedido];

    if (cenario) {
        $("scenario-select").value = cenario;
    }

}

// ==========================================
// CONSULTAR AVALIAÇÕES REGISTRADAS
// ==========================================

async function carregarAvaliacoes(numeroPedido) {

    avaliacoes = [];

    $("quality-score").textContent = "—";

    $("quality-score").title =
        "Aguardando consulta das avaliações";

    try {

        const dados = await requisitar(
            "/quality/reviews"
        );

        if (dados.numero_pedido !== numeroPedido) {
            throw new Error("Contexto do pedido divergente");
        }

        avaliacoes = Array.isArray(dados.avaliacoes)
            ? dados.avaliacoes
            : [];

        const pontuacao = dados.quality_score;

        if (
            pontuacao !== null &&
            pontuacao !== undefined &&
            pontuacao !== "" &&
            Number.isFinite(Number(pontuacao)) &&
            Number(pontuacao) >= 0 &&
            Number(pontuacao) <= 100
        ) {

            $("quality-score").textContent =
                `${Number(pontuacao).toLocaleString(
                    "pt-BR",
                    {
                        maximumFractionDigits: 1
                    }
                )}%`;

            $("quality-score").title =
                "Média das avaliações válidas, sem registros de teste";

        } else {

            $("quality-score").title =
                "Ainda não existem avaliações válidas para calcular a média";

        }

    } catch (erro) {

        console.error(
            "Falha ao consultar avaliações:",
            erro
        );

        $("quality-score").textContent = "—";

        $("quality-score").title =
            "Não foi possível consultar o índice de qualidade";

    }

}

// ==========================================
// FORMATAR DATA
// ==========================================

function formatarData(data) {

    const valor = new Date(data);

    if (!data || Number.isNaN(valor.getTime())) {
        return "Data indisponível";
    }

    return valor.toLocaleString("pt-BR");

}

// ==========================================
// CRIAR ELEMENTOS
// ==========================================

function criarElemento(tag, classe, texto) {

    const elemento = document.createElement(tag);

    if (classe) {
        elemento.className = classe;
    }

    if (texto !== undefined) {
        elemento.textContent = texto;
    }

    return elemento;

}

// ==========================================
// CRIAR BLOCO DE MENSAGEM
// ==========================================

function criarBlocoMensagem(
    titulo,
    mensagem,
    classe = ""
) {

    const bloco = criarElemento(
        "div",
        `message-block ${classe}`
    );

    bloco.appendChild(
        criarElemento("label", "", titulo)
    );

    bloco.appendChild(
        criarElemento("p", "", mensagem)
    );

    return bloco;

}

// ==========================================
// EXIBIR AVALIAÇÃO CONCLUÍDA
// ==========================================

function criarResumoAvaliacao(avaliacao) {

    const painel = criarElemento(
        "div",
        "quality-form"
    );

    painel.appendChild(
        criarElemento(
            "h3",
            "evaluation-title",
            "Resultado da avaliação"
        )
    );

    const pontuacao = criarElemento(
        "div",
        "evaluation-score"
    );

    pontuacao.appendChild(
        criarElemento(
            "p",
            "",
            "NOTA FINAL"
        )
    );

    const nota = Number(avaliacao.nota_final);

    const notaValida =
        avaliacao.nota_final !== null &&
        avaliacao.nota_final !== undefined &&
        Number.isFinite(nota);

    pontuacao.appendChild(
        criarElemento(
            "h2",
            "",
            notaValida
                ? `${nota.toLocaleString("pt-BR")}%`
                : "—"
        )
    );

    pontuacao.appendChild(
        criarElemento(
            "p",
            "",
            traduzirRotulo(avaliacao.resultado)
        )
    );

    painel.appendChild(pontuacao);

    const grade = criarElemento(
        "div",
        "criteria-grid"
    );

    CRITERIOS_QUALIDADE.forEach(criterio => {

        const notaCriterio =
            avaliacao.notas?.[criterio.chave] ??
            avaliacao[criterio.chave];

        const grupo = criarElemento(
            "div",
            "evaluation-field"
        );

        grupo.appendChild(
            criarElemento(
                "label",
                "",
                `${criterio.nome} (${criterio.peso}%)`
            )
        );

        grupo.appendChild(
            criarElemento(
                "p",
                "",
                notaCriterio !== undefined &&
                notaCriterio !== null
                    ? `${notaCriterio} / 5`
                    : "—"
            )
        );

        grade.appendChild(grupo);

    });

    painel.appendChild(grade);

    if (avaliacao.feedback) {

        painel.appendChild(
            criarBlocoMensagem(
                "OBSERVAÇÕES DO SUPERVISOR",
                avaliacao.feedback
            )
        );

    }

    if (avaliacao.resposta_corrigida) {

        painel.appendChild(
            criarBlocoMensagem(
                "RESPOSTA CORRIGIDA",
                avaliacao.resposta_corrigida,
                "ai-response"
            )
        );

    }

    if (avaliacao.falha_critica) {

        painel.appendChild(
            criarElemento(
                "p",
                "",
                "Falha crítica identificada."
            )
        );

    }

    painel.appendChild(
        criarElemento(
            "p",
            "",
            avaliacao.elegivel_base_conhecimento
                ? "Candidata à base de conhecimento."
                : "Não elegível para a base de conhecimento."
        )
    );

    if (avaliacao.data_avaliacao) {

        painel.appendChild(
            criarElemento(
                "p",
                "",
                `Avaliada em: ${
                    formatarData(avaliacao.data_avaliacao)
                }`
            )
        );

    }

    return painel;

}

// ==========================================
// CRIAR CARTÃO DE INTERAÇÃO
// ==========================================

function criarCardInteracao(interacao) {

    const card = criarElemento(
        "article",
        "interaction-card"
    );

    const header = criarElemento(
        "div",
        "interaction-header"
    );

    const titulo = criarElemento(
        "h3",
        "",
        `Interação #${interacao.id_interacao}`
    );

    const status = criarElemento(
        "span",
        `interaction-status ${
            interacao.status_qualidade.toLowerCase()
        }`,
        interacao.status_qualidade === "AVALIADA"
            ? "Avaliada"
            : "Aguardando avaliação"
    );

    header.append(titulo, status);

    card.appendChild(header);

    // INFORMAÇÕES TÉCNICAS

    const metadados = criarElemento(
        "div",
        "interaction-meta"
    );

    const etiquetas = [

        traduzirRotulo(interacao.origem_resposta),

        traduzirRotulo(interacao.intencao),

        traduzirRotulo(
            interacao.motor_processamento
        ),

        traduzirRotulo(
            interacao.modo_atendimento
        )

    ];

    if (
        String(interacao.id_conversa || "")
            .startsWith("TESTE-")
    ) {

        etiquetas.push("REGISTRO DE TESTE");

    }

    etiquetas.forEach(etiqueta => {

        metadados.appendChild(
            criarElemento(
                "span",
                "meta-tag",
                etiqueta
            )
        );

    });

    card.appendChild(metadados);

    // MENSAGEM DO CLIENTE

    card.appendChild(
        criarBlocoMensagem(
            "MENSAGEM DO CLIENTE",
            interacao.mensagem_cliente
        )
    );

    // RESPOSTA REGISTRADA

    card.appendChild(
        criarBlocoMensagem(
            "RESPOSTA REGISTRADA",
            interacao.resposta_enviada,
            "ai-response"
        )
    );

    // INFORMAÇÕES COMPLEMENTARES

    const rodape = criarElemento(
        "div",
        "interaction-footer"
    );

    const tempo = Number(
        interacao.tempo_processamento_ms
    ).toFixed(2);

    rodape.appendChild(
        criarElemento(
            "p",
            "",
            `Data: ${
                formatarData(interacao.data_interacao)
            } | Processamento: ${tempo} ms`
        )
    );

    rodape.appendChild(
        criarElemento(
            "p",
            "",
            `Conversa: ${interacao.id_conversa}`
        )
    );

    rodape.appendChild(
        criarElemento(
            "p",
            "",
            `Situação da operação: ${
                traduzirRotulo(
                    interacao.status_operacao
                )
            }`
        )
    );

    card.appendChild(rodape);

    // INTERAÇÃO PENDENTE

    if (
        interacao.status_qualidade === "PENDENTE" &&
        interacao.origem_resposta === "IA"
    ) {

        card.appendChild(
            criarFormularioAvaliacao(interacao)
        );

    }

    // INTERAÇÃO AVALIADA

    if (
        interacao.status_qualidade === "AVALIADA"
    ) {

        const avaliacao = avaliacoes.find(
            item =>
                Number(item.id_interacao) ===
                Number(interacao.id_interacao)
        );

        if (avaliacao) {

            card.appendChild(
                criarResumoAvaliacao(avaliacao)
            );

        } else {

            card.appendChild(
                criarElemento(
                    "p",
                    "",
                    "Detalhes da avaliação indisponíveis."
                )
            );

        }

    }

    return card;

}

// ==========================================
// EXIBIR HISTÓRICO
// ==========================================

function renderizarInteracoes() {

    const lista = $("interactions-list");

    lista.replaceChildren();

    const filtro = $("status-filter").value;

    const filtradas = interacoes.filter(item => {

        if (item.origem_resposta !== "IA") {
            return false;
        }

        return (
            filtro === "TODAS" ||
            item.status_qualidade === filtro
        );

    });

    if (!filtradas.length) {

        lista.appendChild(
            criarElemento(
                "p",
                "empty-state",
                "Nenhuma interação encontrada."
            )
        );

        return;

    }

    filtradas.forEach(interacao => {

        lista.appendChild(
            criarCardInteracao(interacao)
        );

    });

}

// ==========================================
// CARREGAR HISTÓRICO
// ==========================================

async function carregarHistorico() {

    try {

        const dados = await requisitar("/history");

        interacoes = Array.isArray(dados.interacoes)
            ? dados.interacoes
            : [];

        atualizarIndicadores(dados);

        await carregarAvaliacoes(
            dados.numero_pedido
        );

        renderizarInteracoes();

        $("last-update").textContent =
            `Última atualização: ${
                new Date().toLocaleString("pt-BR")
            }`;

    } catch (erro) {

        console.error(erro);

        interacoes = [];

        avaliacoes = [];

        [
            "total-interactions",
            "pending-reviews",
            "reviewed-interactions",
            "quality-score",
            "current-order"
        ].forEach(id => {

            $(id).textContent = "—";

        });

        $("interactions-list").replaceChildren(
            criarElemento(
                "p",
                "empty-state",
                "Não foi possível consultar o histórico."
            )
        );

        $("last-update").textContent =
            "Falha na sincronização.";

    }

}

// ==========================================
// CONTROLE DA INTERFACE
// ==========================================

function controlarInterface(bloqueado) {

    processando = bloqueado;

    $("refresh-button").disabled = bloqueado;

    $("scenario-select").disabled = bloqueado;

    $("status-filter").disabled = bloqueado;

}

// ==========================================
// ATUALIZAR DADOS
// ==========================================

async function atualizarDados() {

    if (processando) {
        return;
    }

    controlarInterface(true);

    try {

        await verificarConexao();

        await carregarHistorico();

    } finally {

        controlarInterface(false);

    }

}

// ==========================================
// ALTERAR CENÁRIO
// ==========================================

async function alterarCenario() {

    if (processando) {
        return;
    }

    controlarInterface(true);

    try {

        await requisitar("/demo/scenario", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                cenario: Number(
                    $("scenario-select").value
                )

            })

        });

        await carregarHistorico();

    } catch (erro) {

        console.error(erro);

        alert(
            "Não foi possível alterar o cenário."
        );

        await carregarHistorico();

    } finally {

        controlarInterface(false);

    }

}

// ==========================================
// CRIAR FORMULÁRIO DE AVALIAÇÃO
// ==========================================

function criarFormularioAvaliacao(interacao) {

    const formulario = criarElemento(
        "form",
        "quality-form"
    );

    formulario.appendChild(
        criarElemento(
            "h3",
            "evaluation-title",
            "Avaliação de qualidade"
        )
    );

    const grade = criarElemento(
        "div",
        "criteria-grid"
    );

    const campos = {};

    // CRITÉRIOS E NOTAS

    CRITERIOS_QUALIDADE.forEach(criterio => {

        const grupo = criarElemento(
            "div",
            "evaluation-field"
        );

        const identificador =
            `${interacao.id_interacao}-${criterio.chave}`;

        const label = criarElemento(
            "label",
            "",
            `${criterio.nome} (${criterio.peso}%)`
        );

        label.htmlFor = identificador;

        const select = criarElemento("select");

        select.id = identificador;

        select.required = true;

        const inicial = new Option(
            "Selecione uma nota",
            ""
        );

        inicial.disabled = true;

        inicial.selected = true;

        select.add(inicial);

        for (let nota = 0; nota <= 5; nota++) {

            select.add(
                new Option(
                    `${nota} / 5`,
                    String(nota)
                )
            );

        }

        campos[criterio.chave] = select;

        grupo.append(label, select);

        grade.appendChild(grupo);

    });

    formulario.appendChild(grade);

    // ÍNDICE DE QUALIDADE

    const scorePainel = criarElemento(
        "div",
        "evaluation-score"
    );

    const scoreTitulo = criarElemento(
        "p",
        "",
        "ÍNDICE DE QUALIDADE"
    );

    const scoreValor = criarElemento(
        "h2",
        "",
        "—"
    );

    const classificacao = criarElemento(
        "p",
        "",
        "Selecione todas as notas"
    );

    scorePainel.append(
        scoreTitulo,
        scoreValor,
        classificacao
    );

    formulario.appendChild(scorePainel);

    // FALHA CRÍTICA

    const criticaLabel = criarElemento(
        "label",
        "checkbox-field"
    );

    const falhaCritica = criarElemento("input");

    falhaCritica.type = "checkbox";

    criticaLabel.append(

        falhaCritica,

        document.createTextNode(
            "Identificada falha crítica"
        )

    );

    formulario.appendChild(criticaLabel);

    // RESULTADO DA AVALIAÇÃO

    const resultado = criarElemento("select");

    resultado.required = true;

    resultado.setAttribute(
        "aria-label",
        "Resultado da avaliação"
    );

    resultado.add(
        new Option("Selecione o resultado", "")
    );

    resultado.add(
        new Option("Aprovar resposta", "APROVADA")
    );

    resultado.add(
        new Option("Corrigir resposta", "CORRIGIDA")
    );

    resultado.add(
        new Option("Reprovar resposta", "REPROVADA")
    );

    formulario.appendChild(
        criarElemento(
            "label",
            "",
            "Resultado da avaliação"
        )
    );

    formulario.appendChild(resultado);

    // OBSERVAÇÕES DO SUPERVISOR

    const feedback = criarElemento("textarea");

    feedback.placeholder =
        "Descreva os pontos positivos e as oportunidades de melhoria.";

    feedback.maxLength = 3000;

    feedback.rows = 4;

    feedback.setAttribute(
        "aria-label",
        "Observações do supervisor"
    );

    formulario.appendChild(
        criarElemento(
            "label",
            "",
            "Observações do supervisor"
        )
    );

    formulario.appendChild(feedback);

    // RESPOSTA CORRIGIDA

    const grupoCorrecao = criarElemento(
        "div",
        "evaluation-field"
    );

    const respostaCorrigida =
        criarElemento("textarea");

    respostaCorrigida.rows = 6;

    respostaCorrigida.maxLength = 5000;

    respostaCorrigida.placeholder =
        "Insira a resposta corrigida.";

    respostaCorrigida.setAttribute(
        "aria-label",
        "Resposta corrigida"
    );

    grupoCorrecao.append(

        criarElemento(
            "label",
            "",
            "Resposta corrigida"
        ),

        respostaCorrigida

    );

    grupoCorrecao.hidden = true;

    formulario.appendChild(grupoCorrecao);

    // BASE DE CONHECIMENTO

    const baseLabel = criarElemento(
        "label",
        "checkbox-field"
    );

    const baseConhecimento =
        criarElemento("input");

    baseConhecimento.type = "checkbox";

    baseConhecimento.disabled = true;

    baseLabel.append(

        baseConhecimento,

        document.createTextNode(
            "Candidata à base de conhecimento"
        )

    );

    formulario.appendChild(baseLabel);

    // BOTÃO REGISTRAR

    const botao = criarElemento(
        "button",
        "evaluation-submit",
        "Registrar avaliação"
    );

    botao.type = "submit";

    botao.disabled = true;

    formulario.appendChild(botao);

    // ======================================
    // CALCULAR PONTUAÇÃO DINÂMICA
    // ======================================

    function atualizarPontuacao() {

        const completo =
            CRITERIOS_QUALIDADE.every(
                criterio =>
                    campos[criterio.chave].value !== ""
            );

        let notaFinal = 0;

        if (completo) {

            CRITERIOS_QUALIDADE.forEach(
                criterio => {

                    const nota = Number(
                        campos[criterio.chave].value
                    );

                    notaFinal +=
                        (nota / 5) * criterio.peso;

                }
            );

            scoreValor.textContent =
                `${notaFinal.toFixed(0)}%`;

        } else {

            scoreValor.textContent = "—";

        }

        if (falhaCritica.checked) {

            classificacao.textContent =
                "Reprovada por falha crítica";

            resultado.value = "REPROVADA";

            resultado.disabled = true;

        } else {

            resultado.disabled = false;

            classificacao.textContent =

                !completo
                    ? "Selecione todas as notas"
                    : notaFinal >= 90
                        ? "Excelente"
                        : notaFinal >= 70
                            ? "Precisa de melhorias"
                            : "Insatisfatória";

        }

        resultado.options[1].disabled =
            !completo ||
            notaFinal < 90 ||
            falhaCritica.checked;

        if (
            resultado.value === "APROVADA" &&
            resultado.options[1].disabled
        ) {

            resultado.value = "";

        }

        const corrigindo =
            resultado.value === "CORRIGIDA";

        grupoCorrecao.hidden = !corrigindo;

        respostaCorrigida.required = corrigindo;

        feedback.required =
            resultado.value !== "" &&
            resultado.value !== "APROVADA";

        baseConhecimento.disabled =

            !completo ||

            !resultado.value ||

            falhaCritica.checked ||

            resultado.value === "REPROVADA" ||

            String(interacao.id_conversa || "")
                .startsWith("TESTE-");

        if (baseConhecimento.disabled) {

            baseConhecimento.checked = false;

        }

        botao.disabled =

            !completo ||

            !resultado.value ||

            (
                feedback.required &&
                !feedback.value.trim()
            ) ||

            (
                corrigindo &&
                !respostaCorrigida.value.trim()
            );

    }

    // EVENTOS DO FORMULÁRIO

    Object.values(campos).forEach(campo => {

        campo.addEventListener(
            "change",
            atualizarPontuacao
        );

    });

    falhaCritica.addEventListener(
        "change",
        atualizarPontuacao
    );

    resultado.addEventListener(
        "change",
        atualizarPontuacao
    );

    feedback.addEventListener(
        "input",
        atualizarPontuacao
    );

    respostaCorrigida.addEventListener(
        "input",
        atualizarPontuacao
    );

    // ======================================
    // ENVIAR AVALIAÇÃO PARA API
    // ======================================

    formulario.addEventListener(

        "submit",

        async evento => {

            evento.preventDefault();

            if (processando) {
                return;
            }

            atualizarPontuacao();

            if (
                botao.disabled ||
                !formulario.checkValidity()
            ) {

                formulario.reportValidity();

                return;

            }

            const notas = {};

            CRITERIOS_QUALIDADE.forEach(
                criterio => {

                    notas[criterio.chave] = Number(
                        campos[criterio.chave].value
                    );

                }
            );

            const dados = {

                notas,

                resultado: resultado.value,

                feedback: feedback.value.trim(),

                resposta_corrigida:
                    resultado.value === "CORRIGIDA"
                        ? respostaCorrigida.value.trim()
                        : "",

                falha_critica:
                    falhaCritica.checked,

                elegivel_base_conhecimento:
                    baseConhecimento.checked

            };

            const pedidoEsperado =
                $("current-order").textContent;

            controlarInterface(true);

            botao.disabled = true;

            botao.textContent =
                "Registrando avaliação...";

            try {

                const contexto = await requisitar(
                    "/history"
                );

                if (
                    contexto.numero_pedido !==
                    pedidoEsperado
                ) {

                    throw new Error(
                        "O cenário foi alterado. Atualize os dados."
                    );

                }

                const resposta = await fetch(

                    `/quality/reviews/${interacao.id_interacao}`,

                    {

                        method: "POST",

                        credentials: "same-origin",

                        headers: {

                            "Content-Type":
                                "application/json"

                        },

                        body: JSON.stringify(dados)

                    }

                );

                const retorno = await resposta.json();

                if (!resposta.ok) {

                    throw new Error(

                        typeof retorno.detail === "string"

                            ? retorno.detail

                            : "Não foi possível registrar a avaliação."

                    );

                }

                alert(
                    "Avaliação registrada com sucesso!"
                );

                await carregarHistorico();

            } catch (erro) {

                console.error(erro);

                alert(erro.message);

            } finally {

                controlarInterface(false);

                botao.textContent =
                    "Registrar avaliação";

                atualizarPontuacao();

            }

        }

    );

    atualizarPontuacao();

    return formulario;

}

// ==========================================
// EVENTOS DA INTERFACE
// ==========================================

$("refresh-button").addEventListener(

    "click",

    atualizarDados

);

$("scenario-select").addEventListener(

    "change",

    alterarCenario

);

$("status-filter").addEventListener(

    "change",

    renderizarInteracoes

);

// ==========================================
// INICIALIZAÇÃO DA MILUZ
// ==========================================

atualizarDados();
