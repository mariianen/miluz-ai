# Changelog — Miluz

Este documento registra as principais alterações,
funcionalidades e melhorias desenvolvidas na
Miluz — Plataforma de Inteligência Conversacional.

## [1.6.0 - Revisao tecnica] - 01/12/2026

### Corrigido

- Escalonamento de prioridade no Human Handoff.
- Compartilhamento indevido de instrucoes entre
  classificacao e Agent Assist.
- Exposicao da senha durante o cadastro inicial.
- Diagnostico de configuracao do Gemini no Health Check.
- Inicializacao incompleta das tabelas em novas instalacoes.

### Adicionado

- agent_assist_prompt.txt.
- test_handoff.py: seis testes.
- test_llm.py: oito testes.
- Inicializacao centralizada do banco de dados.

### Validado

- 63 testes automatizados aprovados.
- Cadastro e autenticacao em ambiente independente.
- Ocultacao da senha durante o cadastro.
- Elevacao de prioridade para URGENTE na interface.
- Inicializacao de 17 tabelas, incluindo sqlite_sequence.
- Registro e avaliacao de uma interacao demonstrativa.
- Calculo ponderado de qualidade: 94% nessa interacao.

### Pendente

- Geracao real com os prompts separados no Gemini.
- Conferencia final do repositorio antes da publicacao aberta.

## [1.6.0] — Consolidação da versão demonstrativa

### Adicionado

- Integração da Base de Conhecimento ao fluxo conversacional.
- Recuperação de conhecimentos previamente validados.
- Similaridade textual baseada no índice de Jaccard.
- Identificação da origem do conhecimento recuperado.
- Registro de utilização dos conhecimentos.
- Orientações de segurança para incidentes críticos.
- Novos cenários de testes da arquitetura híbrida.
- Testes automatizados de autorização e RBAC.
- Testes de cabeçalhos de segurança.
- Documentação técnica da plataforma.
- Registro das dependências do ambiente Python.

### Melhorado

- Reconhecimento de expressões naturais de rastreamento.
- Priorização do processamento local em Python.
- Classificação de solicitações críticas.
- Integração entre os módulos do backend.
- Organização do fluxo conversacional.
- Rastreabilidade das respostas.
- Padronização da identidade visual e textual da Miluz.
- Redução de orientações redundantes.
- Cobertura funcional dos cenários de teste.

### Corrigido

- Retorno incorreto do fluxo de rastreamento quando
  não havia conhecimento complementar disponível.
- Inconsistências de indentação no processamento da API.
- Referências à identidade anterior da assistente.
- Carregamento duplicado de scripts no frontend.
- Cenários de testes incompatíveis com a evolução
  do classificador local.

### Validado

- 49 testes automatizados aprovados.
- 32 verificações manuais de permissões aprovadas.
- Quatro perfis de acesso avaliados.
- Recuperação contextual de conhecimento.
- Fallback em situações de indisponibilidade do Gemini.
- Classificação prioritária de incidentes críticos.
- Proteção das rotas avaliadas.
- Consolidação das funcionalidades na branch main.

## Histórico de funcionalidades

As etapas abaixo representam marcos de desenvolvimento
e não necessariamente versões publicadas individualmente.

### Indicadores Avançados de Qualidade

#### Adicionado

- Dashboard consolidado de qualidade.
- Indicadores de atendimento humano.
- Indicadores de atendimento automatizado.
- Comparação entre modalidades de atendimento.
- Distribuição das avaliações.
- Indicadores de sugestões da inteligência artificial.
- Indicadores de utilização da Base de Conhecimento.

#### Componentes

- indicadores_api.py
- frontend/quality-analytics.html
- frontend/quality-analytics.css
- frontend/quality-analytics.js

### Monitoria Humana

#### Adicionado

- Registro de atendimentos demonstrativos.
- Avaliação estruturada dos atendentes.
- Critérios ponderados de qualidade.
- Identificação de falhas críticas.
- Indicadores individuais.
- Consolidação de resultados de monitoria.
- Interface dedicada à supervisão.

#### Componentes

- monitoria_api.py
- monitoria_db.py
- frontend/human-quality.html
- frontend/human-quality.css
- frontend/human-quality.js

