const API_URL = "http://127.0.0.1:8000";

const estilosFinanceiros = document.createElement("link");
estilosFinanceiros.rel = "stylesheet";
estilosFinanceiros.href = "financeiro.css";
document.head.appendChild(estilosFinanceiros);

let alunos = [];
let alunoSelecionado = null;

function obterPersonalId() {
    return Number(
        localStorage.getItem("personal_id") ||
        localStorage.getItem("personalId") ||
        localStorage.getItem("id") ||
        1
    );
}

function iniciais(nome = "") {
    return nome
        .trim()
        .split(/\s+/)
        .slice(0, 2)
        .map(parte => parte[0]?.toUpperCase() || "")
        .join("") || "—";
}

function calcularIdade(nascimento) {
    if (!nascimento) return "—";

    const data = new Date(`${nascimento}T00:00:00`);
    if (Number.isNaN(data.getTime())) return "—";

    const hoje = new Date();
    let idade = hoje.getFullYear() - data.getFullYear();

    const aniversarioPassou =
        hoje.getMonth() > data.getMonth() ||
        (
            hoje.getMonth() === data.getMonth() &&
            hoje.getDate() >= data.getDate()
        );

    if (!aniversarioPassou) idade -= 1;

    return `${idade} anos`;
}

function dinheiro(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL"
    });
}

function dataBrasil(data) {
    if (!data) return "—";

    return new Date(`${data}T00:00:00`)
        .toLocaleDateString("pt-BR");
}

function nomeStatus(status) {
    const nomes = {
        pago: "Pago",
        pendente: "Pendente",
        atrasado: "Atrasado",
        cancelado: "Cancelado"
    };

    return nomes[status] || status;
}

async function lerJson(resposta) {
    const dados = await resposta.json().catch(() => ({}));

    if (!resposta.ok) {
        const detalhe = Array.isArray(dados.detail)
            ? dados.detail.map(item => item.msg).join(", ")
            : dados.detail;

        throw new Error(
            detalhe || "Não foi possível concluir a operação."
        );
    }

    return dados;
}

async function carregarAlunos() {
    const lista = document.getElementById("lista-alunos");

    if (!lista) return;

    try {
        const resposta = await fetch(
            `${API_URL}/alunos/?personal_id=${obterPersonalId()}`
        );

        alunos = await lerJson(resposta);

        renderizarAlunos(alunos);

        document.getElementById("total-alunos").textContent =
            alunos.length;

        document.getElementById("contador-menu").textContent =
            alunos.length;

        if (alunos.length) {
            selecionarAluno(alunos[0]);
        }

    } catch (erro) {
        lista.innerHTML =
            `<div class="empty-list">${erro.message}</div>`;
    }
}

function renderizarAlunos(listaAlunos) {
    const lista = document.getElementById("lista-alunos");

    if (!lista) return;

    if (!listaAlunos.length) {
        lista.innerHTML =
            '<div class="empty-list">Nenhum aluno encontrado.</div>';

    } else {
        lista.innerHTML = listaAlunos.map((aluno, indice) => `
            <button
                class="student-item ${
                    alunoSelecionado?.id === aluno.id
                        ? "active"
                        : ""
                }"
                type="button"
                data-aluno-index="${indice}"
            >
                <span class="avatar avatar-blue">
                    ${iniciais(aluno.nome)}
                </span>

                <span class="student-copy">
                    <strong>${aluno.nome}</strong>

                    <small>
                        ${aluno.objetivo || "Objetivo não informado"}
                    </small>
                </span>

                <span class="student-arrow">›</span>
            </button>
        `).join("");
    }

    document.getElementById("resumo-lista").textContent =
        `Mostrando ${listaAlunos.length} aluno${
            listaAlunos.length === 1 ? "" : "s"
        }`;

    lista.querySelectorAll("[data-aluno-index]")
        .forEach(botao => {
            botao.addEventListener("click", () => {
                selecionarAluno(
                    listaAlunos[
                        Number(botao.dataset.alunoIndex)
                    ]
                );
            });
        });
}

