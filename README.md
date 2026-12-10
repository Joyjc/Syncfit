# SyncFit

Sistema de gestão para personal trainers. Backend FastAPI, SQLAlchemy e PostgreSQL; frontend HTML/CSS/JavaScript.

## Requisitos
- Python 3.11+
- PostgreSQL 15+

## Instalação
1. Crie um banco PostgreSQL chamado `syncfit`.
2. Crie e ative um ambiente virtual dentro de `backend`.
3. Instale: `pip install -r backend/requirements.txt`.
4. Copie `backend/.env.example` para `backend/.env`, configure `DATABASE_URL` e gere `JWT_SECRET` com `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
5. Carregue as variáveis de ambiente e execute na raiz: `uvicorn backend.main:app --reload`.
6. Acesse `http://127.0.0.1:8000/docs`.

Para carregar `.env` automaticamente, execute `python -m pip install python-dotenv` (incluído) e inicie pela raiz com `python -c "from dotenv import load_dotenv; load_dotenv('backend/.env'); import uvicorn; uvicorn.run('backend.main:app', reload=True)"`.

## Frontend
Abra `frontend/login.html` usando um servidor local (ex.: Live Server na porta 5500). A API permite essa origem no desenvolvimento. O token é guardado no localStorage do navegador.

## API
- `POST /auth/register` cria a conta do personal.
- `POST /auth/login` autentica e retorna JWT.
- `GET /auth/me` retorna o perfil autenticado.
- `/alunos`: GET, POST, PUT e DELETE.
- `/treinos`: GET e POST.
- `/financeiro`: GET, POST e PATCH `/financeiro/{id}/status?status=pago`.

## Observações importantes
- A criação automática de tabelas é adequada apenas ao início do projeto; adote Alembic antes de evoluir o schema em produção.
- Configure HTTPS, CORS com os domínios reais, backups e gestão de segredos antes de publicar.
- Bancos SQLite não devem ser versionados. Arquivos `.db` existentes foram retirados do branch de correção; verifique o histórico do repositório e troque senhas caso os bancos contivessem dados reais.
- Contas criadas no sistema antigo com senha em texto puro precisam ser migradas por fluxo seguro de redefinição de senha; não são compatíveis com o novo hash.

## Estado
Esta branch reúne uma primeira correção estrutural e endpoints essenciais. Ainda exige testes de execução e integração visual antes de ser considerada pronta para produção.
