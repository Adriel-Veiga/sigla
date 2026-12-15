# SIGLA · HUB de Gestão de Contratos

Plataforma para o Fiscal de Contrato acompanhar sua carteira: pendências documentais,
efetivo e a esteira mensal de medição e pagamento (RO → Relatório → Aprovação →
Medição/SAP → FRS → RM → ANL/NL).

O objetivo é substituir planilhas dispersas por um dashboard onde o fiscal identifica,
de imediato, quais contratos estão **em dia**, **pendentes** ou **críticos**.

## Stack

| Camada | Tecnologia | Papel |
| --- | --- | --- |
| Backend | Python 3.12+ · FastAPI · SQLAlchemy 2 · Alembic · SQLite | Regras de negócio, persistência e API REST |
| Frontend | TypeScript · React 19 · Vite · Tailwind CSS 4 | Dashboard, detalhe do contrato e cadastro |

O semáforo de cada contrato é **calculado no backend** (`backend/app/domain/health.py`)
a partir do ciclo de medição e das pendências do contrato. O frontend apenas exibe o
resultado — não há regra duplicada entre as duas linguagens.

## Estrutura

```text
backend/
  app/
    domain/        regras puras (semáforo, etapas, competência)
    services/      orquestração de casos de uso (contratos, equipe, ciclos)
    api/           rotas FastAPI
    models.py      tabelas SQLAlchemy
    schemas.py     contratos de entrada/saída (Pydantic)
    seed.py        dados de exemplo
  alembic/         migrações
  tests/           pytest
frontend/
  src/
    api/           cliente HTTP e tipos da API
    components/    dashboard, detalhe do contrato, equipe, medição e formulários
    hooks/         carregamento da carteira e do detalhe
    lib/           rotas (hash), formatação de moeda/competência
    test/          fixtures compartilhadas
docs/              especificação do produto
```

## Como rodar

Pré-requisitos: Python 3.12+ e Node.js 20+.

```bash
make install   # cria a venv, instala dependências Python e Node
make seed      # aplica as migrações e cria 8 contratos de exemplo com histórico
make dev       # API em :8000 e interface em :5173
```

Acesse <http://127.0.0.1:5173>. A documentação interativa da API fica em
<http://127.0.0.1:8000/docs>.

Credenciais criadas pelo seed (troque antes de publicar):

| Perfil | E-mail | Senha |
| --- | --- | --- |
| Fiscal | `fiscal@sigla.local` | `sigla-fiscal` |
| Administrador | `admin@sigla.local` | `sigla-admin` |

O fiscal vê apenas os contratos dos quais é responsável; o administrador vê todos.

Para rodar cada parte separadamente: `make backend` e `make frontend`.

## Comandos

| Comando | O que faz |
| --- | --- |
| `make test` | pytest + vitest |
| `make lint` | ruff + eslint + typecheck |
| `make check` | lint, testes e build do frontend |
| `make migrate` | aplica as migrações pendentes |
| `make seed` | popula o banco com dados de exemplo (idempotente) |

## API

| Método | Rota | Descrição |
| --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Autentica e grava o cookie de sessão (`HttpOnly`) |
| `POST` | `/api/v1/auth/logout` | Encerra a sessão |
| `GET` | `/api/v1/auth/me` | Devolve o usuário da sessão atual |
| `GET` | `/api/v1/contracts?competence=AAAA-MM` | Lista contratos ativos com o semáforo da competência |
| `POST` | `/api/v1/contracts` | Cadastra contrato e cria o ciclo da competência atual |
| `GET` | `/api/v1/contracts/{id}?competence=AAAA-MM` | Detalhe do contrato: dados cadastrais, equipe, ciclo e semáforo |
| `PATCH` | `/api/v1/contracts/{id}` | Atualiza dados cadastrais, preposto, conformidade e situação |
| `POST` | `/api/v1/contracts/{id}/employees` | Adiciona colaborador ao contrato |
| `PATCH` | `/api/v1/employees/{id}` | Atualiza colaborador, checklist documental e situação |
| `DELETE` | `/api/v1/employees/{id}` | Remove colaborador |
| `POST` | `/api/v1/contracts/{id}/cycles` | Abre ciclo de medição (competência informada ou a próxima) |
| `PATCH` | `/api/v1/cycles/{id}` | Atualiza prazo e pendências do ciclo (NF, desempenho, SMS) |
| `PATCH` | `/api/v1/cycles/{id}/steps/{key}` | Marca o status de uma das 7 etapas da esteira |
| `GET` | `/api/v1/health` | Verificação simples de disponibilidade |

Exemplo de cadastro:

```json
{
  "sapNumber": "4500123456",
  "object": "Manutenção predial preventiva e corretiva",
  "globalValueCents": 125000000,
  "managerName": "Ana Paula Ribeiro"
}
```

O valor é transportado em **centavos** (`globalValueCents`) para evitar erros de
arredondamento; a conversão de/para `R$` acontece na interface.

## Telas

- **Login**: e-mail e senha; a sessão fica num cookie `HttpOnly` de 7 dias.
- **Painel**: sidebar com a carteira e grid de cards com o semáforo; cada card abre o
  contrato.
- **Detalhe do contrato** (`#/contracts/{id}`): quatro abas.
  - *Dados cadastrais*: identificação, responsáveis, contratada/preposto e conformidade.
  - *Equipe*: efetivo alocado e checklist de integração, ASO e crachá por colaborador.
  - *Medição*: competência, prazo de pagamento, pendências (NF, desempenho, SMS) e as 7
    etapas da esteira.
  - *Histórico*: fechamento de cada competência, com progresso, pendências e atalho para
    a medição do mês.
- **Novo contrato**: botão flutuante com modal (visível no painel).

## Regra do semáforo

- 🔴 **Crítico**: existe pendência bloqueante (protocolo de NF com pendência ou prazo
  de pagamento vencido com etapas abertas).
- 🟡 **Atenção**: ciclo incompleto, prazo próximo, efetivo abaixo do previsto,
  documentação de colaborador incompleta, formulário de desempenho não preenchido ou
  requisito de SMS pendente.
- 🟢 **Em dia**: todas as etapas concluídas e nenhuma pendência.

Cada motivo é devolvido junto do status (`health.reasons`), o que permite explicar ao
fiscal exatamente o que falta.

No histórico, o semáforo de cada competência avalia só o fechamento da esteira (etapas,
prazo, NF, desempenho e SMS): efetivo e documentação são o retrato de hoje e aparecem no
semáforo da competência atual.

## Premissas do MVP

- Sessão em cookie `HttpOnly` assinado por token aleatório guardado no banco (sem JWT);
  senhas com `scrypt` da biblioteca padrão.
- Cada contrato pertence a um fiscal (quem cadastrou); administradores enxergam todos.
- A competência é representada como `AAAA-MM` (evita ambiguidades de fuso horário).
- O prazo de pagamento padrão é o dia 10 do mês seguinte ao da competência
  (`DEFAULT_PAYMENT_DUE_DAY` em `app/domain/competence.py`).

## Próximos passos

- Publicação: PostgreSQL, HTTPS, proxy reverso e backups.
- Reatribuição de contratos entre fiscais pela interface.
- Trilha de auditoria das alterações.
