# Política de segurança

## Escopo

Este é um projeto acadêmico, que roda localmente. Não há versão publicada na internet. A política abaixo vale para o repositório e para quem instalar o sistema.

## Como reportar um problema

Se você encontrar uma falha de segurança, **não abra uma issue pública**. Avise a equipe diretamente (preencha aqui o contato da equipe) com a descrição do problema e os passos para reproduzi-lo.

## Dados e LGPD

- Todos os dados de desenvolvimento e teste são **fictícios**. Não use dados reais de crianças em nenhum ambiente de teste.
- Relatórios e CSV mostram o código do paciente (`SP-XXXXXXXX`), e não o nome.
- O parecer do coordenador é texto livre: a tela orienta a usar o código do paciente. Quem escreve é responsável por não colocar nomes de crianças.
- Se o sistema for usado com dados reais, será necessário definir a base legal, o tempo de guarda e quem pode acessar os dados, além de usar HTTPS.

## Segredos

Nunca versione:

- `.streamlit/secrets.toml` e qualquer `.env`;
- o token do cabeçalho `X-API-Token`;
- senhas do banco, do usuário administrador do PostgreSQL e do e-mail (senha de aplicativo);
- workflows exportados com dados fixados ou e-mails pessoais.

O `.gitignore` cobre os arquivos de segredos, mas confira o `git status` antes de cada commit.

### Se um segredo vazar

1. **Token dos webhooks:** gere outro valor, atualize a credencial **Header Auth** do n8n e o `secrets.toml` do Streamlit. Os dois precisam ter o mesmo valor.
2. **Senha de aplicativo do e-mail:** revogue-a na conta Google e crie outra na credencial SMTP.
3. **Senha do banco:** altere com `ALTER USER` no PostgreSQL e atualize a credencial do n8n.
4. Se o segredo entrou em um commit, trocar o valor é obrigatório. Apagar o arquivo depois não remove o histórico do Git.

## O que o sistema faz hoje

- Todos os webhooks exigem o token. Sem ele, o n8n responde 403.
- Senhas com bcrypt. Nenhum workflow devolve o hash.
- Cada consulta verifica a permissão do usuário no banco, e não a partir de dados enviados pela interface.
- Consultas parametrizadas.
- Quem cadastra não escolhe o perfil que vai criar: ele depende do perfil de quem cadastra.

## Limitações conhecidas

- Tráfego em HTTP local. Para qualquer uso fora do computador de desenvolvimento, é necessário HTTPS.
- Token único e compartilhado entre a interface e o n8n.
- Não há bloqueio de login após tentativas erradas.
- Não há registro de auditoria de quem acessou cada dado.
- O n8n usa PostgreSQL 15, que ele avisa não ser a versão recomendada (17 ou mais nova).
- O resumo diário usa uma conta de e-mail pessoal na fase de testes.
