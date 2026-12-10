from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Personal
from backend.schemas import PersonalCreate, PersonalResponse, LoginSchema, TokenResponse
from backend.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Autenticação"])

@router.post("/register", response_model=PersonalResponse, status_code=status.HTTP_201_CREATED)
def register(dados: PersonalCreate, db: Session = Depends(get_db)):
    email = dados.email.lower()
    if db.query(Personal).filter(Personal.email == email).first():
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
    personal = Personal(nome=dados.nome, email=email, senha_hash=hash_password(dados.senha), telefone=dados.telefone, cref=dados.cref)
    db.add(personal); db.commit(); db.refresh(personal)
    return personal

@router.post("/login", response_model=TokenResponse)
def login(dados: LoginSchema, db: Session = Depends(get_db)):
    personal = db.query(Personal).filter(Personal.email == dados.email.lower()).first()
    if not personal or not verify_password(dados.senha, personal.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos.")
    return {"access_token": create_access_token(personal.id), "token_type": "bearer", "personal": personal}

@router.get("/me", response_model=PersonalResponse)
def me(personal: Personal = Depends(__import__("backend.security", fromlist=["get_current_personal"]).get_current_personal)):
    return personal
