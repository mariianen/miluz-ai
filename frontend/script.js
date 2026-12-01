// ==========================================
// Miluz - ORDER INTELLIGENCE
// ==========================================

// ELEMENTOS DO CHAT

const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const chatMessages = document.getElementById("chat-messages");
const sendButton = document.getElementById("send-button");
const newChatButton = document.getElementById("new-chat-button");

const systemStatus = document.getElementById("system-status");
const statusDot = document.querySelector(".status-dot");

const intentValue = document.getElementById("intent-value");
const toolValue = document.getElementById("tool-value");
const operationValue = document.getElementById("operation-value");
const handoffValue = document.getElementById("handoff-value");
const jsonOutput = document.getElementById("json-output");

const quickButtons = document.querySelectorAll(
    ".quick-actions button"
);


// ==========================================
// ELEMENTOS DO ANALYTICS
// ==========================================

const totalMessages = document.getElementById("total-messages");
const averageResponse = document.getElementById("average-response");
const catalogQueries = document.getElementById("catalog-queries");
const totalHandoffs = document.getElementById("total-handoffs");
const recognitionRate = document.getElementById("recognition-rate");
const undefinedIntents = document.getElementById("undefined-intents");

const analyticsStatus = document.getElementById("analytics-status");
const analyticsUpdate = document.getElementById("analytics-update");
const liveDot = document.querySelector(".live-dot");


// ==========================================
// ELEMENTOS DO ORDER INTELLIGENCE
// ==========================================

const scenarioSelect = document.getElementById("scenario-select");

const orderNumber = document.getElementById("order-number");
const orderCustomer = document.getElementById("order-customer");
const orderProduct = document.getElementById("order-product");
const orderPrice = document.getElementById("order-price");
const orderChannel = document.getElementById("order-channel");
const orderDate = document.getElementById("order-date");

const orderPaymentMethod = document.getElementById("order-payment-method");
const orderPayment = document.getElementById("order-payment");

const orderCarrier = document.getElementById("order-carrier");
const orderTracking = document.getElementById("order-tracking");
const orderEstimated = document.getElementById("order-estimated");
const orderDelivered = document.getElementById("order-delivered");

const orderLogistics = document.getElementById("order-logistics-status");
const orderSyncStatus = document.getElementById("order-sync-status");


// ==========================================
// CONTROLE DO SISTEMA
// ==========================================

let processando = false;
let atualizandoMetricas = false;
let cenarioAtual = null;
let pedidoSincronizado = false;

const formatadorNumero = new Intl.NumberFormat("pt-BR", {
    maximumFractionDigits: 2
});


// ==========================================
// FUNÇÕES AUXILIARES
// ==========================================

async function requisitar(url, opcoes = {}) {

    const response = await fetch(url, {
        cache: "no-store",
        ...opcoes
    });

    if (!response.ok) {

        throw new Error(
            `Erro HTTP: ${response.status}`
        );
    }

    return await response.json();
}


function formatarMoeda(centavos) {

    if (centavos === null || centavos === undefined) {
        return "Não informado";
    }

    return new Intl.NumberFormat("pt-BR", {
        style: "currency",
        currency: "BRL"
    }).format(centavos / 100);
}


function formatarData(data) {

    if (!data) {
        return "Não informada";
    }

    const partes = data.split("-");

    if (partes.length !== 3) {
        return data;
    }

    return `${partes[2]}/${partes[1]}/${partes[0]}`;
}


function formatarStatus(status) {

    const traducoes = {

        "APROVADO": "Aprovado",
        "PENDENTE": "Pendente",
        "RECUSADO": "Recusado",

        "REEMBOLSO_SOLICITADO":
            "Reembolso solicitado",

        "REEMBOLSADO":
            "Reembolsado",

        "EM_TRANSPORTE":
            "Em transporte",

        "ATRASADO":
            "Entrega atrasada",

        "ENTREGUE":
            "Entregue",

        "AGUARDANDO_COLETA":
            "Aguardando coleta",

        "CANCELADO":
            "Cancelado",

        "PIX": "PIX",
        "CARTAO": "Cartão"
    };

    return traducoes[status] ||
        status ||
        "Não informado";
}


// ==========================================
// VERIFICAÇÃO DO BACKEND
// ==========================================

async function verificarConexao() {

    const architectureStatus = document.getElementById(
        "architecture-status"
    );

    try {

        const dados = await requisitar("/health");

        systemStatus.textContent = "Sistema conectado";

        statusDot.style.background = "#0FFCBE";

        if (architectureStatus) {

            architectureStatus.textContent =
                dados.gemini_habilitado
                    ? "Python ativo | Gemini habilitado"
                    : "Python ativo | Gemini desativado";

        }

    } catch (error) {

        systemStatus.textContent = "Sistema indisponível";

        statusDot.style.background = "#EF4444";

        if (architectureStatus) {

            architectureStatus.textContent =
                "Arquitetura indisponível";

        }

        console.error("Erro de conexão:", error);

    }

}



// ==========================================
// CONTROLE DA INTERFACE
// ==========================================

function controlarInterface(bloqueado) {

    processando = bloqueado;

    sendButton.disabled =
        bloqueado || !pedidoSincronizado;

    messageInput.disabled =
        bloqueado || !pedidoSincronizado;

    newChatButton.disabled =
        bloqueado || !pedidoSincronizado;

    scenarioSelect.disabled = bloqueado;

    quickButtons.forEach(function (button) {

        button.disabled =
            bloqueado || !pedidoSincronizado;
    });

    if (!bloqueado && pedidoSincronizado) {

        messageInput.focus();
    }
}


// ==========================================
// DASHBOARD EM TEMPO REAL
// ==========================================

