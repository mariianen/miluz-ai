// ==========================================
// MILUZ - GESTÃO DE USUÁRIOS
// ==========================================

const $ = id => document.getElementById(id);

let usuarios = [];
let processando = false;

const PERFIS = {

    CLIENTE: "Cliente",

    ATENDENTE: "Atendente",

    SUPERVISOR: "Supervisor",

    ADMINISTRADOR: "Administrador"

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

    if (!/(Z|[+-]\d{2}:\d{2})$/.test(texto)) {

        texto += "Z";

    }

    const valor = new Date(texto);

    return Number.isNaN(valor.getTime())

        ? "Data indisponível"

        : valor.toLocaleString("pt-BR");

}

function obterIniciais(nome) {

    return String(nome || "Usuário")

        .trim()

        .split(/\s+/)

        .slice(0, 2)

        .map(parte => parte.charAt(0).toUpperCase())

        .join("");

}

// ==========================================
// MENSAGENS DO SISTEMA
// ==========================================

function mostrarMensagem(id, texto, tipo) {

    const mensagem = $(id);

    mensagem.textContent = texto;

    mensagem.className = `form-message ${tipo}`;

    mensagem.hidden = false;

}

function limparMensagem(id) {

    $(id).textContent = "";

    $(id).hidden = true;

}

// ==========================================
// MOSTRAR E OCULTAR SENHAS
// ==========================================

function alternarSenha(idCampo, idBotao) {

    const campo = $(idCampo);

    const botao = $(idBotao);

    const mostrar = campo.type === "password";

    campo.type = mostrar ? "text" : "password";

    botao.textContent = mostrar

        ? "Ocultar"

        : "Mostrar";

    botao.setAttribute(

        "aria-pressed",

        String(mostrar)

    );

    botao.setAttribute(

        "aria-label",

        mostrar ? "Ocultar senha" : "Mostrar senha"

    );

}

function ocultarSenha(idCampo, idBotao) {

    $(idCampo).type = "password";

    $(idBotao).textContent = "Mostrar";

    $(idBotao).setAttribute(

        "aria-pressed",

        "false"

    );

    $(idBotao).setAttribute(

        "aria-label",

        "Mostrar senha"

    );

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

            throw new Error("Servidor indisponível.");

        }

        $("connection-status").textContent =
            "Sistema conectado";

        if (indicador) {

            indicador.style.background = "#0FFCBE";

        }

    } catch (erro) {

        $("connection-status").textContent =
            "Sistema indisponível";

        if (indicador) {

            indicador.style.background = "#DC2626";

        }

    }

}

// ==========================================
// ATUALIZAR INDICADORES
// ==========================================

function atualizarIndicadores() {

    $("total-users").textContent =
        usuarios.length;

    $("total-admins").textContent =
        usuarios.filter(
            u => u.perfil === "ADMINISTRADOR"
        ).length;

    $("total-supervisors").textContent =
        usuarios.filter(
            u => u.perfil === "SUPERVISOR"
        ).length;

    $("total-agents").textContent =
        usuarios.filter(
            u => u.perfil === "ATENDENTE"
        ).length;

    $("total-customers").textContent =
        usuarios.filter(
            u => u.perfil === "CLIENTE"
        ).length;

    $("active-users").textContent =
        usuarios.filter(
            u => Number(u.ativo) === 1
        ).length;

}

// ==========================================
// CRIAR LINHA DA TABELA
// ==========================================

function criarLinha(usuario) {

    const linha = criarElemento("tr");

    linha.appendChild(

        criarElemento(

            "td",

            "",

            `#${usuario.id_usuario}`

        )

    );

    const colunaUsuario = criarElemento("td");

    const identidade = criarElemento(

        "div",

        "user-identity"

    );

    identidade.append(

        criarElemento(

            "div",

            "user-avatar",

            obterIniciais(usuario.nome)

        ),

        criarElemento(

            "span",

            "user-name",

            usuario.nome

        )

    );

    colunaUsuario.appendChild(identidade);

    linha.appendChild(colunaUsuario);

    linha.appendChild(

        criarElemento("td", "", usuario.email)

    );

    const colunaPerfil = criarElemento("td");

    colunaPerfil.appendChild(

        criarElemento(

            "span",

            `user-role ${usuario.perfil.toLowerCase()}`,

            PERFIS[usuario.perfil] || usuario.perfil

        )

    );

    linha.appendChild(colunaPerfil);

    const colunaStatus = criarElemento("td");

    const ativo = Number(usuario.ativo) === 1;

    colunaStatus.appendChild(

        criarElemento(

            "span",

            `user-status ${ativo ? "ativo" : "inativo"}`,

            ativo ? "Ativo" : "Inativo"

        )

    );

    linha.appendChild(colunaStatus);

    linha.appendChild(

        criarElemento(

            "td",

            "",

            formatarData(usuario.data_criacao)

        )

    );

    return linha;

}

