from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend import models


router = APIRouter(
    prefix="/auth",
    tags=["Login"]
)


@router.post("/login")
def login(
    dados: dict,
    db: Session = Depends(get_db)
):

    personal = db.query(models.Personal).filter(
        models.Personal.email == dados["email"]
    ).first()


    if not personal:
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado"
        )


    if personal.senha != dados["senha"]:
        raise HTTPException(
            status_code=401,
            detail="Senha incorreta"
        )


    return {
        "mensagem": "Login realizado",
        "personal_id": personal.id,
        "nome": personal.nome
    }


@router.get("/")
def teste_auth():
    return {
        "mensagem": "Auth funcionando!"
    }