async function atualizarMetricas() {

    if (atualizandoMetricas) {
        return;
    }

    atualizandoMetricas = true;

    try {

        const dados = await requisitar("/metrics");
        
        
        atualizarGraficoIntencoes(dados);

        totalMessages.textContent =
            formatadorNumero.format(
                dados.total_mensagens
            );

        averageResponse.textContent =
            formatadorNumero.format(
                dados.tempo_medio_ms
            ) + " ms";

        catalogQueries.textContent =
            formatadorNumero.format(
                dados.consultas_catalogo
            );

        totalHandoffs.textContent =
            formatadorNumero.format(
                dados.transbordos_solicitados
            );

        recognitionRate.textContent =
            dados.total_mensagens > 0
                ? formatadorNumero.format(
                    dados.taxa_reconhecimento
                ) + "%"
                : "—";

        undefinedIntents.textContent =
            formatadorNumero.format(
                dados.intencoes_indefinidas
            );

        analyticsStatus.textContent =
            "Indicadores em tempo real";

        liveDot.style.background = "#0FFCBE";

        analyticsUpdate.textContent =
            "Última atualização: " +
            new Date().toLocaleTimeString("pt-BR");

    } catch (error) {

        console.error(
            "Erro nos indicadores:",
            error
        );

        analyticsStatus.textContent =
            "Dados indisponíveis";

        liveDot.style.background = "#EF4444";

        analyticsUpdate.textContent =
            "Não foi possível atualizar os indicadores.";

    } finally {

        atualizandoMetricas = false;
    }
}


// ==========================================
// LIMPAR DADOS DO PEDIDO
// ==========================================

function limparPainelPedido() {

    const campos = [

        orderNumber,
        orderCustomer,
        orderProduct,
        orderPrice,
        orderChannel,
        orderDate,
        orderPaymentMethod,
        orderPayment,
        orderCarrier,
        orderTracking,
        orderEstimated,
        orderDelivered
    ];

    campos.forEach(function (campo) {

        campo.textContent = "—";
    });

    orderLogistics.className = "";

    orderLogistics.textContent =
        "Aguardando dados";
}


// ==========================================
// CONSULTAR PEDIDO VINCULADO
// ==========================================

async function atualizarPedido() {

    try {

        orderSyncStatus.textContent =
            "Sincronizando informações...";

        const dados = await requisitar("/order");

        if (!dados.pedido) {

            throw new Error(
                "Pedido indisponível"
            );
        }

        const pedido = dados.pedido;

        orderNumber.textContent =
            pedido.numero_pedido || "—";

        orderCustomer.textContent =
            pedido.cliente || "Não informado";

        orderProduct.textContent =
            pedido.itens?.length
                ? pedido.itens.map(function (item) {

                    return item.produto +
                        ` (${item.quantidade} un.)`;

                }).join(", ")
                : "Não informado";

        orderPrice.textContent =
            formatarMoeda(pedido.valor_centavos);

        orderChannel.textContent =
            pedido.canal_venda || "Não informado";

        orderDate.textContent =
            formatarData(pedido.data_compra);

        orderPaymentMethod.textContent =
            formatarStatus(pedido.forma_pagamento);

        orderPayment.textContent =
            formatarStatus(pedido.status_pagamento);

        orderCarrier.textContent =
            pedido.transportadora || "Não informada";

        orderTracking.textContent =
            pedido.codigo_rastreio || "Não informado";

        orderEstimated.textContent =
            formatarData(pedido.previsao_entrega);

        orderDelivered.textContent =
            formatarData(pedido.data_entrega);

        orderLogistics.textContent =
            formatarStatus(pedido.status_logistico);

        // Atualização das cores do status

        orderLogistics.className = "";

        const classesStatus = {

            "ATRASADO": "status-atrasado",

            "ENTREGUE": "status-entregue",

            "EM_TRANSPORTE": "status-transporte",

            "CANCELADO": "status-cancelado"
        };

        const classe =
            classesStatus[pedido.status_logistico];

        if (classe) {

            orderLogistics.classList.add(classe);
        }

        // Sincroniza o seletor com o pedido real da sessão

        const cenarios = {

            "MG20260001": "1",

            "MG20260002": "2",

            "MG20260003": "3"
        };

        cenarioAtual =
            cenarios[pedido.numero_pedido] || null;

        if (cenarioAtual) {

            scenarioSelect.value = cenarioAtual;
        }

        pedidoSincronizado = true;

        orderSyncStatus.textContent =
            "Sincronizado com SQLite às " +
            new Date().toLocaleTimeString("pt-BR");

        return true;

    } catch (error) {

        console.error(
            "Erro ao consultar pedido:",
            error
        );

        pedidoSincronizado = false;

        limparPainelPedido();

        orderLogistics.textContent =
            "Dados indisponíveis";

        orderSyncStatus.textContent =
            "Não foi possível sincronizar o pedido.";

        return false;
    }
}


// ==========================================
// MENSAGENS DO CHAT
// ==========================================

function adicionarMensagem(texto, tipo) {

    const mensagem = document.createElement("div");

    mensagem.className =
        `message ${tipo}-message`;

    const autor = document.createElement("strong");

    autor.textContent =
    tipo === "bot"
        ? "Miluz"
        : "Você";

    const conteudo = document.createElement("p");

    conteudo.textContent = texto;

    mensagem.appendChild(autor);
    mensagem.appendChild(conteudo);

    chatMessages.appendChild(mensagem);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

    return mensagem;
}


// ==========================================
// ANIMAÇÃO DE DIGITAÇÃO
// ==========================================

