// ==========================================
// MILUZ - INDICADORES AVANÇADOS DE QUALIDADE
// ==========================================

const $ = id => document.getElementById(id);

const API = "/quality-analytics/overview";

let processando = false;

const CRITERIOS = {

    assertividade: "Assertividade",

    procedimentos: "Conformidade com procedimentos",

    resolucao: "Capacidade de resolução",

    empatia: "Empatia e cordialidade",

    clareza: "Clareza e objetividade",

    seguranca: "Segurança e confiabilidade"

};


// ==========================================
// COMUNICAÇÃO COM A API
// ==========================================

async function requisitar(url) {

    const resposta = await fetch(url, {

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

                : "Não foi possível consultar os indicadores."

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


function numero(valor) {

    if (valor === null || valor === undefined) {

        return "—";

    }

    return Number(valor).toLocaleString("pt-BR", {

        maximumFractionDigits: 2

    });

}


function percentual(valor) {

    if (valor === null || valor === undefined) {

        return "—";

    }

    return numero(valor) + "%";

}


function definirTexto(id, valor) {

    const item = $(id);

    if (item) {

        item.textContent = valor ?? "—";

    }

}


function definirBarra(id, valor) {

    const item = $(id);

    if (!item) {

        return;

    }

    const largura = Math.min(

        100,

        Math.max(0, Number(valor) || 0)

    );

    item.style.width = `${largura}%`;

}


function mostrarMensagem(texto, tipo = "info") {

    const aviso = $("analytics-message");

    aviso.textContent = texto;

    aviso.className = `analytics-message ${tipo}`;

    aviso.hidden = false;

}


function limparMensagem() {

    $("analytics-message").hidden = true;

    $("analytics-message").textContent = "";

}


// ==========================================
// VERIFICAR CONEXÃO
// ==========================================

async function verificarConexao() {

    const indicador =

        document.querySelector(".status-dot");

    try {

        const dados = await requisitar("/health");

        const conectado = dados.status === "online";

        definirTexto(

            "connection-status",

            conectado

                ? "Sistema conectado"

                : "Sistema indisponível"

        );

        if (indicador) {

            indicador.style.background = conectado

                ? "#0FFCBE"

                : "#DC2626";

        }

    } catch {

        definirTexto(

            "connection-status",

            "Sistema indisponível"

        );

        if (indicador) {

            indicador.style.background = "#DC2626";

        }

    }

}


// ==========================================
// INDICADORES CONSOLIDADOS
// ==========================================

function atualizarIndicadores(dados) {

    const consolidado = dados.consolidado;

    const ia = dados.qualidade_ia;

    const humano = dados.qualidade_humana;

    definirTexto(

        "total-reviews",

        numero(consolidado.total_avaliacoes)

    );

    definirTexto(

        "overall-quality",

        percentual(consolidado.indice_qualidade)

    );

    definirTexto(

        "ai-quality",

        percentual(ia.indice_qualidade)

    );

    definirTexto(

        "human-quality",

        percentual(humano.indice_qualidade)

    );

    definirTexto(

        "critical-failures",

        numero(consolidado.falhas_criticas)

    );

    definirTexto(

        "critical-rate",

        percentual(consolidado.taxa_falhas_criticas)

    );

}


// ==========================================
// COMPARATIVO IA E HUMANO
// ==========================================

function atualizarComparativo(ia, humano) {

    definirTexto(

        "ai-comparison-value",

        percentual(ia.indice_qualidade)

    );

    definirTexto(

        "human-comparison-value",

        percentual(humano.indice_qualidade)

    );

    definirBarra(

        "ai-comparison-bar",

        ia.indice_qualidade

    );

    definirBarra(

        "human-comparison-bar",

        humano.indice_qualidade

    );

    definirTexto(

        "ai-review-count",

        `${ia.avaliados} avaliação(ões) da IA`

    );

    definirTexto(

        "human-review-count",

        `${humano.avaliados} avaliação(ões) humana(s)`

    );

    if (

        ia.indice_qualidade === null ||

        humano.indice_qualidade === null

    ) {

        definirTexto("quality-difference", "—");

        definirTexto(

            "quality-insight",

            "Ainda não existem avaliações suficientes para comparar as duas modalidades."

        );

        return;

    }

    const diferenca =

        humano.indice_qualidade -

        ia.indice_qualidade;

    const magnitude = Math.abs(diferenca);

    definirTexto(

        "quality-difference",

        `${numero(magnitude)} p.p.`

    );

    let analise;

    if (diferenca > 0) {

        analise =

            `O atendimento humano apresentou índice médio ${numero(magnitude)} pontos percentuais superior ao da inteligência artificial nos registros avaliados.`;

    } else if (diferenca < 0) {

        analise =

            `A inteligência artificial apresentou índice médio ${numero(magnitude)} pontos percentuais superior ao do atendimento humano nos registros avaliados.`;

    } else {

        analise =

            "As duas modalidades apresentaram o mesmo índice médio de qualidade.";

    }

    analise +=

        " Os resultados são demonstrativos e dependem do volume e do perfil das avaliações.";

    definirTexto("quality-insight", analise);

}


// ==========================================
// GRÁFICO DE DISTRIBUIÇÃO
// ==========================================

function atualizarDistribuicao(dados) {

    const total = dados.total_avaliacoes;

    const totalIA = dados.avaliacoes_ia;

    const totalHumano = dados.avaliacoes_humanas;

    const grafico = $("distribution-chart");

    definirTexto(

        "distribution-total",

        numero(total)

    );

    if (!total) {

        grafico.style.background = "#E3EFFA";

        definirTexto("distribution-ai", "—");

        definirTexto("distribution-human", "—");

        grafico.setAttribute(

            "aria-label",

            "Nenhuma avaliação disponível."

        );

        return;

    }

    const percentualIA = totalIA / total * 100;

    const percentualHumano =

        totalHumano / total * 100;

    grafico.style.background = `conic-gradient(

        #106EBE 0% ${percentualIA}%,

        #079C80 ${percentualIA}% 100%

    )`;

    definirTexto(

        "distribution-ai",

        `${totalIA} (${percentual(percentualIA)})`

    );

    definirTexto(

        "distribution-human",

        `${totalHumano} (${percentual(percentualHumano)})`

    );

    grafico.setAttribute(

        "aria-label",

        `Distribuição: inteligência artificial ${percentual(percentualIA)}, atendimento humano ${percentual(percentualHumano)}.`

    );

}


// ==========================================
// TABELA DE RESULTADOS
// ==========================================

function criarLinhaResultados(nome, dados) {

    const linha = elemento("tr");

    linha.append(

        elemento("td", "highlight", nome),

        elemento(

            "td", "", numero(dados.avaliados)

        ),

        elemento(

            "td", "positive", numero(dados.aprovados)

        ),

        elemento(

            "td", "", numero(dados.corrigidos)

        ),

        elemento(

            "td",

            dados.reprovados > 0 ? "negative" : "",

            numero(dados.reprovados)

        ),

        elemento(

            "td",

            dados.falhas_criticas > 0 ? "negative" : "",

            numero(dados.falhas_criticas)

        ),

        elemento(

            "td",

            "highlight",

            percentual(dados.taxa_aprovacao)

        )

    );

    return linha;

}


function atualizarResultados(ia, humano) {

    const tabela = $("results-table");

    tabela.replaceChildren(

        criarLinhaResultados(

            "Inteligência Artificial",

            ia

        ),

        criarLinhaResultados(

            "Atendimento Humano",

            humano

        )

    );

}


// ==========================================
// COMPARATIVO POR CRITÉRIO
// ==========================================

function criarBarraCriterio(nome, valor, classe) {

    const linha = elemento(

        "div",

        "criterion-bar-row"

    );

    const trilha = elemento(

        "div",

        "comparison-track"

    );

    const barra = elemento(

        "div",

        `comparison-fill ${classe}`

    );

    const largura = Math.min(

        100,

        Math.max(0, Number(valor) || 0)

    );

    barra.style.width = `${largura}%`;

    trilha.appendChild(barra);

    linha.append(

        elemento(

            "span",

            "criterion-label",

            nome

        ),

        trilha,

        elemento(

            "strong",

            "criterion-value",

            percentual(valor)

        )

    );

    return linha;

}


function atualizarCriterios(registros) {

    const painel = $("criteria-comparison");

    painel.replaceChildren();

    if (!registros.length) {

        painel.appendChild(

            elemento(

                "p",

                "empty-state",

                "Nenhuma avaliação disponível."

            )

        );

        return;

    }

    registros.forEach(item => {

        const bloco = elemento(

            "article",

            "criterion-comparison"

        );

        const titulo = elemento(

            "div",

            "criterion-title"

        );

        titulo.append(

            elemento(

                "h3",

                "",

                CRITERIOS[item.criterio] ||

                item.criterio

            ),

            elemento(

                "small",

                "",

                `Peso na avaliação: ${item.peso}%`

            )

        );

        bloco.append(

            titulo,

            criarBarraCriterio(

                "IA",

                item.qualidade_ia,

                "ai-fill"

            ),

            criarBarraCriterio(

                "Humano",

                item.qualidade_humana,

                "human-fill"

            )

        );

        painel.appendChild(bloco);

    });

}


// ==========================================
// DESEMPENHO INDIVIDUAL DOS ATENDENTES
// ==========================================

function atualizarAtendentes(registros) {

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

            elemento(

                "td",

                "",

                numero(item.avaliacoes)

            ),

            elemento(

                "td",

                "highlight",

                percentual(item.nota_media)

            ),

            elemento(

                "td",

                item.falhas_criticas > 0

                    ? "negative"

                    : "",

                numero(item.falhas_criticas)

            )

        );

        tabela.appendChild(linha);

    });

}