function selecionarAluno(aluno) {
    alunoSelecionado = aluno;

    const valores = {
        "aluno-avatar": iniciais(aluno.nome),
        "aluno-nome": aluno.nome,
        "aluno-contato":
            aluno.telefone ||
            aluno.email ||
            "Contato não informado",

        "aluno-idade": calcularIdade(aluno.nascimento),

        "aluno-peso":
            aluno.peso ? `${aluno.peso} kg` : "—",

        "aluno-altura":
            aluno.altura ? `${aluno.altura} m` : "—",

        "aluno-imc":
            aluno.imc
                ? Number(aluno.imc).toFixed(2)
                : "—",

        "aluno-objetivo":
            aluno.objetivo || "Não informado"
    };

    Object.entries(valores).forEach(([id, valor]) => {
        const elemento = document.getElementById(id);

        if (elemento) {
            elemento.textContent = valor;
        }
    });

    renderizarAlunos(alunos);
    carregarFinanceiroDoAluno(aluno.id);
}

async function carregarFinanceiroDoAluno(alunoId) {
    const area = document.getElementById("aba-financeiro");

    if (!area) return;

    try {
        const resposta = await fetch(
            `${API_URL}/financeiro/alunos/${alunoId}/mensalidades?personal_id=${obterPersonalId()}`
        );

        const mensalidades = await lerJson(resposta);
        const atual = mensalidades[0];

        if (!atual) {
            area.innerHTML = `
                <div class="finance-empty">
                    <strong>
                        Nenhuma mensalidade cadastrada
                    </strong>

                    <span>
                        Use o Financeiro geral para criar
                        a primeira cobrança.
                    </span>
                </div>
            `;

            return;
        }

        area.innerHTML = `
            <div class="finance-summary">

                <div>
                    <span>Mensalidade atual</span>
                    <strong>${dinheiro(atual.valor)}</strong>
                </div>

                <div class="finance-badge status-${atual.status}">
                    ${nomeStatus(atual.status)}
                </div>

            </div>

            <div class="payment-row">

                <div class="payment-icon">
                    ▣
                </div>

                <div>
                    <strong>
                        Referência ${atual.mes_referencia}
                    </strong>

                    <span>
                        Vencimento em
                        ${dataBrasil(atual.vencimento)}
                    </span>
                </div>

                <b>${dinheiro(atual.valor)}</b>

            </div>

            <button
                class="secondary-button full-width"
                type="button"
                data-abrir-financeiro
            >
                Ver histórico financeiro
            </button>
        `;

        area
            .querySelector("[data-abrir-financeiro]")
            ?.addEventListener(
                "click",
                abrirFinanceiroGeral
            );

    } catch (erro) {
        area.innerHTML =
            `<div class="finance-empty">${erro.message}</div>`;
    }
}

function configurarAbas() {
    document
        .querySelectorAll(".tabs [data-tab]")
        .forEach(botao => {

            botao.addEventListener("click", () => {

                document
                    .querySelectorAll(".tabs [data-tab]")
                    .forEach(item =>
                        item.classList.remove("active")
                    );

                document
                    .querySelectorAll(".detail-content")
                    .forEach(item =>
                        item.classList.add("hidden")
                    );

                botao.classList.add("active");

                document
                    .getElementById(
                        `aba-${botao.dataset.tab}`
                    )
                    ?.classList.remove("hidden");
            });
        });
}

