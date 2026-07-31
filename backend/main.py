from fastapi import FastAPI
from backend.database import engine, Base
from backend import models


Base.metadata.create_all(bind=engine)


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