function mostrarDigitando() {

    const carregando =
        adicionarMensagem("", "bot");

    const indicador =
        document.createElement("div");

    indicador.className =
        "typing-indicator";

    indicador.setAttribute(
        "aria-hidden",
        "true"
    );

    for (let i = 0; i < 3; i++) {

        indicador.appendChild(
            document.createElement("span")
        );
    }

    const texto =
        document.createElement("small");

    texto.className = "typing-text";

    texto.textContent = "Digitando...";

    texto.setAttribute("role", "status");

    carregando.appendChild(indicador);

    carregando.appendChild(texto);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

    return carregando;
}


// ==========================================
// DEVELOPER CONSOLE
// ==========================================

function atualizarConsole(dados) {

    intentValue.textContent =
        dados.intencao ?? "Indefinida";

    toolValue.textContent =
        dados.acao_api ?? "none";

    operationValue.textContent =
        dados.status_acao ?? "nao_aplicavel";

    handoffValue.textContent =
        dados.requer_transbordo === true
            ? "Solicitado"
            : "Não solicitado";

    jsonOutput.textContent =
        JSON.stringify(dados, null, 4);
}


function limparConsole() {

    intentValue.textContent =
        "Aguardando mensagem";

    toolValue.textContent = "none";

    operationValue.textContent = "Aguardando";

    handoffValue.textContent = "Não solicitado";

    jsonOutput.textContent =
        JSON.stringify({

            status: "aguardando"

        }, null, 4);
}


// ==========================================
// REINICIAR INTERFACE DO CHAT
// ==========================================

function limparChat(mensagem) {

    chatMessages.replaceChildren();

    messageInput.value = "";

    limparConsole();

    adicionarMensagem(

        mensagem ||
        "Olá! Sou a Miluz, sua assistente virtual. " +
        "Como posso ajudar você hoje?",

        "bot"
    );
}


// ==========================================
// ALTERAR CENÁRIO DEMONSTRATIVO
// ==========================================

async function alterarCenario() {

    if (processando) {
        return;
    }

    const novoCenario =
        Number(scenarioSelect.value);

    controlarInterface(true);

    pedidoSincronizado = false;

    limparPainelPedido();

    orderSyncStatus.textContent =
        "Alterando cenário de atendimento...";

    try {

        const dados = await requisitar(
            "/demo/scenario",
            {
                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({

                    cenario: novoCenario
                })
            }
        );

        if (
            dados.status !== "concluido" ||
            dados.memoria_reiniciada !== true
        ) {

            throw new Error(
                "Alteração não confirmada"
            );
        }

        // Limpa o histórico do cliente anterior

        limparChat(
            "Olá! Sou a Miluz, sua assistente " +
            "virtual. Como posso ajudar você hoje?"
        );

        // Recupera o novo pedido da sessão

        await atualizarPedido();

        await atualizarMetricas();

    } catch (error) {

        console.error(
            "Erro ao alterar cenário:",
            error
        );

        limparChat();

        // Confirma novamente qual pedido está
        // realmente vinculado no servidor.

        await atualizarPedido();

        alert(
            "Não foi possível confirmar a alteração. " +
            "Confira o pedido exibido no painel."
        );

    } finally {

        controlarInterface(false);
    }
}


// ==========================================
// ENVIO DE MENSAGENS
// ==========================================

async function enviarMensagem(texto) {

    texto = texto.trim();

    if (
        !texto ||
        processando ||
        !pedidoSincronizado ||
        texto.length > 2000
    ) {

        return;
    }

    controlarInterface(true);

    adicionarMensagem(texto, "user");

    messageInput.value = "";

    let carregando = null;

    try {

        carregando = mostrarDigitando();

        // Atraso visual para demonstração

        await new Promise(
            resolve => setTimeout(resolve, 1500)
        );

        const dados = await requisitar(
            "/chat",
            {
                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({

                    mensagem: texto
                })
            }
        );

        if (
            !dados ||
            typeof dados.resposta_cliente !== "string"
        ) {

            throw new Error(
                "Resposta inválida"
            );
        }

        carregando.remove();

        adicionarMensagem(
            dados.resposta_cliente,
            "bot"
        );

        atualizarConsole(dados);

        systemStatus.textContent =
            "Sistema conectado";

        statusDot.style.background =
            "#0FFCBE";

        await atualizarMetricas();

        await atualizarPedido();

    } catch (error) {

        console.error(
            "Erro na Miluz:",
            error
        );

        if (carregando) {

            carregando.remove();
        }

        adicionarMensagem(

            "Pedimos desculpas pelo transtorno. " +
            "Não foi possível processar sua solicitação. " +
            "Por gentileza, tente novamente.",

            "bot"
        );

        intentValue.textContent =
            "Indisponível";

        toolValue.textContent = "none";

        operationValue.textContent = "falhou";

        handoffValue.textContent =
            "Não confirmado";

        jsonOutput.textContent =
            JSON.stringify({

                erro: "Falha no processamento",

                status_acao: "falhou"

            }, null, 4);

        verificarConexao();

    } finally {

        if (carregando) {

            carregando.remove();
        }

        controlarInterface(false);
    }
}


// ==========================================
// NOVA CONVERSA
// ==========================================

async function reiniciarConversa() {

    if (processando) {
        return;
    }

    controlarInterface(true);

    newChatButton.textContent =
        "Reiniciando...";

    try {

        const dados = await requisitar(
            "/reset",
            {
                method: "POST"
            }
        );

        if (dados.memoria_reiniciada !== true) {

            throw new Error(
                "Reinicialização não confirmada"
            );
        }

        limparChat(dados.mensagem);

        await atualizarPedido();

        await atualizarMetricas();

    } catch (error) {

        console.error(
            "Erro ao reiniciar conversa:",
            error
        );

        alert(
            "Não foi possível reiniciar a conversa."
        );

        verificarConexao();

    } finally {

        newChatButton.textContent =
            "+ Nova conversa";

        controlarInterface(false);
    }
}


