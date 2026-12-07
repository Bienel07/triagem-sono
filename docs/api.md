# API

O sistema expõe dois tipos de interface: os **webhooks do n8n**, que a interface Streamlit chama, e a **API FastAPI de escores**, chamada só pelo n8n.

## Convenções dos webhooks do n8n

- Base: `http://localhost:5678/webhook/<caminho>`
- Método: `POST`, corpo em JSON (`Content-Type: application/json`)
- Autenticação: cabeçalho `X-API-Token` com o valor da credencial Header Auth. Sem o token correto, o n8n responde **403**.
- A URL `/webhook-test/<caminho>` só funciona com o botão "Listen for test event" ativo e vale para uma chamada. Use `/webhook/` (workflow publicado).
- Operações de cadastro respondem **HTTP 200** com `"ok": true` ou `"ok": false`, mesmo quando recusam a operação.
- Listas sem resultado voltam vazias (por exemplo `{"pacientes": []}`), não como erro.

Exemplo de chamada, lendo o token do `secrets.toml` sem exibi-lo:

```
python -c "import requests,tomllib; s=tomllib.load(open('.streamlit/secrets.toml','rb')); r=requests.post(s['N8N_URL']+'/dashboard-resumo', json={'usuario_id':1}, headers={'X-API-Token':s['N8N_TOKEN']}); print(r.status_code); print(r.text)"
```

## Resumo

| Caminho | Quem usa | Função |
|---|---|---|
| `login` | todos | Autentica |
| `dashboard-resumo` | todos | Quatro totais |
| `pacientes-listar` | todos | Lista os pacientes visíveis |
| `pacientes-cadastrar` | bolsista, coordenador | Cadastra paciente |
| `pacientes-trocar-responsavel` | coordenador | Troca o bolsista responsável |
| `avaliacao-iniciar` | bolsista | Inicia a avaliação |
| `avaliacao-responder` | bolsista | Registra uma resposta |
| `avaliacao-resultado` | todos | Escores por subescala |
| `relatorio-resumo` | todos | Total, média e lista |
| `relatorio-graficos` | todos | Dados dos gráficos |
| `pareceres-salvar` | coordenador | Grava um parecer |
| `pareceres-listar` | coordenador, super_admin | Lista pareceres |
| `usuarios-listar` | coordenador, super_admin | Lista usuários visíveis |
| `usuarios-cadastrar` | coordenador, super_admin | Cadastra usuário |

O workflow **Resumo diario - coordenadores** é agendado e não tem webhook.

## `login`

Entrada:

```json
{"email": "bolsista@teste.com", "senha": "..."}
```

Resposta **200**:

```json
{"id": 2, "nome": "Bolsista Teste", "perfil": "bolsista", "coordenador_id": 1}
```

Resposta **401** se o e-mail ou a senha estiverem incorretos: `{"erro": "..."}`.

## `dashboard-resumo`

Entrada: `{"usuario_id": 1}`

Resposta **200**:

```json
{"pacientes": 5, "concluidas": 4, "pendentes": 4, "com_alteracao": 4}
```

Para usuário inexistente, todos os valores são 0.

## `pacientes-listar`

Entrada: `{"usuario_id": 1}`

Resposta **200**:

```json
{"pacientes": [
  {"id": 1, "codigo": "SP-E8F1FE17", "nome": "Crianca Teste",
   "data_nascimento": "2019-03-15", "sexo": "Feminino",
   "avaliador_id": 2, "situacao": "concluida"}
]}
```

`situacao` é `concluida` (tem avaliação concluída) ou `pendente`. Visibilidade: bolsista vê os próprios, coordenador vê o grupo, super_admin vê todos.

## `pacientes-cadastrar`

Entrada:

```json
{"usuario_id": 2, "nome": "Crianca Teste D", "data_nascimento": "2021-03-12",
 "sexo": "Masculino", "avaliador_id": 0}
```

- `sexo`: `Feminino` ou `Masculino`.
- `avaliador_id`: usado só pelo coordenador, para escolher um bolsista ativo do próprio grupo. Para o bolsista é ignorado (o paciente vai sempre para ele).

Resposta com sucesso:

```json
{"ok": true, "paciente": {"id": 5, "codigo": "SP-E452FECE", "nome": "Crianca Teste D",
 "data_nascimento": "2021-03-12", "sexo": "Masculino", "avaliador_id": 2}}
```

Recusas (super_admin, sexo inválido, bolsista de outro grupo, coordenador sem informar bolsista):

```json
{"ok": false, "erro": "Não foi possível cadastrar."}
```

## `pacientes-trocar-responsavel`

Entrada:

```json
{"usuario_id": 1, "paciente_id": 11, "avaliador_id": 7}
```

Só o coordenador, em paciente do próprio grupo e para um bolsista ativo do mesmo grupo. Muda apenas o responsável do paciente; as avaliações já feitas continuam com o bolsista original.

Resposta com sucesso: `{"ok": true, "paciente": {"id": 11, "codigo": "SP-5FF59AAD", "avaliador_id": 7}}`

Recusa: `{"ok": false, "erro": "Não foi possível trocar o responsável."}`

## `avaliacao-iniciar`

Entrada: `{"paciente_id": 1, "avaliador_id": 2}`

Resposta **200** (pergunta 1):

