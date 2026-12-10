# SyncFit

Sistema web responsivo para personal trainers, com gestão de alunos, fichas com cálculo de IMC, treinos, financeiro e relatórios. A aplicação é composta por API FastAPI e interface HTML/CSS/JavaScript, com estrutura de PWA para instalação em dispositivos móveis.

## Tecnologias

- Python 3.11+
- FastAPI e Uvicorn
- SQLAlchemy 2
- PostgreSQL
- Pydantic
- JWT e hash de senha Argon2
- HTML5, CSS3 e JavaScript
- Progressive Web App (manifest e service worker)

## Configuração do backend

1. Instale Python 3.11+ e PostgreSQL 15+.
2. Crie um banco chamado `syncfit`.
3. Na raiz do projeto, crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS/Linux
   source .venv/bin/activate
   ```
4. Instale as dependências:
   ```bash
   pip install -r backend/requirements.txt
   ```
5. Copie `backend/.env.example` para `backend/.env` e configure o acesso ao PostgreSQL. Gere uma chave JWT forte:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
6. Inicie a API a partir da raiz:
   ```bash
   uvicorn backend.main:app --reload
   ```
7. Verifique `http://127.0.0.1:8000/health` e a documentação interativa em `http://127.0.0.1:8000/docs`.

Exemplo de `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:SUA_SENHA@localhost:5432/syncfit
JWT_SECRET=COLOQUE_A_CHAVE_ALEATORIA_GERADA
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Iniciar a interface

Sirva a pasta `frontend` por um servidor HTTP local. Exemplo com VS Code Live Server: abra `frontend/login.html` e inicie o Live Server na porta 5500. A API já permite as origens locais `localhost:5500` e `127.0.0.1:5500`.

O endereço da API padrão é `http://127.0.0.1:8000`. Ele pode ser alterado em Configurações no painel. Para acessar a API a partir de outro dispositivo da rede, use o endereço de rede do computador servidor e ajuste CORS para a origem exata usada. Não exponha o servidor de desenvolvimento diretamente à internet.

## Funcionalidades implementadas nesta branch

### Conta e segurança
- Cadastro de personal e login.
- Senhas armazenadas com Argon2.
- Autenticação por JWT com expiração.
- Rotas de alunos, treinos e financeiro protegidas por usuário.
- Consultas e alterações limitadas aos registros pertencentes ao personal autenticado.
- Token mantido em sessionStorage no navegador e removido ao sair/expirar.

### Alunos
- Cadastro, listagem, edição e exclusão.
- Ficha com idade, contato, peso, altura e objetivo.
- Cálculo de IMC na interface quando peso e altura estão preenchidos.
- Pesquisa por nome, contato ou objetivo.

### Treinos
- Cadastro, listagem, edição e exclusão.
- Associação do treino ao aluno do personal autenticado.
- Filtro por aluno.

### Financeiro
- Receitas e despesas com valor, vencimento, aluno opcional e status.
- Edição e exclusão de lançamentos.
- Atualização de pagamento para pago.
- Geração de lançamentos de mensalidade recorrentes por quantidade de meses configurada.
- Indicadores de receitas pagas, despesas pagas, valores a receber e a pagar.

### Relatórios
- Resumo financeiro mensal.
- Receitas, despesas, valores pendentes e saldo efetivamente pago.
- Detalhamento por lançamento e exportação CSV.

### PWA
- Manifesto, ícone e service worker.
- Cache dos arquivos estáticos da interface.
- Respostas da API e dados pessoais não são armazenados em cache.
- Instalação depende de hospedagem HTTPS (ou localhost durante desenvolvimento) e suporte do navegador.

## Rotas principais

- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- `GET/POST /alunos`, `PUT/DELETE /alunos/{id}`
- `GET/POST /treinos`, `PUT/DELETE /treinos/{id}`
- `GET/POST /financeiro`, `PUT/DELETE /financeiro/{id}`, `PATCH /financeiro/{id}/status`
- `POST /mensalidades`
- `GET /relatorios/resumo`, `GET /relatorios/financeiro?mes=1&ano=2026`

## Limitações e próximos passos antes de produção

- Esta branch ainda precisa de testes locais de instalação, integração e fluxo completo. Não considerar validada ou pronta para produção antes dessa etapa.
- O frontend usa JWT em sessionStorage; isso reduz a persistência após fechar a sessão, mas não substitui uma arquitetura com cookie HttpOnly/Secure/SameSite e proteção CSRF para uma implantação pública.
- Ajustar CORS para os domínios finais, usar HTTPS, configurar backups, logs, monitoramento, política de privacidade e gestão segura de segredos.
- `Base.metadata.create_all` cria tabelas ausentes, mas não altera tabelas existentes. Para evoluções de estrutura do banco, preparar migrações versionadas com Alembic antes de atualizar uma base já utilizada.
- Mensalidades são geradas como lançamentos financeiros individuais; ainda não existe cobrança automática via banco, cartão ou Pix.
- O service worker mantém a interface disponível em cache, mas o sistema exige conexão com a API para consultar ou alterar dados.
- Os bancos SQLite que apareceram no histórico antigo do Git precisam de revisão do histórico e de eventual rotação de credenciais. Remover um arquivo em um commit posterior não apaga versões anteriores do histórico.

## Estado do projeto

Implementação estrutural e integração dos módulos adicionadas na branch `fix/preparar-syncfit`. Os testes de execução e validação final foram deliberadamente deixados pendentes para serem feitos no computador local, com a configuração real do PostgreSQL.