// ==========================================
// APROVEITAMENTO DAS SUGESTÕES DA IA
// ==========================================

function atualizarSugestoes(dados) {

    if (!dados) {

        [

            "total-suggestions",

            "suggestion-acceptance",

            "suggestion-approval",

            "suggestion-editing",

            "suggestion-rejection"

        ].forEach(id => {

            definirTexto(id, "—");

        });

        definirTexto(

            "suggestions-summary",

            "Indicadores de sugestões aguardando integração com a API consolidada."

        );

        return;

    }

    definirTexto(

        "total-suggestions",

        numero(dados.total_sugestoes)

    );

    definirTexto(

        "suggestion-acceptance",

        percentual(dados.taxa_aceitacao)

    );

    definirTexto(

        "suggestion-approval",

        percentual(dados.taxa_aprovacao)

    );

    definirTexto(

        "suggestion-editing",

        percentual(dados.taxa_edicao)

    );

    definirTexto(

        "suggestion-rejection",

        percentual(dados.taxa_descarte)

    );

    definirTexto(

        "suggestions-summary",

        `${dados.revisadas} sugestões revisadas | ${dados.pendentes} aguardando avaliação humana. As taxas consideram somente as sugestões revisadas.`

    );

}


// ==========================================
// GOVERNANÇA DO CONHECIMENTO
// ==========================================

