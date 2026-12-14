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
| Frontend | TypeScript · React 19 · Vite · Tailwind CSS 4 | Dashboard e cadastro de contratos |

O semáforo de cada contrato é **calculado no backend** (`backend/app/domain/health.py`)
a partir do ciclo de medição e das pendências do contrato. O frontend apenas exibe o
resultado — não há regra duplicada entre as duas linguagens.

## Estrutura

```text
backend/
  app/
    domain/        regras puras (semáforo, etapas, competência)
    services/      orquestração de casos de uso
    api/           rotas FastAPI
    models.py      tabelas SQLAlchemy
    schemas.py     contratos de entrada/saída (Pydantic)
    seed.py        dados de exemplo
  alembic/         migrações
  tests/           pytest
frontend/
  src/
    api/           cliente HTTP e tipos da API
    components/    dashboard, cards, modal e formulário
    hooks/         carregamento da carteira
    lib/           formatação de moeda e competência
docs/              especificação do produto
```

## Como rodar

Pré-requisitos: Python 3.12+ e Node.js 20+.

```bash
make install   # cria a venv, instala dependências Python e Node
make seed      # aplica as migrações e cria 8 contratos de exemplo
make dev       # API em :8000 e interface em :5173
```

Acesse <http://127.0.0.1:5173>. A documentação interativa da API fica em
<http://127.0.0.1:8000/docs>.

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
| `GET` | `/api/v1/contracts?competence=AAAA-MM` | Lista contratos ativos com o semáforo da competência |
| `POST` | `/api/v1/contracts` | Cadastra contrato e cria o ciclo da competência atual |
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

## Regra do semáforo

- 🔴 **Crítico**: existe pendência bloqueante (protocolo de NF com pendência ou prazo
  de pagamento vencido com etapas abertas).
- 🟡 **Atenção**: ciclo incompleto, prazo próximo, efetivo abaixo do previsto,
  documentação de colaborador incompleta, formulário de desempenho não preenchido ou
  requisito de SMS pendente.
- 🟢 **Em dia**: todas as etapas concluídas e nenhuma pendência.

Cada motivo é devolvido junto do status (`health.reasons`), o que permite explicar ao
fiscal exatamente o que falta.

## Premissas do MVP

- Sem autenticação: o app assume um único fiscal por instalação.
- A competência é representada como `AAAA-MM` (evita ambiguidades de fuso horário).
- O prazo de pagamento padrão é o dia 10 do mês seguinte ao da competência
  (`DEFAULT_PAYMENT_DUE_DAY` em `app/domain/competence.py`).

## Próximos passos

- Tela de detalhe do contrato com os pilares de dados cadastrais, equipe e medição.
- Edição das pendências e marcação das 7 etapas pela interface.
- Autenticação e escopo por fiscal, caso o app seja publicado.
- Migração para PostgreSQL em ambiente com disco efêmero (SQLite é local).