// ==========================================
// EVENTOS DA INTERFACE
// ==========================================

chatForm.addEventListener(
    "submit",
    function (event) {

        event.preventDefault();

        enviarMensagem(messageInput.value);
    }
);


quickButtons.forEach(function (button) {

    button.addEventListener(
        "click",
        function () {

            if (button.dataset.message) {

                enviarMensagem(
                    button.dataset.message
                );
            }
        }
    );
});


newChatButton.addEventListener(
    "click",
    reiniciarConversa
);


scenarioSelect.addEventListener(
    "change",
    alterarCenario
);


// ==========================================
// INICIALIZAÇÃO DO SISTEMA
// ==========================================

async function inicializarSistema() {

    controlarInterface(true);

    try {

        await verificarConexao();

        await atualizarPedido();

        await atualizarMetricas();

    } finally {

        controlarInterface(false);
    }
}


inicializarSistema();


// Atualização periódica dos indicadores

setInterval(atualizarMetricas, 5000);
// ==========================================
// EVIDENCE MANAGEMENT - ENVIO DE ANEXOS
// ==========================================

const attachmentButton =
    document.getElementById("attachment-button");

const attachmentInput =
    document.getElementById("attachment-input");

const MAXIMO_ANEXOS = 5;

const FORMATOS_ANEXOS = {
    ".jpg": 10,
    ".jpeg": 10,
    ".png": 10,
    ".webp": 10,
    ".mp4": 50,
    ".webm": 50
};


// ==========================================
// ABRIR SELETOR DE ARQUIVOS
// ==========================================

attachmentButton.addEventListener("click", function () {

    if (processando || !pedidoSincronizado) {
        return;
    }

    attachmentInput.click();
});


// ==========================================
// VALIDAR ANEXOS
// ==========================================

function validarAnexos(arquivos) {

    if (arquivos.length > MAXIMO_ANEXOS) {

        throw new Error(
            "Envie até 5 arquivos por vez."
        );
    }

    for (const arquivo of arquivos) {

        const extensao = "." +
            arquivo.name.split(".").pop().toLowerCase();

        const limite = FORMATOS_ANEXOS[extensao];

        if (!limite) {

            throw new Error(
                `Formato não permitido: ${arquivo.name}`
            );
        }

        if (arquivo.size === 0) {

            throw new Error(
                `O arquivo ${arquivo.name} está vazio.`
            );
        }

        if (arquivo.size > limite * 1024 * 1024) {

            throw new Error(
                `O arquivo ${arquivo.name} excede ` +
                `o limite de ${limite} MB.`
            );
        }
    }
}


// ==========================================
// ENVIO DE EVIDÊNCIAS
// ==========================================

async function enviarEvidencias(arquivos) {

    if (
        processando ||
        !pedidoSincronizado ||
        arquivos.length === 0
    ) {
        return;
    }

    try {

        validarAnexos(arquivos);

    } catch (error) {

        adicionarMensagem(
            error.message,
            "bot"
        );

        return;
    }

    controlarInterface(true);

    attachmentButton.disabled = true;

    const nomes = arquivos.map(
        arquivo => arquivo.name
    );

    adicionarMensagem(
        "Arquivos selecionados:\n" +
        nomes.map(nome => "📎 " + nome).join("\n"),
        "user"
    );

    const carregando = adicionarMensagem(
        "Enviando evidências...",
        "bot"
    );

    try {

        const formulario = new FormData();

        for (const arquivo of arquivos) {

            formulario.append(
                "arquivos",
                arquivo
            );
        }

        const response = await fetch("/evidence", {

            method: "POST",

            body: formulario
        });

        if (!response.ok) {

            throw new Error(
                `Erro HTTP: ${response.status}`
            );
        }

        const dados = await response.json();

        if (
            !dados ||
            typeof dados.mensagem !== "string"
        ) {

            throw new Error(
                "Resposta inválida do servidor."
            );
        }

        carregando.remove();

        adicionarMensagem(
            dados.mensagem,
            "bot"
        );

        // Exibe arquivos recebidos

        if (dados.arquivos_recebidos?.length) {

            const recebidos = dados.arquivos_recebidos
                .map(arquivo =>
                    "✓ " + arquivo.nome_arquivo
                )
                .join("\n");

            adicionarMensagem(
                "Arquivos recebidos:\n" + recebidos,
                "bot"
            );
        }

        // Exibe arquivos rejeitados

        if (dados.arquivos_rejeitados?.length) {

            const rejeitados = dados.arquivos_rejeitados
                .map(arquivo =>
                    arquivo.arquivo +
                    ": " +
                    arquivo.motivo
                )
                .join("\n");

            adicionarMensagem(
                "Arquivos não recebidos:\n" + rejeitados,
                "bot"
            );
        }

        // Atualiza o Developer Console

        intentValue.textContent =
            "ENVIO_EVIDENCIAS";

        toolValue.textContent =
            "salvar_evidencia";

        operationValue.textContent =
            dados.status;

        handoffValue.textContent =
            "Não solicitado neste envio";

        jsonOutput.textContent =
            JSON.stringify(dados, null, 4);

    } catch (error) {

        console.error(
            "Erro no envio de evidências:",
            error
        );

        carregando.remove();

        adicionarMensagem(

            "Pedimos desculpas pelo transtorno. " +
            "Não conseguimos confirmar o recebimento " +
            "dos arquivos. Por gentileza, tente novamente.",

            "bot"
        );

        operationValue.textContent = "falhou";

        jsonOutput.textContent = JSON.stringify({
            erro: error.message,
            status: "falhou"
        }, null, 4);

    } finally {

        carregando.remove();

        attachmentInput.value = "";

        controlarInterface(false);

        attachmentButton.disabled =
            !pedidoSincronizado;
    }
}