// ==========================================
// PESQUISAR E FILTRAR USUÁRIOS
// ==========================================

function renderizarUsuarios() {

    const lista = $("users-list");

    lista.replaceChildren();

    const pesquisa = normalizarTexto(

        $("users-search").value

    );

    const perfil = $("role-filter").value;

    const status = $("active-filter").value;

    const filtrados = usuarios.filter(usuario => {

        const texto = normalizarTexto(

            [

                usuario.nome,

                usuario.email,

                PERFIS[usuario.perfil]

            ].join(" ")

        );

        const ativo = Number(usuario.ativo) === 1;

        return (

            (!pesquisa || texto.includes(pesquisa))

            &&

            (

                perfil === "TODOS" ||

                usuario.perfil === perfil

            )

            &&

            (

                status === "TODOS" ||

                (status === "ATIVO" && ativo) ||

                (status === "INATIVO" && !ativo)

            )

        );

    });

    $("users-results").textContent =

        `${filtrados.length} de ${usuarios.length} usuário(s) encontrado(s).`;

    if (!filtrados.length) {

        exibirTabelaVazia(

            "Nenhum usuário encontrado."

        );

        return;

    }

    filtrados.forEach(usuario => {

        lista.appendChild(

            criarLinha(usuario)

        );

    });

}

function exibirTabelaVazia(texto) {

    const linha = criarElemento("tr");

    const coluna = criarElemento(

        "td",

        "empty-state",

        texto

    );

    coluna.colSpan = 6;

    linha.appendChild(coluna);

    $("users-list").replaceChildren(linha);

}

// ==========================================
// CARREGAR USUÁRIOS
// ==========================================

async function carregarUsuarios() {

    try {

        const dados = await requisitar("/auth/users");

        usuarios = Array.isArray(dados.usuarios)

            ? dados.usuarios

            : [];

        atualizarIndicadores();

        renderizarUsuarios();

        $("last-update").textContent =

            `Última atualização: ${
                new Date().toLocaleString("pt-BR")
            }`;

    } catch (erro) {

        console.error(erro);

        usuarios = [];

        [

            "total-users",

            "total-admins",

            "total-supervisors",

            "total-agents",

            "total-customers",

            "active-users"

        ].forEach(id => {

            $(id).textContent = "—";

        });

        $("users-results").textContent =
            "Consulta indisponível.";

        exibirTabelaVazia(erro.message);

        $("last-update").textContent =
            "Falha na sincronização.";

    }

}

// ==========================================
// CONTROLAR INTERFACE
// ==========================================

function controlarInterface(bloqueado) {

    processando = bloqueado;

    [

        "refresh-button",

        "toggle-user-form",

        "create-user-button",

        "user-name",

        "user-email",

        "user-role",

        "user-password",

        "confirm-password",

        "toggle-user-password",

        "toggle-confirm-password",

        "users-search",

        "role-filter",

        "active-filter"

    ].forEach(id => {

        $(id).disabled = bloqueado;

    });

}

// ==========================================
// ABRIR FORMULÁRIO
// ==========================================

function alternarFormulario() {

    if (processando) {
        return;
    }

    const formulario = $("user-form");

    formulario.hidden = !formulario.hidden;

    $("toggle-user-form").textContent =

        formulario.hidden

            ? "Novo usuário"

            : "Fechar formulário";

    $("toggle-user-form").setAttribute(

        "aria-expanded",

        String(!formulario.hidden)

    );

    if (formulario.hidden) {

        formulario.reset();

        limparMensagem("user-form-message");

        ocultarSenha(

            "user-password",

            "toggle-user-password"

        );

        ocultarSenha(

            "confirm-password",

            "toggle-confirm-password"

        );

    }

}

// ==========================================
// CADASTRAR USUÁRIO
// ==========================================

