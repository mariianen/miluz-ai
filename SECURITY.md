# Miluz — Segurança e Governança

## 1. Visão geral

A Miluz foi desenvolvida considerando princípios
de segurança da informação, controle de acesso,
governança de inteligência artificial e
supervisão humana.

Este documento apresenta os mecanismos de
proteção implementados na versão demonstrativa
1.6.0 e suas limitações conhecidas.

## 2. Princípios de segurança

O desenvolvimento considera os seguintes princípios:

- Privilégio mínimo.
- Separação de responsabilidades.
- Validação de entradas.
- Controle de acesso no backend.
- Rastreabilidade das operações.
- Minimização da exposição de dados.
- Supervisão humana em decisões sensíveis.
- Restrições de autonomia da inteligência artificial.
- Tratamento controlado de falhas.

## 3. Autenticação

A plataforma possui mecanismos de autenticação
e gerenciamento de usuários.

Componentes responsáveis:

- auth_api.py
- auth_db.py
- frontend/login.html
- frontend/login.js
- frontend/session.js

Recursos implementados:

- Autenticação por credenciais.
- Armazenamento de senhas por hash.
- Gerenciamento de sessões.
- Cookies de autenticação.
- Encerramento de sessão.
- Alteração de senha.
- Controle de usuários ativos.
- Proteção de recursos autenticados.

As credenciais não devem ser compartilhadas
ou armazenadas diretamente no código-fonte.

## 4. Autorização baseada em perfis

A Miluz utiliza Role-Based Access Control
(RBAC) para restringir o acesso aos recursos.

### Administrador

- Gestão de usuários.
- Acesso aos módulos operacionais.
- Acesso aos módulos de qualidade.
- Acesso aos indicadores.
- Acesso à documentação da API.

### Supervisor

- Assistência ao atendente.
- Qualidade da inteligência artificial.
- Monitoria Humana.
- Base de Conhecimento.
- Indicadores Avançados.

### Atendente

- Atendimento conversacional.
- Assistência ao atendente.
- Gestão operacional autorizada.
- Revisão de sugestões de atendimento.

### Cliente

- Interface conversacional.
- Consulta ao pedido demonstrativo.
- Envio de informações e evidências.
- Acompanhamento do atendimento demonstrativo.

Os acessos são verificados no backend,
independentemente da visibilidade dos
elementos na interface.

## 5. Proteção das rotas

O middleware de segurança verifica as sessões
e as permissões dos usuários.

Respostas HTTP utilizadas:

| Código | Significado |
|---|---|
| 200 | Solicitação processada com sucesso |
| 303 | Redirecionamento para autenticação |
| 400 | Solicitação inválida |
| 401 | Autenticação necessária |
| 403 | Acesso não autorizado |

Recursos administrativos são restritos
aos perfis autorizados.

A documentação Swagger, ReDoc e OpenAPI
é restrita ao administrador.

## 6. Cabeçalhos de segurança

### Cache-Control: no-store

Restringe o armazenamento em cache das
respostas protegidas.

### X-Frame-Options: DENY

Impede a incorporação das páginas protegidas
em frames, reduzindo riscos de clickjacking.

### X-Content-Type-Options: nosniff

Restringe a interpretação incorreta dos
tipos de conteúdo pelo navegador.

Esses cabeçalhos foram verificados por
testes automatizados.

## 7. Governança da inteligência artificial

A Miluz utiliza uma arquitetura híbrida
de processamento conversacional.

O classificador local possui prioridade
sobre a integração com o modelo externo.

O modelo de linguagem não é considerado
autoridade para executar operações comerciais.

A execução de ações depende das regras
de negócio e das validações do backend.

### Controles implementados

- Validação de intenções autorizadas.
- Restrição de operações sensíveis.
- Avaliação de risco conversacional.
- Controle de autonomia.
- Supervisão humana.
- Fallback em situações de indisponibilidade.
- Recuperação restrita de conhecimento validado.
- Registro das interações.

## 8. Política de autonomia

O motor de decisão diferencia solicitações
conforme suas características e riscos.

| Modalidade | Comportamento |
|---|---|
| Automático | Executa consultas autorizadas |
| Esclarecimento | Solicita informações adicionais |
| Aprovação | Submete sugestões à supervisão humana |
| Encaminhamento | Direciona situações sensíveis ao atendimento humano |

A plataforma não executa automaticamente:

- Reembolsos financeiros reais.
- Cancelamentos comerciais reais.
- Alterações reais de endereço.
- Alterações reais de pedidos.
- Transações bancárias.
- Decisões comerciais não autorizadas.

## 9. Segurança em incidentes críticos

O classificador possui regras de prioridade
para identificar relatos relacionados a:

- Incêndios.
- Explosões.
- Choques elétricos.
- Ferimentos.
- Acidentes envolvendo produtos.

Nesses cenários, a plataforma apresenta
orientações iniciais de segurança e
encaminhamento para atendimento humano.

A aplicação não substitui serviços
de emergência ou profissionais especializados.

A atualização da prioridade de protocolos
já existentes ainda requer validação adicional.

## 10. Proteção da Base de Conhecimento

A recuperação de conhecimento considera:

- Status de validação.
- Intenção identificada.
- Similaridade textual.
- Nível de risco.
- Modo de atendimento.
- Restrições de utilização.

Na versão atual, o conhecimento recuperado
complementa o fluxo automático de rastreamento.

As informações estruturadas dos pedidos
possuem prioridade sobre orientações
complementares recuperadas.