// ==========================================
// SELEÇÃO DE ARQUIVOS
// ==========================================

attachmentInput.addEventListener(
    "change",
    async function () {

        const arquivos = Array.from(
            attachmentInput.files
        );

        try {

            await enviarEvidencias(arquivos);

        } finally {

            attachmentInput.value = "";
        }
    }
);
// ==========================================
// EVIDENCE MANAGEMENT - HISTÓRICO
// ==========================================

const evidenceTotal =
    document.getElementById("evidence-total");

const evidenceList =
    document.getElementById("evidence-list");

const evidenceSyncStatus =
    document.getElementById("evidence-sync-status");

let versaoConsultaEvidencias = 0;


// ==========================================
// FORMATAÇÃO DO TAMANHO
// ==========================================

function formatarTamanhoArquivo(bytes) {

    if (bytes < 1024) {

        return bytes + " B";
    }

    if (bytes < 1024 * 1024) {

        return (bytes / 1024).toFixed(2) + " KB";
    }

    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
}


// ==========================================
// FORMATAÇÃO DO STATUS
// ==========================================

function formatarStatusEvidencia(status) {

    const traducoes = {

        "AGUARDANDO_ANALISE": "Aguardando análise",

        "EM_ANALISE": "Em análise",

        "ANALISADA": "Analisada"
    };

    return traducoes[status] || "Não informado";
}


// ==========================================
// CRIAR CARD DE EVIDÊNCIA
// ==========================================

function criarCardEvidencia(evidencia) {

    const card = document.createElement("div");

    card.className = "evidence-item";

    const nome = document.createElement("h4");

    const icone = evidencia.tipo_arquivo.startsWith("video/")
        ? "🎬 "
        : "📎 ";

    nome.textContent =
        icone + evidencia.nome_original;

    const identificador = document.createElement("p");

    identificador.textContent =
        "Evidência #" + evidencia.id_evidencia;

    const tamanho = document.createElement("p");

    tamanho.textContent =
        "Tamanho: " +
        formatarTamanhoArquivo(evidencia.tamanho_bytes);

    const formato = document.createElement("p");

    formato.textContent =
        "Formato: " + evidencia.tipo_arquivo;

    const data = document.createElement("p");

    data.textContent =
        "Enviado em: " +
        new Date(evidencia.data_envio).toLocaleString("pt-BR");

    const status = document.createElement("span");

    status.className = "evidence-status";

    status.textContent = formatarStatusEvidencia(
        evidencia.status_evidencia
    );

    if (evidencia.status_evidencia === "EM_ANALISE") {

        status.classList.add("em-analise");
    }

    if (evidencia.status_evidencia === "ANALISADA") {

        status.classList.add("analisada");
    }

    card.appendChild(nome);
    card.appendChild(identificador);
    card.appendChild(tamanho);
    card.appendChild(formato);
    card.appendChild(data);
    card.appendChild(status);

    return card;
}


// ==========================================
// CONSULTAR HISTÓRICO NO SQLITE
// ==========================================

async function atualizarEvidencias() {

    if (!evidenceList || !evidenceTotal ||
        !evidenceSyncStatus) {

        return;
    }

    const versao = ++versaoConsultaEvidencias;

    const pedidoEsperado = orderNumber.textContent.trim();

    evidenceList.replaceChildren();

    evidenceTotal.textContent = "—";

    evidenceSyncStatus.textContent =
        "Sincronizando evidências...";

    if (!pedidoSincronizado) {

        evidenceSyncStatus.textContent =
            "Aguardando pedido vinculado.";

        return;
    }

    try {

        const dados = await requisitar("/evidence");

        if (
            versao !== versaoConsultaEvidencias ||
            pedidoEsperado !== orderNumber.textContent.trim()
        ) {

            return;
        }

        if (dados.numero_pedido !== pedidoEsperado) {

            throw new Error("Pedido divergente.");
        }

        evidenceTotal.textContent =
            dados.total_evidencias;

        if (!dados.evidencias?.length) {

            const mensagem = document.createElement("p");

            mensagem.className = "evidence-empty";

            mensagem.textContent =
                "Nenhuma evidência vinculada a este pedido.";

            evidenceList.appendChild(mensagem);

        } else {

            dados.evidencias.forEach(function (evidencia) {

                evidenceList.appendChild(
                    criarCardEvidencia(evidencia)
                );
            });
        }

        evidenceSyncStatus.textContent =
            "Sincronizado com SQLite às " +
            new Date().toLocaleTimeString("pt-BR");

        evidenceSyncStatus.style.color = "#087F68";

    } catch (error) {

        if (versao !== versaoConsultaEvidencias) {
            return;
        }

        console.error(
            "Erro no histórico de evidências:",
            error
        );

        evidenceList.replaceChildren();

        evidenceTotal.textContent = "—";

        const mensagem = document.createElement("p");

        mensagem.className = "evidence-empty";

        mensagem.textContent =
            "Não foi possível consultar as evidências.";

        evidenceList.appendChild(mensagem);

        evidenceSyncStatus.textContent =
            "Falha na sincronização";

        evidenceSyncStatus.style.color = "#EF4444";
    }
}


// ==========================================
// SINCRONIZAÇÃO AUTOMÁTICA
// ==========================================

const atualizarPedidoOriginal = atualizarPedido;

