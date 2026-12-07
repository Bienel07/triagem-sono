# Triagem do Sono

Sistema de apoio à triagem de distúrbios do sono em crianças, baseado na **Escala de Distúrbios de Sono em Crianças (UNIFESP)**: 26 itens com notas de 1 a 5, agrupados em 6 subescalas, cada uma com ponto de corte.

É o projeto da disciplina Projeto Integrador (UFSC, 2026.2). A proposta original previa LLM e RAG. A equipe optou por um sistema **sem LLM, baseado em regras**: o cálculo dos escores e a comparação com os cortes são determinísticos e auditáveis. O uso do n8n é exigência do professor.

> O sistema é uma ferramenta de apoio à triagem e **não emite diagnóstico**.
> Todos os dados usados no desenvolvimento e nos testes são fictícios.

## Funcionalidades

- **Perfis e grupos:** super_admin, coordenador e bolsista, com isolamento por grupo. Cada coordenador vê só o grupo que cadastrou.
- **Pacientes:** código `SP-XXXXXXXX` gerado automaticamente, bolsista responsável, status pendente ou avaliada. O bolsista cadastra para si, o coordenador cadastra para um bolsista do grupo e pode trocar o responsável depois.
- **Questionário:** 26 perguntas passo a passo, com resultado por subescala (escore, corte e Normal ou Alterado).
- **Dashboard:** crianças cadastradas, avaliações concluídas, pacientes pendentes e avaliações com alteração.
- **Relatórios:** filtro de período e bolsista, totais, gráficos, exportação em CSV e **parecer do coordenador** com histórico.
- **Usuários:** o super_admin cadastra coordenadores e o coordenador cadastra bolsistas.
- **Resumo diário por e-mail** ao coordenador (segunda a sexta, 20h), só com quantidades por bolsista e sem dados de paciente.

A lista dos requisitos, com o workflow e a tela que atendem cada um, está em [`docs/requisitos-rastreabilidade.md`](docs/requisitos-rastreabilidade.md).

## Stack

| Camada | Tecnologia |
|---|---|
| Interface | Python 3.14, Streamlit 1.67.0, pandas 3.1.1, requests 2.34.2 |
| Regras e permissões | n8n (série 2.x), em Docker, com webhooks protegidos por token |
| Banco de dados | PostgreSQL 15, com pgcrypto (senhas com bcrypt) |
| Cálculo dos escores | API FastAPI 0.115.0 em Python 3.11, em Docker |
| Testes | Manuais (banco, webhooks e interface). Script automatizado em planejamento |
| Execução | Local, com Docker Desktop (sem hospedagem pública) |

A interface nunca fala direto com o banco: toda leitura e escrita passa por um workflow do n8n, que valida o token e aplica a permissão do perfil em cada consulta.

```
Streamlit  ->  n8n (webhooks)  ->  PostgreSQL
                    |
                    +->  API FastAPI de escores
```

## Documentação

- [`INSTALL.md`](INSTALL.md): instalação do zero, passo a passo.
- [`docs/visao-geral.md`](docs/visao-geral.md): escopo, perfis, regras de negócio e a escala.
- [`docs/arquitetura.md`](docs/arquitetura.md): componentes, diagramas e modelo de dados.
- [`docs/api.md`](docs/api.md): os 14 webhooks do n8n e a API de escores.
- [`docs/requisitos-rastreabilidade.md`](docs/requisitos-rastreabilidade.md): cada requisito ligado ao workflow e à tela.
- [`docs/decisoes-tecnicas.md`](docs/decisoes-tecnicas.md): decisões não óbvias e o motivo de cada uma.
- [`software/codigo/banco/`](software/codigo/banco): `schema.sql`, `seed_perguntas.sql` e `seed_admin.sql`.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) e [`SECURITY.md`](SECURITY.md): fluxo de trabalho da equipe e política de segurança.

## Pré-requisitos

- Docker Desktop (n8n, PostgreSQL e API de escores rodam em contêineres).
- Python 3.12 ou superior (testado com 3.14).
- Um navegador Chrome (o Brave apresentou erro de login no n8n).
- Para o resumo diário: uma conta de e-mail com SMTP (por exemplo, Gmail com senha de aplicativo).

## Como rodar

Resumo (o passo a passo completo está no [`INSTALL.md`](INSTALL.md)):

1. Subir a pilha do n8n e do PostgreSQL e criar o banco `triagem_sono`.
2. Restaurar `schema.sql`, `seed_perguntas.sql` e `seed_admin.sql`.
3. Subir a API de escores: `docker compose up -d --build`.
4. No n8n, criar as credenciais, importar os 15 workflows e publicá-los.
5. Na pasta da interface: instalar as dependências, preencher o `secrets.toml` com o token e rodar `streamlit run app.py`.

## Estrutura do repositório

```
.
├── README.md, INSTALL.md, CONTRIBUTING.md, SECURITY.md
├── .gitignore, .editorconfig
├── docs/                      documentação
└── software/
    ├── codigo/
    │   ├── streamlit/         interface (app.py, requirements.txt)
    │   ├── api/               API FastAPI de escores
    │   ├── n8n/               15 workflows em JSON
    │   └── banco/             schema.sql e seeds
    └── prints_telas/          capturas das telas
```

## Segurança e LGPD

- Token no cabeçalho `X-API-Token` em todos os webhooks, guardado fora do Git.
- Senhas com bcrypt. Nenhum workflow devolve o hash.
- Permissões verificadas no banco a cada chamada, a partir do usuário.
- Consultas parametrizadas.
- O CSV exportado traz o código do paciente, não o nome.

A política completa está em [`SECURITY.md`](SECURITY.md).

## Pendências conhecidas

- Compartilhamento de dados entre coordenadores, com autorização.
- Edição e desativação de usuários, e tela de Configurações.
- Bloqueio de login após tentativas erradas.
- Tratamento de avaliações iniciadas e não concluídas.
- Testes automatizados.
- Textos de interpretação clínica, em espera até haver fontes e aprovação.

## Equipe

Preencha aqui os nomes da equipe, a disciplina e o professor orientador.