O sistema registra indicadores de utilização
e identifica a origem do conhecimento
na resposta estruturada da API.

A recuperação textual não garante
a eliminação de erros ou alucinações.

## 11. Proteção contra entradas indevidas

O sistema utiliza mecanismos de validação,
incluindo:

- Limites de tamanho das mensagens.
- Modelagem de entradas com Pydantic.
- Validação de operações autorizadas.
- Consultas SQL parametrizadas.
- Restrições de caminhos.
- Regras de negócio independentes da IA.

A proteção contra prompt injection é tratada
por restrições de intenção, instruções do
modelo e controles no backend.

Esses mecanismos reduzem determinados riscos,
mas não garantem imunidade contra ataques.

## 12. Gestão de evidências

A plataforma possui recursos demonstrativos
para recebimento de imagens e vídeos.

Os mecanismos incluem:

- Validação de formatos.
- Limites de tamanho.
- Verificação de assinaturas de arquivos.
- Vinculação ao contexto demonstrativo.
- Armazenamento separado dos recursos públicos.

Uma implantação real exigiria mecanismos
adicionais de análise de arquivos maliciosos,
retenção, isolamento e controle de acesso.

## 13. Privacidade e proteção de dados

A Miluz deve utilizar exclusivamente dados
fictícios no ambiente demonstrativo.

Não devem ser incluídos no repositório:

- Dados reais de clientes.
- Documentos pessoais.
- Informações comerciais confidenciais.
- Credenciais de usuários.
- Chaves de API.
- Bancos de dados operacionais.
- Evidências reais de atendimento.
- Informações internas de organizações.

A utilização de serviços externos de IA
deve considerar a natureza das informações
enviadas e as políticas de privacidade
aplicáveis.

O projeto considera princípios de proteção
de dados, mas não possui certificação
de conformidade integral com a LGPD.

## 14. Gerenciamento de segredos

Credenciais de integrações externas devem
ser armazenadas em variáveis de ambiente.

Arquivos e recursos que não devem ser
publicados incluem:

- .env
- .venv/
- __pycache__/
- Bancos de dados SQLite.
- Arquivos de evidências.
- Credenciais de autenticação.
- Chaves e tokens de acesso.

Antes de qualquer publicação, o conteúdo
versionado e o histórico do Git devem
ser revisados.

A configuração do .gitignore não remove
automaticamente segredos anteriormente
registrados em commits.

Caso uma credencial seja exposta, ela
deve ser revogada ou substituída.

## 15. Validação de segurança

Foram executados 24 testes automatizados
relacionados ao controle de acesso,
autenticação simulada e cabeçalhos HTTP.

| Verificação | Resultado |
|---|---|
| Recursos públicos | Aprovado |
| Bloqueio sem autenticação | Aprovado |
| Redirecionamento para login | Aprovado |
| Restrições do cliente | Aprovado |
| Restrições do atendente | Aprovado |
| Restrições do supervisor | Aprovado |
| Acessos administrativos testados | Aprovado |
| Bloqueio de perfil inválido | Aprovado |
| Controle de cache | Aprovado |
| Proteção contra clickjacking | Aprovado |
| Proteção contra MIME sniffing | Aprovado |

Resultado: 24 de 24 testes aprovados.

Também foram realizadas 32 verificações
manuais de acesso às interfaces:

| Perfil | Resultado |
|---|---|
| Administrador | 8/8 |
| Supervisor | 8/8 |
| Atendente | 8/8 |
| Cliente | 8/8 |

Resultado: 32 de 32 verificações aprovadas.

Os testes automatizados de autorização
utilizam sessões simuladas.

Os resultados representam exclusivamente
os cenários avaliados.

## 16. Limitações conhecidas

A Miluz é uma aplicação demonstrativa,
não certificada para produção.

Pontos que exigem avaliação adicional:

- Isolamento de dados entre clientes.
- Controle de acesso por objeto e organização.
- Expiração e revogação de sessões.
- Proteção contra CSRF.
- Limitação de tentativas de autenticação.
- Rate limiting.
- Configuração de HTTPS e cookies seguros.
- Análise de vulnerabilidades nas dependências.
- Testes de segurança em uploads.
- Proteção avançada contra prompt injection.
- Testes de concorrência.
- Monitoramento e resposta a incidentes.
- Política de retenção e exclusão de dados.
- Auditoria de segurança independente.

Os cenários demonstrativos de pedidos
não representam isolamento real de dados
entre usuários.

A plataforma não deve processar dados
reais ou operações comerciais sem
avaliações e controles adicionais.

## 17. Comunicação de vulnerabilidades

Eventuais vulnerabilidades devem ser
comunicadas de maneira responsável
à pessoa mantenedora do projeto.

Não devem ser divulgados publicamente:

- Credenciais.
- Dados pessoais.
- Tokens de autenticação.
- Informações que exponham terceiros.

A correção deve ser acompanhada de
testes de regressão e revisão técnica.

---

Miluz — Plataforma de Inteligência Conversacional

Segurança, responsabilidade e supervisão humana
no desenvolvimento de soluções de inteligência artificial.

## Auditoria de dependencias - 01/12/2026

Ferramenta: pip-audit
Arquivo auditado: requirements-lock.txt
Resultado: No known vulnerabilities found.
Testes de regressao: 63/63 aprovados.

Nenhuma vulnerabilidade conhecida foi identificada
nas dependencias auditadas na data da verificacao.

Esse resultado nao constitui certificacao de seguranca
nem garantia de ausencia de vulnerabilidades futuras.