atualizarPedido = async function () {

    versaoConsultaEvidencias++;

    evidenceList?.replaceChildren();

    if (evidenceTotal) {
        evidenceTotal.textContent = "—";
    }

    const resultado = await atualizarPedidoOriginal();

    await atualizarEvidencias();

    return resultado;
};


const enviarEvidenciasOriginal = enviarEvidencias;

enviarEvidencias = async function (arquivos) {

    await enviarEvidenciasOriginal(arquivos);

    await atualizarEvidencias();
};


// Limpa o histórico durante a troca de cenário

scenarioSelect.addEventListener("change", function () {

    versaoConsultaEvidencias++;

    evidenceList?.replaceChildren();

    if (evidenceTotal) {
        evidenceTotal.textContent = "—";
    }

    if (evidenceSyncStatus) {
        evidenceSyncStatus.textContent =
            "Alterando contexto do pedido...";
    }
});


// Carregamento inicial

atualizarEvidencias();
// ==========================================
// HUMAN HANDOFF - CUSTOMER SUPPORT QUEUE
// ==========================================

const handoffWaiting =
    document.getElementById("handoff-waiting");

const handoffActive =
    document.getElementById("handoff-active");

const handoffCompleted =
    document.getElementById("handoff-completed");

const handoffList =
    document.getElementById("handoff-list");

const handoffSyncStatus =
    document.getElementById("handoff-sync-status");

let versaoConsultaHandoff = 0;


// ==========================================
// FORMATACAO DE STATUS
// ==========================================

function formatarStatusHandoff(status) {

    const traducoes = {

        "AGUARDANDO": "Aguardando atendimento",

        "EM_ATENDIMENTO": "Em atendimento",

        "FINALIZADO": "Atendimento finalizado"
    };

    return traducoes[status] || "Não informado";
}


// ==========================================
// FORMATACAO DE PRIORIDADE
// ==========================================

function formatarPrioridade(prioridade) {

    const traducoes = {

        "NORMAL": "Normal",

        "ALTA": "Alta",

        "URGENTE": "Urgente"
    };

    return traducoes[prioridade] || "Não informada";
}


// ==========================================
// CRIAR CAMPO DO ATENDIMENTO
// ==========================================

function criarCampoHandoff(rotulo, valor, classe = "") {

    const campo = document.createElement("div");

    campo.className = "handoff-field";

    const label = document.createElement("span");

    label.textContent = rotulo;

    const conteudo = document.createElement("strong");

    conteudo.textContent = valor ?? "Não informado";

    if (classe) {

        conteudo.className = classe;
    }

    campo.appendChild(label);

    campo.appendChild(conteudo);

    return campo;
}


// ==========================================
// CRIAR CARD DE ATENDIMENTO
// ==========================================

function criarCardHandoff(atendimento) {

    const card = document.createElement("div");

    card.className = "handoff-item";

    const label = document.createElement("small");

    label.textContent = "Protocolo de atendimento";

    const protocolo = document.createElement("h3");

    protocolo.textContent = atendimento.protocolo;

    card.appendChild(label);

    card.appendChild(protocolo);

    const campos = [

        ["Cliente", atendimento.cliente],

        ["Pedido", atendimento.numero_pedido],

        ["Motivo", atendimento.motivo],

        [
            "Setor",
            atendimento.setor === "POS_VENDA"
                ? "Pós-venda"
                : atendimento.setor
        ],

        [
            "Prioridade",
            formatarPrioridade(atendimento.prioridade),
            "handoff-priority priority-" +
                atendimento.prioridade.toLowerCase()
        ],

        [
            "Evidências vinculadas",
            atendimento.total_evidencias + " arquivo(s)"
        ],

        [
            "Data de abertura",
            new Date(
                atendimento.data_abertura
            ).toLocaleString("pt-BR")
        ],

        [
            "Última atualização",
            new Date(
                atendimento.data_atualizacao
            ).toLocaleString("pt-BR")
        ]
    ];

    campos.forEach(function (campo) {

        card.appendChild(
            criarCampoHandoff(
                campo[0],
                campo[1],
                campo[2]
            )
        );
    });

    if (atendimento.data_encerramento) {

        card.appendChild(

            criarCampoHandoff(

                "Data de encerramento",

                new Date(
                    atendimento.data_encerramento
                ).toLocaleString("pt-BR")
            )
        );
    }

    const status = document.createElement("span");

    status.className = "handoff-status";

    status.textContent = formatarStatusHandoff(
        atendimento.status
    );

    const classesStatus = {

        "AGUARDANDO": "aguardando",

        "EM_ATENDIMENTO": "em-atendimento",

        "FINALIZADO": "finalizado"
    };

    const classe = classesStatus[atendimento.status];

    if (classe) {

        status.classList.add(classe);
    }

    card.appendChild(status);

    return card;
}


// ==========================================
// LIMPAR PAINEL
// ==========================================

function limparPainelHandoff() {

    handoffWaiting.textContent = "—";

    handoffActive.textContent = "—";

    handoffCompleted.textContent = "—";

    handoffList.replaceChildren();
}


// ==========================================
// CONSULTAR ATENDIMENTOS NO SQLITE
// ==========================================

