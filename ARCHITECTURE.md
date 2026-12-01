# Miluz — Arquitetura de Software

## 1. Visão geral

A Miluz é uma plataforma demonstrativa de inteligência
conversacional, desenvolvida com arquitetura modular,
processamento híbrido de inteligência artificial,
persistência de dados e supervisão humana.

A solução integra atendimento ao cliente, automação,
governança, gestão da qualidade e análise de indicadores.

Versão: 1.6.0

## 2. Arquitetura em camadas

```mermaid
flowchart TD
    A[Frontend Web] --> B[API REST - FastAPI]
    B --> C[Autenticacao e RBAC]
    C --> D[Orquestrador Conversacional]
    D --> E[Processamento Local Python]
    D --> F[Gemini]
    E --> G[Motor de Decisao]
    F --> G
    G --> H[Regras de Negocio]
    G --> I[Supervisao Humana]
    H --> J[Base de Conhecimento]
    H --> K[Consulta de Pedidos]
    J --> L[(SQLite)]
    K --> L
    I --> L
    G --> M[Historico de Interacoes]
    M --> L
    L --> N[Gestao da Qualidade]
    N --> O[Indicadores Avancados]
```

## 3. Camadas da aplicação

### 3.1. Apresentação

Responsável pelas interfaces e pela experiência
dos usuários.

Tecnologias:

- HTML5
- CSS3
- JavaScript

Interfaces:

- Chat conversacional
- Autenticação
- Assistência ao atendente
- Qualidade da IA
- Base de Conhecimento
- Monitoria Humana
- Indicadores Avançados
- Gestão de Usuários

### 3.2. API e comunicação

Responsável pela comunicação entre o frontend
e os módulos internos.

Tecnologias:

- FastAPI
- Uvicorn
- Pydantic
- HTTP e JSON

Arquivo principal:

- api.py

### 3.3. Inteligência Conversacional

Responsável pela classificação de intenções,
interpretação das solicitações e gerenciamento
do contexto conversacional.

Componentes:

| Arquivo | Responsabilidade |
|---|---|
| agente.py | Classificação local de intenções |
| orquestrador.py | Coordenação do processamento híbrido |
| llm.py | Integração com Gemini |
| system_prompt.txt | Instruções do modelo de linguagem |
| memoria.py | Contexto conversacional |
| resposta.py | Padronização das respostas |
| tools.py | Ferramentas e regras de atendimento |

## 4. Arquitetura híbrida de inteligência artificial

A Miluz prioriza o processamento local em Python.

O Gemini pode ser consultado quando a intenção
não é reconhecida localmente e a integração
externa está habilitada.

```mermaid
flowchart TD
    A[Mensagem do usuario] --> B[Classificador Python]
    B --> C{Intencao reconhecida?}
    C -->|Sim| D[Motor de Decisao]
    C -->|Nao| E{Gemini habilitado?}
    E -->|Sim| F[Consultar Gemini]
    E -->|Nao| G[Resposta local de fallback]
    F --> H{Intencao valida?}
    H -->|Sim| D
    H -->|Nao| G
    D --> I[Aplicar regras de negocio]
    I --> J[Resposta estruturada]
    G --> J
```

### Benefícios da abordagem

- Menor dependência de serviços externos.
- Redução de chamadas desnecessárias ao LLM.
- Previsibilidade das regras de negócio.
- Continuidade em situações de indisponibilidade.
- Controle das decisões automatizadas.
- Rastreabilidade do processamento.

## 5. Motor de decisão

O motor de decisão define o nível de autonomia
aplicável a cada solicitação.

Componentes:

- motor_decisao.py
- avaliacao_risco.py
- politica_autonomia.py
- controle_atendimento.py

A plataforma diferencia solicitações que podem
ser tratadas automaticamente daquelas que
necessitam de esclarecimento, aprovação ou
encaminhamento humano.

```mermaid
flowchart TD
    A[Intencao identificada] --> B[Avaliacao de risco]
    B --> C{Decisao operacional}
    C --> D[Atendimento automatico]
    C --> E[Solicitar esclarecimento]
    C --> F[Supervisao e aprovacao]
    C --> G[Encaminhamento humano]
```

Operações financeiras e alterações reais em
pedidos não são executadas autonomamente.

## 6. Base de Conhecimento

A Base de Conhecimento permite recuperar
orientações previamente validadas.

Componentes:

- conhecimento_api.py
- conhecimento_db.py
- conhecimento_motor.py

Etapas de recuperação:

1. Normalização textual.
2. Identificação da intenção.
3. Seleção de conhecimentos validados.
4. Comparação por similaridade de Jaccard.
5. Verificação de relevância.
6. Aplicação das restrições de risco e autonomia.
7. Redução de orientações redundantes.
8. Registro da utilização do conhecimento.

### Similaridade de Jaccard

O índice compara dois conjuntos de elementos.

J(A,B) = |A ∩ B| / |A ∪ B|

O resultado varia entre zero e um.

Um resultado igual a um representa conjuntos
idênticos segundo a representação textual
utilizada pelo mecanismo.

Isso não representa uma medida de precisão
semântica ou de acurácia geral da IA.

Na versão atual, a recuperação complementar
está integrada ao fluxo automático de
rastreamento de pedidos.

