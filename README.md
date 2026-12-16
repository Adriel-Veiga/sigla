# SIGLA · HUB de Gestão de Contratos

Plataforma para o Fiscal de Contrato acompanhar sua carteira: pendências documentais,
efetivo e a esteira mensal de medição e pagamento (RO → Relatório → Medição →
Aprovação de NL e pagamento).

O objetivo é substituir planilhas dispersas por um dashboard onde o fiscal identifica,
de imediato, quais contratos estão **em dia**, **pendentes** ou **críticos**.

## Stack

| Camada | Tecnologia | Papel |
| --- | --- | --- |
| Backend | Python 3.12+ · FastAPI · SQLAlchemy 2 · Alembic · SQLite (dev) / PostgreSQL (produção) | Regras de negócio, persistência e API REST |
| Frontend | TypeScript · React 19 · Vite · Tailwind CSS 4 | Dashboard, detalhe do contrato e cadastro |

O semáforo de cada contrato é **calculado no backend** (`backend/app/domain/health.py`)
a partir do ciclo de medição e das pendências do contrato. O frontend apenas exibe o
resultado — não há regra duplicada entre as duas linguagens.

## Estrutura

```text
backend/
  app/
    domain/        regras puras (semáforo, etapas, competência)
    services/      orquestração de casos de uso (contratos, ciclos)
    api/           rotas FastAPI
    models.py      tabelas SQLAlchemy
    schemas.py     contratos de entrada/saída (Pydantic)
    seed.py        dados de exemplo (apenas desenvolvimento)
  alembic/         migrações
  tests/           pytest
frontend/
  src/
    api/           cliente HTTP e tipos da API
    components/    dashboard, detalhe do contrato, medição e formulários
    hooks/         carregamento da carteira e do detalhe
    lib/           rotas (hash), formatação de moeda/competência
    test/          fixtures compartilhadas
deploy/            publicação (VPS com Nginx/systemd ou Render + Supabase)
docs/              especificação do produto
render.yaml        Blueprint do Render para o plano grátis
```

## Como rodar

Pré-requisitos: Python 3.12+ e Node.js 20+.

```bash
make install   # cria a venv, instala dependências Python e Node
make migrate   # cria o banco vazio
make dev       # API em :8000 e interface em :5173
```

Acesse <http://127.0.0.1:5173>. No primeiro acesso, o SIGLA pede o **cadastro da
única conta** do sistema; depois disso, só o login. A documentação interativa da API
fica em <http://127.0.0.1:8000/docs>.

Para carregar 8 contratos de demonstração em desenvolvimento: `make seed`. Em produção,
não rode o seed: o sistema deve começar vazio.

Para rodar cada parte separadamente: `make backend` e `make frontend`.

Para apagar a conta e voltar ao cadastro inicial (útil em desenvolvimento ou se a
senha for perdida): `make reset-account`. Para apagar os contratos de exemplo e
começar com a carteira vazia: `make clear-contracts`.

## Comandos

| Comando | O que faz |
| --- | --- |
| `make test` | pytest + vitest |
| `make lint` | ruff + eslint + typecheck |
| `make check` | lint, testes e build do frontend |
| `make migrate` | aplica as migrações pendentes |
| `make seed` | popula o banco com dados de exemplo para desenvolvimento (idempotente) |
| `make reset-account` | apaga a conta e as sessões para permitir um novo cadastro |
| `make clear-contracts` | apaga todos os contratos, colaboradores e ciclos |

## API

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/api/v1/auth/setup` | Informa se o primeiro cadastro ainda está pendente |
| `POST` | `/api/v1/auth/register` | Cria a única conta (só funciona antes do primeiro cadastro) |
| `POST` | `/api/v1/auth/login` | Autentica e grava o cookie de sessão (`HttpOnly`) |
| `POST` | `/api/v1/auth/logout` | Encerra a sessão |
| `GET` | `/api/v1/auth/me` | Devolve o usuário da sessão atual |
| `GET` | `/api/v1/contracts?competence=AAAA-MM` | Lista contratos ativos com o semáforo da competência |
| `POST` | `/api/v1/contracts` | Cadastra contrato e cria o ciclo da competência atual |
| `GET` | `/api/v1/contracts/{id}?competence=AAAA-MM` | Detalhe do contrato: dados cadastrais, ciclo e semáforo |
| `PATCH` | `/api/v1/contracts/{id}` | Atualiza dados cadastrais, responsáveis, preposto, conformidade e status |
| `POST` | `/api/v1/contracts/{id}/employees` | Adiciona colaborador ao contrato |
| `PATCH` | `/api/v1/employees/{id}` | Atualiza colaborador, checklist documental e status |
| `DELETE` | `/api/v1/employees/{id}` | Remove colaborador |
| `POST` | `/api/v1/contracts/{id}/cycles` | Abre ciclo de medição (competência informada ou a próxima) |
| `PATCH` | `/api/v1/cycles/{id}` | Atualiza prazo e pendências do ciclo (NF, desempenho, SMS) |
| `PATCH` | `/api/v1/cycles/{id}/steps/{key}` | Marca o status de uma das 4 etapas da esteira |
| `PATCH` | `/api/v1/cycles/{id}/substeps/{key}` | Marca um subitem da medição ou da aprovação como concluído/pendente |
| `GET` | `/api/v1/health` | Verificação simples de disponibilidade |

Exemplo de cadastro de contrato:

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

- **Cadastro**: primeira tela de uma instalação nova; cria a única conta do SIGLA.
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

- **Uma única conta**: o cadastro só é liberado enquanto não existe usuário; depois
  disso, apenas login. Não há perfis nem escopo por fiscal.
- Sessão em cookie `HttpOnly` com token aleatório guardado no banco (sem JWT); senhas
  com `scrypt` da biblioteca padrão.
- A competência é representada como `AAAA-MM` (evita ambiguidades de fuso horário).
- O prazo de pagamento padrão é o dia 10 do mês seguinte ao da competência
  (`DEFAULT_PAYMENT_DUE_DAY` em `app/domain/competence.py`).

## Publicação

Há dois caminhos documentados:

- **VPS + SQLite**: [`deploy/README.md`](deploy/README.md). Para uma única pessoa, usa
  SQLite no próprio servidor, com Nginx e systemd; sem Docker e sem dependência nova.
- **Render + Supabase (grátis)**: [`deploy/render.md`](deploy/render.md). O frontend e
  a API rodam no Render e o banco fica no Postgres do Supabase, com o driver `pg8000`.
  O plano grátis do Render dorme após 15 minutos e o Supabase pausa após 7 dias sem uso.

## Próximos passos

- Multiusuário com perfis e escopo por fiscal (exige PostgreSQL e reatribuição de
  contratos pela interface).
- Trilha de auditoria das alterações.
- Anexos de NF, ASO e relatórios, hoje representados apenas por checkboxes.