async function cadastrarUsuario(evento) {

    evento.preventDefault();

    if (processando) {
        return;
    }

    limparMensagem("user-form-message");

    const nome = $("user-name").value.trim();

    const email = $("user-email").value.trim();

    const perfil = $("user-role").value;

    const senha = $("user-password").value;

    const confirmacao = $("confirm-password").value;

    if (!nome || !email || !PERFIS[perfil]) {

        mostrarMensagem(

            "user-form-message",

            "Preencha todos os campos corretamente.",

            "error"

        );

        return;

    }

    if (senha.length < 12 || senha.length > 128) {

        mostrarMensagem(

            "user-form-message",

            "A senha deve possuir entre 12 e 128 caracteres.",

            "error"

        );

        return;

    }

    if (senha !== confirmacao) {

        mostrarMensagem(

            "user-form-message",

            "As senhas não coincidem.",

            "error"

        );

        return;

    }

    controlarInterface(true);

    $("create-user-button").textContent =
        "Cadastrando usuário...";

    try {

        const dados = await requisitar(

            "/auth/users",

            {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    nome,

                    email,

                    senha,

                    perfil

                })

            }

        );

        $("user-form").reset();

        ocultarSenha(

            "user-password",

            "toggle-user-password"

        );

        ocultarSenha(

            "confirm-password",

            "toggle-confirm-password"

        );

        mostrarMensagem(

            "user-form-message",

            dados.mensagem ||

            "Usuário cadastrado com sucesso!",

            "success"

        );

        $("users-search").value = "";

        $("role-filter").value = "TODOS";

        $("active-filter").value = "TODOS";

        await carregarUsuarios();

    } catch (erro) {

        mostrarMensagem(

            "user-form-message",

            erro.message,

            "error"

        );

    } finally {

        controlarInterface(false);

        $("create-user-button").textContent =
            "Cadastrar usuário";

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

        await carregarUsuarios();

    } finally {

        controlarInterface(false);

    }

}

// ==========================================
// EVENTOS
// ==========================================

$("refresh-button").addEventListener(

    "click",

    atualizarDados

);

$("toggle-user-form").addEventListener(

    "click",

    alternarFormulario

);

$("user-form").addEventListener(

    "submit",

    cadastrarUsuario

);

$("users-search").addEventListener(

    "input",

    renderizarUsuarios

);

$("role-filter").addEventListener(

    "change",

    renderizarUsuarios

);

$("active-filter").addEventListener(

    "change",

    renderizarUsuarios

);

// CONTROLES DE VISIBILIDADE DAS SENHAS

const controlesSenha = [

    ["user-password", "toggle-user-password"],

    ["confirm-password", "toggle-confirm-password"],

    ["current-password", "toggle-current-password"],

    ["new-password", "toggle-new-password"],

    ["confirm-new-password", "toggle-new-confirmation"]

];

controlesSenha.forEach(([campo, botao]) => {

    $(botao).addEventListener("click", () => {

        alternarSenha(campo, botao);

    });

});

// ==========================================
// ALTERAÇÃO SEGURA DE SENHA
// ==========================================

$("change-password-button").disabled = false;

$("change-password-form").addEventListener(
    "submit",
    alterarMinhaSenha
);

async function alterarMinhaSenha(evento) {

    evento.preventDefault();

    if (processando) {
        return;
    }

    limparMensagem("password-message");

    const senhaAtual = $("current-password").value;

    const novaSenha = $("new-password").value;

    const confirmacao = $("confirm-new-password").value;

    if (!senhaAtual) {

        mostrarMensagem(
            "password-message",
            "Informe a senha atual.",
            "error"
        );

        return;

    }

    if (novaSenha.length < 12 || novaSenha.length > 128) {

        mostrarMensagem(
            "password-message",
            "A nova senha deve possuir entre 12 e 128 caracteres.",
            "error"
        );

        return;

    }

    if (novaSenha !== confirmacao) {

        mostrarMensagem(
            "password-message",
            "As novas senhas não coincidem.",
            "error"
        );

        return;

    }

    if (senhaAtual === novaSenha) {

        mostrarMensagem(
            "password-message",
            "A nova senha deve ser diferente da atual.",
            "error"
        );

        return;

    }

    const confirmado = window.confirm(
        "Deseja alterar sua senha? Todas as sessões serão encerradas."
    );

    if (!confirmado) {
        return;
    }

    controlarInterface(true);

    const botao = $("change-password-button");

    botao.disabled = true;

    botao.textContent = "Alterando senha...";

    let concluido = false;

    try {

        const dados = await requisitar(
            "/auth/change-password",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    senha_atual: senhaAtual,

                    nova_senha: novaSenha

                })
            }
        );

        concluido = true;

        $("change-password-form").reset();

        controlesSenha.forEach(([campo, botao]) => {

            ocultarSenha(campo, botao);

        });

        mostrarMensagem(
            "password-message",
            dados.mensagem ||
            "Senha alterada com sucesso!",
            "success"
        );

        alert(
            "Senha alterada com sucesso! Entre novamente com a nova senha."
        );

        window.location.replace("/login.html");

    } catch (erro) {

        mostrarMensagem(
            "password-message",
            erro.message,
            "error"
        );

    } finally {

        if (!concluido) {

            controlarInterface(false);

            botao.disabled = false;

            botao.textContent = "Alterar minha senha";

        }

    }

}

// ==========================================
// INICIALIZAÇÃO
// ==========================================

atualizarDados();


mostrarMensagem(

    "password-message",

    "A alteração de senha estará disponível após a integração de segurança da conta.",

    "info"

);

// ==========================================
// INICIALIZAÇÃO
// ==========================================

atualizarDados();
