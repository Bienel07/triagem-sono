# Visão geral

## Objetivo

Apoiar a triagem de distúrbios do sono em crianças a partir da Escala de Distúrbios de Sono em Crianças (UNIFESP). O bolsista aplica o questionário, o sistema calcula os escores por subescala e compara cada um com o ponto de corte. O coordenador acompanha o grupo por relatórios e escreve pareceres.

O sistema é uma ferramenta de apoio à triagem. **Não emite diagnóstico.**

## Escopo

**Dentro do escopo:** login por perfil, cadastro de pacientes e usuários, aplicação do questionário, resultado por subescala, relatórios com filtros e gráficos, exportação em CSV, parecer do coordenador e resumo diário por e-mail.

**Fora do escopo desta versão:** compartilhamento de dados entre coordenadores, edição e desativação de usuários, tela de Configurações, bloqueio de login por tentativas erradas, textos de interpretação clínica e sugestões de conduta.

## Perfis

| Perfil | Cadastra | Vê |
|---|---|---|
| super_admin | Coordenadores | Todos os dados |
| coordenador | Bolsistas do grupo e pacientes (para um bolsista do grupo). Troca o responsável de um paciente. Escreve pareceres | Pacientes, avaliações e bolsistas do próprio grupo |
| bolsista | Pacientes, sempre para si. Aplica o questionário | Somente os próprios pacientes e avaliações |

## A escala

26 itens, cada um com nota de 1 a 5, agrupados em 6 subescalas:

| Subescala | Corte |
|---|---|
| Distúrbios de Início e Manutenção do Sono | 21 |
| Distúrbios Respiratórios do Sono | 6 |
| Distúrbios do Despertar | 11 |
| Distúrbios da Transição Sono-Vigília | 23 |
| Hiperidrose do Sono | 7 |
| Sonolência Excessiva Diurna | 19 |

Uma subescala é marcada como **Alterada** quando o escore supera o corte. Escore igual ao corte aparece como Normal. Essa regra aguarda confirmação do professor.

## Regras de negócio

- Cada paciente tem um código `SP-XXXXXXXX` gerado automaticamente e um bolsista responsável.
- O bolsista só enxerga os próprios pacientes e avaliações. O coordenador enxerga o grupo dele.
- A avaliação nasce **em andamento** e vira **concluída** quando a 26ª pergunta é respondida.
- O paciente aparece como **Avaliada** se tem pelo menos uma avaliação concluída, e como **Pendente** caso contrário.
- Relatórios, gráficos, Dashboard e resumo diário contam apenas avaliações concluídas.
- Ao trocar o responsável de um paciente, as avaliações já feitas continuam com o bolsista que as aplicou.
- O e-mail de cadastro é único, sem diferenciar maiúsculas de minúsculas, e a senha tem 8 ou mais caracteres.
- O parecer do coordenador é texto livre, de 1 a 5.000 caracteres, e só é acrescentado (não há edição).

## Resumo diário

Todo dia útil às 20h (fuso America/Sao_Paulo), o coordenador que tem bolsistas recebe um e-mail com a quantidade de avaliações concluídas no dia por bolsista. O e-mail não traz nenhum dado de paciente. O relatório individual fica dentro do sistema.

## Mais detalhes

- Requisitos ligados a workflows e telas: [`requisitos-rastreabilidade.md`](requisitos-rastreabilidade.md)
- Componentes, diagramas e modelo de dados: [`arquitetura.md`](arquitetura.md)
- Webhooks e API: [`api.md`](api.md)
- Por que cada decisão foi tomada: [`decisoes-tecnicas.md`](decisoes-tecnicas.md)
