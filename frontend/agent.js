// ==========================================
// MILUZ - AGENT ASSIST WORKSPACE
// ==========================================

const connectionStatus = document.getElementById("connection-status");
const currentOrder = document.getElementById("current-order");
const scenarioSelect = document.getElementById("scenario-select");
const statusFilter = document.getElementById("status-filter");
const suggestionsList = document.getElementById("suggestions-list");
const refreshButton = document.getElementById("refresh-button");
const lastUpdate = document.getElementById("last-update");

let sugestoes = [];
let processando = false;
let pedidoAtual = null;


// ==========================================
// COMUNICACAO COM FASTAPI
// ==========================================

async function requisitar(url, opcoes = {}) {

    const resposta = await fetch(url, {
        cache: "no-store",
        ...opcoes
    });

    const dados = await resposta.json();

    if (!resposta.ok) {

        throw new Error(
            typeof dados.detail === "string"
                ? dados.detail
                : "Erro na comunicação com o servidor."
        );

    }

    return dados;
}


// ==========================================
// STATUS DO BACKEND
// ==========================================

async function verificarConexao() {

    try {

        await requisitar("/health");

        connectionStatus.textContent = "Sistema conectado";
        connectionStatus.style.color = "#00876C";

    } catch (erro) {

        connectionStatus.textContent = "Sistema indisponível";
        connectionStatus.style.color = "#DC2626";

    }

}


// ==========================================
// INDICADORES
// ==========================================

function atualizarIndicadores(dados) {

    document.getElementById(
        "total-suggestions"
    ).textContent = dados.total_sugestoes;

    document.getElementById(
        "pending-suggestions"
    ).textContent = dados.pendentes;

    document.getElementById(
        "approved-suggestions"
    ).textContent = dados.aprovadas;

    document.getElementById(
        "edited-suggestions"
    ).textContent = dados.editadas;

    document.getElementById(
        "discarded-suggestions"
    ).textContent = dados.descartadas;

}


// ==========================================
// FUNCOES VISUAIS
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


function criarBloco(titulo, texto) {

    const bloco = criarElemento(
        "div",
        "suggestion-content"
    );

    const label = criarElemento(
        "strong",
        "",
        titulo
    );

    const conteudo = criarElemento(
        "p",
        "",
        texto || "Não informado"
    );

    bloco.append(label, conteudo);

    return bloco;
}


function formatarData(data) {

    if (!data) {
        return "Não registrado";
    }

    return new Date(data).toLocaleString("pt-BR");
}


// ==========================================
// CARD DE SUGESTAO
// ==========================================

