const formulario = document.getElementById("form-login");

formulario.addEventListener("submit", fazerLogin);

async function fazerLogin(event) {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const senha = document.getElementById("senha").value.trim();
    const mensagem = document.getElementById("mensagem");

    mensagem.textContent = "Entrando...";

    try {
        const resposta = await fetch("http://127.0.0.1:8000/auth/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                senha: senha
            })
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            mensagem.textContent = dados.detail || "E-mail ou senha incorretos.";
            return;
        }

        localStorage.setItem("usuario", JSON.stringify(dados));
        localStorage.setItem("nome", dados.nome);
        localStorage.setItem("personal_id", dados.personal_id);

        window.location.href = "dashboard.html";

    } catch (erro) {
        mensagem.textContent =
            "Não foi possível conectar ao servidor. Verifique se a API está ligada.";
    }
}