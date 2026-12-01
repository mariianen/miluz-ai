# Miluz — Documentação de Testes

## 1. Objetivo

Este documento apresenta a estratégia de testes,
os cenários avaliados e os resultados obtidos
durante o desenvolvimento da Miluz.

A estratégia busca identificar regressões,
validar regras de negócio, verificar o
comportamento da arquitetura híbrida de IA
e testar os controles de acesso da aplicação.

Versão avaliada: 1.6.0

## 2. Estratégia de testes

O projeto utiliza diferentes abordagens:

- Testes unitários.
- Testes de regressão.
- Testes de integração com a API.
- Simulação de dependências externas.
- Testes de autorização.
- Testes manuais de funcionalidades.
- Validação de contratos JSON.
- Testes de comportamento conversacional.

## 3. Ferramentas utilizadas

| Ferramenta | Finalidade |
|---|---|
| unittest | Execução dos testes automatizados |
| unittest.mock | Simulação de dependências |
| Mock | Simulação de respostas externas |
| FastAPI TestClient | Testes HTTP da aplicação |
| HTTPX | Suporte aos testes da API |
| Swagger UI | Consulta e validação de endpoints |
| Git | Versionamento e rastreabilidade |

## 4. Organização dos testes

| Arquivo | Categoria | Quantidade |
|---|---|---:|
| test_agente.py | Agente e funcionalidades básicas | 14 |
| test_orquestrador.py | Arquitetura híbrida | 11 |
| test_seguranca.py | Segurança e autorização | 24 |
| test_handoff.py | Human Handoff | 6 |
| test_llm.py | Integracao LLM | 8 |
| Total | Testes automatizados | 63 |

## 5. Testes do agente conversacional

Arquivo: test_agente.py

| Cenário | Resultado |
|---|---|
| Consulta ao catálogo | Aprovado |
| Contrato JSON | Aprovado |
| Solicitação de devolução | Aprovado |
| Intenção indefinida | Aprovado |
| Memória conversacional | Aprovado |
| Política de atendimento | Aprovado |
| Consulta de presente | Aprovado |
| Prioridade humana | Aprovado |
| Produto inexistente | Aprovado |
| Rastreamento | Aprovado |
| Solicitação de reembolso | Aprovado |
| Regra de CEP | Aprovado |
| Restrição de idade | Aprovado |
| Encaminhamento humano | Aprovado |

Resultado: 14/14 testes aprovados.

## 6. Testes da arquitetura híbrida

Arquivo: test_orquestrador.py

| Cenário | Resultado |
|---|---|
| Gemini disponível | Aprovado |
| Gemini indisponível | Aprovado |
| Intenção inválida retornada pelo Gemini | Aprovado |
| Prioridade do processamento local | Aprovado |
| Exceção na integração externa | Aprovado |
| Rastreamento por encomenda | Aprovado |
| Rastreamento por pedido | Aprovado |
| Rastreamento por compra | Aprovado |
| Consulta de previsão de entrega | Aprovado |
| Classificação de incidente crítico | Aprovado |
| Prioridade de incidente sobre reembolso | Aprovado |

Resultado: 11/11 testes aprovados.

Os testes utilizam dependências simuladas
para validar o comportamento da aplicação
sem depender da disponibilidade do Gemini.

Esses resultados não representam uma
avaliação da qualidade geral do modelo externo.

## 7. Testes de segurança

Arquivo: test_seguranca.py

### Recursos públicos

| Cenário | Resultado |
|---|---|
| Health Check público | Aprovado |
| Página de login pública | Aprovado |

### Usuários não autenticados

| Cenário | Resultado |
|---|---|
| Redirecionamento para login | Aprovado |
| Bloqueio do chat | Aprovado |
| Bloqueio das métricas | Aprovado |
| Bloqueio do OpenAPI | Aprovado |

### Perfil Cliente

| Cenário | Resultado |
|---|---|
| Bloqueio de sugestões | Aprovado |
| Bloqueio do histórico interno | Aprovado |
| Bloqueio dos indicadores | Aprovado |
| Bloqueio da monitoria | Aprovado |
| Bloqueio da alteração de atendimento | Aprovado |

### Perfil Atendente

| Cenário | Resultado |
|---|---|
| Bloqueio dos critérios de qualidade | Aprovado |
| Bloqueio da monitoria | Aprovado |
| Bloqueio dos indicadores avançados | Aprovado |

### Perfil Supervisor

| Cenário | Resultado |
|---|---|
| Bloqueio do OpenAPI | Aprovado |
| Bloqueio do Swagger | Aprovado |
| Bloqueio do ReDoc | Aprovado |
| Acesso aos critérios de qualidade | Aprovado |