function criarCardSugestao(sugestao) {

    const card = criarElemento(
        "article",
        "suggestion-card"
    );

    const cabecalho = criarElemento(
        "div",
        "suggestion-header"
    );

    const titulo = criarElemento(
        "h3",
        "",
        "Sugestão #" + sugestao.id_sugestao
    );

    const status = criarElemento(
        "span",
        "suggestion-status status-" +
        sugestao.status_sugestao.toLowerCase(),
        sugestao.status_sugestao
    );

    cabecalho.append(titulo, status);

    card.appendChild(cabecalho);

    card.appendChild(
        criarElemento(
            "p",
            "suggestion-meta",
            "Intenção: " + sugestao.intencao +
            " | Origem: " + sugestao.origem_sugestao +
            " | Risco: " + sugestao.nivel_risco
        )
    );

    card.appendChild(
        criarBloco(
            "Mensagem do consumidor",
            sugestao.mensagem_cliente
        )
    );

    card.appendChild(
        criarBloco(
            "Sugestão original da IA",
            sugestao.sugestao_original
        )
    );

    card.appendChild(
        criarBloco(
            "Avaliação de risco",
            sugestao.motivo_risco
        )
    );

    card.appendChild(
        criarElemento(
            "p",
            "suggestion-meta",
            "Criada em: " +
            formatarData(sugestao.data_criacao)
        )
    );


    // SUGESTOES JA REVISADAS

    if (sugestao.status_sugestao !== "PENDENTE") {

        card.appendChild(
            criarBloco(
                "Resposta final do atendente",
                sugestao.resposta_final ||
                "Nenhuma resposta aprovada."
            )
        );

        card.appendChild(
            criarBloco(
                "Feedback da revisão",
                sugestao.observacao_revisor ||
                "Sem observações."
            )
        );

        card.appendChild(
            criarElemento(
                "p",
                "suggestion-meta",
                "Revisada em: " +
                formatarData(sugestao.data_revisao)
            )
        );

        return card;

    }


    // SUGESTOES PENDENTES

    card.appendChild(
        criarElemento(
            "label",
            "",
            "Resposta do atendente"
        )
    );

    const respostaEditada = criarElemento(
        "textarea",
        ""
    );

    respostaEditada.value =
        sugestao.sugestao_original;

    respostaEditada.maxLength = 5000;

    card.appendChild(respostaEditada);

    card.appendChild(
        criarElemento(
            "label",
            "",
            "Observação para treinamento"
        )
    );

    const observacao = criarElemento(
        "textarea",
        ""
    );

    observacao.placeholder =
        "Informe o motivo da aprovação, correção ou descarte.";

    observacao.maxLength = 2000;

    card.appendChild(observacao);

    const acoes = criarElemento(
        "div",
        "suggestion-actions"
    );

    const aprovar = criarElemento(
        "button",
        "approve-button",
        "Aprovar"
    );

    const editar = criarElemento(
        "button",
        "",
        "Editar e aprovar"
    );

    const descartar = criarElemento(
        "button",
        "discard-button",
        "Descartar"
    );

    const pedidoEsperado = pedidoAtual;

    aprovar.onclick = () => {

        if (
            respostaEditada.value.trim() !==
            sugestao.sugestao_original.trim()
        ) {

            alert(
                "A resposta foi alterada. Utilize Editar e aprovar."
            );

            return;
        }

        revisarSugestao(
            sugestao.id_sugestao,
            "APROVAR",
            null,
            observacao.value,
            pedidoEsperado
        );

    };

    editar.onclick = () => revisarSugestao(
        sugestao.id_sugestao,
        "EDITAR",
        respostaEditada.value,
        observacao.value,
        pedidoEsperado
    );

    descartar.onclick = () => {

        if (!observacao.value.trim()) {

            alert("Informe o motivo do descarte.");
            return;

        }

        if (confirm("Deseja descartar esta sugestão?")) {

            revisarSugestao(
                sugestao.id_sugestao,
                "DESCARTAR",
                null,
                observacao.value,
                pedidoEsperado
            );

        }

    };

    acoes.append(aprovar, editar, descartar);

    card.appendChild(acoes);

    return card;

}


// ==========================================
// FILTRO DE SUGESTOES
// ==========================================

function renderizarSugestoes() {

    const filtro = statusFilter.value;

    const filtradas = sugestoes.filter(item =>
        filtro === "TODAS" ||
        item.status_sugestao === filtro
    );

    suggestionsList.replaceChildren();

    if (filtradas.length === 0) {

        suggestionsList.appendChild(
            criarElemento(
                "div",
                "empty-state",
                "Nenhuma sugestão encontrada."
            )
        );

        return;

    }

    filtradas.forEach(sugestao => {

        suggestionsList.appendChild(
            criarCardSugestao(sugestao)
        );

    });

}


// ==========================================
// CARREGAR SUGESTOES
// ==========================================

async function carregarSugestoes() {

    try {

        const dados = await requisitar(
            "/suggestions"
        );

        pedidoAtual = dados.numero_pedido;

        currentOrder.textContent = pedidoAtual;

        const cenarios = {
            MG20260001: "1",
            MG20260002: "2",
            MG20260003: "3"
        };

        scenarioSelect.value =
            cenarios[pedidoAtual] || "";

        sugestoes = dados.sugestoes || [];

        atualizarIndicadores(dados);
        atualizarFeedback(dados);
        renderizarSugestoes();

        lastUpdate.textContent =
            "Última atualização: " +
            new Date().toLocaleTimeString("pt-BR");

    } catch (erro) {

        pedidoAtual = null;
        sugestoes = [];

        currentOrder.textContent =
            "Pedido indisponível";

        suggestionsList.replaceChildren(
            criarElemento(
                "div",
                "empty-state",
                "Não foi possível carregar as sugestões."
            )
        );

        atualizarIndicadores({
            total_sugestoes: "—",
            pendentes: "—",
            aprovadas: "—",
            editadas: "—",
            descartadas: "—"
        });

        lastUpdate.textContent =
            "Falha na sincronização";

        console.error(erro);

    }

}