```json
{"avaliacao_id": 8, "item": 1,
 "texto": "Quantas horas a criança dorme durante a noite?",
 "opcoes": "1 = 9-11 horas | 2 = 8-9 horas | 3 = 7-8 horas | 4 = 5-7 horas | 5 = Menos de 5 horas"}
```

`opcoes` é um único texto, com as opções separadas por ` | ` e cada uma no formato `nota = descrição`.

Resposta **403** se o avaliador não é o responsável pelo paciente.

## `avaliacao-responder`

Entrada: `{"avaliacao_id": 8, "avaliador_id": 2, "nota": 3}`

Resposta **200** com a próxima pergunta, no mesmo formato de `avaliacao-iniciar`. Após a 26ª resposta, o n8n chama a API de escores, grava os escores, conclui a avaliação e responde:

```json
{"fim": true, "avaliacao_id": 8, "escore_total": 73}
```

Erros: **400** se a nota não for de 1 a 5. **403** se a avaliação não existe, já foi concluída ou é de outro avaliador.

## `avaliacao-resultado`

Entrada: `{"avaliacao_id": 9, "usuario_id": 2}`

Resposta **200**:

```json
{"subescalas": [
  {"subescala": "Distúrbios Respiratórios do Sono", "escore": 10, "corte": 6, "alterado": true}
]}
```

Devolve uma entrada por subescala (6 no total). Se o usuário não pode ver a avaliação, a lista volta vazia: `{"subescalas": []}`.

## `relatorio-resumo`

Entrada:

```json
{"usuario_id": 1, "data_inicial": "2026-01-01", "data_final": "2026-12-31", "avaliador_id": 0}
```

`avaliador_id` `0` significa todos os bolsistas visíveis. Só avaliações **concluídas** entram.

Resposta **200**:

```json
{"total": 4, "escore_medio": 58.5,
 "avaliacoes": [{"id": 10, "codigo": "SP-E8F1FE17", "avaliador": "Bolsista Teste",
                 "escore_total": 81, "data": "2026-11-25"}]}
```

Sem avaliações: `{"total": 0, "escore_medio": 0, "avaliacoes": []}`.

## `relatorio-graficos`

Entrada: a mesma de `relatorio-resumo`.

Resposta **200**:

```json
{"por_bolsista": [{"avaliador": "Bolsista Teste", "total": 4}],
 "por_subescala": [{"subescala": "Distúrbios Respiratórios do Sono", "alteradas": 4, "total": 4}]}
```

`alteradas` é o número de avaliações em que a subescala ficou acima do corte.

## `pareceres-salvar`

Entrada:

```json
{"usuario_id": 1, "data_inicial": "2026-01-01", "data_final": "2026-11-30",
 "avaliador_id": 0, "texto": "Texto do parecer."}
```

Só coordenador. O bolsista informado (se `avaliador_id` não for 0) precisa ser do grupo dele. O texto tem de 1 a 5.000 caracteres e o período não pode estar invertido. O parecer só é acrescentado: não há edição.

Resposta: `{"ok": true}` ou `{"ok": false, "erro": "Não foi possível salvar o parecer."}`

## `pareceres-listar`

Entrada: `{"usuario_id": 1}`

Resposta **200** (até os 20 mais recentes):

```json
{"pareceres": [{"id": 2, "data_inicial": "2026-01-01", "data_final": "2026-11-30",
  "bolsista": "Todos os bolsistas", "texto": "Texto do parecer.",
  "criado_em": "2026-12-03T07:04:21.813Z", "autor": "Coordenadora Teste"}]}
```

Coordenador vê os próprios, super_admin vê todos e o bolsista recebe lista vazia.

## `usuarios-listar`

Entrada: `{"usuario_id": 1}`

Resposta **200** (nunca inclui a senha):

```json
{"usuarios": [{"id": 2, "nome": "Bolsista Teste", "email": "bolsista@teste.com",
               "perfil": "bolsista", "ativo": true}]}
```

Super_admin vê todos, coordenador vê os bolsistas do grupo e bolsista recebe lista vazia.

## `usuarios-cadastrar`

Entrada:

```json
{"usuario_id": 3, "nome": "Coordenador D", "email": "coordd@teste.com", "senha": "..."}
```

O perfil criado depende de quem cadastra: super_admin cria **coordenador**, coordenador cria **bolsista** (no grupo dele). O bolsista não cadastra. A senha precisa ter 8 ou mais caracteres, e o e-mail é único sem diferenciar maiúsculas de minúsculas.

Resposta com sucesso: `{"ok": true, "usuario": {"id": 8, "nome": "Coordenador D", "email": "coordd@teste.com", "perfil": "coordenador"}}`

Recusa: `{"ok": false, "erro": "Não foi possível cadastrar."}`

## API FastAPI de escores

Roda na porta 8000 e só o n8n a chama (`http://host.docker.internal:8000/avaliar-sono`, de dentro do contêiner).

| Método | Caminho | Função |
|---|---|---|
| GET | `/saude` | Verifica se a API está no ar |
| GET | `/escala-sono` | Devolve a definição da escala |
| POST | `/avaliar-sono` | Calcula os escores por subescala |

Entrada de `/avaliar-sono`:

```json
{"respostas": {"1": 3, "2": 4, "...": 0, "26": 2}}
```

Um item para cada pergunta (de `"1"` a `"26"`), com nota de 1 a 5. A resposta traz o escore, o ponto de corte e se a subescala está alterada, para cada uma das 6 subescalas. O formato exato está em `software/codigo/api/app/main.py`.
