# Requisitos e rastreabilidade

Cada requisito vem do que o professor descreveu (áudio e telas de um sistema de referência) e de decisões da equipe. A tabela mostra o workflow do n8n e a tela do Streamlit que o atendem, e o estado atual.

Estados: **Atendido**, **Parcial** (existe, mas falta parte) e **Fora desta versão**.

## Requisitos funcionais

| Código | Requisito | Workflow (n8n) | Tela | Estado |
|---|---|---|---|---|
| RF01 | Login com três perfis: super_admin, coordenador e bolsista | `login` | Login | Atendido |
| RF02 | O coordenador vê só o grupo que cadastrou (pacientes e bolsistas) | todos os de leitura, com filtro por perfil no SQL | todas | Atendido |
| RF03 | Cadastrar pacientes, cada um com código SP-XXXXXXXX e um bolsista responsável | `pacientes-cadastrar` | Pacientes | Atendido |
| RF04 | O coordenador pode trocar o bolsista responsável por um paciente | `pacientes-trocar-responsavel` | Pacientes | Atendido |
| RF05 | Status do paciente: pendente ou avaliada | `pacientes-listar` | Pacientes, Dashboard | Atendido |
| RF06 | O bolsista aplica o questionário (26 itens) e vê só as próprias avaliações | `avaliacao-iniciar`, `avaliacao-responder` | Questionário | Atendido |
| RF07 | Resultado por subescala, com ponto de corte | `avaliacao-resultado` | Questionário | Atendido |
| RF08 | Relatório com filtro de período | `relatorio-resumo` | Relatórios | Atendido |
| RF09 | Relatório com filtro por perfil e por domínio (subescala) | `relatorio-resumo` | Relatórios | Parcial: há filtro por bolsista, não por perfil nem por domínio |
| RF10 | Totais e gráficos: avaliações por bolsista, por paciente e por período, e casos por distúrbio | `relatorio-resumo`, `relatorio-graficos` | Relatórios | Parcial: há gráfico por bolsista e por subescala |
| RF11 | Exportação do relatório em CSV | gerado na interface a partir de `relatorio-resumo` | Relatórios | Atendido |
| RF12 | O coordenador escreve um parecer sobre o relatório | `pareceres-salvar`, `pareceres-listar` | Relatórios | Atendido |
| RF13 | O coordenador recebe por e-mail um resumo diário, só com a quantidade de avaliações por bolsista | `Resumo diario - coordenadores` (agendado) | não tem tela | Atendido, com destinatário fixo na fase de testes |
| RF14 | Gestão de usuários: super_admin cadastra coordenadores, coordenador cadastra bolsistas | `usuarios-listar`, `usuarios-cadastrar` | Usuários | Parcial: lista e cadastro. Faltam editar e desativar |
| RF15 | Compartilhamento de dados entre coordenadores, só com autorização | não implementado | não tem | Fora desta versão |
| RF16 | Painel com totais | `dashboard-resumo` | Dashboard | Atendido |
| RF17 | Tela de Configurações | não implementado | não tem | Fora desta versão |

## Requisitos não funcionais

| Código | Requisito | Como é atendido |
|---|---|---|
| RNF01 | Sem LLM, com cálculo determinístico | API FastAPI com regras fixas de pontuação e corte |
| RNF02 | Uso do n8n | Toda regra e acesso ao banco passam por workflows do n8n |
| RNF03 | Autenticação dos serviços | Token no cabeçalho `X-API-Token` em todos os webhooks |
| RNF04 | Senhas protegidas | bcrypt (pgcrypto), hash nunca devolvido |
| RNF05 | Isolamento entre grupos | Filtro por perfil dentro de cada consulta SQL |
| RNF06 | Proteção contra injeção de SQL | Consultas parametrizadas |
| RNF07 | LGPD | Dados fictícios nos testes, código do paciente no CSV, aviso no parecer para não usar o nome |
| RNF08 | Instalação reproduzível | `INSTALL.md`, scripts do banco e workflows em JSON |
| RNF09 | Testes | Manuais. O script automatizado ainda não existe |

## Observações

- O RF09 e o RF10 ficaram parciais porque os filtros de perfil e domínio e os gráficos por paciente e por período não foram implementados. Se o professor exigir, é uma extensão dos workflows `relatorio-resumo` e `relatorio-graficos`.
- O corte das subescalas usa a regra "escore maior que o corte" para marcar Alterado. Falta confirmar com o professor se o correto é "maior ou igual".
