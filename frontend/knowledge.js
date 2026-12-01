// ==========================================
// MILUZ - BASE DE CONHECIMENTO INTELIGENTE
// ==========================================

const $ = id => document.getElementById(id);

let conhecimentos = [];
let processando = false;

// ==========================================
// TRADUÇÕES
// ==========================================

const INTENCOES = {

    RASTREIO_ENTREGA:
        "Rastreamento e entrega",

    PAGAMENTO_REEMBOLSO:
        "Pagamento e reembolso",

    TROCA_DEVOLUCAO:
        "Troca e devolução",

    CONSULTA_BRINQUEDO_PRESENTE:
        "Consulta de produtos",

    DUVIDA_POLITICA:
        "Políticas de atendimento",

    TRANSBORDO_HUMANO:
        "Encaminhamento humano",

    INTENCAO_INDEFINIDA:
        "Intenção não identificada"

};

const STATUS = {

    PENDENTE: "Pendente",

    VALIDADO: "Validado",

    REJEITADO: "Rejeitado",

    ARQUIVADO: "Arquivado"

};

// ==========================================
// COMUNICAÇÃO COM A API
// ==========================================

async function requisitar(url, opcoes = {}) {

    const resposta = await fetch(url, {

        ...opcoes,

        credentials: "same-origin",

        cache: "no-store"

    });

    const dados = await resposta.json();

    if (!resposta.ok) {

        throw new Error(

            typeof dados.detail === "string"

                ? dados.detail

                : `Erro na solicitação (${resposta.status}).`

        );

    }

    return dados;

}

// ==========================================
// VERIFICAR CONEXÃO
// ==========================================

async function verificarConexao() {

    const indicador =
        document.querySelector(".status-dot");

    try {

        const dados = await requisitar("/health");

        if (dados.status !== "online") {

            throw new Error("Servidor indisponível");

        }

        $("connection-status").textContent =
            "Sistema conectado";

        indicador.style.background = "#0FFCBE";

    } catch (erro) {

        $("connection-status").textContent =
            "Sistema indisponível";

        indicador.style.background = "#DC2626";

    }

}

// ==========================================
// FUNÇÕES AUXILIARES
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

function normalizarTexto(texto) {

    return String(texto ?? "")

        .normalize("NFD")

        .replace(/[\u0300-\u036f]/g, "")

        .toLowerCase()

        .trim();

}

function formatarData(data) {

    if (!data) {
        return "Não registrada";
    }

    let texto = String(data).replace(" ", "T");

    if (
        !/(Z|[+-]\d{2}:\d{2})$/.test(texto)
    ) {
        texto += "Z";
    }

    const valor = new Date(texto);

    if (Number.isNaN(valor.getTime())) {

        return "Data indisponível";

    }

    return valor.toLocaleString("pt-BR");

}

// ==========================================
// ATUALIZAR INDICADORES
// ==========================================

function atualizarIndicadores(dados) {

    const indicadores = {

        "total-knowledge":
            dados.total_conhecimentos,

        "pending-knowledge":
            dados.pendentes,

        "validated-knowledge":
            dados.validados,

        "rejected-knowledge":
            dados.rejeitados,

        "archived-knowledge":
            dados.arquivados,

        "total-usage":
            dados.total_utilizacoes

    };

    Object.entries(indicadores).forEach(
        ([id, valor]) => {

            $(id).textContent = valor ?? "—";

        }
    );

}

// ==========================================
// CRIAR BLOCO DE CONTEÚDO
// ==========================================

function criarBloco(titulo, texto, classe = "") {

    const bloco = criarElemento(

        "div",

        `knowledge-content ${classe}`

    );

    bloco.append(

        criarElemento("label", "", titulo),

        criarElemento("p", "", texto || "—")

    );

    return bloco;

}

// ==========================================
// CONTROLAR INTERFACE
// ==========================================

function controlarInterface(bloqueado) {

    processando = bloqueado;

    [

        "refresh-button",

        "toggle-import-button",

        "import-submit-button",

        "evaluation-id",

        "reference-question",

        "reviewed-answer",

        "privacy-confirmation",

        "knowledge-search",

        "knowledge-status-filter",

        "knowledge-intent-filter"

    ].forEach(id => {

        const elemento = $(id);

        if (elemento) {
            elemento.disabled = bloqueado;
        }

    });

    document.querySelectorAll(

        ".knowledge-action, .knowledge-review textarea"

    ).forEach(elemento => {

        elemento.disabled = bloqueado;

    });

}

// ==========================================
// REVISAR CONHECIMENTO
// ==========================================

async function revisarConhecimento(

    conhecimento,

    status,

    observacoes

) {

    if (processando) {
        return;
    }

    if (!observacoes.trim()) {

        alert("Informe as observações da revisão.");

        return;

    }

    const confirmar = window.confirm(

        `Confirma a alteração do conhecimento #${
            conhecimento.id_conhecimento
        } para ${STATUS[status]}?`

    );

    if (!confirmar) {
        return;
    }

    controlarInterface(true);

    try {

        const dados = await requisitar(

            `/knowledge/${conhecimento.id_conhecimento}`,

            {

                method: "PATCH",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    status,

                    observacoes: observacoes.trim()

                })

            }

        );

        alert(

            dados.mensagem ||
            "Revisão registrada com sucesso!"

        );

        await carregarConhecimentos();

    } catch (erro) {

        console.error(erro);

        alert(erro.message);

    } finally {

        controlarInterface(false);

    }

}

