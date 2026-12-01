// ==========================================
// MILUZ - MONITORIA HUMANA
// ==========================================

const $ = id => document.getElementById(id);

const API = "/human-quality";

let atendimentos = [];
let atendentes = [];
let processando = false;

const CRITERIOS = [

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

const INTENCOES = {

    RASTREIO_ENTREGA: "Rastreamento e entrega",

    PAGAMENTO_REEMBOLSO: "Pagamento e reembolso",

    TROCA_DEVOLUCAO: "Troca e devolução",

    CONSULTA_BRINQUEDO_PRESENTE: "Consulta de produtos",

    DUVIDA_POLITICA: "Políticas de atendimento",

    TRANSBORDO_HUMANO: "Atendimento humano",

    INTENCAO_INDEFINIDA: "Outras solicitações"

};

const CANAIS = {

    CHAT: "Chat",

    EMAIL: "E-mail",

    WHATSAPP: "WhatsApp",

    MARKETPLACE: "Marketplace",

    TELEFONE: "Telefone"

};

const RESULTADOS = {

    APROVADA: "Aprovada",

    CORRIGIDA: "Corrigida",

    REPROVADA: "Reprovada"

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

    if (resposta.status === 401) {

        window.location.replace("/login.html");

        throw new Error("Sessão expirada.");

    }

    const dados = await resposta.json();

    if (!resposta.ok) {

        throw new Error(

            typeof dados.detail === "string"

                ? dados.detail

                : "Não foi possível realizar a operação."

        );

    }

    return dados;

}


// ==========================================
// FUNÇÕES AUXILIARES
// ==========================================

function elemento(tag, classe = "", texto = "") {

    const item = document.createElement(tag);

    if (classe) {

        item.className = classe;

    }

    item.textContent = texto;

    return item;

}


function percentual(valor) {

    if (valor === null || valor === undefined) {

        return "—";

    }

    return Number(valor).toLocaleString("pt-BR", {

        maximumFractionDigits: 2

    }) + "%";

}


function formatarData(data) {

    if (!data) {

        return "Não registrada";

    }

    let texto = String(data).replace(" ", "T");

    if (!/(Z|[+-]\d{2}:\d{2})$/.test(texto)) {

        texto += "Z";

    }

    const valor = new Date(texto);

    return Number.isNaN(valor.getTime())

        ? "Data indisponível"

        : valor.toLocaleString("pt-BR");

}


function normalizar(texto) {

    return String(texto ?? "")

        .normalize("NFD")

        .replace(/[\u0300-\u036f]/g, "")

        .toLowerCase()

        .trim();

}


function mensagem(item, texto, tipo) {

    item.className = `form-message ${tipo}`;

    item.textContent = texto;

    item.hidden = false;

}


function criarOpcao(valor, texto) {

    const opcao = elemento("option", "", texto);

    opcao.value = valor;

    return opcao;

}


// ==========================================
// VERIFICAR CONEXÃO
// ==========================================

async function verificarConexao() {

    try {

        const dados = await requisitar("/health");

        $("connection-status").textContent =

            dados.status === "online"

                ? "Sistema conectado"

                : "Sistema indisponível";

    } catch {

        $("connection-status").textContent =

            "Sistema indisponível";

    }

}


// ==========================================
// ATUALIZAR INDICADORES
// ==========================================

function atualizarIndicadores(dados) {

    $("total-interactions").textContent =

        dados.total_atendimentos;

    $("pending-reviews").textContent =

        dados.pendentes;

    $("reviewed-interactions").textContent =

        dados.avaliados;

    $("quality-score").textContent =

        percentual(dados.indice_qualidade);

    $("critical-failures").textContent =

        dados.falhas_criticas;

    $("critical-rate").textContent =

        percentual(dados.taxa_falhas_criticas);

    $("approved-reviews").textContent =

        dados.aprovados;

    $("corrected-reviews").textContent =

        dados.corrigidos;

    $("rejected-reviews").textContent =

        dados.reprovados;

    renderizarCriterios(

        dados.desempenho_criterios || {}

    );

    renderizarDesempenho(

        dados.desempenho_atendentes || []

    );

}


// ==========================================
// DESEMPENHO POR CRITÉRIO
// ==========================================

function renderizarCriterios(dados) {

    const painel = $("criteria-performance");

    painel.replaceChildren();

    CRITERIOS.forEach(criterio => {

        const valor = dados[criterio.chave];

        const bloco = elemento(

            "div",

            "criterion-performance"

        );

        const cabecalho = elemento(

            "div",

            "criterion-heading"

        );

        cabecalho.append(

            elemento(

                "strong",

                "",

                criterio.nome

            ),

            elemento(

                "span",

                "",

                percentual(valor)

            )

        );

        const trilha = elemento(

            "div",

            "criterion-track"

        );

        const preenchimento = elemento(

            "div",

            "criterion-fill"

        );

        preenchimento.style.width =

            `${Math.min(100, Math.max(0, Number(valor) || 0))}%`;

        trilha.appendChild(preenchimento);

        bloco.append(cabecalho, trilha);

        painel.appendChild(bloco);

    });

}


// ==========================================
// DESEMPENHO POR ATENDENTE
// ==========================================

function renderizarDesempenho(registros) {

    const tabela = $("agent-performance");

    tabela.replaceChildren();

    if (!registros.length) {

        const linha = elemento("tr");

        const coluna = elemento(

            "td",

            "empty-state",

            "Nenhuma monitoria registrada."

        );

        coluna.colSpan = 4;

        linha.appendChild(coluna);

        tabela.appendChild(linha);

        return;

    }

    registros.forEach(item => {

        const linha = elemento("tr");

        linha.append(

            elemento("td", "", item.nome),

            elemento("td", "", item.avaliacoes),

            elemento(

                "td",

                "performance-score",

                percentual(item.nota_media)

            ),

            elemento(

                "td",

                item.falhas_criticas > 0

                    ? "performance-critical"

                    : "",

                item.falhas_criticas

            )

        );

        tabela.appendChild(linha);

    });

}


// ==========================================
// CONSULTAR ATENDENTES
// ==========================================

function carregarOpcoesAtendentes() {

    const cadastro = $("agent-select");

    const filtro = $("agent-filter");

    const selecionado = cadastro.value;

    const filtroAnterior = filtro.value;

    cadastro.replaceChildren(

        criarOpcao("", "Selecione um atendente")

    );

    filtro.replaceChildren(

        criarOpcao("TODOS", "Todos os atendentes")

    );

    atendentes.forEach(item => {

        cadastro.appendChild(

            criarOpcao(

                item.id_atendente,

                item.nome

            )

        );

    });

    const todos = new Map();

    atendentes.forEach(item => {

        todos.set(

            String(item.id_atendente),

            item.nome

        );

    });

    atendimentos.forEach(item => {

        todos.set(

            String(item.id_atendente),

            item.nome_atendente

        );

    });

    todos.forEach((nome, id) => {

        filtro.appendChild(

            criarOpcao(id, nome)

        );

    });

    if (

        Array.from(cadastro.options)

            .some(o => o.value === selecionado)

    ) {

        cadastro.value = selecionado;

    }

    if (todos.has(filtroAnterior)) {

        filtro.value = filtroAnterior;

    }

    if (!atendentes.length) {

        cadastro.replaceChildren(

            criarOpcao(

                "",

                "Cadastre um atendente em Gestão de Usuários"

            )

        );

    }

}


// ==========================================
// REGISTRAR ATENDIMENTO
// ==========================================

async function registrarAtendimento(evento) {

    evento.preventDefault();

    if (processando) {

        return;

    }

    const aviso = $("interaction-message");

    const idAtendente = Number(

        $("agent-select").value

    );

    const textoCliente =

        $("customer-message").value.trim();

    const textoAtendente =

        $("agent-response").value.trim();

    if (!idAtendente || !textoCliente || !textoAtendente) {

        mensagem(

            aviso,

            "Preencha todos os campos obrigatórios.",

            "error"

        );

        return;

    }

    if (!$("privacy-confirmation").checked) {

        mensagem(

            aviso,

            "Confirme que os dados são demonstrativos.",

            "error"

        );

        return;

    }

    const dados = {

        id_atendente: idAtendente,

        mensagem_cliente: textoCliente,

        resposta_atendente: textoAtendente,

        intencao: $("intent-select").value,

        canal: $("channel-select").value

    };

    const botao = $("register-interaction-button");

    processando = true;

    botao.disabled = true;

    botao.textContent = "Registrando...";

    try {

        const resposta = await requisitar(

            `${API}/interactions`,

            {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify(dados)

            }

        );

        $("interaction-form").reset();

        mensagem(

            aviso,

            resposta.mensagem ||

            "Atendimento registrado com sucesso!",

            "success"

        );

        await carregarDados();

    } catch (erro) {

        mensagem(

            aviso,

            erro.message,

            "error"

        );

    } finally {

        processando = false;

        botao.disabled = false;

        botao.textContent = "Registrar atendimento";

    }

}


// ==========================================
// BLOCOS DE MENSAGEM
// ==========================================

function criarMensagem(titulo, texto, classe = "") {

    const bloco = elemento(

        "div",

        `human-message ${classe}`

    );

    bloco.append(

        elemento("label", "", titulo),

        elemento("p", "", texto || "Não informado")

    );

    return bloco;

}


// ==========================================
// CRIAR FORMULÁRIO DE MONITORIA
// ==========================================

function criarFormularioMonitoria(atendimento) {

    const painel = elemento(

        "div",

        "human-evaluation"

    );

    painel.appendChild(

        elemento(

            "h3",

            "human-evaluation-title",

            "Avaliação da supervisão"

        )

    );

    const formulario = elemento(

        "form",

        "quality-form"

    );

    const grade = elemento(

        "div",

        "human-criteria-grid"

    );

    const campos = {};

    CRITERIOS.forEach(criterio => {

        const campo = elemento(

            "div",

            "evaluation-field"

        );

        const id =

            `monitoria-${atendimento.id_atendimento}-${criterio.chave}`;

        const label = elemento(

            "label",

            "",

            `${criterio.nome} (${criterio.peso}%)`

        );

        label.htmlFor = id;

        const select = elemento("select");

        select.id = id;

        select.required = true;

        select.appendChild(

            criarOpcao("", "Selecione a nota")

        );

        for (let nota = 0; nota <= 5; nota++) {

            select.appendChild(

                criarOpcao(nota, `${nota} / 5`)

            );

        }

        campos[criterio.chave] = select;

        campo.append(label, select);

        grade.appendChild(campo);

    });

    formulario.appendChild(grade);

    // PAINEL DE PONTUAÇÃO

    const pontuacao = elemento(

        "div",

        "human-score"

    );

    const notaFinal = elemento("h3", "", "—");

    const classificacao = elemento(

        "p",

        "",

        "Aguardando preenchimento dos critérios"

    );

    pontuacao.append(

        elemento("label", "", "ÍNDICE DE QUALIDADE"),

        notaFinal,

        classificacao

    );

    formulario.appendChild(pontuacao);

    // FALHA CRÍTICA

    const campoCritico = elemento(

        "label",

        "checkbox-field"

    );

    const critica = elemento("input");

    critica.type = "checkbox";

    campoCritico.append(

        critica,

        document.createTextNode(

            "Identificada falha crítica"

        )

    );

    formulario.appendChild(campoCritico);

    // RESULTADO DA AVALIAÇÃO

    const campoResultado = elemento(

        "div",

        "evaluation-field"

    );

    const resultado = elemento("select");

    resultado.required = true;

    resultado.id =

        `resultado-${atendimento.id_atendimento}`;

    const labelResultado = elemento(

        "label",

        "",

        "Resultado da avaliação"

    );

    labelResultado.htmlFor = resultado.id;

    resultado.append(

        criarOpcao("", "Selecione o resultado"),

        criarOpcao("APROVADA", "Aprovar atendimento"),

        criarOpcao("CORRIGIDA", "Corrigir atendimento"),

        criarOpcao("REPROVADA", "Reprovar atendimento")

    );

    campoResultado.append(

        labelResultado,

        resultado

    );

    formulario.appendChild(campoResultado);

    // OBSERVAÇÕES

    const campoFeedback = elemento(

        "div",

        "evaluation-field"

    );

    const feedback = elemento("textarea");

    feedback.id =

        `feedback-${atendimento.id_atendimento}`;

    feedback.rows = 4;

    feedback.maxLength = 3000;

    feedback.placeholder =

        "Descreva os pontos positivos e as oportunidades de melhoria.";

    const labelFeedback = elemento(

        "label",

        "",

        "Observações da supervisão"

    );

    labelFeedback.htmlFor = feedback.id;

    campoFeedback.append(

        labelFeedback,

        feedback

    );

    formulario.appendChild(campoFeedback);

    // RESPOSTA CORRIGIDA

    const campoCorrecao = elemento(

        "div",

        "evaluation-field"

    );

    campoCorrecao.hidden = true;

    const correcao = elemento("textarea");

    correcao.id =

        `correcao-${atendimento.id_atendimento}`;

    correcao.rows = 5;

    correcao.maxLength = 5000;

    correcao.placeholder =

        "Insira a resposta corrigida.";

    const labelCorrecao = elemento(

        "label",

        "",

        "Resposta corrigida"

    );

    labelCorrecao.htmlFor = correcao.id;

    campoCorrecao.append(

        labelCorrecao,

        correcao

    );

    formulario.appendChild(campoCorrecao);

    const aviso = elemento(

        "div",

        "form-message"

    );

    aviso.hidden = true;

    aviso.setAttribute("role", "status");

    formulario.appendChild(aviso);

    const botao = elemento(

        "button",

        "evaluation-submit",

        "Registrar monitoria"

    );

    botao.type = "submit";

    botao.disabled = true;

    formulario.appendChild(botao);


    // ======================================
    // CALCULAR PONTUAÇÃO
    // ======================================

    function atualizarPontuacao() {

        const completo = CRITERIOS.every(

            criterio =>

                campos[criterio.chave].value !== ""

        );

        const nota = CRITERIOS.reduce(

            (total, criterio) =>

                total +

                (

                    Number(campos[criterio.chave].value)

                    / 5

                ) * criterio.peso,

            0

        );

        const notaCalculada = Math.round(nota * 100) / 100;

        notaFinal.textContent = completo

            ? percentual(notaCalculada)

            : "—";

        pontuacao.classList.toggle(

            "critical",

            critica.checked

        );

        if (critica.checked) {

            classificacao.textContent =

                "Reprovada por falha crítica";

            resultado.value = "REPROVADA";

            resultado.disabled = true;

        } else {

            resultado.disabled = false;

            classificacao.textContent =

                !completo

                    ? "Aguardando preenchimento dos critérios"

                    : notaCalculada >= 90

                        ? "Excelente"

                        : notaCalculada >= 70

                            ? "Precisa de melhorias"

                            : "Insatisfatória";

        }

        const aprovar = resultado.querySelector(

            'option[value="APROVADA"]'

        );

        aprovar.disabled =

            !completo ||

            notaCalculada < 90 ||

            critica.checked;

        if (

            resultado.value === "APROVADA" &&

            aprovar.disabled

        ) {

            resultado.value = "";

        }

        const corrigir =

            resultado.value === "CORRIGIDA";

        campoCorrecao.hidden = !corrigir;

        correcao.required = corrigir;

        feedback.required =

            resultado.value !== "APROVADA";

        botao.disabled =

            !completo ||

            !resultado.value ||

            (

                feedback.required &&

                !feedback.value.trim()

            ) ||

            (

                corrigir &&

                !correcao.value.trim()

            );

    }

    Object.values(campos).forEach(campo => {

        campo.addEventListener(

            "change",

            atualizarPontuacao

        );

    });

    critica.addEventListener(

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

    correcao.addEventListener(

        "input",

        atualizarPontuacao

    );


    // ======================================
    // SALVAR A AVALIAÇÃO
    // ======================================

    formulario.addEventListener(

        "submit",

        async evento => {

            evento.preventDefault();

            if (processando || botao.disabled) {

                return;

            }

            const notas = {};

            CRITERIOS.forEach(criterio => {

                notas[criterio.chave] = Number(

                    campos[criterio.chave].value

                );

            });

            const dados = {

                notas,

                resultado: resultado.value,

                falha_critica: critica.checked,

                feedback: feedback.value.trim(),

                resposta_corrigida:

                    resultado.value === "CORRIGIDA"

                        ? correcao.value.trim()

                        : ""

            };

            const confirmado = window.confirm(

                "Deseja registrar esta monitoria?"

            );

            if (!confirmado) {

                return;

            }

            processando = true;

            botao.disabled = true;

            botao.textContent = "Registrando...";

            try {

                const resposta = await requisitar(

                    `${API}/reviews/${atendimento.id_atendimento}`,

                    {

                        method: "POST",

                        headers: {

                            "Content-Type": "application/json"

                        },

                        body: JSON.stringify(dados)

                    }

                );

                alert(

                    resposta.mensagem ||

                    "Monitoria registrada com sucesso!"

                );

                await carregarDados();

            } catch (erro) {

                mensagem(

                    aviso,

                    erro.message,

                    "error"

                );

            } finally {

                processando = false;

                botao.textContent = "Registrar monitoria";

                atualizarPontuacao();

            }

        }

    );

    atualizarPontuacao();

    painel.appendChild(formulario);

    return painel;

}


// ==========================================
// EXIBIR MONITORIA CONCLUÍDA
// ==========================================

function criarMonitoriaConcluida(item) {

    const painel = elemento(

        "div",

        "human-evaluation"

    );

    const pontuacao = elemento(

        "div",

        Number(item.falha_critica)

            ? "human-score critical"

            : "human-score"

    );

    pontuacao.append(

        elemento("label", "", "NOTA FINAL"),

        elemento(

            "h3",

            "",

            percentual(item.nota_final)

        ),

        elemento(

            "p",

            "",

            Number(item.falha_critica)

                ? "Reprovada por falha crítica"

                : RESULTADOS[item.resultado] || item.resultado

        )

    );

    painel.appendChild(pontuacao);

    const grade = elemento(

        "div",

        "human-criteria-grid"

    );

    grade.style.margin = "24px 0";

    CRITERIOS.forEach(criterio => {

        const campo = elemento(

            "div",

            "evaluation-field"

        );

        campo.append(

            elemento(

                "label",

                "",

                `${criterio.nome} (${criterio.peso}%)`

            ),

            elemento(

                "p",

                "",

                `${item[criterio.chave]} / 5`

            )

        );

        grade.appendChild(campo);

    });

    painel.appendChild(grade);

    if (item.feedback) {

        painel.appendChild(

            criarMensagem(

                "OBSERVAÇÕES DA SUPERVISÃO",

                item.feedback

            )

        );

    }

    if (item.resposta_corrigida) {

        painel.appendChild(

            criarMensagem(

                "RESPOSTA CORRIGIDA",

                item.resposta_corrigida,

                "human-response"

            )

        );

    }

    painel.appendChild(

        elemento(

            "p",

            "human-interaction-footer",

            `Avaliada por: ${item.nome_supervisor || "Supervisor"} | ${formatarData(item.data_avaliacao)}`

        )

    );

    return painel;

}


// ==========================================
// CRIAR CARTÃO DE ATENDIMENTO
// ==========================================

function criarCardAtendimento(item) {

    const card = elemento(

        "article",

        "human-interaction-card"

    );

    const cabecalho = elemento(

        "div",

        "human-interaction-header"

    );

    const avaliada =

        item.status_qualidade === "AVALIADA";

    cabecalho.append(

        elemento(

            "h3",

            "",

            `Atendimento #${item.id_atendimento}`

        ),

        elemento(

            "span",

            `human-status ${avaliada ? "avaliada" : "pendente"}`,

            avaliada ? "Avaliado" : "Aguardando avaliação"

        )

    );

    card.appendChild(cabecalho);

    const metadados = elemento(

        "div",

        "human-interaction-meta"

    );

    [

        item.nome_atendente,

        CANAIS[item.canal] || item.canal,

        INTENCOES[item.intencao] || item.intencao,

        "Atendimento humano",

        "Demonstrativo"

    ].forEach(texto => {

        metadados.appendChild(

            elemento(

                "span",

                "human-meta-tag",

                texto

            )

        );

    });

    card.appendChild(metadados);

    card.append(

        criarMensagem(

            "MENSAGEM DO CLIENTE",

            item.mensagem_cliente

        ),

        criarMensagem(

            "RESPOSTA DO ATENDENTE",

            item.resposta_atendente,

            "human-response"

        ),

        elemento(

            "p",

            "human-interaction-footer",

            `Registrado em: ${formatarData(item.data_atendimento)}`

        )

    );

    if (avaliada) {

        card.appendChild(

            criarMonitoriaConcluida(item)

        );

    } else {

        card.appendChild(

            criarFormularioMonitoria(item)

        );

    }

    return card;

}


// ==========================================
// PESQUISAR E FILTRAR ATENDIMENTOS
// ==========================================

function renderizarAtendimentos() {

    const lista = $("interactions-list");

    lista.replaceChildren();

    const pesquisa = normalizar(

        $("interaction-search").value

    );

    const agente = $("agent-filter").value;

    const status = $("status-filter").value;

    const filtrados = atendimentos.filter(item => {

        const texto = normalizar(

            [

                item.nome_atendente,

                item.mensagem_cliente,

                item.resposta_atendente,

                INTENCOES[item.intencao],

                CANAIS[item.canal]

            ].join(" ")

        );

        return (

            (!pesquisa || texto.includes(pesquisa))

            &&

            (

                agente === "TODOS" ||

                String(item.id_atendente) === agente

            )

            &&

            (

                status === "TODAS" ||

                item.status_qualidade === status

            )

        );

    });

    $("interaction-results").textContent =

        `${filtrados.length} de ${atendimentos.length} atendimento(s).`;

    if (!filtrados.length) {

        lista.appendChild(

            elemento(

                "p",

                "empty-state",

                "Nenhum atendimento encontrado."

            )

        );

        return;

    }

    filtrados.forEach(item => {

        lista.appendChild(

            criarCardAtendimento(item)

        );

    });

}


// ==========================================
// ABRIR FORMULÁRIO DE REGISTRO
// ==========================================

function alternarFormulario() {

    if (processando) {

        return;

    }

    const formulario = $("interaction-form");

    formulario.hidden = !formulario.hidden;

    $("toggle-interaction-form").textContent =

        formulario.hidden

            ? "Novo atendimento"

            : "Fechar formulário";

    $("toggle-interaction-form").setAttribute(

        "aria-expanded",

        String(!formulario.hidden)

    );

    if (!formulario.hidden && !atendentes.length) {

        mensagem(

            $("interaction-message"),

            "Cadastre primeiro um usuário com perfil Atendente na Gestão de Usuários.",

            "info"

        );

    }

}


// ==========================================
// CARREGAR DADOS DA API
// ==========================================

async function carregarDados() {

    const [

        dadosAtendentes,

        dadosAtendimentos,

        indicadores

    ] = await Promise.all([

        requisitar(`${API}/agents`),

        requisitar(`${API}/interactions`),

        requisitar(`${API}/metrics`)

    ]);

    atendentes = dadosAtendentes.atendentes || [];

    atendimentos = dadosAtendimentos.atendimentos || [];

    carregarOpcoesAtendentes();

    atualizarIndicadores(indicadores);

    renderizarAtendimentos();

    $("last-update").textContent =

        `Última atualização: ${new Date().toLocaleString("pt-BR")}`;

}


// ==========================================
// ATUALIZAÇÃO GERAL
// ==========================================

async function atualizarDados() {

    if (processando) {

        return;

    }

    processando = true;

    $("refresh-button").disabled = true;

    try {

        await verificarConexao();

        await carregarDados();

    } catch (erro) {

        console.error(erro);

        $("interactions-list").replaceChildren(

            elemento(

                "p",

                "empty-state",

                erro.message

            )

        );

        $("last-update").textContent =

            "Falha na atualização dos dados.";

    } finally {

        processando = false;

        $("refresh-button").disabled = false;

    }

}


// ==========================================
// EVENTOS
// ==========================================

$("refresh-button").addEventListener(

    "click",

    atualizarDados

);

$("toggle-interaction-form").addEventListener(

    "click",

    alternarFormulario

);

$("interaction-form").addEventListener(

    "submit",

    registrarAtendimento

);

$("interaction-search").addEventListener(

    "input",

    renderizarAtendimentos

);

$("agent-filter").addEventListener(

    "change",

    renderizarAtendimentos

);

$("status-filter").addEventListener(

    "change",

    renderizarAtendimentos

);


// ==========================================
// INICIALIZAÇÃO
// ==========================================

atualizarDados();
