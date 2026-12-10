const API_URL = localStorage.getItem("syncfit_api_url") || "http://127.0.0.1:8000";
const token = () => localStorage.getItem("syncfit_token");
async function api(path, options={}) {
  const response = await fetch(API_URL + path, { ...options, headers: { "Content-Type":"application/json", ...(token()?{Authorization:"Bearer "+token()}:{}), ...(options.headers||{}) }});
  if(response.status===401){localStorage.removeItem("syncfit_token");window.location.href="login.html";throw new Error("Sessão expirada. Entre novamente.");}
  if(!response.ok){const data=await response.json().catch(()=>({}));throw new Error(data.detail||"Erro na API");}
  return response.status===204?null:response.json();
}
function money(value){return Number(value||0).toLocaleString("pt-BR",{style:"currency",currency:"BRL"});}
function el(id){return document.getElementById(id);}
async function carregarPainel(){
 if(!token()){window.location.href="login.html";return;}
 try{
  const [alunos,treinos,lancamentos,perfil]=await Promise.all([api("/alunos"),api("/treinos"),api("/financeiro"),api("/auth/me")]);
  if(el("contador-menu"))el("contador-menu").textContent=alunos.length;
  const nome=el("nome-personal");if(nome)nome.textContent=perfil.nome;
  const total=el("total-alunos");if(total)total.textContent=alunos.length;
  const receita=lancamentos.filter(x=>x.tipo==="receita"&&x.status==="pago").reduce((s,x)=>s+x.valor,0);
  const receitaEl=el("receita-total");if(receitaEl)receitaEl.textContent=money(receita);
  const lista=el("lista-alunos");if(lista){lista.replaceChildren();alunos.forEach(a=>{const item=document.createElement("div");item.className="student-row";const nome=document.createElement("strong");nome.textContent=a.nome;const detalhe=document.createElement("span");detalhe.textContent=[a.idade? a.idade+" anos":null,a.objetivo].filter(Boolean).join(" · ");item.append(nome,detalhe);lista.append(item);});}
  const fin=el("lista-financeiro");if(fin){fin.replaceChildren();lancamentos.forEach(l=>{const row=document.createElement("p");row.textContent=l.descricao+" — "+money(l.valor)+" — "+l.status;fin.append(row);});}
  const treinoCount=el("total-treinos");if(treinoCount)treinoCount.textContent=treinos.length;
 }catch(e){console.error(e);const msg=el("mensagem-api");if(msg)msg.textContent=e.message;}
}
document.addEventListener("DOMContentLoaded",()=>{
 if(location.pathname.endsWith("dashboard.html"))carregarPainel();
 const form=el("form-novo-aluno");if(form)form.addEventListener("submit",async e=>{e.preventDefault();const data=Object.fromEntries(new FormData(form));data.idade=data.idade?Number(data.idade):null;try{await api("/alunos",{method:"POST",body:JSON.stringify(data)});form.reset();el("modal-novo-aluno")?.classList.add("hidden");carregarPainel();}catch(err){alert(err.message);}});
 el("fechar-modal")?.addEventListener("click",()=>el("modal-novo-aluno")?.classList.add("hidden"));
 el("novo-aluno")?.addEventListener("click",()=>el("modal-novo-aluno")?.classList.remove("hidden"));
 el("sair")?.addEventListener("click",()=>{localStorage.removeItem("syncfit_token");localStorage.removeItem("syncfit_personal");location.href="login.html";});
});
