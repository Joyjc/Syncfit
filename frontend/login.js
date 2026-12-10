const API_DEFAULT = "http://127.0.0.1:8000";
const apiBase = () => (localStorage.getItem("syncfit_api_url") || API_DEFAULT).replace(/\/$/, "");
let registering = false;
const $ = id => document.getElementById(id);
function setMode(value) {
  registering = value;
  $("name-field").classList.toggle("hidden", !value);
  $("phone-field").classList.toggle("hidden", !value);
  $("name").required = value;
  $("form-title").textContent = value ? "Crie sua conta" : "Bem-vindo de volta";
  $("form-description").textContent = value ? "Cadastre seu acesso para começar a organizar seu negócio." : "Entre para acessar seus alunos, treinos e financeiro.";
  $("submit-button").textContent = value ? "Criar conta" : "Entrar";
  $("switch-copy").textContent = value ? "Já tem uma conta?" : "Ainda não tem conta?";
  $("switch-mode").textContent = value ? "Entrar" : "Criar conta";
  $("password").autocomplete = value ? "new-password" : "current-password";
  $("message").textContent = "";
}
document.addEventListener("DOMContentLoaded", () => {\n  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
  localStorage.removeItem("syncfit_token");
  $("switch-mode").addEventListener("click", () => setMode(!registering));
  $("access-form").addEventListener("submit", async event => {
    event.preventDefault();
    const message = $("message");
    const payload = { email: $("email").value.trim(), senha: $("password").value };
    if (registering) { payload.nome = $("name").value.trim(); payload.telefone = $("phone").value.trim() || null; }
    $("submit-button").disabled = true;
    message.textContent = registering ? "Criando conta…" : "Entrando…";
    try {
      const response = await fetch(apiBase() + (registering ? "/auth/register" : "/auth/login"), {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload)
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Não foi possível concluir o acesso.");
      if (registering) {
        setMode(false);
        $("email").value = payload.email;
        $("message").textContent = "Conta criada. Agora entre com seu e-mail e senha.";
      } else {
        sessionStorage.setItem("syncfit_token", data.access_token);
        location.href = "dashboard.html";
      }
    } catch (error) {
      message.textContent = error.message === "Failed to fetch" ? "Não foi possível conectar à API. Confira se o backend está iniciado." : error.message;
    } finally { $("submit-button").disabled = false; }
  });
});
