from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend import schemas, crud
from backend.models import Personal
from backend.security import get_current_personal

router = APIRouter(prefix="/personais", tags=["Personais"])

@router.post("/", response_model=schemas.PersonalResponse, status_code=201)
def criar_personal(personal: schemas.PersonalCreate, db: Session = Depends(get_db)):
    return crud.criar_personal(db, personal)

@router.get("/me", response_model=schemas.PersonalResponse)
def meu_perfil(personal: Personal = Depends(get_current_personal)):
    return personal
