# Sistema de Apoio à Decisão Clínica — Distúrbios do Sono em Crianças

Sistema baseado em regras (**sem LLM**) que aplica a Escala de Distúrbios
de Sono em Crianças (UNIFESP — Disciplina de Neurologia, Neuro-Sono),
calcula os escores por subescala e sugere possíveis condutas.

## Arquitetura

```
n8n (Webhook + árvore de decisão)  <-- conduz a conversa, 1 pergunta por vez
        |
        | quando as 26 respostas forem coletadas
        v
POST /avaliar-sono  -->  FastAPI (motor de cálculo, só regras)
        |
        v
 escores + relatório (interpretação e sugestões fixas por subescala)
        |
        v
 n8n formata e envia a resposta final no chat
```

A "inteligência" do chatbot — decidir qual pergunta vem a seguir, validar
a resposta, tratar erros de digitação — é **toda construída no n8n**. A
API Python não tem estado nenhum: recebe as 26 respostas de uma vez e
devolve o cálculo. Isso mantém a lógica clínica (a fórmula da escala)
centralizada e testável, e deixa o fluxo de conversa 100% editável
visualmente no n8n.

## Rodando a API

### Com Docker

```bash
docker compose up --build
```

- API: `http://localhost:8000` (documentação em `/docs`)
- n8n: `http://localhost:5678`

### Sem Docker

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoints

```
GET  /escala-sono   → devolve as 26 perguntas (texto + opções), em ordem
POST /avaliar-sono  → recebe as 26 respostas, devolve escores + relatório
GET  /saude          → healthcheck
```

Exemplo de corpo para `/avaliar-sono`:

```json
{
  "respostas": {
    "1": 3, "2": 2, "3": 4, "4": 3, "5": 2, "6": 1, "7": 1, "8": 1,
    "9": 2, "10": 4, "11": 3, "12": 2, "13": 1, "14": 1, "15": 2,
    "16": 2, "17": 1, "18": 2, "19": 1, "20": 1, "21": 2, "22": 4,
    "23": 4, "24": 1, "25": 3, "26": 1
  }
}
```

Resposta: escore de cada subescala, se está alterada (acima do ponto de
corte oficial do instrumento), e para as alteradas — uma interpretação,
sugestões de investigação e o critério de quando encaminhar para
avaliação especializada.

> **Sobre o conteúdo clínico**: o texto de interpretação/sugestões em
> `app/recomendacoes.py` é um rascunho de partida. Revisem e ajustem com
> o orientador do projeto antes de considerar o conteúdo pronto — isso
> é o que dá credibilidade científica ao relatório final.

## Construindo a árvore de decisão no n8n

### Por que Webhook em vez de Chat Trigger

O nó **Chat Trigger** do n8n foi feito para workflows de IA: o próprio
n8n exige conectar um nó de Agente ou Chain logo em seguida. Como vocês
não vão usar LLM nenhum na condução da conversa, o caminho mais simples
e sem gambiarra é usar o nó **Webhook** como entrada — ele te dá controle
total do fluxo, sem essa exigência.

### Desenho do fluxo

Como a conversa acontece em várias mensagens (uma pergunta por vez), o
workflow precisa **lembrar em qual pergunta cada conversa está**. A forma
mais simples no n8n é usar o nó **Data Table** (armazenamento simples
embutido no n8n) guardando, por `sessionId` (ou telefone/usuário), algo
como:

```json
{ "sessao_id": "abc123", "pergunta_atual": 5, "respostas": {"1": 3, "2": 2, "3": 4, "4": 1} }
```

Fluxo, passo a passo:

1. **Webhook** — recebe a mensagem do usuário (texto) e um identificador
   de sessão.
2. **Data Table (leitura)** — busca o estado dessa sessão. Se não existir,
   é a primeira mensagem: cria estado novo com `pergunta_atual = 1`.
3. **IF** — mensagem recebida é resposta a uma pergunta anterior?
   - Se sim: valida se é um número de 1 a 5. Se inválido, responde pedindo
     para repetir, sem avançar a pergunta.
   - Se válido: salva a resposta e incrementa `pergunta_atual`.
4. **IF** — `pergunta_atual > 26`?
   - Se **não**: busca o texto da próxima pergunta (pode vir do endpoint
     `GET /escala-sono` da API, chamado uma vez e guardado, ou copiado
     direto para dentro do workflow) e responde com ela.
   - Se **sim**: todas as respostas foram coletadas → segue para o passo 5.
5. **HTTP Request** — `POST http://api:8000/avaliar-sono` com o objeto
   `respostas` montado a partir do estado salvo.
6. **Set / Function** — formata o JSON de retorno em uma mensagem de chat
   legível (resumo + cada área alterada com sugestões).
7. **Respond to Webhook** — envia a mensagem final e limpa o estado dessa
   sessão na Data Table (para permitir uma nova avaliação depois).

> Dica: comecem só com os passos 1-4 funcionando (a árvore de perguntas),
> testando com `console.log`/nó Set mostrando o estado a cada mensagem.
> Só depois conectem o passo 5 (chamada à API).

### Rede entre os containers

Como a API e o n8n sobem juntos no mesmo `docker-compose.yml`, o n8n
chama a API pelo **nome do serviço**, não por `localhost`:

```
http://api:8000/escala-sono
http://api:8000/avaliar-sono
```

## Extras (não usados no momento)

A pasta `extras_rag_llm/` guarda o código de uma versão anterior do
projeto, que usava RAG + Claude para gerar relatórios em linguagem livre
a partir de artigos científicos indexados. Não está conectada à API
atual — fica preservada caso vocês decidam combinar as duas abordagens
mais adiante (ex: usar o motor de regras para o essencial e o LLM só
para elaborar o texto final de forma mais natural).
