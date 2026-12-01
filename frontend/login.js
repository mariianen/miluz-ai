// ==========================================
// MILUZ - AUTENTICAÇÃO DA PLATAFORMA
// ==========================================

const $ = id => document.getElementById(id);

let processando = false;

// ==========================================
// MOSTRAR E OCULTAR SENHA
// ==========================================

function alternarSenha() {

    const campo = $("password");

    const botao = $("toggle-password");

    const mostrar = campo.type === "password";

    campo.type = mostrar
        ? "text"
        : "password";

    botao.textContent = mostrar
        ? "Ocultar"
        : "Mostrar";

    botao.setAttribute(
        "aria-pressed",
        String(mostrar)
    );

    botao.setAttribute(
        "aria-label",
        mostrar
            ? "Ocultar senha"
            : "Mostrar senha"
    );

}

// ==========================================
// MENSAGENS DO SISTEMA
// ==========================================

function mostrarMensagem(texto, tipo = "info") {

    const mensagem = $("login-message");

    mensagem.textContent = texto;

    mensagem.className =
        `login-message ${tipo}`;

    mensagem.hidden = false;

}

function limparMensagem() {

    $("login-message").hidden = true;

    $("login-message").textContent = "";

}

// ==========================================
// CONTROLAR FORMULÁRIO
// ==========================================

function controlarFormulario(bloqueado) {

    processando = bloqueado;

    $("email").disabled = bloqueado;

    $("password").disabled = bloqueado;

    $("toggle-password").disabled = bloqueado;

    $("login-button").disabled = bloqueado;

    $("login-button").textContent = bloqueado

        ? "Autenticando..."

        : "Entrar na plataforma";

}

// ==========================================
// REDIRECIONAR CONFORME O PERFIL
// ==========================================

function redirecionarUsuario(usuario) {

    const destinos = {

        CLIENTE: "/",

        ATENDENTE: "/agent.html",

        SUPERVISOR: "/quality.html",

        ADMINISTRADOR: "/quality.html"

    };

    const destino = destinos[usuario.perfil];

    if (!destino) {

        mostrarMensagem(
            "Perfil de acesso inválido.",
            "error"
        );

        return false;

    }

    window.location.replace(destino);

    return true;

}

// ==========================================
// REALIZAR LOGIN
// ==========================================

async function realizarLogin(evento) {

    evento.preventDefault();

    if (processando) {
        return;
    }

    limparMensagem();

    const email = $("email").value.trim();

    const senha = $("password").value;

    if (!email || !senha) {

        mostrarMensagem(

            "Informe seu e-mail e sua senha.",

            "error"

        );

        return;

    }

    controlarFormulario(true);

    mostrarMensagem(

        "Verificando suas credenciais...",

        "info"

    );

    let redirecionando = false;

    try {

        const resposta = await fetch(

            "/auth/login",

            {

                method: "POST",

                credentials: "same-origin",

                cache: "no-store",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    email,

                    senha

                })

            }

        );

        const dados = await resposta.json();

        if (!resposta.ok) {

            throw new Error(

                typeof dados.detail === "string"

                    ? dados.detail

                    : "Não foi possível realizar o login."

            );

        }

        if (!dados.usuario) {

            throw new Error(

                "Não foi possível identificar o usuário."

            );

        }

        $("password").value = "";

        $("password").type = "password";

        $("toggle-password").textContent = "Mostrar";

        $("toggle-password").setAttribute(
            "aria-pressed",
            "false"
        );

        $("toggle-password").setAttribute(
            "aria-label",
            "Mostrar senha"
        );

        mostrarMensagem(

            "Autenticação realizada com sucesso!",

            "success"

        );

        redirecionando = redirecionarUsuario(
            dados.usuario
        );

    } catch (erro) {

        mostrarMensagem(

            erro.message ||
            "Não foi possível conectar ao servidor.",

            "error"

        );

    } finally {

        if (!redirecionando) {

            controlarFormulario(false);

        }

    }

}

// ==========================================
// VERIFICAR SESSÃO EXISTENTE
// ==========================================

async function verificarSessao() {

    controlarFormulario(true);

    let redirecionando = false;

    try {

        const resposta = await fetch(

            "/auth/me",

            {

                method: "GET",

                credentials: "same-origin",

                cache: "no-store"

            }

        );

        if (!resposta.ok) {

            return;

        }

        const dados = await resposta.json();

        if (

            dados.autenticado &&

            dados.usuario

        ) {

            redirecionando = redirecionarUsuario(
                dados.usuario
            );

        }

    } catch (erro) {

        mostrarMensagem(

            "Não foi possível conectar ao sistema.",

            "error"

        );

    } finally {

        if (!redirecionando) {

            controlarFormulario(false);

        }

    }

}

// ==========================================
// EVENTOS
// ==========================================

$("toggle-password").addEventListener(

    "click",

    alternarSenha

);

$("login-form").addEventListener(

    "submit",

    realizarLogin

);

// ==========================================
// INICIALIZAÇÃO
// ==========================================

verificarSessao();