function configurarDashboard() {
    const busca = document.getElementById("buscar-aluno");

    busca?.addEventListener("input", () => {
        const termo =
            busca.value.trim().toLowerCase();

        renderizarAlunos(
            alunos.filter(aluno =>
                aluno.nome.toLowerCase().includes(termo)
            )
        );
    });

    document
        .getElementById("btn-sugerir-treino")
        ?.addEventListener("click", () => {

            document
                .getElementById("caixa-sugestao")
                ?.classList.remove("hidden");
        });

    document
        .getElementById("fechar-sugestao")
        ?.addEventListener("click", () => {

            document
                .getElementById("caixa-sugestao")
                ?.classList.add("hidden");
        });

    const sidebar =
        document.getElementById("sidebar");

    document
        .getElementById("abrir-menu")
        ?.addEventListener("click", () => {
            sidebar?.classList.add("open");
        });

    document
        .getElementById("fechar-menu")
        ?.addEventListener("click", () => {
            sidebar?.classList.remove("open");
        });
}

function marcarMenu(secao) {
    document
        .querySelectorAll(".nav-button")
        .forEach(botao => {

            botao.classList.toggle(
                "active",
                botao.dataset.section === secao
            );
        });
}

function abrirFinanceiroGeral() {
    marcarMenu("financeiro");

    document.getElementById("pagina-atual").textContent =
        "Financeiro geral";

    document.querySelector(".page-content").innerHTML = `
        <section class="finance-page-heading">

            <div>
                <p class="overline">
                    CONTROLE FINANCEIRO
                </p>

                <h1>Financeiro geral</h1>

                <p>
                    Acompanhe mensalidades, vencimentos
                    e pagamentos dos alunos.
                </p>
            </div>

            <button
                class="primary-button"
                id="nova-mensalidade"
                type="button"
            >
                <span>＋</span>
                Nova mensalidade
            </button>

        </section>

        <section class="finance-metrics">

            <article>
                <span>Recebido</span>
                <strong id="finance-recebido">
                    R$ 0,00
                </strong>
                <small>mensalidades pagas</small>
            </article>

            <article>
                <span>Pendente</span>
                <strong id="finance-pendente">
                    R$ 0,00
                </strong>
                <small>aguardando pagamento</small>
            </article>

            <article>
                <span>Em atraso</span>
                <strong id="finance-atrasado">
                    R$ 0,00
                </strong>
                <small>cobranças vencidas</small>
            </article>

            <article>
                <span>Total previsto</span>
                <strong id="finance-total">
                    R$ 0,00
                </strong>
                <small>todas as mensalidades</small>
            </article>

        </section>

        <section class="panel finance-table-panel">

            <div class="finance-toolbar">

                <div>
                    <p class="overline">
                        MENSALIDADES
                    </p>

                    <h2>
                        Controle de pagamentos
                    </h2>
                </div>

                <select id="filtro-financeiro">

                    <option value="">
                        Todos os status
                    </option>

                    <option value="pago">
                        Pagos
                    </option>

                    <option value="pendente">
                        Pendentes
                    </option>

                    <option value="atrasado">
                        Atrasados
                    </option>

                    <option value="cancelado">
                        Cancelados
                    </option>

                </select>

            </div>

            <div class="finance-table-wrap">

                <table class="finance-table">

                    <thead>
                        <tr>
                            <th>Aluno</th>
                            <th>Referência</th>
                            <th>Vencimento</th>
                            <th>Valor</th>
                            <th>Status</th>
                            <th>Ações</th>
                        </tr>
                    </thead>

                    <tbody id="finance-lista">

                        <tr>
                            <td colspan="6">
                                Carregando mensalidades...
                            </td>
                        </tr>

                    </tbody>

                </table>

            </div>

        </section>

        <div
            class="modal-backdrop hidden"
            id="modal-mensalidade"
        >

            <form
                class="modal-card"
                id="form-mensalidade"
            >

                <div class="modal-heading">

                    <div>
                        <p class="overline">
                            NOVA COBRANÇA
                        </p>

                        <h2>
                            Cadastrar mensalidade
                        </h2>
                    </div>

                    <button
                        type="button"
                        id="fechar-mensalidade"
                    >
                        ×
                    </button>

                </div>

                <label>
                    Aluno
                    <select
                        name="aluno_id"
                        required
                    ></select>
                </label>

                <div class="form-row">

                    <label>
                        Mês de referência

                        <input
                            name="mes_referencia"
                            type="month"
                            required
                        >
                    </label>

                    <label>
                        Valor

                        <input
                            name="valor"
                            type="number"
                            min="0.01"
                            step="0.01"
                            required
                        >
                    </label>

                </div>

                <label>
                    Vencimento

                    <input
                        name="vencimento"
                        type="date"
                        required
                    >
                </label>

                <label>
                    Observações

                    <input
                        name="observacoes"
                        type="text"
                        placeholder="Opcional"
                    >
                </label>

                <p
                    class="finance-form-message"
                    id="mensagem-mensalidade"
                ></p>

                <button
                    class="primary-button full-button"
                    type="submit"
                >
                    Salvar mensalidade
                </button>

            </form>

        </div>
    `;

    configurarTelaFinanceira();
}

