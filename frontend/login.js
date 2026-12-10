const API_URL = localStorage.getItem("syncfit_api_url") || "http://127.0.0.1:8000";
async function login() {
 const email=document.getElementById("email").value.trim(), senha=document.getElementById("senha").value, mensagem=document.getElementById("mensagem");
 mensagem.textContent="Entrando...";
 try {const r=await fetch(API_URL+"/auth/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,senha})});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Falha no login");localStorage.setItem("syncfit_token",d.access_token);localStorage.setItem("syncfit_personal",JSON.stringify(d.personal));location.href="dashboard.html";}
 catch(e){mensagem.textContent=e.message==="Failed to fetch"?"Não foi possível conectar à API. Confira se o backend está iniciado.":e.message;}
}
document.addEventListener("DOMContentLoaded",()=>document.getElementById("form-login")?.addEventListener("submit",e=>{e.preventDefault();login();}));
