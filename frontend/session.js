// ==========================================
// MILUZ - GERENCIAMENTO DE SESSÃO
// ==========================================

(() => {

    "use strict";

    const PERFIS = {

        CLIENTE: "Cliente",

        ATENDENTE: "Atendente",

        SUPERVISOR: "Supervisor",

        ADMINISTRADOR: "Administrador"

    };

    let encerrando = false;

    // ======================================
    // CONSULTAR SESSÃO
    // ======================================

    async function consultarSessao() {

        const resposta = await fetch("/auth/me", {

            credentials: "same-origin",

            cache: "no-store"

        });

        if (resposta.status === 401) {

            window.location.replace("/login.html");

            return null;

        }

        if (!resposta.ok) {

            throw new Error(
                "Não foi possível consultar a sessão."
            );

        }

        const dados = await resposta.json();

        return dados.usuario;

    }

    // ======================================
    // ENCERRAR SESSÃO
    // ======================================

    async function sair(botao) {

        if (encerrando) {
            return;
        }

        const confirmado = window.confirm(

            "Deseja sair da plataforma Miluz?"

        );

        if (!confirmado) {
            return;
        }

        encerrando = true;

        botao.disabled = true;

        botao.textContent = "Saindo...";

        try {

            const resposta = await fetch(

                "/auth/logout",

                {

                    method: "POST",

                    credentials: "same-origin",

                    cache: "no-store"

                }

            );

            if (!resposta.ok) {

                throw new Error(

                    "Não foi possível encerrar a sessão."

                );

            }

            window.location.replace("/login.html");

        } catch (erro) {

            alert(erro.message);

            encerrando = false;

            botao.disabled = false;

            botao.textContent = "Sair";

        }

    }

    // ======================================
    // CRIAR IDENTIFICAÇÃO DO USUÁRIO
    // ======================================

    function criarPainelUsuario(usuario) {

        const header = document.querySelector(".header");

        if (!header) {
            return;
        }

        if (document.getElementById("miluz-session")) {
            return;
        }

        const painel = document.createElement("div");

        painel.id = "miluz-session";

        painel.className = "miluz-session";

        const avatar = document.createElement("div");

        avatar.className = "session-avatar";

        const iniciais = String(usuario.nome || "Usuário")

            .trim()

            .split(/\s+/)

            .slice(0, 2)

            .map(nome => nome.charAt(0).toUpperCase())

            .join("");

        avatar.textContent = iniciais;

        const informacoes = document.createElement("div");

        informacoes.className = "session-user";

        const nome = document.createElement("strong");

        nome.textContent = usuario.nome;

        const perfil = document.createElement("span");

        perfil.textContent =

            PERFIS[usuario.perfil] ||

            usuario.perfil;

        informacoes.append(nome, perfil);

        const botao = document.createElement("button");

        botao.type = "button";

        botao.className = "session-logout";

        botao.textContent = "Sair";

        botao.addEventListener("click", () => {

            sair(botao);

        });

        painel.append(

            avatar,

            informacoes,

            botao

        );

        header.appendChild(painel);

    }

    // ======================================
    // NAVEGAÇÃO POR PERFIL
    // ======================================

    function ajustarNavegacao(usuario) {

            const menu = document.querySelector(".navigation");

    if (
        menu &&
        usuario.perfil === "ADMINISTRADOR" &&
        !menu.querySelector('a[href="/users.html"]')
    ) {

        const link = document.createElement("a");

        link.href = "/users.html";

        link.textContent = "Gestão de Usuários";

        if (window.location.pathname === "/users.html") {
            link.classList.add("active");
        }

        menu.appendChild(link);

    }

        const perfil = usuario.perfil;

        const podeAtender = [

            "ATENDENTE",

            "SUPERVISOR",

            "ADMINISTRADOR"

        ].includes(perfil);

        const podeSupervisionar = [

            "SUPERVISOR",

            "ADMINISTRADOR"

        ].includes(perfil);

        document.querySelectorAll(".navigation a")

            .forEach(link => {

                const caminho = new URL(

                    link.href,

                    window.location.origin

                ).pathname;

                if (

                    caminho === "/agent.html" &&

                    !podeAtender

                ) {

                    link.hidden = true;

                }

                if (

                    [

                        "/quality.html",

                        "/knowledge.html",

                        "/human-quality.html",

                        "/quality-analytics.html"

                    ].includes(caminho) &&

                    !podeSupervisionar

                ) {

                    link.hidden = true;

                }

                if (

                    caminho === "/users.html" &&

                    perfil !== "ADMINISTRADOR"

                ) {

                    link.hidden = true;

                }

            });

    }

    // ======================================
    // INICIALIZAÇÃO
    // ======================================

    async function inicializarSessao() {

        try {

            const usuario = await consultarSessao();

            if (!usuario) {
                return;
            }

            criarPainelUsuario(usuario);

            ajustarNavegacao(usuario);

        } catch (erro) {

            console.error(

                "Falha ao consultar sessão:",

                erro

            );

        }

    }

    inicializarSessao();

    // Verificar sessão a cada minuto.

    window.setInterval(async () => {

        if (encerrando) {
            return;
        }

        try {

            await consultarSessao();

        } catch (erro) {

            console.error(erro);

        }

    }, 60000);

    // Verificar sessão ao retornar à página.

    window.addEventListener("pageshow", () => {

        if (!encerrando) {

            inicializarSessao();

        }

    });

})();