async function configurarTelaFinanceira() {
    const modal =
        document.getElementById("modal-mensalidade");

    const selectAluno =
        document.querySelector(
            '#form-mensalidade [name="aluno_id"]'
        );

    document
        .getElementById("nova-mensalidade")
        ?.addEventListener("click", () => {

            selectAluno.innerHTML =
                alunos.map(aluno => `
                    <option value="${aluno.id}">
                        ${aluno.nome}
                    </option>
                `).join("");

            modal.classList.remove("hidden");
        });

    document
        .getElementById("fechar-mensalidade")
        ?.addEventListener("click", () => {

            modal.classList.add("hidden");
        });

    document
        .getElementById("filtro-financeiro")
        ?.addEventListener("change", evento => {

            carregarMensalidades(
                evento.target.value
            );
        });

    document
        .getElementById("form-mensalidade")
        ?.addEventListener(
            "submit",
            criarMensalidade
        );

    await carregarMensalidades();
}

async function carregarMensalidades(status = "") {
    const corpo =
        document.getElementById("finance-lista");

    if (!corpo) return;

    try {
        const filtro = status
            ? `&status=${encodeURIComponent(status)}`
            : "";

        const resposta = await fetch(
            `${API_URL}/financeiro/mensalidades?personal_id=${obterPersonalId()}${filtro}`
        );

        const mensalidades =
            await lerJson(resposta);

        atualizarResumoFinanceiro(
            mensalidades,
            status
        );

        renderizarMensalidades(mensalidades);

    } catch (erro) {
        corpo.innerHTML = `
            <tr>
                <td colspan="6">
                    ${erro.message}
                </td>
            </tr>
        `;
    }
}

function atualizarResumoFinanceiro(
    mensalidades,
    filtroAtual
) {
    if (filtroAtual) return;

    const soma = status =>
        mensalidades
            .filter(item =>
                item.status === status
            )
            .reduce(
                (total, item) =>
                    total + Number(item.valor),
                0
            );

    const total = mensalidades.reduce(
        (somaTotal, item) =>
            somaTotal + Number(item.valor),
        0
    );

    document.getElementById(
        "finance-recebido"
    ).textContent = dinheiro(soma("pago"));

    document.getElementById(
        "finance-pendente"
    ).textContent = dinheiro(soma("pendente"));

    document.getElementById(
        "finance-atrasado"
    ).textContent = dinheiro(soma("atrasado"));

    document.getElementById(
        "finance-total"
    ).textContent = dinheiro(total);
}