### Autenticação e Gestão de Usuários

#### Adicionado

- Interface de autenticação.
- Cadastro e gerenciamento de usuários.
- Controle de acesso baseado em perfis.
- Sessões autenticadas.
- Encerramento de sessão.
- Alteração de senha.
- Proteção de rotas no backend.
- Restrição da documentação administrativa da API.

#### Perfis implementados

- Administrador.
- Supervisor.
- Atendente.
- Cliente.

### Qualidade da Inteligência Artificial

#### Adicionado

- Histórico das interações.
- Registro estruturado das respostas.
- Critérios de avaliação com pesos.
- Identificação de erros críticos.
- Feedback de qualidade.
- Validação de conhecimentos.
- Interface de acompanhamento das avaliações.

### Assistência ao Atendente

#### Adicionado

- Geração de sugestões de atendimento.
- Revisão humana das sugestões.
- Aprovação de respostas.
- Edição de respostas.
- Descarte de sugestões.
- Registro das decisões.
- Gestão demonstrativa de encaminhamentos.

### Governança e Motor de Decisão

#### Adicionado

- Avaliação de risco conversacional.
- Políticas de autonomia.
- Restrição de ações sensíveis.
- Controle das intenções autorizadas.
- Supervisão humana.
- Encaminhamento de situações críticas.

### Arquitetura Híbrida de IA

#### Adicionado

- Integração com Google Gemini.
- Classificação local de intenções.
- Priorização do processamento em Python.
- Fallback automático.
- Validação das intenções retornadas pelo modelo.
- Indicadores de processamento.
- Rastreabilidade da origem das classificações.

### Fundação da plataforma conversacional

#### Adicionado

- Backend desenvolvido com FastAPI.
- Interface web em HTML, CSS e JavaScript.
- Banco de dados SQLite.
- Catálogo demonstrativo de produtos.
- Consulta contextualizada de pedidos.
- Memória conversacional.
- Respostas estruturadas em JSON.
- Regras de atendimento.
- Endpoint de monitoramento do backend.
- Suíte inicial de testes automatizados.

## Histórico de versionamento Git

| Commit | Descrição |
|---|---|
| da68642 | Versão inicial da plataforma Miluz |
| b5c5416 | Implementação da Monitoria Humana |
| e73d051 | Indicadores Avançados de Qualidade |
| 444149e | Checkpoint anterior à revisão da API |
| f397656 | Integração do conhecimento e segurança conversacional |
| cb3aa1b | Ampliação dos testes da arquitetura híbrida |
| 227b23b | Testes de autenticação, RBAC e cabeçalhos de segurança |

As funcionalidades foram consolidadas na branch
main utilizando integração fast-forward,
preservando o histórico de desenvolvimento.

## Evolução dos testes automatizados

| Etapa | Quantidade de testes |
|---|---:|
| Suíte inicial | 19 |
| Ampliação da arquitetura híbrida | 25 |
| Inclusão dos testes de segurança | 49 |

Resultado registrado após a consolidação:

49 testes automatizados aprovados.

Também foram realizadas 32 verificações
manuais de permissões de acesso.

## Trabalhos futuros

### Engenharia de software

- Integração contínua.
- Medição de cobertura de código.
- Conteinerização com Docker.
- Testes de carga e concorrência.
- Observabilidade da aplicação.
- Instalação reproduzível em ambientes independentes.

### Inteligência artificial

- Otimização da latência das integrações externas.
- Ampliação da recuperação de conhecimento.
- Avaliação sistemática da qualidade das respostas.
- Expansão dos cenários de testes conversacionais.
- Aprimoramento dos mecanismos de governança.

### Segurança

- Isolamento de dados por usuário e organização.
- Validação de expiração e revogação de sessões.
- Auditoria de segurança.
- Aprimoramento da proteção contra prompt injection.
- Validação da prioridade de protocolos críticos existentes.
- Análise de vulnerabilidades nas dependências.

## Status do projeto

Versão atual: 1.6.0

Classificação: projeto demonstrativo e educacional.

A plataforma não possui certificação de segurança
para produção e não realiza operações comerciais reais.

---

Miluz — Plataforma de Inteligência Conversacional

Desenvolvimento incremental, qualidade e evolução contínua.
