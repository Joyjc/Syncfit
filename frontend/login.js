const API_URL = localStorage.getItem("syncfit_api_url") || "http://127.0.0.1:8000";

async function login() {
  const email = document.getElementById("email").value.trim();
  const senha = document.getElementById("senha").value;
  const mensagem = document.getElementById("mensagem");
  mensagem.textContent = "Entrando...";
  try {
    const resposta = await fetch(`${API_URL}/auth/login`, {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({email, senha})
    });
    const dados = await resposta.json();
    if (!resposta.ok) throw new Error(dados.detail || "Não foi possível entrar.");
    localStorage.setItem("syncfit_token", dados.access_token);
    localStorage.setItem("syncfit_personal", JSON.stringify(dados.personal));
    window.location.href = "dashboard.html";
  } catch (erro) {
    mensagem.textContent = erro.message === "Failed to fetch" ? "Não foi possível conectar à API. Confira se o backend está iniciado." : erro.message;
  }
}
document.addEventListener("DOMContentLoaded", () => {
  document.querySelector("button")?.addEventListener("click", login);
  document.getElementById("senha")?.addEventListener("keydown", e => { if (e.key === "Enter") login(); });
});
