from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import engine, Base
from backend.routers import (
    personais,
    auth,
    alunos,
    sugestoes,
    exercicios,
    treinos,
    financeiro,
)
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="SyncFit API",
    description="Sistema de gerenciamento para Personal Trainers",
    version="1.0"
)


# CORS - precisa ficar antes das rotas
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def inicio():
    return {
        "mensagem": "SyncFit API funcionando!"
    }


app.include_router(personais.router)
app.include_router(auth.router)
app.include_router(alunos.router)
app.include_router(sugestoes.router)
app.include_router(exercicios.router)
app.include_router(treinos.router)
app.include_router(financeiro.router)