// ==========================================
// CRIAR ÁREA DE REVISÃO
// ==========================================

function criarRevisao(conhecimento) {

    const area = criarElemento(

        "div",

        "knowledge-review"

    );

    if (conhecimento.status === "ARQUIVADO") {

        area.appendChild(

            criarElemento(

                "p",

                "knowledge-notice",

                "Conhecimento arquivado e indisponível para reutilização."

            )

        );

        return area;

    }

    const observacoes = criarElemento("textarea");

    observacoes.rows = 3;

    observacoes.maxLength = 3000;

    observacoes.placeholder =
        "Informe o motivo e as observações da revisão.";

    observacoes.setAttribute(

        "aria-label",

        "Observações da revisão"

    );

    area.append(

        criarElemento(

            "label",

            "",

            "Observações da supervisão"

        ),

        observacoes

    );

    const acoes = criarElemento(

        "div",

        "knowledge-actions"

    );

    function criarBotao(texto, classe, status) {

        const botao = criarElemento(

            "button",

            `knowledge-action ${classe}`,

            texto

        );

        botao.type = "button";

        botao.addEventListener("click", () => {

            revisarConhecimento(

                conhecimento,

                status,

                observacoes.value

            );

        });

        return botao;

    }

    if (conhecimento.status === "PENDENTE") {

        area.appendChild(

            criarElemento(

                "p",

                "knowledge-notice",

                "Antes de validar, confira a precisão, a segurança, a conformidade e a ausência de informações pessoais."

            )

        );

        acoes.append(

            criarBotao(

                "Rejeitar conhecimento",

                "reject",

                "REJEITADO"

            ),

            criarBotao(

                "Validar conhecimento",

                "validate",

                "VALIDADO"

            )

        );

    }

    if (

        conhecimento.status === "VALIDADO" ||

        conhecimento.status === "REJEITADO"

    ) {

        acoes.appendChild(

            criarBotao(

                "Arquivar conhecimento",

                "archive",

                "ARQUIVADO"

            )

        );

    }

    area.appendChild(acoes);

    return area;

}

// ==========================================
// CRIAR CARTÃO DE CONHECIMENTO
// ==========================================

function criarCard(conhecimento) {

    const card = criarElemento(

        "article",

        "knowledge-card"

    );

    const cabecalho = criarElemento(

        "div",

        "knowledge-card-header"

    );

    cabecalho.append(

        criarElemento(

            "h3",

            "",

            `Conhecimento #${conhecimento.id_conhecimento}`

        ),

        criarElemento(

            "span",

            `knowledge-status ${conhecimento.status.toLowerCase()}`,

            STATUS[conhecimento.status] ||
            conhecimento.status

        )

    );

    card.appendChild(cabecalho);

    card.appendChild(

        criarElemento(

            "span",

            "knowledge-category",

            INTENCOES[conhecimento.intencao] ||

            conhecimento.intencao

        )

    );

    card.appendChild(

        criarBloco(

            "PERGUNTA DE REFERÊNCIA",

            conhecimento.pergunta_referencia

        )

    );

    card.appendChild(

        criarBloco(

            conhecimento.status === "VALIDADO"

                ? "RESPOSTA VALIDADA"

                : "RESPOSTA REVISADA",

            conhecimento.resposta_validada,

            conhecimento.status === "VALIDADO"

                ? "validated-answer"

                : ""

        )

    );

    if (conhecimento.observacoes) {

        card.appendChild(

            criarBloco(

                "OBSERVAÇÕES DA SUPERVISÃO",

                conhecimento.observacoes

            )

        );

    }

    const metadados = criarElemento(

        "div",

        "knowledge-meta"

    );

    const detalhes = [

        `Avaliação de origem: #${conhecimento.id_avaliacao}`,

        `Utilizações: ${conhecimento.total_utilizacoes}`,

        `Cadastro: ${formatarData(
            conhecimento.data_criacao
        )}`,

        `Validação: ${formatarData(
            conhecimento.data_validacao
        )}`

    ];

    detalhes.forEach(texto => {

        metadados.appendChild(

            criarElemento("p", "", texto)

        );

    });

    card.appendChild(metadados);

    card.appendChild(

        criarRevisao(conhecimento)

    );

    return card;

}

// ==========================================
// PESQUISAR E FILTRAR CONHECIMENTOS
// ==========================================

