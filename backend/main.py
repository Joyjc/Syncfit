from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend.database import Base, engine, get_db
from backend import models, schemas
from backend.models import Personal, Aluno, Treino, LancamentoFinanceiro
from backend.security import get_current_personal
from backend.routers import auth, personais

Base.metadata.create_all(bind=engine)
app = FastAPI(title="SyncFit API", version="1.0.0", description="Gestão de alunos, treinos e financeiro para personal trainers.")

app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5500", "http://127.0.0.1:5500", "http://localhost:8000"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(personais.router)

@app.get("/")
def root():
    return {"message": "SyncFit API funcionando", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/alunos", response_model=list[schemas.AlunoResponse], tags=["Alunos"])
def listar_alunos(db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    return db.query(Aluno).filter(Aluno.personal_id == personal.id).order_by(Aluno.nome).all()

@app.post("/alunos", response_model=schemas.AlunoResponse, status_code=201, tags=["Alunos"])
def criar_aluno(dados: schemas.AlunoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    return __import__("backend.crud", fromlist=["criar_aluno"]).criar_aluno(db, personal.id, dados)

@app.put("/alunos/{aluno_id}", response_model=schemas.AlunoResponse, tags=["Alunos"])
def atualizar_aluno(aluno_id: int, dados: schemas.AlunoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno: raise HTTPException(404, "Aluno não encontrado")
    for key, value in dados.model_dump().items(): setattr(aluno, key, value)
    db.commit(); db.refresh(aluno); return aluno

@app.delete("/alunos/{aluno_id}", status_code=204, tags=["Alunos"])
def excluir_aluno(aluno_id: int, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno: raise HTTPException(404, "Aluno não encontrado")
    db.delete(aluno); db.commit()

@app.get("/treinos", response_model=list[schemas.TreinoResponse], tags=["Treinos"])
def listar_treinos(db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    return db.query(Treino).join(Aluno).filter(Aluno.personal_id == personal.id).all()

@app.post("/treinos", response_model=schemas.TreinoResponse, status_code=201, tags=["Treinos"])
def criar_treino(dados: schemas.TreinoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno: raise HTTPException(404, "Aluno não encontrado")
    treino = Treino(**dados.model_dump()); db.add(treino); db.commit(); db.refresh(treino); return treino

@app.get("/financeiro", response_model=list[schemas.LancamentoResponse], tags=["Financeiro"])
def listar_lancamentos(db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    return db.query(LancamentoFinanceiro).outerjoin(Aluno).filter((LancamentoFinanceiro.aluno_id == None) | (Aluno.personal_id == personal.id)).order_by(LancamentoFinanceiro.criado_em.desc()).all()

@app.post("/financeiro", response_model=schemas.LancamentoResponse, status_code=201, tags=["Financeiro"])
def criar_lancamento(dados: schemas.LancamentoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    if dados.aluno_id is not None and not db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first(): raise HTTPException(404, "Aluno não encontrado")
    lancamento = LancamentoFinanceiro(**dados.model_dump()); db.add(lancamento); db.commit(); db.refresh(lancamento); return lancamento

@app.patch("/financeiro/{lancamento_id}/status", response_model=schemas.LancamentoResponse, tags=["Financeiro"])
def atualizar_status_financeiro(lancamento_id: int, status: str, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    if status not in ("pendente", "pago", "cancelado"): raise HTTPException(422, "Status inválido")
    lancamento = db.query(LancamentoFinanceiro).outerjoin(Aluno).filter(LancamentoFinanceiro.id == lancamento_id, (LancamentoFinanceiro.aluno_id == None) | (Aluno.personal_id == personal.id)).first()
    if not lancamento: raise HTTPException(404, "Lançamento não encontrado")
    lancamento.status = status; db.commit(); db.refresh(lancamento); return lancamento
