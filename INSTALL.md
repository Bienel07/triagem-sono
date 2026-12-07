# Instalação

Guia para montar o sistema do zero. Testado no **Windows 11** com Docker Desktop, PowerShell e Chrome.

## Pré-requisitos

- Docker Desktop
- Python 3.12 ou superior (testado com 3.14)
- Git (opcional) e um editor, como o VS Code
- Navegador Chrome (o Brave apresentou erro de login no n8n)

Os comandos abaixo usam PowerShell e partem da raiz do repositório.

## 1. n8n e PostgreSQL

O sistema usa uma pilha Docker com o n8n e um PostgreSQL (`n8n-evo-docker-starter-main`), que **não faz parte deste repositório**. Suba a pilha na pasta dela:

```
docker compose up -d
```

Confira os contêineres e seus nomes:

```
docker ps --format "{{.Names}}"
```

Os nomes usados neste guia são `n8n` e `postgres_n8n` (com sublinhado). Se os seus forem outros, troque nos comandos.

O n8n abre em http://localhost:5678.

Observações:

- A pilha usa **PostgreSQL 15**. O n8n avisa que recomenda a versão 17 ou mais nova, mas funciona normalmente. Numa instalação nova, prefira a 17.
- Para o n8n mostrar o horário certo no agendamento, defina `GENERIC_TIMEZONE=America/Sao_Paulo` no `.env` da pilha e reinicie o n8n.

## 2. Banco de dados `triagem_sono`

O n8n e o sistema ficam no mesmo servidor PostgreSQL, em bancos separados. Crie o usuário e o banco com o administrador do servidor. Descubra o nome do administrador:

```
docker exec postgres_n8n printenv POSTGRES_USER
```

Neste guia ele é `n8n`. Defina uma senha para o usuário `triagem` (troque `SENHA_DO_BANCO`) e crie o banco:

```
docker exec postgres_n8n psql -U n8n -d postgres -c "CREATE USER triagem WITH PASSWORD 'SENHA_DO_BANCO';"
docker exec postgres_n8n psql -U n8n -d postgres -c "CREATE DATABASE triagem_sono OWNER triagem;"
```

Restaure o esquema e as 26 perguntas:

```
Get-Content software\codigo\banco\schema.sql -Raw | docker exec -i postgres_n8n psql -U triagem -d triagem_sono
Get-Content software\codigo\banco\seed_perguntas.sql -Raw | docker exec -i postgres_n8n psql -U triagem -d triagem_sono
```

Crie o **primeiro super_admin** (sem ele ninguém consegue entrar, pois só o super_admin cadastra coordenadores). Escolha seu e-mail e uma senha de pelo menos 8 caracteres:

```
Get-Content software\codigo\banco\seed_admin.sql -Raw | docker exec -i postgres_n8n psql -U triagem -d triagem_sono -v admin_email=SEU_EMAIL -v admin_senha=SUA_SENHA
```

Confira:

```
docker exec postgres_n8n psql -U triagem -d triagem_sono -c "SELECT (SELECT count(*) FROM perguntas) AS perguntas, (SELECT count(*) FROM usuarios) AS usuarios;"
```

Esperado: 26 perguntas e 1 usuário.

Para abrir o `psql` e consultar o banco:

```
docker exec -it postgres_n8n psql -U triagem -d triagem_sono
```

## 3. API de escores

```
cd software\codigo\api
docker compose up -d --build
cd ..\..\..
```

Teste:

```
curl http://localhost:8000/saude
```

O n8n chama a API em `http://host.docker.internal:8000/avaliar-sono`. Em Linux, `host.docker.internal` pode exigir configuração extra no Docker.

## 4. Workflows no n8n

### 4.1 Credenciais

No n8n, em **Credentials**, crie três credenciais:

| Tipo | Valores |
|---|---|
| **Header Auth** | Name: `X-API-Token`. Value: um token aleatório (veja abaixo) |
| **Postgres** | Host: `postgres_n8n`. Porta: `5432`. Banco: `triagem_sono`. Usuário: `triagem`. Senha: a definida no passo 2 |
| **SMTP** (só para o resumo diário) | Host: `smtp.gmail.com`. Porta: `465`. SSL ligado. Usuário: o e-mail remetente. Senha: senha de aplicativo do Gmail |

Para gerar um token aleatório:

```
powershell -Command "[guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')"
```

Guarde o token: ele será usado também no passo 5. **Nunca o coloque no Git.**

### 4.2 Importar os workflows

Importe os 15 arquivos de `software/codigo/n8n/`. Pela interface: **Workflows > Import from file**, um por vez. Pela linha de comando:

```
docker cp software\codigo\n8n n8n:/tmp/wf
docker exec n8n n8n import:workflow --separate --input=/tmp/wf
```

### 4.3 Ligar as credenciais

Os arquivos exportados **não levam as credenciais**. Em cada workflow, abra:

- o nó **Webhook** e escolha a credencial Header Auth criada;
- cada nó **Postgres** e escolha a credencial Postgres criada;
- no **Resumo diario - coordenadores**, o nó **Send Email**, escolhendo a credencial SMTP e trocando `REMETENTE@exemplo.com` pelo e-mail remetente.

Depois, **Save** e **Publish** em cada workflow. O n8n só passa a responder em `/webhook/...` depois da publicação.

### 4.4 Workflow do resumo diário

O envio automático (segunda a sexta, 20h) começa com o destinatário fixo. Para enviar a cada coordenador, no nó **Send Email** troque o campo **To Email** pela expressão `{{ $json.para }}`. Faça isso só quando os coordenadores tiverem e-mails reais cadastrados.

## 5. Interface (Streamlit)

```
cd software\codigo\streamlit
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```

Abra `.streamlit/secrets.toml` e preencha o token (o mesmo do passo 4.1):

```toml
N8N_URL = "http://localhost:5678/webhook"
N8N_TOKEN = "COLE_AQUI_O_TOKEN"
```

Se o PowerShell bloquear a ativação do ambiente virtual, rode `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

Inicie:

```
streamlit run app.py
```

A interface abre em http://localhost:8501. Entre com o super_admin criado no passo 2.

## 6. Primeiro uso

1. Entre como **super_admin** e, em **Usuários**, cadastre um **coordenador**.
2. Entre como coordenador e cadastre um **bolsista**.
3. Entre como bolsista, cadastre um paciente em **Pacientes** e aplique o questionário em **Questionário**.
4. Entre como coordenador para ver o Dashboard, os Relatórios e escrever um parecer.

## Problemas comuns

| Sintoma | Causa provável |
|---|---|
| Erro 404 ao chamar um webhook | O workflow não está publicado, ou o Path está diferente. O caminho de produção é `/webhook/...`; `/webhook-test/...` só vale com o botão "Listen for test event" |
| Erro 403 | O token do `secrets.toml` é diferente do valor da credencial Header Auth |
| Tela vazia depois do login | Erro de digitação no menu em `app.py`, ou workflow não publicado |
| "No such container" | O nome do contêiner é diferente. Confira com `docker ps --format "{{.Names}}"` |
| Erro de login no n8n | Usar o Chrome |
| Resposta vazia (HTTP 200) de um workflow | O nó Postgres precisa de **Always Output Data** ligado (em Settings do nó) |
| Parâmetros SQL quebrados com nomes que têm vírgula | Passar os parâmetros como lista: `{{ [ a, b, c ] }}` |
| Resumo diário disparando no horário errado | Fuso do n8n (`GENERIC_TIMEZONE`) |
