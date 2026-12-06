# Registro de uso de IA

Registro das formas em que o assistente **Claude (Claude Code, modelo Claude
Opus)** foi usado no desenvolvimento. Antes dele, o **ChatGPT (OpenAI)** foi
usado para conversar sobre o projeto e redigir o arquivo de instruções (ver
"Como o assistente foi usado"). É mantido ao longo do projeto para que a
declaração de uso de IA no PDF final seja fiel ao que realmente aconteceu.

> **Pendente — revisão do autor.** A coluna "Revisão e confirmação do autor"
> deve ser preenchida **pelo autor do projeto**, descrevendo o que ele
> efetivamente revisou, testou ou alterou em cada etapa. O assistente não
> preenche essa coluna e nenhuma revisão humana deve ser presumida enquanto
> ela estiver marcada como pendente.

| Etapa | Uso do assistente | Revisão e confirmação do autor |
|---|---|---|
| 0 — Planejamento | Inspeção do ambiente; proposta de arquitetura, estrutura de diretórios, dependências, checklist de requisitos e riscos. | ⚠️ **Pendente**: o autor deve confirmar o que revisou e quais decisões aprovou. |
| 1 — Ambiente | Criação da estrutura de diretórios, ambiente virtual, arquivos de configuração (Ruff, pytest, oxlint, TypeScript, Vite), `.gitignore` e README inicial; execução das verificações. | ⚠️ **Pendente** |
| 1 — Camada de dados | Modelagem com SQLAlchemy 2 (restrições `CHECK`/`UNIQUE`), normalização de texto para busca, script de carga idempotente, 12 recursos fictícios de demonstração, testes de persistência, integridade e carga, e documentação no README. | ⚠️ **Pendente** |
| 1 — Correções da revisão | Limites de tamanho garantidos por `CHECK`; refatoração para `create_app(engine)` isolando o banco dos testes; carga automática na primeira inicialização; guarda de testes contra alteração do banco de desenvolvimento; revisão do README (versões testadas, comandos Windows/Linux, `npm ci`, onde cada validação acontece); registro de decisões em `docs/decisoes.md`. | ⚠️ **Pendente** |
| 1 — Organização e versionamento | Investigação de compatibilidade `httpx`/`httpx2` com FastAPI e Starlette; fixação de `httpx==0.28.1`; configuração do nvm (`nvm alias default 22`); configuração local do e-mail `noreply` do GitHub; preparação dos commits. | ⚠️ **Pendente** |
| 2 — API REST | Implementação das rotas de listagem, busca e detalhe, schemas Pydantic, camada de consultas, tratamento de erros em português e documentação OpenAPI; testes da API; execução real da API com testes via `curl`; documentação no README. | ⚠️ **Pendente** |
| 2 — Revisão do backend | Revisão de organização, exceções, validação, respostas, nomenclatura e OpenAPI; identificação e correção de erro 500 com números enormes (testes de regressão escritos antes da correção); remoção de log duplicado de erros; `operationId` simplificados; exemplos reais no README capturados com `curl`. | ⚠️ **Pendente** |
| 3 — Interface web | Proposta visual e de componentes; implementação das páginas, componentes, serviço da API e estilos; teste de consistência de rótulos; validação em navegador real (Chrome headless controlado por script) com screenshots; correções de layout encontradas nas screenshots; documentação. | ⚠️ **Pendente** |
| 3 — Acessibilidade | Revisão das pendências; roteiro de validação em navegador incluído no repositório; correções de foco, layout e contraste (com verificações escritas antes das correções); execução do axe-core e análise dos itens de revisão manual; testes de ampliação de texto, espaçamento e reflow; documentação em `docs/acessibilidade.md` e roteiro do teste com leitor de tela (a ser executado pelo autor). | ⚠️ **Pendente** |
| 3 — Auditoria de acessibilidade | Auditoria da árvore de acessibilidade (regiões, títulos, nomes, regiões live, tamanho de alvos) e revisão de código dos 12 itens da atividade; seis correções com verificações no roteiro; matriz de evidências em `docs/acessibilidade.md`. | ⚠️ **Pendente** |
| 3 — Ajuste do link ilustrativo | A partir de uma observação do autor ao explorar a interface: aviso de recurso fictício movido para antes do botão e "(link ilustrativo)" no texto do botão; verificações no roteiro. | ⚠️ **Pendente** |
| 3 — Teste com leitor de tela | Preparação do roteiro de teste (seção 4.1 de `docs/acessibilidade.md`) e registro do relato do autor; o assistente não ouviu o leitor de tela. | **Teste executado pelo autor** com Orca 49.4 e Firefox 161 em 06/12/2026. |

## Como o assistente foi usado

- **Arquivo de instruções:** antes do desenvolvimento, o autor conversou
  sobre o projeto com o **ChatGPT (OpenAI)** e redigiu com o apoio dele o
  arquivo de instruções do projeto (não publicado). Nele o autor definiu a
  stack, as funcionalidades, os requisitos de acessibilidade, as regras de
  trabalho e o que era proibido.
- **Geração de código e documentação:** o assistente escreveu o código e os
  textos listados acima, a partir de instruções e decisões do autor.
- **Execução de verificações:** o assistente executou testes, lint, build e
  inicialização dos servidores e relatou os resultados obtidos.
- **Decisões:** a stack e o escopo foram definidos pelo autor no arquivo de
  instruções; a arquitetura interna (camadas, restrições no banco, busca,
  isolamento dos testes) foi proposta pelo assistente e aprovada ou ajustada
  pelo autor (ver `docs/decisoes.md`).