async function atualizarHandoff() {

    if (
        !handoffList ||
        !handoffWaiting ||
        !handoffActive ||
        !handoffCompleted ||
        !handoffSyncStatus
    ) {

        return;
    }

    const versao = ++versaoConsultaHandoff;

    const pedidoEsperado =
        orderNumber.textContent.trim();

    limparPainelHandoff();

    handoffSyncStatus.textContent =
        "Sincronizando atendimentos...";

    handoffSyncStatus.style.color = "#64748B";

    if (!pedidoSincronizado) {

        handoffSyncStatus.textContent =
            "Aguardando pedido vinculado.";

        return;
    }

    try {

        const dados = await requisitar("/handoff");

        if (
            versao !== versaoConsultaHandoff ||
            pedidoEsperado !==
                orderNumber.textContent.trim() ||
            !pedidoSincronizado
        ) {

            return;
        }

        if (dados.numero_pedido !== pedidoEsperado) {

            throw new Error("Pedido divergente.");
        }

        handoffWaiting.textContent =
            dados.aguardando;

        handoffActive.textContent =
            dados.em_atendimento;

        handoffCompleted.textContent =
            dados.finalizados;

        if (!dados.atendimentos?.length) {

            const mensagem =
                document.createElement("p");

            mensagem.className = "handoff-empty";

            mensagem.textContent =
                "Nenhum atendimento vinculado a este pedido.";

            handoffList.appendChild(mensagem);

        } else {

            dados.atendimentos.forEach(
                function (atendimento) {

                    handoffList.appendChild(

                        criarCardHandoff(atendimento)
                    );
                }
            );
        }

        handoffSyncStatus.textContent =
            "Sincronizado com SQLite às " +
            new Date().toLocaleTimeString("pt-BR");

        handoffSyncStatus.style.color = "#087F68";

    } catch (error) {

        if (versao !== versaoConsultaHandoff) {

            return;
        }

        console.error(
            "Erro no Human Handoff:",
            error
        );

        limparPainelHandoff();

        const mensagem =
            document.createElement("p");

        mensagem.className = "handoff-empty";

        mensagem.textContent =
            "Não foi possível consultar os atendimentos.";

        handoffList.appendChild(mensagem);

        handoffSyncStatus.textContent =
            "Falha na sincronização";

        handoffSyncStatus.style.color = "#EF4444";
    }
}


// ==========================================
// SINCRONIZACAO COM ORDER INTELLIGENCE
// ==========================================

const atualizarPedidoComEvidencias = atualizarPedido;

atualizarPedido = async function () {

    versaoConsultaHandoff++;

    limparPainelHandoff();

    const resultado =
        await atualizarPedidoComEvidencias();

    await atualizarHandoff();

    return resultado;
};


// ==========================================
// SINCRONIZACAO APOS ENVIO DE ANEXOS
// ==========================================

const enviarEvidenciasComHistorico = enviarEvidencias;

enviarEvidencias = async function (arquivos) {

    await enviarEvidenciasComHistorico(arquivos);

    await atualizarHandoff();
};


// ==========================================
// LIMPAR PAINEL AO ALTERAR CENARIO
// ==========================================

scenarioSelect.addEventListener(
    "change",
    function () {

        versaoConsultaHandoff++;

        limparPainelHandoff();

        handoffSyncStatus.textContent =
            "Alterando contexto do pedido...";
    }
);


// ==========================================
// CARREGAMENTO INICIAL
// ==========================================

atualizarHandoff();
// ==========================================
// HUMAN HANDOFF - GESTAO OPERACIONAL
// ==========================================

async function alterarStatusHandoff(
    idAtendimento,
    novoStatus,
    pedidoEsperado
) {

    if (
        processando ||
        !pedidoSincronizado ||
        orderNumber.textContent.trim() !== pedidoEsperado
    ) {
        return;
    }

    if (novoStatus === "FINALIZADO") {

        const confirmado = confirm(
            "Deseja realmente finalizar este atendimento?"
        );

        if (!confirmado) {
            return;
        }
    }

    controlarInterface(true);

    attachmentButton.disabled = true;

    handoffList.querySelectorAll("button")
        .forEach(button => {
            button.disabled = true;
        });

    handoffSyncStatus.textContent =
        "Atualizando atendimento...";

    try {

        const dados = await requisitar(
            `/handoff/${idAtendimento}`,
            {
                method: "PATCH",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    novo_status: novoStatus
                })
            }
        );

        if (
            dados.status !== "concluido" ||
            dados.atendimento?.status !== novoStatus
        ) {

            throw new Error(
                "Atualização não confirmada."
            );
        }

        await atualizarHandoff();

        jsonOutput.textContent =
            JSON.stringify(dados, null, 4);

        intentValue.textContent =
            "GESTAO_ATENDIMENTO";

        toolValue.textContent =
            "atualizar_status_atendimento";

        operationValue.textContent =
            "concluido";

        handoffValue.textContent =
            formatarStatusHandoff(novoStatus);

    } catch (error) {

        console.error(
            "Erro ao atualizar atendimento:",
            error
        );

        await atualizarHandoff();

        operationValue.textContent =
            "falhou";

        alert(
            "Não foi possível confirmar a alteração " +
            "do atendimento. Confira o status no painel."
        );

    } finally {

        controlarInterface(false);

        attachmentButton.disabled =
            !pedidoSincronizado;

        handoffList.querySelectorAll("button")
            .forEach(button => {
                button.disabled = !pedidoSincronizado;
            });
    }
}


// ==========================================
// BOTOES OPERACIONAIS
// ==========================================

const criarCardHandoffOriginal = criarCardHandoff;

criarCardHandoff = function (atendimento) {

    const card = criarCardHandoffOriginal(
        atendimento
    );

    if (atendimento.status === "FINALIZADO") {

        return card;
    }

    const acoes = document.createElement("div");

    acoes.className = "handoff-actions";

    const botao = document.createElement("button");

    botao.type = "button";

    let novoStatus;

    if (atendimento.status === "AGUARDANDO") {

        botao.textContent =
            "Iniciar atendimento";

        novoStatus = "EM_ATENDIMENTO";

    } else if (
        atendimento.status === "EM_ATENDIMENTO"
    ) {

        botao.textContent =
            "Finalizar atendimento";

        novoStatus = "FINALIZADO";

    } else {

        return card;
    }

    botao.addEventListener("click", function () {

        alterarStatusHandoff(
            atendimento.id_atendimento,
            novoStatus,
            atendimento.numero_pedido
        );
    });

    acoes.appendChild(botao);

    card.appendChild(acoes);

    return card;
};


