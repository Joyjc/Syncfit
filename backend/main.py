from fastapi import FastAPI

app = FastAPI(
    title="SyncFit API",
    description="Sistema de gerenciamento para Personal Trainers",
    version="1.0"
)


@app.get("/")
def inicio():
    return {
        "mensagem": "SyncFit API funcionando!"
    }
from fastapi import FastAPI
from models import Aluno


app = FastAPI(
    title="SyncFit API",
    description="Sistema de gerenciamento para Personal Trainers",
    version="1.0"
)


@app.get("/")
def inicio():
    return {
        "mensagem": "SyncFit API funcionando!"
    }


@app.post("/alunos")
def criar_aluno(aluno: Aluno):

    return {
        "mensagem": "Aluno cadastrado!",
        "aluno": aluno
    }