# Decisões técnicas

Decisões que não são óbvias e o raciocínio por trás de cada uma.

## 1. Sistema sem LLM, baseado em regras

**Decisão:** o cálculo dos escores e a comparação com os pontos de corte são feitos por regras fixas, sem LLM nem RAG.
**Motivo:** a escala tem pontuação e cortes definidos, então o resultado deve ser determinístico e auditável. Um modelo de linguagem poderia gerar texto clínico sem fonte. Os textos de interpretação ficam em espera até haver artigos de referência e aprovação do professor (`recomendacoes.py` existe na API, mas o sistema não o usa).

## 2. O n8n como camada de regras

**Decisão:** a interface só chama webhooks do n8n. Ela nunca acessa o banco.
**Motivo:** o n8n é exigência do professor, e concentrar as permissões nos workflows deixa um único lugar para auditar quem pode ver ou criar o quê. O token fica no servidor do Streamlit, não no navegador.

## 3. Permissão dentro do SQL

**Decisão:** toda consulta recebe o `usuario_id` e aplica a regra de visibilidade no próprio `WHERE`, com o perfil lido do banco.
**Motivo:** o perfil enviado pela interface não é confiável. Com a regra no SQL, um usuário sem permissão recebe lista vazia ou `ok` falso, mesmo que chame o webhook diretamente. O perfil criado em `usuarios-cadastrar` também depende do perfil de quem cadastra, e não de um campo da requisição, para ninguém conseguir se promover.

## 4. Parâmetros SQL passados como lista

**Decisão:** os nós Postgres recebem os parâmetros como uma expressão de lista (`{{ [ a, b, c ] }}`), e não como texto separado por vírgulas.
**Motivo:** na primeira versão, um nome como "Silva, João" virava dois valores, e a consulta falhava com erro 500. O teste revelou o problema antes de ligar o formulário.

## 5. Always Output Data nos nós de consulta

**Decisão:** os nós Postgres que podem não achar linhas têm o Always Output Data ligado, e a resposta filtra a linha vazia gerada.
**Motivo:** sem isso, o fluxo termina sem resposta e o cliente recebe HTTP 200 vazio em vez de uma lista vazia ou de `ok` falso.

## 6. Testes pela URL de produção

**Decisão:** os workflows foram testados em `/webhook/` (publicados), e não em `/webhook-test/`.
**Motivo:** a URL de teste só vale para uma chamada e exige clicar em Listen antes. Na prática, ela devolvia a resposta de forma instável. A de produção é a que a interface usa.

## 7. Senhas com bcrypt dentro do banco

**Decisão:** `crypt(senha, gen_salt('bf', 12))` do pgcrypto, e o hash nunca é devolvido por nenhum workflow.
**Motivo:** a verificação acontece no próprio PostgreSQL, então a senha não precisa de biblioteca extra no n8n.

## 8. Código do paciente no lugar do nome

**Decisão:** relatórios e CSV mostram o código `SP-XXXXXXXX`. O parecer orienta a usar o código.
**Motivo:** reduz a exposição de dados de crianças (LGPD). Se o sistema deve guardar o nome completo ou só o código é uma pergunta aberta para o professor.

## 9. Regras de cadastro

**Decisão:** o super_admin cadastra coordenadores. O coordenador cadastra bolsistas, e pacientes para bolsistas do grupo dele, e troca o responsável. O bolsista cadastra pacientes só para si.
**Motivo:** um bolsista sempre precisa ter um coordenador, então o super_admin não cadastra bolsistas. Se um bolsista tentar apontar outro bolsista no cadastro, o alvo é ignorado.

## 10. A troca de responsável não mexe no histórico

**Decisão:** ao trocar o responsável, só o paciente muda de bolsista. As avaliações já feitas continuam com quem as aplicou.
**Motivo:** a avaliação registra quem aplicou o questionário. As avaliações em andamento não podem ser retomadas, então transferi-las não traria benefício.

## 11. Avaliação concluída e paciente pendente

**Decisão:** a avaliação nasce `em_andamento` e vira `concluida` na 26ª resposta. O paciente é Avaliada se tem alguma avaliação concluída. Todos os relatórios, gráficos e totais contam só as concluídas.
**Motivo:** uma avaliação abandonada não tem resultado e não deve aparecer nos números. Ela fica no banco como `em_andamento`, o que está registrado como pendência.

## 12. Resumo diário em dias úteis

**Decisão:** o e-mail sai de segunda a sexta às 20h, e também sai com totais zerados.
**Motivo:** um e-mail zerado em dia útil informa que ninguém avaliou e serve de sinal se o sistema falhar. Enviar só quando houver avaliação deixaria o coordenador sem saber se o sistema parou. Feriados em dia útil geram e-mail zerado, o que é aceitável por ora.

## 13. Token único compartilhado

**Decisão:** um token no cabeçalho `X-API-Token`, guardado em `secrets.toml` (Streamlit) e numa credencial do n8n.
**Motivo:** é simples e suficiente para o ambiente de desenvolvimento local. Em produção seria preciso HTTPS e um esquema mais forte. O token já foi trocado uma vez, e a troca exige atualizar os dois lugares.

## 14. O que entra no repositório

**Decisão:** dos 23 workflows exportados do n8n, entram os 15 do sistema. As credenciais não são exportadas e o e-mail pessoal foi trocado por `REMETENTE@exemplo.com`. A pasta `extras_rag_llm` (código da proposta original com LLM) não foi copiada.
**Motivo:** o repositório deve mostrar só o que o sistema usa e não pode conter segredos.

## 15. PostgreSQL 15

**Decisão:** a pilha usa PostgreSQL 15.
**Motivo:** é a versão que acompanhava a pilha. O n8n avisa que recomenda 17 ou mais nova (16 com compatibilidade). O aviso não impediu o funcionamento, e o `INSTALL.md` recomenda a versão 17 em instalações novas.
