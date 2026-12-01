# Miluz — Plataforma de Inteligência Conversacional

## Explore a Miluz

[![Website](https://img.shields.io/badge/Website-Miluz-106EBE)](https://mariianen.github.io/miluz-website/)
[![Interactive Demo](https://img.shields.io/badge/Interactive-Demo-0FFCBE)](https://mariianen.github.io/miluz-website/demo.html)

- [Site oficial da Miluz](https://mariianen.github.io/miluz-website/)
- [Experimente a demonstracao interativa](https://mariianen.github.io/miluz-website/demo.html)

A demonstracao utiliza cenarios ficticios e simulacao local em JavaScript, sem conexao com o backend ou a API do Gemini.



![Version](https://img.shields.io/badge/Version-1.6.0-106EBE)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![AI](https://img.shields.io/badge/AI-Hybrid-106EBE)
![Tests](https://img.shields.io/badge/Automated%20Tests-63%2F63-success)
![RBAC](https://img.shields.io/badge/RBAC-32%2F32-success)
![Status](https://img.shields.io/badge/Status-Demonstration-orange)

## Sobre o projeto

A Miluz é uma plataforma de inteligência conversacional desenvolvida para demonstrar a aplicação de inteligência artificial, automação, engenharia de software, análise de dados e gestão da qualidade em operações de atendimento ao cliente.

O projeto combina processamento local em Python, integração com inteligência artificial generativa, regras de negócio, persistência de dados e supervisão humana.

Mais do que um chatbot, a Miluz propõe um ambiente integrado de atendimento, monitoramento, análise operacional e governança da inteligência artificial.

## Objetivos

- Automatizar demandas de atendimento de baixo risco.
- Reduzir atividades operacionais repetitivas.
- Contextualizar respostas com informações estruturadas.
- Preservar a supervisão humana em decisões sensíveis.
- Monitorar a qualidade dos atendimentos.
- Aproveitar conhecimentos previamente validados.
- Garantir rastreabilidade das decisões automatizadas.
- Demonstrar a aplicação de boas práticas de engenharia de software.

## Principais funcionalidades

### 1. Inteligência Conversacional

- Classificação de intenções.
- Processamento híbrido com Python e Gemini.
- Priorização do processamento local.
- Fallback automático em situações de indisponibilidade.
- Memória conversacional por sessão.
- Consulta contextualizada de pedidos.
- Consulta ao catálogo de produtos.
- Orientações sobre entregas, pagamentos e devoluções.
- Encaminhamento para atendimento humano.
- Identificação de incidentes críticos.

### 2. Assistência ao Atendente — Agent Assist

- Geração de sugestões de atendimento.
- Apoio à tomada de decisão.
- Supervisão humana das respostas.
- Aprovação, edição ou descarte de sugestões.
- Registro das interações.
- Controle da fila de atendimento demonstrativa.

### 3. Motor de Decisão e Governança

- Avaliação de risco conversacional.
- Políticas de autonomia da inteligência artificial.
- Identificação de solicitações sensíveis.
- Restrição de operações não autorizadas.
- Encaminhamento humano quando necessário.
- Priorização da segurança do consumidor.

A inteligência artificial não realiza automaticamente operações financeiras, reembolsos ou alterações reais em pedidos.

### 4. Qualidade da Inteligência Artificial

- Histórico das interações.
- Avaliação estruturada das respostas.
- Critérios de qualidade com pesos definidos.
- Identificação de erros críticos.
- Registro de feedbacks.
- Validação de respostas para aproveitamento na Base de Conhecimento.

### 5. Base de Conhecimento

- Cadastro de conhecimentos validados.
- Recuperação contextual de informações.
- Normalização textual.
- Similaridade baseada no índice de Jaccard.
- Restrições de utilização conforme intenção e risco.
- Redução de orientações redundantes.
- Registro da utilização dos conhecimentos.
- Identificação da origem das informações recuperadas.

A recuperação de conhecimento complementa as respostas do sistema sem substituir as informações estruturadas dos pedidos.

O mecanismo utiliza recuperação textual de conhecimentos validados, não treinamento ou ajuste fino de modelos de linguagem.

### 6. Monitoria Humana

- Registro de interações demonstrativas.
- Avaliação da qualidade dos atendimentos humanos.
- Critérios estruturados de avaliação.
- Identificação de falhas críticas.
- Indicadores individuais e consolidados.
- Acompanhamento do desempenho operacional.

### 7. Indicadores Avançados de Qualidade

- Indicadores de qualidade da inteligência artificial.
- Indicadores da monitoria humana.
- Comparação entre modalidades de atendimento.
- Distribuição das avaliações.
- Acompanhamento de sugestões da IA.
- Indicadores da Base de Conhecimento.
- Visualização consolidada de resultados.

### 8. Autenticação e Controle de Acesso

A plataforma possui controle de acesso baseado em perfis, utilizando o conceito de Role-Based Access Control (RBAC).

| Funcionalidade | Administrador | Supervisor | Atendente | Cliente |
|---|---|---|---|---|
| Chat | Sim | Sim | Sim | Sim |
| Agent Assist | Sim | Sim | Sim | Não |
| Qualidade da IA | Sim | Sim | Não | Não |
| Monitoria Humana | Sim | Sim | Não | Não |
| Indicadores Avançados | Sim | Sim | Não | Não |
| Base de Conhecimento | Sim | Sim | Não | Não |
| Gestão de Usuários | Sim | Não | Não | Não |
| Documentação da API | Sim | Não | Não | Não |

## Arquitetura da solução

```mermaid
flowchart TD
    A[Interface Web] --> B[FastAPI]
    B --> C[Autenticacao e RBAC]
    C --> D[Orquestrador Conversacional]
    D --> E[Classificador Python]
    E -->|Intencao reconhecida| G[Motor de Decisao]
    E -->|Intencao indefinida| F[Gemini]
    F -->|Resposta validada ou fallback| G
    G --> H[Regras de Negocio]
    G --> I[Supervisao Humana]
    H --> J[Consulta de Dados]
    H --> K[Base de Conhecimento]
    J --> L[(SQLite)]
    K --> L
    I --> L
    G --> M[Historico e Rastreabilidade]
    M --> L
    L --> N[Qualidade e Monitoria]
    N --> O[Indicadores Analiticos]
```

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Backend e lógica de negócio |
| FastAPI | Desenvolvimento da API REST |
| Uvicorn | Servidor ASGI |
| Pydantic | Modelagem e validação de dados |
| SQLite | Persistência de dados |
| SQL | Consultas e indicadores |
| HTML5 | Estrutura das interfaces |
| CSS3 | Design e responsividade |
| JavaScript | Interatividade e integração frontend |
| Google Gemini | Integração com IA generativa |
| Unittest | Testes automatizados |
| Mock | Simulação de dependências externas |
| HTTPX | Suporte aos testes HTTP |
| Swagger UI | Documentação interativa |
| ReDoc | Documentação da API |
| Git | Controle de versão |

## Organização do projeto

```text
miluz-ai/
│
├── api.py
├── agente.py
├── orquestrador.py
├── llm.py
├── system_prompt.txt
│
├── motor_decisao.py
├── avaliacao_risco.py
├── politica_autonomia.py
├── controle_atendimento.py
│
├── auth_api.py
├── auth_db.py
│
├── database.py
├── pedidos.py
├── memoria.py
├── resposta.py
├── tools.py
│
├── handoff.py
├── evidencias.py
├── evidence_api.py
│
├── sugestoes_ia.py
├── sugestoes_api.py
├── sugestoes_db.py
│
├── historico_db.py
├── qualidade_api.py
├── qualidade_db.py
│
├── conhecimento_api.py
├── conhecimento_db.py
├── conhecimento_motor.py
│
├── monitoria_api.py
├── monitoria_db.py
├── indicadores_api.py
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── agent.html
│   ├── quality.html
│   ├── knowledge.html
│   ├── human-quality.html
│   ├── quality-analytics.html
│   ├── users.html
│   ├── logo.svg
│   └── Arquivos CSS e JavaScript
│
├── test_agente.py
├── test_orquestrador.py
├── test_seguranca.py
└── README.md
```

A estrutura acima apresenta os principais componentes da aplicação.

## Segurança e governança

O projeto implementa mecanismos demonstrativos de segurança, incluindo:

- Autenticação de usuários.
- Controle de acesso baseado em perfis.
- Proteção de rotas no backend.
- Sessões por cookies.
- Validação de entradas.
- Consultas SQL parametrizadas.
- Restrições de autonomia da IA.
- Validação de intenções autorizadas.
- Supervisão humana.
- Controle de cache em respostas protegidas.
- Cabeçalhos de proteção contra clickjacking.
- Proteção contra MIME sniffing.
- Restrições de acesso à documentação da API.

## Testes e validação

Foram realizados testes automatizados e verificações manuais para validar funcionalidades, comportamento conversacional e controle de acesso.

| Categoria | Total | Aprovados |
|---|---:|---:|
| Agente e funcionalidades básicas | 14 | 14 |
| Arquitetura híbrida | 11 | 11 |
| Segurança e autorização | 24 | 24 |
| Permissões manuais de acesso | 32 | 32 |
| Human Handoff | 6 | 6 |
| Integracao LLM | 8 | 8 |
| Total | 95 | 95 |

### Resultado da suíte automatizada

```text
Ran 63 tests in 0.678s

OK
```

O tempo apresentado corresponde a uma execução local específica e pode variar conforme o ambiente.

Os testes relacionados ao Gemini utilizam simulações para verificar disponibilidade, indisponibilidade, exceções e fallback sem depender de chamadas externas.

Os testes automatizados de autorização utilizam sessões simuladas.

Os resultados representam os cenários avaliados e não constituem uma certificação integral de segurança.

## Execução local

### Pré-requisitos

- Python
- Git
- Ambiente virtual Python
- Dependências do backend
- Banco de dados demonstrativo inicializado
### Instalação inicial no Windows

Utilize Python 3.13 e execute os comandos abaixo
na pasta principal do projeto.

#### 1. Criar o ambiente virtual

```powershell
python -m venv .venv --prompt miluz-ai
```

#### 2. Instalar as dependências

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```

#### 3. Verificar as dependências

```powershell
.\.venv\Scripts\python.exe -m pip check
```

#### 4. Configurar as variáveis de ambiente

```powershell
Copy-Item .env.example .env
```

A integração com o Gemini pode ser configurada
utilizando uma chave própria no arquivo .env.

Nunca compartilhe credenciais reais.

#### 5. Inicializar o banco demonstrativo

```powershell
.\.venv\Scripts\python.exe database.py
```

O comando database.py inicializa as tabelas principais e os modulos complementares da Miluz.

#### 6. Cadastrar o primeiro administrador

```powershell
.\.venv\Scripts\python.exe auth_db.py
```

Informe os dados solicitados:

- Nome.
- E-mail.
- Senha.
- Confirmação da senha.

A senha deve possuir entre 12 e 128 caracteres.

A senha e sua confirmação ficam ocultas no terminal por meio do modulo getpass.

Se já existir um administrador ativo, o sistema
não realizará um novo cadastro inicial.

#### 7. Executar os testes automatizados

```powershell
.\.venv\Scripts\python.exe -m unittest discover -q
```

#### 8. Iniciar a plataforma

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --reload
```

Acesse http://127.0.0.1:8000 e autentique-se
com as credenciais cadastradas.

### Inicialização do servidor

No ambiente virtual configurado:

```bash
python -m uvicorn api:app --reload
```

No Windows, utilizando diretamente o interpretador do ambiente virtual:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --reload
```

### Endereços locais

| Recurso | Endereço |
|---|---|
| Plataforma | http://127.0.0.1:8000 |
| Login | http://127.0.0.1:8000/login.html |
| Health Check | http://127.0.0.1:8000/health |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

O acesso aos recursos protegidos depende da autenticação e do perfil do usuário.

A integração com serviços externos deve utilizar credenciais próprias, armazenadas em variáveis de ambiente e nunca diretamente no código-fonte.

### Executar os testes

```bash
python -m unittest discover -v
```

### Executar os testes de segurança

```bash
python -m unittest test_seguranca -v
```

## Diferenciais técnicos

- Arquitetura híbrida com prioridade para processamento local.
- Separação entre classificação, decisão e execução.
- Integração de inteligência artificial com regras de negócio.
- Recuperação de conhecimentos previamente validados.
- Supervisão humana em decisões sensíveis.
- Rastreabilidade das interações.
- Gestão integrada da qualidade humana e automatizada.
- Controle de acesso validado no backend.
- Desenvolvimento incremental com branches e commits.
- Testes automatizados de regressão e autorização.

## Contexto e aplicação

A Miluz foi idealizada a partir de desafios comuns de operações digitais, atendimento ao cliente, Customer Experience e pós-venda.

Seu desenvolvimento representa a conexão entre conhecimento operacional e competências em tecnologia da informação, desenvolvimento de software, inteligência artificial, banco de dados e análise de indicadores.

## Limitações e trabalhos futuros

A Miluz é um projeto demonstrativo e educacional.

Não está conectada a sistemas reais de marketplaces, pagamentos, transportadoras ou operações comerciais.

Os dados de demonstração devem ser fictícios.

Entre as possibilidades de evolução estão:

- Isolamento de dados por usuário e organização.
- Ampliação dos testes de autenticação e expiração de sessões.
- Auditoria de segurança.
- Testes de carga e concorrência.
- Integração contínua com execução automatizada dos testes.
- Conteinerização com Docker.
- Ampliação da recuperação de conhecimento.
- Otimização da latência das integrações externas.
- Observabilidade e monitoramento em produção.
- Revisão de privacidade e proteção de dados.

## Autoria

**Mariane Ferreira Santos**

Estudante de Gestão da Tecnologia da Informação, com experiência profissional em atendimento ao cliente, operações digitais e Customer Experience.

Projeto desenvolvido como iniciativa de aprendizado e portfólio tecnológico, com apoio de ferramentas de inteligência artificial durante o desenvolvimento.

### Áreas de interesse

- Inteligência Artificial
- Engenharia de Software
- Dados e Business Intelligence
- Banco de Dados
- Automação de Processos
- Customer Experience Technology

---

**Miluz — Inteligência artificial, conhecimento e supervisão humana conectados à experiência do cliente.**


## Revisao tecnica - 01/12/2026

- 63 testes automatizados aprovados.
- 32 verificacoes manuais anteriores de RBAC aprovadas.
- Prompts independentes para classificacao e Agent Assist.
- Escalonamento de prioridade sem duplicar protocolos.
- Cadastro inicial com senha oculta.
- Health Check com diagnostico de configuracao do Gemini.
- Inicializacao centralizada das tabelas.
- Avaliacao de qualidade demonstrativa validada.

A geracao real pelo Gemini permanece pendente.
Foram observados erros HTTP 429, 503 e 404 durante
os testes de disponibilidade e de modelos alternativos.

A plataforma continua operacional com processamento local.

O Health Check nao realiza chamadas externas.
O estado CONFIGURADO_NAO_VERIFICADO nao garante
a disponibilidade do Gemini.

Projeto autoral e demonstrativo, desenvolvido para fins educacionais, inovação tecnológica e portfólio profissional, utilizando exclusivamente dados fictícios. Não destinado à operação em produção.
