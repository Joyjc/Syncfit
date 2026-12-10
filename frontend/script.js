const API_URL = localStorage.getItem("syncfit_api_url") || "http://127.0.0.1:8000";
const token = () => localStorage.getItem("syncfit_token");
async function api(path, options={}) {
 const response=await fetch(API_URL+path,{...options,headers:{"Content-Type":"application/json",...(token()?{Authorization:"Bearer "+token()}:{}),...(options.headers||{})}});
 if(response.status===401){localStorage.removeItem("syncfit_token");location.href="login.html";throw new Error("Sessão expirada. Entre novamente.");}
 if(!response.ok){const data=await response.json().catch(()=>({}));throw new Error(data.detail||"Erro na API");}
 return response.status===204?null:response.json();
}
const money=v=>Number(v||0).toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
const el=id=>document.getElementById(id);
async function carregarPainel(){
 if(!token()){location.href="login.html";return;}
 try{
  const [alunos,treinos,lancamentos,perfil]=await Promise.all([api("/alunos"),api("/treinos"),api("/financeiro"),api("/auth/me")]);
  if(el("contador-menu"))el("contador-menu").textContent=alunos.length;
  if(el("total-alunos"))el("total-alunos").textContent=alunos.length;
  if(el("total-treinos"))el("total-treinos").textContent=treinos.length;
  const heading=document.querySelector(".welcome-section h1, .page-heading h1");
  if(heading)heading.textContent="Olá, "+perfil.nome;
  const lista=el("lista-alunos");if(lista){lista.replaceChildren();alunos.forEach(a=>{
   const card=document.createElement("button");card.type="button";card.className="student-row";
   const name=document.createElement("strong");name.textContent=a.nome;
   const detail=document.createElement("span");detail.textContent=[a.idade?a.idade+" anos":null,a.objetivo,a.telefone].filter(Boolean).join(" · ");
   card.append(name,detail);lista.append(card);
  });if(!alunos.length){const empty=document.createElement("p");empty.className="empty-list";empty.textContent="Nenhum aluno cadastrado ainda.";lista.append(empty);}}
  const receita=lancamentos.filter(x=>x.tipo==="receita"&&x.status==="pago").reduce((s,x)=>s+x.valor,0);
  const metric=document.querySelector(".tone-yellow .metric-copy strong");if(metric)metric.textContent=money(receita);
  const finance=el("aba-financeiro");if(finance){const summary=finance.querySelector(".finance-summary strong");if(summary)summary.textContent=money(lancamentos.reduce((s,x)=>s+(x.tipo==="receita"?x.valor:-x.valor),0));const status=el("status-pagamento");if(status)status.textContent=lancamentos.filter(x=>x.status==="pendente").length+" lançamento(s) pendente(s)";}
  const search=el("buscar-aluno");if(search)search.oninput=()=>{const q=search.value.toLowerCase();[...lista.children].forEach(n=>n.hidden=!n.textContent.toLowerCase().includes(q));};
 }catch(e){console.error(e);let msg=el("mensagem-api");if(!msg){msg=document.createElement("p");msg.id="mensagem-api";document.querySelector(".content-area")?.prepend(msg);}if(msg)msg.textContent=e.message;}
}
document.addEventListener("DOMContentLoaded",()=>{
 if(location.pathname.endsWith("dashboard.html"))carregarPainel();
 const form=el("form-novo-aluno");if(form)form.addEventListener("submit",async e=>{e.preventDefault();const data=Object.fromEntries(new FormData(form));data.idade=data.idade?Number(data.idade):null;try{await api("/alunos",{method:"POST",body:JSON.stringify(data)});form.reset();el("modal-novo-aluno")?.classList.add("hidden");carregarPainel();}catch(err){alert(err.message);}});
 el("fechar-modal")?.addEventListener("click",()=>el("modal-novo-aluno")?.classList.add("hidden"));
 el("abrir-modal-aluno")?.addEventListener("click",()=>el("modal-novo-aluno")?.classList.remove("hidden"));
 el("sair")?.addEventListener("click",()=>{localStorage.removeItem("syncfit_token");localStorage.removeItem("syncfit_personal");location.href="login.html";});
});
