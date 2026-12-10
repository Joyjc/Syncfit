const API_DEFAULT = "http://127.0.0.1:8000";
const apiBase = () => (localStorage.getItem("syncfit_api_url") || API_DEFAULT).replace(/\/$/, "");
const token = () => sessionStorage.getItem("syncfit_token");
const $ = id => document.getElementById(id);
const state = { profile: null, students: [], workouts: [], finance: [], report: null, deferredInstall: null };
const money = value => Number(value || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
const dateBR = value => value ? new Date(value + "T12:00:00").toLocaleDateString("pt-BR") : "—";
function notify(message, type = "success") {
  const box = $("notice");
  box.textContent = message;
  box.className = "notice show " + type;
  window.clearTimeout(notify.timer);
  notify.timer = window.setTimeout(() => box.className = "notice", 5000);
}
async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(token() ? { Authorization: "Bearer " + token() } : {}), ...(options.headers || {}) };
  let response;
  try { response = await fetch(apiBase() + path, { ...options, headers }); }
  catch { throw new Error("Não foi possível conectar à API. Confira se o servidor está ligado e o endereço está correto."); }
  if (response.status === 401) {
    sessionStorage.removeItem("syncfit_token");
    location.href = "login.html";
    throw new Error("Sua sessão expirou. Entre novamente.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "Não foi possível concluir a operação.");
  }
  return response.status === 204 ? null : response.json();
}
function addCell(row, value, className = "") {
  const cell = document.createElement("td");
  cell.textContent = value == null || value === "" ? "—" : String(value);
  if (className) cell.className = className;
  row.append(cell);
  return cell;
}
function actionButton(label, action, id, danger = false) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "small-btn" + (danger ? " danger" : "");
  button.textContent = label;
  button.addEventListener("click", () => action(id));
  return button;
}
function imc(student) {
  if (!student.peso || !student.altura) return "—";
  return (student.peso / (student.altura * student.altura)).toFixed(1).replace(".", ",");
}
function fillStudentOptions() {
  ["workout-student", "workout-filter", "finance-student", "monthly-student"].forEach(id => {
    const select = $(id);
    if (!select) return;
    const current = select.value;
    const first = id === "workout-filter" ? "Todos os alunos" : id === "finance-student" ? "Sem aluno vinculado" : "Selecione um aluno";
    select.replaceChildren(new Option(first, ""));
    state.students.forEach(student => select.add(new Option(student.nome, student.id)));
    if ([...select.options].some(option => option.value === current)) select.value = current;
  });
}
function renderStudents() {
  const body = $("students-table");
  body.replaceChildren();
  const query = ($("student-search").value || "").toLowerCase();
  const filtered = state.students.filter(s => [s.nome, s.email, s.telefone, s.objetivo].join(" ").toLowerCase().includes(query));
  if (!filtered.length) {
    const row = body.insertRow(); const cell = row.insertCell(); cell.colSpan = 8; cell.className = "empty"; cell.textContent = "Nenhum aluno encontrado."; return;
  }
  filtered.forEach(student => {
    const row = body.insertRow();
    addCell(row, student.nome);
    addCell(row, student.idade ? student.idade + " anos" : "—");
    addCell(row, [student.email, student.telefone].filter(Boolean).join(" · "));
    addCell(row, student.peso ? student.peso + " kg" : "—");
    addCell(row, student.altura ? student.altura + " m" : "—");
    addCell(row, imc(student));
    addCell(row, student.objetivo);
    const actions = row.insertCell(); actions.className = "row-actions";
    actions.append(actionButton("Editar", editStudent, student.id), actionButton("Excluir", deleteStudent, student.id, true));
  });
}
function renderRecent() {
  const body = $("recent-students"); body.replaceChildren();
  state.students.slice(0, 5).forEach(student => {
    const row = body.insertRow();
    addCell(row, student.nome);
    addCell(row, student.idade ? student.idade + " anos" : "—");
    addCell(row, student.objetivo);
    addCell(row, imc(student));
    const actions = row.insertCell();
    actions.append(actionButton("Editar", editStudent, student.id));
  });
  if (!state.students.length) { const row = body.insertRow(); const cell = row.insertCell(); cell.colSpan = 5; cell.className = "empty"; cell.textContent = "Cadastre seu primeiro aluno para começar."; }
}
function editStudent(id) {
  const s = state.students.find(item => item.id === id); if (!s) return;
  $("student-id").value = s.id; $("student-name").value = s.nome; $("student-age").value = s.idade || "";
  $("student-email").value = s.email || ""; $("student-phone").value = s.telefone || "";
  $("student-weight").value = s.peso || ""; $("student-height").value = s.altura || ""; $("student-goal").value = s.objetivo || "";
  $("student-form-title").textContent = "Editar aluno"; $("student-submit").textContent = "Salvar alterações"; $("student-cancel").hidden = false;
  showView("alunos"); $("student-name").focus();
}
function resetStudentForm() {
  $("student-form").reset(); $("student-id").value = ""; $("student-form-title").textContent = "Cadastrar aluno";
  $("student-submit").textContent = "Salvar aluno"; $("student-cancel").hidden = true;
}
async function deleteStudent(id) {
  const student = state.students.find(item => item.id === id);
  if (!confirm("Excluir " + (student?.nome || "este aluno") + "? Os treinos e lançamentos vinculados também serão excluídos.")) return;
  try { await api("/alunos/" + id, { method: "DELETE" }); notify("Aluno excluído."); await loadData(); }
  catch (error) { notify(error.message, "error"); }
}
function renderWorkouts() {
  const body = $("workouts-table"); body.replaceChildren();
  const filter = $("workout-filter").value;
  const items = state.workouts.filter(w => !filter || String(w.aluno_id) === filter);
  if (!items.length) { const row = body.insertRow(); const cell = row.insertCell(); cell.colSpan = 5; cell.className = "empty"; cell.textContent = "Nenhum treino cadastrado."; return; }
  items.forEach(workout => {
    const student = state.students.find(s => s.id === workout.aluno_id);
    const row = body.insertRow();
    addCell(row, workout.nome); addCell(row, student?.nome || "Aluno"); addCell(row, workout.duracao_minutos + " min"); addCell(row, workout.descricao);
    const actions = row.insertCell(); actions.className = "row-actions";
    actions.append(actionButton("Editar", editWorkout, workout.id), actionButton("Excluir", deleteWorkout, workout.id, true));
  });
}
function editWorkout(id) {
  const w = state.workouts.find(item => item.id === id); if (!w) return;
  $("workout-id").value = w.id; $("workout-student").value = w.aluno_id; $("workout-name").value = w.nome;
  $("workout-duration").value = w.duracao_minutos; $("workout-description").value = w.descricao || "";
  $("workout-form-title").textContent = "Editar treino"; $("workout-submit").textContent = "Salvar alterações"; $("workout-cancel").hidden = false;
  showView("treinos");
}
function resetWorkoutForm() {
  $("workout-form").reset(); $("workout-id").value = ""; $("workout-duration").value = 45;
  $("workout-form-title").textContent = "Novo treino"; $("workout-submit").textContent = "Salvar treino"; $("workout-cancel").hidden = true;
}
async function deleteWorkout(id) {
  if (!confirm("Excluir este treino?")) return;
  try { await api("/treinos/" + id, { method: "DELETE" }); notify("Treino excluído."); await loadData(); }
  catch (error) { notify(error.message, "error"); }
}
function renderFinance() {
  const body = $("finance-table"); body.replaceChildren();
  const statusFilter = $("finance-status-filter").value;
  const month = $("finance-month").value;
  const items = state.finance.filter(item => (!statusFilter || item.status === statusFilter) && (!month || (item.vencimento || "").startsWith(month)));
  if (!items.length) { const row = body.insertRow(); const cell = row.insertCell(); cell.colSpan = 6; cell.className = "empty"; cell.textContent = "Nenhum lançamento neste filtro."; return; }
  items.forEach(item => {
    const row = body.insertRow();
    addCell(row, dateBR(item.vencimento)); addCell(row, item.descricao);
    addCell(row, item.tipo, item.tipo === "receita" ? "type-receita" : "type-despesa");
    addCell(row, money(item.valor));
    const statusCell = row.insertCell(); const badge = document.createElement("span"); badge.className = "status " + item.status; badge.textContent = item.status; statusCell.append(badge);
    const actions = row.insertCell(); actions.className = "row-actions";
    if (item.status !== "pago" && item.status !== "cancelado") actions.append(actionButton("Marcar pago", () => updateFinanceStatus(item.id, "pago"), item.id));
    actions.append(actionButton("Editar", editFinance, item.id), actionButton("Excluir", deleteFinance, item.id, true));
  });
}
async function updateFinanceStatus(id, status) {
  try { await api("/financeiro/" + id + "/status?status=" + status, { method: "PATCH" }); notify("Pagamento atualizado."); await loadData(); }
  catch (error) { notify(error.message, "error"); }
}
async function editFinance(id) {
  const item = state.finance.find(x => x.id === id); if (!item) return;
  const description = prompt("Descrição:", item.descricao); if (description === null) return;
  const value = prompt("Valor:", String(item.valor)); if (value === null) return;
  const due = prompt("Vencimento (AAAA-MM-DD):", item.vencimento || ""); if (due === null) return;
  const status = prompt("Status: pendente, pago ou cancelado", item.status); if (status === null) return;
  try {
    await api("/financeiro/" + id, { method: "PUT", body: JSON.stringify({ aluno_id: item.aluno_id, descricao: description, tipo: item.tipo, valor: Number(value), vencimento: due || null, status }) });
    notify("Lançamento atualizado."); await loadData();
  } catch (error) { notify(error.message, "error"); }
}
async function deleteFinance(id) {
  if (!confirm("Excluir este lançamento financeiro?")) return;
  try { await api("/financeiro/" + id, { method: "DELETE" }); notify("Lançamento excluído."); await loadData(); }
  catch (error) { notify(error.message, "error"); }
}
async function loadReport() {
  const month = $("report-month").value || new Date().toISOString().slice(0, 7);
  const [year, m] = month.split("-");
  try {
    const report = await api("/relatorios/financeiro?mes=" + Number(m) + "&ano=" + Number(year));
    state.report = report;
    $("report-income").textContent = money(report.receitas);
    $("report-expense").textContent = money(report.despesas);
    $("report-balance").textContent = money(report.saldo_pago);
    $("report-pending").textContent = money(report.pendente);
    const body = $("report-table"); body.replaceChildren();
    report.lancamentos.forEach(item => {
      const row = body.insertRow(); addCell(row, dateBR(item.vencimento)); addCell(row, item.descricao);
      addCell(row, item.tipo); addCell(row, money(item.valor)); addCell(row, item.status);
    });
    if (!report.lancamentos.length) { const row = body.insertRow(); const cell = row.insertCell(); cell.colSpan = 5; cell.className = "empty"; cell.textContent = "Sem lançamentos neste período."; }
  } catch (error) { notify(error.message, "error"); }
}
async function loadData() {
  const [students, workouts, finance, profile, summary] = await Promise.all([
    api("/alunos"), api("/treinos"), api("/financeiro"), api("/auth/me"), api("/relatorios/resumo")
  ]);
  state.students = students; state.workouts = workouts; state.finance = finance; state.profile = profile;
  $("profile-name").textContent = profile.nome; $("welcome-name").textContent = profile.nome.split(" ")[0];
  $("avatar").textContent = profile.nome.split(" ").map(x => x[0]).slice(0, 2).join("").toUpperCase();
  $("metric-alunos").textContent = summary.alunos; $("metric-treinos").textContent = summary.treinos;
  $("metric-receitas").textContent = money(summary.receitas_pagas); $("metric-despesas").textContent = money(summary.despesas_pagas);
  $("finance-income").textContent = money(summary.receitas_pagas); $("finance-expense").textContent = money(summary.despesas_pagas);
  $("finance-receivable").textContent = money(summary.a_receber); $("finance-payable").textContent = money(summary.a_pagar);
  renderStudents(); renderRecent(); renderWorkouts(); renderFinance(); fillStudentOptions();
  $("connection-state").textContent = "API conectada"; document.querySelector(".connection-dot").classList.add("online");
  await loadReport();
}
function showView(name) {
  document.querySelectorAll(".view").forEach(view => view.classList.toggle("active", view.id === "view-" + name));
  document.querySelectorAll(".nav-link").forEach(button => button.classList.toggle("active", button.dataset.section === name));
  const labels = { inicio: "Visão geral", alunos: "Alunos", treinos: "Treinos", financeiro: "Financeiro", relatorios: "Relatórios", configuracoes: "Configurações" };
  $("page-title").textContent = labels[name] || "SyncFit";
  $("sidebar").classList.remove("open");
  if (name === "relatorios") loadReport();
}
function setDefaultDates() {
  const month = new Date().toISOString().slice(0, 7);
  $("finance-month").value = month; $("report-month").value = month;
  $("finance-due").value = new Date().toISOString().slice(0, 10);
}
document.addEventListener("DOMContentLoaded", async () => {
  if (!token()) { location.href = "login.html"; return; }
  setDefaultDates();
  document.querySelectorAll("[data-section]").forEach(button => button.addEventListener("click", () => showView(button.dataset.section)));
  document.querySelectorAll("[data-go]").forEach(button => button.addEventListener("click", () => showView(button.dataset.go)));
  $("menu-toggle").addEventListener("click", () => $("sidebar").classList.toggle("open"));
  $("logout").addEventListener("click", () => { sessionStorage.removeItem("syncfit_token"); location.href = "login.html"; });
  $("student-search").addEventListener("input", renderStudents);
  $("student-cancel").addEventListener("click", resetStudentForm);
  $("workout-cancel").addEventListener("click", resetWorkoutForm);
  $("workout-filter").addEventListener("change", renderWorkouts);
  $("finance-month").addEventListener("change", renderFinance);
  $("finance-status-filter").addEventListener("change", renderFinance);
  $("report-month").addEventListener("change", loadReport);
  $("api-url").value = apiBase();
  $("save-api").addEventListener("click", () => { const value = $("api-url").value.trim().replace(/\/$/, ""); if (!/^https?:\/\//.test(value)) return notify("Informe uma URL válida.", "error"); localStorage.setItem("syncfit_api_url", value); notify("Endereço salvo. Recarregue a página para reconectar."); });
  $("student-form").addEventListener("submit", async event => {
    event.preventDefault();
    const id = $("student-id").value;
    const data = { nome: $("student-name").value.trim(), idade: $("student-age").value ? Number($("student-age").value) : null, email: $("student-email").value || null, telefone: $("student-phone").value || null, peso: $("student-weight").value ? Number($("student-weight").value) : null, altura: $("student-height").value ? Number($("student-height").value) : null, objetivo: $("student-goal").value || null };
    try { await api(id ? "/alunos/" + id : "/alunos", { method: id ? "PUT" : "POST", body: JSON.stringify(data) }); notify(id ? "Ficha do aluno atualizada." : "Aluno cadastrado."); resetStudentForm(); await loadData(); }
    catch (error) { notify(error.message, "error"); }
  });
  $("workout-form").addEventListener("submit", async event => {
    event.preventDefault(); const id = $("workout-id").value;
    const data = { aluno_id: Number($("workout-student").value), nome: $("workout-name").value.trim(), duracao_minutos: Number($("workout-duration").value), descricao: $("workout-description").value || null };
    try { await api(id ? "/treinos/" + id : "/treinos", { method: id ? "PUT" : "POST", body: JSON.stringify(data) }); notify(id ? "Treino atualizado." : "Treino cadastrado."); resetWorkoutForm(); await loadData(); }
    catch (error) { notify(error.message, "error"); }
  });
  $("finance-form").addEventListener("submit", async event => {
    event.preventDefault();
    const data = { tipo: $("finance-type").value, descricao: $("finance-description").value.trim(), valor: Number($("finance-value").value), vencimento: $("finance-due").value || null, aluno_id: $("finance-student").value ? Number($("finance-student").value) : null, status: $("finance-status").value };
    try { await api("/financeiro", { method: "POST", body: JSON.stringify(data) }); $("finance-form").reset(); $("finance-due").value = new Date().toISOString().slice(0, 10); notify("Lançamento registrado."); await loadData(); }
    catch (error) { notify(error.message, "error"); }
  });
  $("monthly-form").addEventListener("submit", async event => {
    event.preventDefault();
    const data = { aluno_id: Number($("monthly-student").value), valor: Number($("monthly-value").value), dia_vencimento: Number($("monthly-day").value), meses: Number($("monthly-count").value), descricao: "Mensalidade" };
    try { const created = await api("/mensalidades", { method: "POST", body: JSON.stringify(data) }); $("monthly-form").reset(); $("monthly-day").value = 10; $("monthly-count").value = 12; notify(created.length + " mensalidades geradas."); await loadData(); }
    catch (error) { notify(error.message, "error"); }
  });
  $("export-report").addEventListener("click", () => {
    if (!state.report) return;
    const rows = [["Vencimento", "Descrição", "Tipo", "Valor", "Status"], ...state.report.lancamentos.map(x => [x.vencimento || "", x.descricao, x.tipo, x.valor, x.status])];
    const csv = rows.map(row => row.map(value => '"' + String(value ?? "").replace(/"/g, '""') + '"').join(";")).join("\r\n");
    const link = document.createElement("a"); link.href = URL.createObjectURL(new Blob(["\ufeff" + csv], { type: "text/csv;charset=utf-8" })); link.download = "syncfit-relatorio-" + state.report.ano + "-" + String(state.report.mes).padStart(2, "0") + ".csv"; link.click(); URL.revokeObjectURL(link.href);
  });
  try { await loadData(); }
  catch (error) { $("connection-state").textContent = "API indisponível"; notify(error.message, "error"); }
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
  window.addEventListener("beforeinstallprompt", event => { event.preventDefault(); state.deferredInstall = event; $("install-app").hidden = false; });
  $("install-app").addEventListener("click", async () => { if (!state.deferredInstall) return; state.deferredInstall.prompt(); await state.deferredInstall.userChoice; state.deferredInstall = null; $("install-app").hidden = true; });
});