// ==========================================
// ATUALIZACAO DOS CONTROLES
// ==========================================

atualizarHandoff();
// ==========================================
// PROCESSING ENGINE
// ==========================================

const engineValue = document.getElementById("engine-value");

const engineDescription = document.getElementById(
    "engine-description"
);

const geminiStatus = document.getElementById(
    "gemini-status"
);


const motoresProcessamento = {

    PYTHON_LOCAL: {
        nome: "PYTHON_LOCAL",
        descricao: "Classificação determinística por regras locais.",
        classe: "engine-local"
    },

    GEMINI: {
        nome: "GEMINI",
        descricao: "Classificação realizada pelo modelo Google Gemini.",
        classe: "engine-gemini"
    },

    FALLBACK_LOCAL: {
        nome: "FALLBACK_LOCAL",
        descricao: "Processamento local após indisponibilidade ou resposta inválida do Gemini.",
        classe: "engine-fallback"
    },

    CONTEXTO_SESSAO: {
        nome: "CONTEXTO_SESSAO",
        descricao: "Continuidade do atendimento pela memória conversacional.",
        classe: "engine-context"
    }

};


function atualizarMotorProcessamento(resultado) {

    const motor = motoresProcessamento[
        resultado.motor_processamento
    ];

    engineValue.classList.remove(
        "engine-local",
        "engine-gemini",
        "engine-fallback",
        "engine-context"
    );

    if (motor) {

        engineValue.textContent = motor.nome;

        engineDescription.textContent = motor.descricao;

        engineValue.classList.add(motor.classe);

    } else {

        engineValue.textContent = "Não aplicável";

        engineDescription.textContent =
            "Motor de classificação não identificado.";

    }

    if (!resultado.gemini_habilitado) {

        geminiStatus.textContent = "Desativado";

    } else if (resultado.fallback_utilizado) {

        geminiStatus.textContent = "Fallback local ativado";

    } else if (resultado.gemini_consultado) {

        geminiStatus.textContent = "Consultado com sucesso";

    } else {

        geminiStatus.textContent = "Habilitado — não consultado";

    }

}


// ==========================================
// INTEGRACAO COM DEVELOPER CONSOLE
// ==========================================

const atualizarConsoleOriginalEngine = atualizarConsole;

atualizarConsole = function(resultado) {

    atualizarConsoleOriginalEngine(resultado);

    atualizarMotorProcessamento(resultado);

};


// ==========================================
// RESET DO PROCESSING ENGINE
// ==========================================

const limparConsoleOriginalEngine = limparConsole;

limparConsole = function() {

    limparConsoleOriginalEngine();

    engineValue.textContent = "Aguardando processamento";

    engineValue.classList.remove(
        "engine-local",
        "engine-gemini",
        "engine-fallback",
        "engine-context"
    );

    engineDescription.textContent =
        "Motor de classificação conversacional";

    geminiStatus.textContent = "Aguardando processamento";

};
// ==========================================
// INTENT DISTRIBUTION ANALYTICS
// ==========================================

function atualizarGraficoIntencoes(dados) {

    const grafico = document.getElementById(
        "intent-chart"
    );

    const atualizacao = document.getElementById(
        "intent-chart-update"
    );

    if (!grafico || !atualizacao) {
        return;
    }

    const rotulos = {

        RASTREIO_ENTREGA:
            "Rastreamento de pedidos",

        CONSULTA_BRINQUEDO_PRESENTE:
            "Consulta de brinquedos",

        TROCA_DEVOLUCAO:
            "Trocas e devoluções",

        PAGAMENTO_REEMBOLSO:
            "Pagamento e reembolso",

        TRANSBORDO_HUMANO:
            "Atendimento humano",

        DUVIDA_POLITICA:
            "Garantia e políticas",

        INTENCAO_INDEFINIDA:
            "Intenções indefinidas"
    };

    const historico = dados.historico_intencoes || {};

    const intencoes = Object.entries(rotulos)
        .map(([chave, rotulo]) => ({
            chave,
            rotulo,
            quantidade: Number(historico[chave] || 0)
        }))
        .sort((a, b) => b.quantidade - a.quantidade);

    const total = intencoes.reduce(
        (soma, item) => soma + item.quantidade,
        0
    );

    grafico.replaceChildren();

    for (const item of intencoes) {

        const percentual = total > 0
            ? (item.quantidade / total) * 100
            : 0;

        const linha = document.createElement("div");

        linha.className = "intent-chart-row";

        const label = document.createElement("div");

        label.className = "intent-chart-label";

        const nome = document.createElement("span");

        nome.textContent = item.rotulo;

        const valor = document.createElement("span");

        valor.textContent =
            item.quantidade + " | " +
            percentual.toFixed(1).replace(".", ",") + "%";

        label.appendChild(nome);
        label.appendChild(valor);

        const trilho = document.createElement("div");

        trilho.className = "intent-chart-track";

        const barra = document.createElement("div");

        barra.className = "intent-chart-bar";

        if (item.chave === "INTENCAO_INDEFINIDA") {
            barra.classList.add("undefined");
        }

        barra.style.width = percentual + "%";

        trilho.appendChild(barra);

        linha.appendChild(label);
        linha.appendChild(trilho);

        grafico.appendChild(linha);

    }

    atualizacao.textContent =
        total + " mensagens classificadas | " +
        "Atualizado às " +
        new Date().toLocaleTimeString("pt-BR");

}
