from sqlalchemy.orm import Session
from backend import models, schemas
from backend.security import hash_password

def criar_personal(db: Session, dados: schemas.PersonalCreate):
    personal = models.Personal(nome=dados.nome, email=dados.email.lower(), senha_hash=hash_password(dados.senha), telefone=dados.telefone, cref=dados.cref)
    db.add(personal)
    db.commit()
    db.refresh(personal)
    return personal

def listar_personais(db: Session):
    return db.query(models.Personal).order_by(models.Personal.nome).all()

def criar_aluno(db: Session, personal_id: int, dados: schemas.AlunoCreate):
    aluno = models.Aluno(**dados.model_dump(), personal_id=personal_id)
    db.add(aluno); db.commit(); db.refresh(aluno)
    return aluno

def listar_alunos(db: Session, personal_id: int):
    return db.query(models.Aluno).filter(models.Aluno.personal_id == personal_id).order_by(models.Aluno.nome).all()

def buscar_aluno(db: Session, personal_id: int, aluno_id: int):
    return db.query(models.Aluno).filter(models.Aluno.id == aluno_id, models.Aluno.personal_id == personal_id).first()
