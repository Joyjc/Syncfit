const nomeProfessora = "Maria";

document.getElementById("boas-vindas").innerHTML =
    `Olá, Professora ${nomeProfessora}! 👋`;


form.addEventListener("submit", async (event) => {

    event.preventDefault();


    const personal = {
        nome: document.getElementById("nome").value,
        email: document.getElementById("email").value,
        senha: document.getElementById("senha").value,
        telefone: document.getElementById("telefone").value,
        cref: document.getElementById("cref").value
    };


    try {

        const resposta = await fetch("http://127.0.0.1:8000/personais/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(personal)
        });


        const dados = await resposta.json();


        if (resposta.ok) {
            mensagem.textContent = "Personal cadastrado com sucesso!";
            form.reset();
        } else {
            mensagem.textContent = "Erro: " + JSON.stringify(dados);
        }


    } catch (erro) {

        mensagem.textContent = "Erro ao conectar com o servidor.";

    }

});

async function cadastrar(){

    const dados = {
        nome: document.getElementById("nome").value,
        email: document.getElementById("email").value,
        senha: document.getElementById("senha").value,
        telefone: document.getElementById("telefone").value,
        cref: document.getElementById("cref").value
    };


    const resposta = await fetch("http://127.0.0.1:8000/personais/", {
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body: JSON.stringify(dados)
    });


    const resultado = await resposta.json();

    document.getElementById("resultado").innerHTML =
        JSON.stringify(resultado);
}

async function login(){

    const email =
    document.getElementById("email").value;


    const senha =
    document.getElementById("senha").value;



    const resposta = await fetch(
        "http://127.0.0.1:8000/auth/login",
        {

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({

                email:email,
                senha:senha

            })

        }
    );



    const dados = await resposta.json();



    if(resposta.ok){


        localStorage.setItem(
            "nome",
            dados.nome
        );


        localStorage.setItem(
            "personal_id",
            dados.personal_id
        );


        window.location.href =
        "dashboard.html";


    }else{


        document.getElementById("mensagem").innerHTML =
        dados.detail;


    }


}