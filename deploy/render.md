# Render + Supabase (plano grátis)

Este é o caminho para publicar o SIGLA sem VPS: o **frontend e a API rodam no Render**
e o **banco fica no Postgres do Supabase**. O SQLite continua sendo usado apenas no
desenvolvimento local.

> **Limites do plano grátis**
>
> - O Render “dorme” o serviço após 15 minutos sem acesso; a primeira visita depois
>   disso demora cerca de 1 minuto.
> - O Supabase pausa projetos free após **7 dias sem uso**. Se o projeto pausar, abra o
>   painel do Supabase e restaure-o. Para evitar a pausa, acesse o SIGLA pelo menos uma
>   vez por semana.
> - O banco free do Supabase tem 500 MB, o que é bastante para este uso.

## 1. Criar o banco no Supabase

1. Crie um projeto em <https://supabase.com/dashboard>.
2. Guarde a senha do banco definida na criação.
3. Vá em **Project Settings → Database → Connection string**.
4. Escolha a aba **Session pooler** (IPv4, porta 5432). Não use a conexão direta
   (IPv6) nem a transaction pooler.
5. Copie a URL e troque o começo:

   ```text
   postgresql://postgres.<ref>:<senha>@aws-0-<região>.pooler.supabase.com:5432/postgres
   ```

   por:

   ```text
   postgresql+pg8000://postgres.<ref>:<senha>@aws-0-<região>.pooler.supabase.com:5432/postgres
   ```

   O `+pg8000` é o driver pure Python usado pelo backend. A senha deve estar
   URL-encoded, como o Supabase já entrega.

## 2. Criar o serviço no Render

O arquivo [`render.yaml`](../render.yaml) já descreve o serviço. No painel do Render:

1. Clique em **New → Blueprint**.
2. Conecte o repositório `Adriel-Veiga/sigla` e selecione a branch que contém o
   `render.yaml` (`feat/hub-gestao-contratos`, se ainda não tiver sido mergeada).
3. O Render vai pedir o valor de `SIGLA_DATABASE_URL`; cole a URL do Supabase com
   `postgresql+pg8000://`.
4. Aplique o Blueprint. O primeiro deploy roda as migrações Alembic automaticamente
   antes de iniciar a API.

Se preferir criar o Web Service manualmente, use:

| Campo | Valor |
| --- | --- |
| Runtime | Python |
| Build Command | `pip install -e backend && cd frontend && npm ci && npm run build` |
| Start Command | `cd backend && python -m alembic upgrade head && python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/api/v1/health` |
| `PYTHON_VERSION` | `3.13.5` |
| `SIGLA_SESSION_COOKIE_SECURE` | `true` |
| `SIGLA_DATABASE_URL` | URL do Supabase com `postgresql+pg8000://` |

O Render fornece HTTPS e uma URL `https://sigla.onrender.com` (o nome pode variar).

## 3. Primeiro acesso

Abra a URL do Render. Como o banco está vazio, o SIGLA mostra o **cadastro da única
conta**. Crie a conta imediatamente; depois disso, o cadastro fica bloqueado e só o
login funciona.

## 4. Confirmar que os dados persistem

1. Crie um contrato de teste pelo site.
2. No Render, use **Manual Deploy → Deploy latest commit** (ou espere o próximo deploy).
3. Depois que o serviço voltar, confirme que o contrato continua lá.

Como o banco é externo (Supabase), o contrato não depende do disco efêmero do Render.

## 5. Atualizações

Cada push na branch configurada dispara um novo deploy. O comando de início roda
`alembic upgrade head` antes de subir a API, então migrações novas são aplicadas
automaticamente.

## 6. Backup e recuperação

O `deploy/backup.sh` é específico para SQLite e **não** se aplica a este formato. No
Supabase, use os backups/exportação do painel do projeto ou um `pg_dump` a partir de
uma máquina com o cliente PostgreSQL instalado.

Para apagar a conta e voltar ao cadastro, use o **Shell** do Render (disponível apenas
em planos pagos) ou rode localmente contra o banco do Supabase, com a mesma
`SIGLA_DATABASE_URL`:

```bash
cd backend
SIGLA_DATABASE_URL='postgresql+pg8000://...' .venv/bin/python -m app.manage reset-account
```

Para limpar contratos de exemplo nesse banco, troque `reset-account` por
`clear-contracts`.

## 7. Segurança

- A senha do Supabase fica apenas na variável de ambiente `SIGLA_DATABASE_URL` do
  Render; não a coloque no repositório.
- O cookie de sessão usa `Secure` e `HttpOnly`, e o site é servido por HTTPS.
- O Supabase não tem IP fixo; a conexão usa o session pooler com TLS. Como o pooler
  usa uma CA própria, o backend usa o equivalente a `sslmode=require`: a conexão é
  criptografada, mas o certificado não é validado.