### Perfil Administrador

| Cenário | Resultado |
|---|---|
| Acesso ao OpenAPI | Aprovado |
| Acesso ao Swagger | Aprovado |

### Validação adicional

| Cenário | Resultado |
|---|---|
| Bloqueio de perfil inválido | Aprovado |
| Cache-Control: no-store | Aprovado |
| X-Frame-Options: DENY | Aprovado |
| X-Content-Type-Options: nosniff | Aprovado |

Resultado: 24/24 testes aprovados.

Os testes de autorização utilizam sessões
simuladas e não substituem a validação
completa do mecanismo de autenticação.

## 8. Validação manual de RBAC

Foram cadastrados quatro perfis fictícios
para validar o controle de acesso diretamente
pelas interfaces da aplicação.

| Funcionalidade | Admin | Supervisor | Atendente | Cliente |
|---|---|---|---|---|
| Chat | Permitido | Permitido | Permitido | Permitido |
| Agent Assist | Permitido | Permitido | Permitido | Bloqueado |
| Qualidade da IA | Permitido | Permitido | Bloqueado | Bloqueado |
| Monitoria Humana | Permitido | Permitido | Bloqueado | Bloqueado |
| Indicadores | Permitido | Permitido | Bloqueado | Bloqueado |
| Conhecimento | Permitido | Permitido | Bloqueado | Bloqueado |
| Gestão de usuários | Permitido | Bloqueado | Bloqueado | Bloqueado |
| Documentação da API | Permitido | Bloqueado | Bloqueado | Bloqueado |

Todos os resultados corresponderam
às permissões esperadas.

| Perfil | Resultado |
|---|---:|
| Administrador | 8/8 |
| Supervisor | 8/8 |
| Atendente | 8/8 |
| Cliente | 8/8 |
| Total | 32/32 |

## 9. Validação funcional complementar

### Cenário 01 — Rastreamento contextualizado

Entrada:

Onde está meu pedido?

Comportamento observado:

- Reconhecimento da intenção de rastreamento.
- Consulta ao pedido demonstrativo.
- Identificação da situação de atraso.
- Resposta contextualizada.
- Ausência de perguntas desnecessárias.

Resultado: aprovado no cenário observado.

### Cenário 02 — Incidente crítico

Entrada:

Meu brinquedo pegou fogo.

Comportamento observado:

- Identificação da situação crítica.
- Apresentação de orientações de segurança.
- Encaminhamento para atendimento humano.
- Identificação de protocolo existente.
- Prevenção de abertura duplicada.

Resultado: aprovado no cenário observado.

A atualização de prioridade foi validada por testes automatizados e pela interface.

### Cenário 03 — Recuperação de conhecimento

Entrada:

Como acompanhar a previsão de entrega do meu pedido?

Resultado registrado:

```json
{
  "intencao": "RASTREIO_ENTREGA",
  "acao_api": "consultar_pedido",
  "status_acao": "concluido",
  "requer_transbordo": false,
  "conhecimento_utilizado": true,
  "id_conhecimento": 1,
  "origem_conhecimento": "BASE_CONHECIMENTO_VALIDADA",
  "relevancia_conhecimento": 1,
  "motor_processamento": "PYTHON_LOCAL",
  "gemini_consultado": false,
  "fallback_utilizado": false,
  "tempo_processamento_ms": 43.61,
  "historico_registrado": true
}
```

Trecho selecionado da resposta original da API.

Comportamento observado:

- Consulta ao pedido concluída.
- Conhecimento validado recuperado.
- Redução de orientações redundantes.
- Origem do conhecimento identificada.
- Registro da interação no histórico.

Resultado: aprovado no cenário observado.

A relevância igual a 1 representa
similaridade textual segundo o mecanismo
utilizado, não acurácia geral da IA.

### Cenário 04 — Indisponibilidade da IA externa

Comportamento observado:

- Consulta ao Gemini.
- Ativação do fallback local.
- Resposta dentro do escopo da plataforma.
- Registro da interação.

Resultado: aprovado no cenário observado.

Uma execução manual apresentou latência
de aproximadamente 11 segundos.

A otimização da latência permanece como
oportunidade de melhoria.

## 10. Resultados consolidados

| Categoria | Total | Aprovados |
|---|---:|---:|
| Funcionalidades básicas | 14 | 14 |
| Arquitetura híbrida | 11 | 11 |
| Segurança e autorização | 24 | 24 |
| Validação manual de RBAC | 32 | 32 |
| Human Handoff | 6 | 6 |
| Integracao LLM | 8 | 8 |
| Total | 95 | 95 |

