# Arquitetura

## Visão geral

O sistema tem quatro componentes. A interface nunca acessa o banco: toda leitura e escrita passa por um workflow do n8n, onde ficam as regras de negócio e as permissões.

```mermaid
flowchart LR
    U[Usuário no navegador] --> S[Streamlit<br/>interface]
    S -->|POST + X-API-Token| N[n8n<br/>14 webhooks e 1 agendado]
    N -->|SQL parametrizado| P[(PostgreSQL 15<br/>triagem_sono)]
    N -->|POST /avaliar-sono| A[API FastAPI<br/>escores]
    N -->|SMTP| E[E-mail ao coordenador]
```

| Componente | Função | Execução |
|---|---|---|
| Streamlit | Telas, sessão do usuário. Guarda o token no servidor | Python, porta 8501 |
| n8n | Autenticação por token, permissões por perfil, acesso ao banco, e-mail | Docker, porta 5678 |
| PostgreSQL 15 | Dados, em banco próprio no mesmo servidor do n8n | Docker |
| API FastAPI | Calcula escores e pontos de corte | Docker, porta 8000 |

## Fluxo do questionário

```mermaid
sequenceDiagram
    participant B as Bolsista
    participant S as Streamlit
    participant N as n8n
    participant D as PostgreSQL
    participant A as API de escores
    B->>S: Iniciar avaliação
    S->>N: avaliacao-iniciar
    N->>D: cria avaliação (em andamento)
    N-->>S: pergunta 1
    loop Perguntas 1 a 26
        B->>S: nota de 1 a 5
        S->>N: avaliacao-responder
        N->>D: grava a resposta
    end
    N->>A: /avaliar-sono (26 notas)
    A-->>N: escores por subescala
    N->>D: grava escores e conclui a avaliação
    N-->>S: escore total
    S->>N: avaliacao-resultado
    N-->>S: escores por subescala
```

## Banco de dados

```mermaid
erDiagram
    usuarios ||--o{ usuarios : "coordenador_id"
    usuarios ||--o{ pacientes : "coordenador_id / avaliador_id"
    pacientes ||--o{ avaliacoes : "paciente_id"
    usuarios ||--o{ avaliacoes : "avaliador_id / coordenador_id"
    avaliacoes ||--o{ respostas : "avaliacao_id"
    avaliacoes ||--o{ escores : "avaliacao_id"
    usuarios ||--o{ pareceres : "coordenador_id / avaliador_id"
    usuarios {
        int id PK
        text nome
        text email UK
        text senha_hash
        text perfil
        int coordenador_id FK
        bool ativo
        timestamp criado_em
    }
    pacientes {
        int id PK
        text codigo UK
        text nome
        date data_nascimento
        text sexo
        int coordenador_id FK
        int avaliador_id FK
        timestamp criado_em
    }
    avaliacoes {
        int id PK
        int paciente_id FK
        int avaliador_id FK
        int coordenador_id FK
        text status
        int pergunta_atual
        int escore_total
        timestamp iniciada_em
        timestamp concluida_em
    }
    respostas {
        int avaliacao_id PK
        int item PK
        int nota
    }
    escores {
        int avaliacao_id PK
        text subescala PK
        int escore
        int corte
        bool alterado
    }
    pareceres {
        int id PK
        int coordenador_id FK
        date data_inicial
        date data_final
        int avaliador_id FK
        text texto
        timestamp criado_em
    }
    perguntas {
        int item PK
        text texto
        text opcoes
    }
```

O esquema completo está em `software/codigo/banco/schema.sql`.

## Perfis e visibilidade

Toda consulta de leitura recebe o `usuario_id` e aplica a mesma regra dentro do SQL:

| Perfil | Enxerga |
|---|---|
| super_admin | Tudo |
| coordenador | Registros cujo `coordenador_id` é o dele |
| bolsista | Registros cujo `avaliador_id` é o dele |

Regras de escrita:

- O perfil criado em `usuarios-cadastrar` depende do perfil de quem cadastra (super_admin cria coordenador, coordenador cria bolsista). A interface não escolhe o perfil.
- Em `pacientes-cadastrar`, o bolsista cadastra sempre para si. O coordenador informa um bolsista do próprio grupo. O super_admin não cadastra pacientes.
- Em `pacientes-trocar-responsavel`, só o coordenador troca, em paciente do próprio grupo e para um bolsista ativo do mesmo grupo. As avaliações já feitas continuam com o bolsista original.
- O pacote de permissões foi testado nos três perfis, em dois grupos independentes.

## Avaliação concluída e paciente pendente

São conceitos diferentes:

- **Avaliação** (`avaliacoes.status`): `em_andamento` desde que o bolsista clica em Iniciar, e `concluida` quando a 26ª pergunta é respondida.
- **Paciente**: **Avaliada** se tem pelo menos uma avaliação concluída, **Pendente** caso contrário.

Relatórios, gráficos, Dashboard e resumo diário contam **apenas avaliações concluídas**. Uma avaliação iniciada e abandonada fica em andamento e não é retomada (pendência conhecida).

## Escala e pontos de corte

| Subescala | Corte |
|---|---|
| Distúrbios de Início e Manutenção do Sono | 21 |
| Distúrbios Respiratórios do Sono | 6 |
| Distúrbios do Despertar | 11 |
| Distúrbios da Transição Sono-Vigília | 23 |
| Hiperidrose do Sono | 7 |
| Sonolência Excessiva Diurna | 19 |

Uma subescala é marcada como alterada quando o escore **supera** o corte (escore igual ao corte aparece como Normal). Essa regra está em confirmação com o professor.

## Decisões técnicas

- **Sem LLM.** O cálculo é determinístico e auditável.
- **n8n como camada de regras.** Cada operação é um workflow com um webhook, o que concentra as permissões em um lugar.
- **SQL parametrizado** (`$1`, `$2`...) em todos os workflows. Para textos livres, os parâmetros são passados como lista (`{{ [a, b, c] }}`), porque um nome com vírgula quebrava a lista separada por vírgulas.
- **Nós Postgres com Always Output Data**, para devolver listas vazias em vez de resposta sem corpo.
- **Teste em produção.** A URL `/webhook-test/` só vale para uma chamada e exige clicar em "Listen"; os testes usaram a URL de produção `/webhook/`.
- **Senhas com bcrypt** (pgcrypto, `gen_salt('bf', 12)`).
- **Código do paciente** (`SP-XXXXXXXX`, gerado no banco) no lugar do nome em relatórios e CSV.

## Resumo diário

Workflow agendado (**Resumo diario - coordenadores**), segunda a sexta, 20h, no fuso America/Sao_Paulo. Conta as avaliações concluídas no dia por bolsista de cada coordenador e envia um e-mail de texto por coordenador, só com o nome do bolsista e a quantidade, sem dados de paciente. Em dia útil sem avaliações o e-mail também sai, com os totais zerados, o que ajuda a perceber falhas. Feriados em dia útil geram e-mail zerado.

## Limitações

- Tráfego em HTTP, apenas local. Em produção seria necessário HTTPS.
- Um único token compartilhado entre a interface e o n8n.
- Sem bloqueio de login por tentativas erradas.
- Avaliações abandonadas permanecem em andamento.
- Sem compartilhamento entre coordenadores.
- Sem suíte de testes automatizados.