function renderizarMensalidades(mensalidades) {
    const corpo =
        document.getElementById("finance-lista");

    if (!mensalidades.length) {
        corpo.innerHTML = `
            <tr>
                <td colspan="6">
                    Nenhuma mensalidade encontrada.
                </td>
            </tr>
        `;

        return;
    }

    corpo.innerHTML = mensalidades.map(item => {
        const aluno = alunos.find(
            candidato =>
                candidato.id === item.aluno_id
        );

        return `
            <tr>

                <td>
                    <div class="finance-student">

                        <span class="avatar avatar-blue">
                            ${iniciais(aluno?.nome)}
                        </span>

                        <strong>
                            ${
                                aluno?.nome ||
                                `Aluno #${item.aluno_id}`
                            }
                        </strong>

                    </div>
                </td>

                <td>${item.mes_referencia}</td>

                <td>
                    ${dataBrasil(item.vencimento)}
                </td>

                <td>
                    <strong>
                        ${dinheiro(item.valor)}
                    </strong>
                </td>

                <td>
                    <span class="status-pill status-${item.status}">
                        ${nomeStatus(item.status)}
                    </span>
                </td>

                <td class="finance-actions">

                    ${
                        item.status !== "pago" &&
                        item.status !== "cancelado"

                            ? `
                                <button
                                    type="button"
                                    data-pagar="${item.id}"
                                >
                                    Marcar pago
                                </button>
                            `

                            : "—"
                    }

                </td>

            </tr>
        `;
    }).join("");

    corpo
        .querySelectorAll("[data-pagar]")
        .forEach(botao => {

            botao.addEventListener(
                "click",
                () => registrarPagamento(
                    botao.dataset.pagar
                )
            );
        });
}

async function criarMensalidade(evento) {
    evento.preventDefault();

    const formulario = evento.currentTarget;

    const mensagem =
        document.getElementById(
            "mensagem-mensalidade"
        );

    const dadosFormulario =
        new FormData(formulario);

    const dados = {
        aluno_id: Number(
            dadosFormulario.get("aluno_id")
        ),

        personal_id: obterPersonalId(),

        mes_referencia:
            dadosFormulario.get(
                "mes_referencia"
            ),

        valor: Number(
            dadosFormulario.get("valor")
        ),

        vencimento:
            dadosFormulario.get("vencimento"),

        status: "pendente",

        observacoes:
            dadosFormulario.get("observacoes") ||
            null
    };

    try {
        const resposta = await fetch(
            `${API_URL}/financeiro/mensalidades`,
            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify(dados)
            }
        );

        await lerJson(resposta);

        formulario.reset();

        document
            .getElementById(
                "modal-mensalidade"
            )
            .classList.add("hidden");

        await carregarMensalidades();

    } catch (erro) {
        mensagem.textContent = erro.message;
    }
}

async function registrarPagamento(
    mensalidadeId
) {
    const forma = window.prompt(
        "Forma de pagamento: pix, dinheiro, cartao, transferencia ou boleto",
        "pix"
    );

    if (!forma) return;

    try {
        const resposta = await fetch(
            `${API_URL}/financeiro/mensalidades/${mensalidadeId}/pagar?forma_pagamento=${encodeURIComponent(
                forma.toLowerCase()
            )}`,
            {
                method: "POST"
            }
        );

        await lerJson(resposta);

        await carregarMensalidades(
            document.getElementById(
                "filtro-financeiro"
            )?.value || ""
        );

    } catch (erro) {
        window.alert(erro.message);
    }
}

function configurarNavegacao() {
    document
        .querySelectorAll("[data-section]")
        .forEach(botao => {

            botao.addEventListener("click", () => {
                const secao =
                    botao.dataset.section;

                if (secao === "financeiro") {
                    abrirFinanceiroGeral();

                } else if (
                    secao === "dashboard"
                ) {
                    window.location.reload();

                } else if (
                    secao === "alunos"
                ) {
                    marcarMenu("alunos");

                    document.getElementById(
                        "pagina-atual"
                    ).textContent = "Alunos";

                    document
                        .querySelector(
                            ".students-panel"
                        )
                        ?.scrollIntoView({
                            behavior: "smooth"
                        });

                } else {
                    window.alert(
                        "Esta seção será criada na próxima etapa do SyncFit."
                    );
                }
            });
        });
}

document.addEventListener(
    "DOMContentLoaded",
    async () => {
        configurarAbas();
        configurarDashboard();
        configurarNavegacao();
        await carregarAlunos();
    }
);