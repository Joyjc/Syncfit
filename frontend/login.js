function login(){

    let email = document.getElementById("email").value;
    let senha = document.getElementById("senha").value;


    if(email && senha){

        document.getElementById("mensagem").innerHTML =
        "✅ Login realizado!";

        setTimeout(()=>{

            window.location.href="dashboard.html";

        },1000);


    }else{

        document.getElementById("mensagem").innerHTML =
        "❌ Preencha os campos";

    }

}