function atualizarConhecimento(dados) {

    definirTexto(

        "knowledge-total",

        numero(dados.total_conhecimentos)

    );

    definirTexto(

        "knowledge-validated",

        numero(dados.validados)

    );

    definirTexto(

        "knowledge-pending",

        numero(dados.pendentes)

    );

    definirTexto(

        "knowledge-rejected",

        numero(dados.rejeitados)

    );

    definirTexto(

        "knowledge-archived",

        numero(dados.arquivados)

    );

    definirTexto(

        "knowledge-validation-rate",

        percentual(dados.taxa_validacao)

    );

    definirTexto(

        "knowledge-uses",

        numero(dados.total_utilizacoes)

    );

}


// ==========================================
// CARREGAR DASHBOARD
// ==========================================

async function carregarIndicadores() {

    if (processando) {

        return;

    }

    processando = true;

    const botao = $("refresh-button");

    botao.disabled = true;

    botao.textContent = "Atualizando...";

    limparMensagem();

    try {

        await verificarConexao();

        const dados = await requisitar(API);

        atualizarIndicadores(dados);

        atualizarComparativo(

            dados.qualidade_ia,

            dados.qualidade_humana

        );

        atualizarDistribuicao(

            dados.consolidado

        );

        atualizarResultados(

            dados.qualidade_ia,

            dados.qualidade_humana

        );

        atualizarCriterios(

            dados.comparativo_criterios || []

        );

        atualizarAtendentes(

            dados.qualidade_humana

                .desempenho_atendentes || []

        );

        atualizarSugestoes(

            dados.sugestoes_ia

        );

        atualizarConhecimento(

            dados.base_conhecimento

        );

        definirTexto(

            "last-update",

            `Última atualização: ${new Date().toLocaleString("pt-BR")}`

        );

    } catch (erro) {

        console.error(erro);

        mostrarMensagem(

            erro.message +

            " Os dados exibidos podem estar desatualizados.",

            "error"

        );

        definirTexto(

            "last-update",

            "Falha na atualização dos indicadores."

        );

    } finally {

        processando = false;

        botao.disabled = false;

        botao.textContent =

            "Atualizar indicadores";

    }

}


// ==========================================
// EVENTOS
// ==========================================

$("refresh-button").addEventListener(

    "click",

    carregarIndicadores

);


// ==========================================
// INICIALIZAÇÃO
// ==========================================

carregarIndicadores();