function renderizarConhecimentos() {

    const lista = $("knowledge-list");

    lista.replaceChildren();

    const pesquisa = normalizarTexto(

        $("knowledge-search").value

    );

    const status = $("knowledge-status-filter").value;

    const intencao = $("knowledge-intent-filter").value;

    const filtrados = conhecimentos.filter(item => {

        const texto = normalizarTexto(

            [

                item.pergunta_referencia,

                item.resposta_validada,

                item.intencao,

                INTENCOES[item.intencao],

                item.observacoes

            ].join(" ")

        );

        const correspondePesquisa =

            !pesquisa || texto.includes(pesquisa);

        const correspondeStatus =

            status === "TODOS" ||

            item.status === status;

        const correspondeIntencao =

            intencao === "TODAS" ||

            item.intencao === intencao;

        return (

            correspondePesquisa &&

            correspondeStatus &&

            correspondeIntencao

        );

    });

    $("knowledge-results").textContent =

        `${filtrados.length} de ${conhecimentos.length} conhecimento(s) encontrado(s).`;

    if (!filtrados.length) {

        lista.appendChild(

            criarElemento(

                "p",

                "empty-state",

                "Nenhum conhecimento encontrado."

            )

        );

        return;

    }

    filtrados.forEach(conhecimento => {

        lista.appendChild(

            criarCard(conhecimento)

        );

    });

}

// ==========================================
// CARREGAR BASE DE CONHECIMENTO
// ==========================================

async function carregarConhecimentos() {

    try {

        const dados = await requisitar("/knowledge");

        conhecimentos = Array.isArray(

            dados.conhecimentos

        )

            ? dados.conhecimentos

            : [];

        atualizarIndicadores(dados);

        renderizarConhecimentos();

        $("last-update").textContent =

            `Última atualização: ${
                new Date().toLocaleString("pt-BR")
            }`;

    } catch (erro) {

        console.error(erro);

        conhecimentos = [];

        atualizarIndicadores({});

        $("knowledge-results").textContent =

            "Consulta indisponível.";

        $("knowledge-list").replaceChildren(

            criarElemento(

                "p",

                "empty-state",

                "Não foi possível consultar a base de conhecimento."

            )

        );

        $("last-update").textContent =

            "Falha na sincronização.";

    }

}

// ==========================================
// ABRIR FORMULÁRIO DE IMPORTAÇÃO
// ==========================================

function alternarFormulario() {

    if (processando) {
        return;
    }

    const formulario = $("knowledge-import-form");

    formulario.hidden = !formulario.hidden;

    $("toggle-import-button").textContent =

        formulario.hidden

            ? "Novo conhecimento"

            : "Fechar formulário";

    $("toggle-import-button").setAttribute(

        "aria-expanded",

        String(!formulario.hidden)

    );

}

// ==========================================
// IMPORTAR NOVO CONHECIMENTO
// ==========================================

async function importarConhecimento(evento) {

    evento.preventDefault();

    if (processando) {
        return;
    }

    const idAvaliacao = Number(

        $("evaluation-id").value

    );

    const pergunta =

        $("reference-question").value.trim();

    const resposta =

        $("reviewed-answer").value.trim();

    if (

        !Number.isInteger(idAvaliacao) ||

        idAvaliacao <= 0

    ) {

        alert("Informe uma avaliação válida.");

        return;

    }

    if (!pergunta || !resposta) {

        alert("Preencha a pergunta e a resposta.");

        return;

    }

    if (!$("privacy-confirmation").checked) {

        alert("Confirme a revisão de privacidade.");

        return;

    }

    controlarInterface(true);

    $("import-submit-button").textContent =

        "Importando conhecimento...";

    try {

        const dados = await requisitar(

            "/knowledge",

            {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    id_avaliacao: idAvaliacao,

                    pergunta_referencia: pergunta,

                    resposta_revisada: resposta

                })

            }

        );

        alert(

            dados.mensagem ||

            "Conhecimento importado com sucesso!"

        );

        $("knowledge-import-form").reset();

        $("knowledge-import-form").hidden = true;

        $("toggle-import-button").textContent =

            "Novo conhecimento";

        $("toggle-import-button").setAttribute(

            "aria-expanded",

            "false"

        );

        $("knowledge-status-filter").value =

            "TODOS";

        $("knowledge-intent-filter").value =

            "TODAS";

        $("knowledge-search").value = "";

        await carregarConhecimentos();

    } catch (erro) {

        console.error(erro);

        alert(erro.message);

    } finally {

        controlarInterface(false);

        $("import-submit-button").textContent =

            "Importar conhecimento";

    }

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

        await carregarConhecimentos();

    } finally {

        controlarInterface(false);

    }

}

// ==========================================
// EVENTOS DA INTERFACE
// ==========================================

$("refresh-button").addEventListener(

    "click",

    atualizarDados

);

$("toggle-import-button").addEventListener(

    "click",

    alternarFormulario

);

$("knowledge-import-form").addEventListener(

    "submit",

    importarConhecimento

);

$("knowledge-search").addEventListener(

    "input",

    renderizarConhecimentos

);

$("knowledge-status-filter").addEventListener(

    "change",

    renderizarConhecimentos

);

$("knowledge-intent-filter").addEventListener(

    "change",

    renderizarConhecimentos

);

// ==========================================
// INICIALIZAÇÃO
// ==========================================

atualizarDados();