As validações funcionais complementares
descritas na seção anterior não foram
adicionadas a esse total.

## 11. Resultado final da suíte automatizada

Após a consolidação das funcionalidades
na branch fix/auditoria-final, foi executada
novamente a suíte completa de testes.

```text
----------------------------------------------------------------------
Ran 63 tests in 0.678s

OK
```

O tempo corresponde a uma execução local
específica e não representa um benchmark
de desempenho da aplicação.

## 12. Evolução dos testes

| Etapa | Quantidade |
|---|---:|
| Suíte inicial | 19 |
| Ampliação da arquitetura híbrida | 25 |
| Inclusão dos testes de segurança | 49 |
| Testes Human Handoff | 55 |
| Testes da integracao LLM | 63 |

Durante o desenvolvimento, dois testes
da arquitetura híbrida apresentaram falhas.

A investigação identificou que uma expressão
anteriormente encaminhada ao Gemini passou
a ser reconhecida pelo classificador local.

Os testes foram revisados para utilizar
mensagens adequadas a cada cenário.

Também foram adicionados novos casos
de rastreamento e prioridade de incidentes.

A revisão preservou os resultados esperados
das regras de negócio e das políticas
de processamento híbrido.

## 13. Execução dos testes

### Executar toda a suíte

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

### Executar com saída resumida

```powershell
.\.venv\Scripts\python.exe -m unittest discover -q
```

### Testar o agente

```powershell
.\.venv\Scripts\python.exe -m unittest test_agente -v
```

### Testar a arquitetura híbrida

```powershell
.\.venv\Scripts\python.exe -m unittest test_orquestrador -v
```

### Testar segurança

```powershell
.\.venv\Scripts\python.exe -m unittest test_seguranca -v
```

Os testes devem ser executados em ambiente
demonstrativo, utilizando dados fictícios.

## 14. Rastreabilidade no Git

| Commit | Descrição |
|---|---|
| cb3aa1b | Ampliação dos testes da arquitetura híbrida |
| 227b23b | Testes de autenticação, RBAC e cabeçalhos de segurança |

As funcionalidades foram consolidadas
na branch main por integração fast-forward.

A suíte automatizada foi executada
novamente após a integração.

## 15. Limitações dos testes

A quantidade de testes aprovados não
representa percentual de cobertura
do código-fonte.

A suíte atual não comprova:

- Ausência de vulnerabilidades.
- Segurança integral da autenticação.
- Isolamento real entre clientes.
- Precisão geral da inteligência artificial.
- Disponibilidade contínua do Gemini.
- Capacidade de processamento em larga escala.
- Conformidade integral com requisitos legais.
- Ausência de regressões em cenários não avaliados.

## 16. Trabalhos futuros

- Medição de cobertura de código.
- Testes completos de autenticação.
- Testes de expiração e revogação de sessões.
- Testes de isolamento de dados.
- Testes automatizados da Base de Conhecimento.
- Testes de regressão dos módulos de monitoria.
- Testes de concorrência.
- Testes de carga e desempenho.
- Testes de segurança em uploads.
- Testes de interface automatizados.
- Integração contínua.
- Auditoria de segurança independente.

## 17. Conclusão

A Miluz apresentou resultados satisfatórios
nos cenários funcionais, conversacionais
e de autorização avaliados.

A estratégia de testes contribuiu para
identificar regressões, documentar decisões
técnicas e validar a integração das
funcionalidades desenvolvidas.

A plataforma permanece classificada
como demonstrativa e educacional.

---

Miluz — Plataforma de Inteligência Conversacional

Qualidade, validação e evolução contínua.


## 18. Validacoes da revisao tecnica

Data: 01/12/2026.

| Validacao | Resultado |
|---|---|
| Suite automatizada | 63/63 |
| RBAC manual anterior | 32/32 |
| Human Handoff | 6/6 |
| Integracao LLM simulada | 8/8 |
| Senha oculta | Aprovado |
| Login independente | Aprovado |
| Health Check configurado | Aprovado |
| Inicializacao temporaria do banco | 17 tabelas |
| Prioridade URGENTE na interface | Aprovado |
| Avaliacao humana demonstrativa | 94% |
| Geracao real pelo Gemini | Pendente |

Os testes Human Handoff e LLM fazem parte dos 63
testes automatizados e nao devem ser somados novamente.

O indice de 94% corresponde a uma unica interacao
avaliada, nao a precisao geral da inteligencia artificial.

Os testes reais do Gemini apresentaram indisponibilidade
e restricoes de cota. A resiliencia foi observada, mas
a interpretacao real dos prompts permanece pendente.

Os resultados nao constituem auditoria integral
de seguranca ou certificacao para producao.