O mecanismo não realiza treinamento ou
ajuste fino de modelos de linguagem.

## 7. Supervisão humana

A plataforma mantém controle humano sobre
solicitações que exigem análise adicional.

Componentes:

- handoff.py
- sugestoes_ia.py
- sugestoes_api.py
- sugestoes_db.py

Fluxo de supervisão:

```mermaid
flowchart LR
    A[Solicitacao sensivel] --> B[Analise de risco]
    B --> C[Sugestao da IA]
    C --> D[Revisao humana]
    D --> E[Aprovacao]
    D --> F[Edicao]
    D --> G[Descarte]
    E --> H[Registro]
    F --> H
    G --> H
```

O ambiente demonstra a gestão de sugestões
e encaminhamentos, sem integração com uma
operação comercial real.

## 8. Persistência de dados

A aplicação utiliza SQLite como banco de dados
relacional.

Os principais domínios de dados incluem:

- Usuários e sessões.
- Clientes demonstrativos.
- Pedidos e produtos.
- Histórico de conversas.
- Atendimento humano.
- Evidências.
- Sugestões da IA.
- Avaliações de qualidade.
- Base de Conhecimento.
- Monitoria Humana.

O arquivo database.py centraliza recursos
de conexão utilizados pelos módulos de dados.

A memória conversacional e determinados
indicadores operacionais utilizam também
estruturas mantidas em memória durante
a execução do backend.

## 9. Gestão da qualidade

### Qualidade da IA

Componentes:

- historico_db.py
- qualidade_api.py
- qualidade_db.py

Responsabilidades:

- Registro das interações.
- Avaliação estruturada das respostas.
- Aplicação de critérios ponderados.
- Identificação de falhas críticas.
- Registro de feedback.
- Seleção de conhecimentos elegíveis.

### Monitoria Humana

Componentes:

- monitoria_api.py
- monitoria_db.py

Responsabilidades:

- Registro de atendimentos demonstrativos.
- Avaliação de atendentes.
- Consolidação de resultados.
- Identificação de oportunidades de melhoria.

### Indicadores Avançados

Componente:

- indicadores_api.py

Responsabilidades:

- Consolidação dos indicadores de qualidade.
- Comparação entre atendimento humano e IA.
- Acompanhamento de sugestões.
- Indicadores da Base de Conhecimento.

## 10. Segurança e controle de acesso

A Miluz implementa controle de acesso baseado
em perfis (RBAC).

Perfis:

- Administrador
- Supervisor
- Atendente
- Cliente

As permissões são verificadas no backend,
não apenas na interface.

Componentes:

- auth_api.py
- auth_db.py
- Middleware de segurança em api.py

A arquitetura inclui validação de entradas,
sessões autenticadas, proteção de rotas
e cabeçalhos de segurança.

## 11. Comunicação da API

Principais endpoints:

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | /health | Estado do backend |
| POST | /chat | Processamento conversacional |
| POST | /reset | Reiniciar conversa |
| GET | /order | Consultar pedido demonstrativo |
| GET | /metrics | Indicadores operacionais |
| POST | /demo/scenario | Alterar cenário demonstrativo |
| GET | /history | Histórico de interações |
| GET | /handoff | Consultar atendimentos humanos |
| GET | /quality/criteria | Critérios de qualidade |
| GET | /human-quality/metrics | Indicadores de monitoria |
| GET | /quality-analytics/overview | Indicadores consolidados |
| GET | /docs | Swagger UI |
| GET | /redoc | Documentação ReDoc |

Os endpoints protegidos dependem das
permissões do perfil autenticado.

A documentação completa das rotas está
disponível no Swagger para administradores.

## 12. Decisões arquiteturais

| Decisão | Justificativa |
|---|---|
| Backend modular | Facilitar manutenção e evolução |
| FastAPI | Organização das rotas e validação |
| SQLite | Simplificar a demonstração local |
| Python como primeira camada | Priorizar previsibilidade |
| Gemini complementar | Ampliar classificação de intenções |
| Supervisão humana | Controlar decisões sensíveis |
| RBAC | Restringir recursos por perfil |
| Base validada | Complementar respostas com conhecimento |
| Testes automatizados | Detectar regressões |

## 13. Validação técnica

Resultados registrados na consolidação local:

- 63 testes automatizados aprovados.
- 32 verificações manuais de permissões aprovadas.
- Quatro perfis de acesso validados.
- Integração das branches em modo fast-forward.

Os testes incluem simulação de dependências
externas e sessões autenticadas.

Os resultados não representam certificação
integral de segurança ou cobertura completa
do código-fonte.

## 14. Limitações arquiteturais

A arquitetura atual foi desenvolvida para
um ambiente local e demonstrativo.

Pontos de evolução:

- Isolamento de dados entre usuários.
- Persistência distribuída das sessões.
- Escalabilidade horizontal.
- Controle de concorrência.
- Testes de carga.
- Observabilidade.
- Integração contínua.
- Conteinerização.
- Auditoria de segurança.
- Revisão de privacidade.
- Integrações comerciais autorizadas.

O sistema não deve ser considerado pronto
para produção sem essas avaliações adicionais.

---

Miluz — Plataforma de Inteligência Conversacional
