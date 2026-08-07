from sqlalchemy.orm import Session

from backend import models, schemas


def criar_personal(db: Session, personal: schemas.PersonalCreate):
    novo_personal = models.Personal(
        nome=personal.nome,
        email=personal.email,
        senha=personal.senha,
        telefone=personal.telefone,
        cref=personal.cref
    )

    db.add(novo_personal)
    db.commit()
    db.refresh(novo_personal)

    return novo_personal


def listar_personais(db: Session):
    return db.query(models.Personal).all()


def buscar_personal(db: Session, personal_id: int):
    return db.query(models.Personal).filter(
        models.Personal.id == personal_id
    ).first()


def atualizar_personal(db: Session, personal_id: int, dados: schemas.PersonalCreate):
    personal = buscar_personal(db, personal_id)

    if not personal:
        return None

    personal.nome = dados.nome
    personal.email = dados.email
    personal.senha = dados.senha
    personal.telefone = dados.telefone
    personal.cref = dados.cref

    db.commit()
    db.refresh(personal)

    return personal


def deletar_personal(db: Session, personal_id: int):
    personal = buscar_personal(db, personal_id)

    if not personal:
        return None

    db.delete(personal)
    db.commit()

    return personal

from backend import models


def criar_aluno(db, aluno):
    dados = aluno.dict()

    altura = dados.get("altura")
    peso = dados.get("peso")

    if altura and peso and altura > 0:
        dados["imc"] = round(peso / (altura * altura), 2)

    novo_aluno = models.Aluno(**dados)

    db.add(novo_aluno)
    db.commit()
    db.refresh(novo_aluno)

    return novo_aluno


def listar_alunos(db, personal_id):
    return db.query(models.Aluno).filter(
        models.Aluno.personal_id == personal_id
    ).all()