// ==========================================
// CONTROLE DA INTERFACE
// ==========================================

function controlarInterface(bloqueado) {

    processando = bloqueado;

    refreshButton.disabled = bloqueado;
    scenarioSelect.disabled = bloqueado;
    statusFilter.disabled = bloqueado;

    suggestionsList
        .querySelectorAll("button, textarea")
        .forEach(elemento => {
            elemento.disabled = bloqueado;
        });

}


async function atualizarPainel() {

    if (processando) return;

    controlarInterface(true);

    try {

        await verificarConexao();
        await carregarSugestoes();

    } finally {

        controlarInterface(false);

    }

}


// ==========================================
// APROVACAO HUMANA
// ==========================================

async function revisarSugestao(
    id,
    acao,
    resposta,
    observacao,
    pedidoEsperado
) {

    if (
        processando ||
        !pedidoAtual ||
        pedidoAtual !== pedidoEsperado
    ) return;

    if (
        acao === "EDITAR" &&
        !resposta?.trim()
    ) {

        alert("Informe a resposta corrigida.");
        return;

    }

    controlarInterface(true);

    try {

        const contexto = await requisitar(
            "/suggestions"
        );

        if (
            contexto.numero_pedido !== pedidoEsperado
        ) {

            throw new Error(
                "O cenário foi alterado. Atualize o painel."
            );

        }

        await requisitar(
            "/suggestions/" + id,
            {
                method: "PATCH",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    acao: acao,
                    resposta_editada: resposta,
                    observacao: observacao
                })
            }
        );

        await carregarSugestoes();

        alert(
            "Revisão registrada com sucesso."
        );

    } catch (erro) {

        alert(erro.message);

        await carregarSugestoes();

    } finally {

        controlarInterface(false);

    }

}


// ==========================================
// ALTERAR CENARIO
// ==========================================

async function alterarCenario() {

    if (processando) return;

    controlarInterface(true);

    try {

        await requisitar("/demo/scenario", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                cenario: Number(scenarioSelect.value)
            })

        });

    } catch (erro) {

        alert(erro.message);

    } finally {

        await carregarSugestoes();

        controlarInterface(false);

    }

}


// ==========================================
// EVENTOS E INICIALIZACAO
// ==========================================

refreshButton.addEventListener(
    "click",
    atualizarPainel
);

scenarioSelect.addEventListener(
    "change",
    alterarCenario
);

statusFilter.addEventListener(
    "change",
    renderizarSugestoes
);

atualizarPainel();
// ==========================================
// AI FEEDBACK ANALYTICS
// ==========================================

function atualizarFeedback(dados) {

    const aprovadas = Number(dados.aprovadas || 0);
    const editadas = Number(dados.editadas || 0);
    const descartadas = Number(dados.descartadas || 0);
    const pendentes = Number(dados.pendentes || 0);

    const revisadas =
        aprovadas + editadas + descartadas;

    function calcularPercentual(valor) {

        if (revisadas === 0) {
            return "—";
        }

        return (
            (valor / revisadas) * 100
        ).toLocaleString("pt-BR", {
            maximumFractionDigits: 1
        }) + "%";

    }

    document.getElementById(
        "acceptance-rate"
    ).textContent = calcularPercentual(
        aprovadas + editadas
    );

    document.getElementById(
        "approval-rate"
    ).textContent = calcularPercentual(
        aprovadas
    );

    document.getElementById(
        "editing-rate"
    ).textContent = calcularPercentual(
        editadas
    );

    document.getElementById(
        "discard-rate"
    ).textContent = calcularPercentual(
        descartadas
    );

    document.getElementById(
        "feedback-summary"
    ).textContent =
        revisadas + " sugestões revisadas | " +
        pendentes + " aguardando avaliação humana";

}
