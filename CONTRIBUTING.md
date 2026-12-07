# Como contribuir

Fluxo de trabalho da equipe.

## Antes de começar

Siga o [`INSTALL.md`](INSTALL.md) para ter o sistema rodando localmente. Use **somente dados fictícios**. Nunca coloque dados reais de crianças no sistema, nos testes ou em prints.

## Branches e commits

- A branch `main` deve estar sempre funcionando. Trabalhe em uma branch por assunto, por exemplo `feat/parecer-editavel` ou `fix/filtro-relatorio`.
- Mensagens de commit curtas, no formato `tipo: descrição`:

| Tipo | Quando usar |
|---|---|
| `feat` | funcionalidade nova |
| `fix` | correção de erro |
| `docs` | documentação |
| `chore` | tarefas de manutenção (dependências, organização) |
| `test` | testes |

Exemplo: `feat: coordenador troca o responsável de um paciente`.

- Abra um Pull Request para a `main` e peça a revisão de outra pessoa da equipe antes de juntar.

## O que nunca vai para o Git

- O arquivo `.streamlit/secrets.toml` (token) e qualquer `.env`.
- Senhas, tokens, chaves de API e a senha de aplicativo do e-mail.
- Exportações de workflows que contenham dados fixados (`pinData`) ou e-mails pessoais.
- Dados reais de pacientes.

O `.gitignore` já cobre os arquivos de segredos. Antes de cada commit, rode `git status` e confira o que está sendo enviado.

## Alterando o sistema

### Workflows do n8n

1. Edite o workflow no n8n e teste pela URL de produção (`/webhook/...`), depois de publicar. A URL `/webhook-test/` só vale para uma chamada.
2. Exporte os workflows para o repositório:

```
docker exec n8n n8n export:workflow --all --separate --output=/tmp/wf
docker cp n8n:/tmp/wf/. wf-bruto
```

3. Copie para `software/codigo/n8n/` só os 15 workflows do sistema, com o nome legível (por exemplo `pacientes-listar.json`).
4. Troque o e-mail do remetente por `REMETENTE@exemplo.com` e confira que não ficaram e-mails, senhas ou `pinData` nos arquivos.

Convenções dos workflows:

- O caminho do webhook é minúsculo, com hífens e sem espaços (`pacientes-trocar-responsavel`).
- Autenticação Header Auth em todos os webhooks.
- Nós Postgres com **Always Output Data** ligado, quando a consulta pode não achar linhas.
- Parâmetros SQL como lista (`{{ [ a, b, c ] }}`), para textos com vírgula.
- A regra de permissão fica dentro do `WHERE` da consulta.

### Banco de dados

Alterações no esquema precisam atualizar o `schema.sql`:

```
docker exec postgres_n8n pg_dump -U triagem -d triagem_sono --schema-only --no-owner --no-privileges
```

Remova as linhas `\restrict` e `\unrestrict` do arquivo gerado. Teste a restauração em um banco temporário antes de enviar.

### Interface

O código está em `software/codigo/streamlit/app.py`. Cada tela é uma função (`tela_dashboard`, `tela_pacientes` e assim por diante). A regra de quem vê ou faz o quê é decidida no n8n. A interface só decide o que mostrar.

## Testes

Hoje os testes são manuais, e a lista de verificação abaixo vale para qualquer alteração de permissão:

1. Testar com os três perfis, em dois grupos independentes.
2. Conferir que o coordenador e o bolsista do outro grupo **não** veem os dados.
3. Testar o caso de recusa (`ok` falso, lista vazia ou 403) e o de usuário inexistente.
4. Testar o fluxo pela interface, depois de testar o webhook.

Um script automatizado com esses casos é uma pendência.

## Segurança

Veja o [`SECURITY.md`](SECURITY.md).
