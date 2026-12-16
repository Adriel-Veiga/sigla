# Publicação do SIGLA numa VPS

Este guia publica o SIGLA num servidor Linux com **domínio, HTTPS e backup**, usando
**SQLite** no próprio servidor. É o caminho mais simples para uma única pessoa: não
exige Docker nem PostgreSQL.

> Se você prefere um plano gratuito sem administrar servidor, veja
> [`render.md`](render.md): Render + Supabase (Postgres).

> Substitua `sigla.exemplo.gov.br` pelo seu domínio e `<URL-DO-REPOSITORIO>` pelo
> endereço do repositório Git. O DNS do domínio precisa apontar para o IP do servidor
> antes do passo do Certbot.

## 1. Pacotes do sistema

Em Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx certbot python3-certbot-nginx git ufw
```

O frontend precisa de Node.js 20+ (recomendado 22):

```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt install -y nodejs
```

## 2. Usuário e código

```bash
sudo adduser --system --group --home /var/lib/sigla --shell /usr/sbin/nologin sigla
sudo install -d -m 750 -o sigla -g sigla /var/lib/sigla
sudo install -d -m 755 -o sigla -g sigla /opt/sigla
sudo -u sigla git clone <URL-DO-REPOSITORIO> /opt/sigla
```

## 3. Backend

```bash
sudo -u sigla bash -lc '
  cd /opt/sigla/backend
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip
  .venv/bin/pip install -e .
'
```

## 4. Configuração

```bash
sudo install -d -m 750 -o sigla -g sigla /etc/sigla
sudo install -m 600 -o sigla -g sigla /opt/sigla/deploy/sigla.env.example /etc/sigla/sigla.env
sudo -u sigla ln -sfn /etc/sigla/sigla.env /opt/sigla/backend/.env
sudo -u sigla nano /etc/sigla/sigla.env
```

O banco fica em `/opt/sigla/backend/sigla.db` (note as **quatro barras** em
`sqlite:////...`, que indicam caminho absoluto). Mantenha
`SIGLA_SESSION_COOKIE_SECURE=false` até o HTTPS estar funcionando. Se o frontend e a
API ficarem em domínios diferentes, descomente e ajuste `SIGLA_CORS_ORIGINS`; no mesmo
domínio, não é necessário.

Aplique as migrações:

```bash
sudo -u sigla bash -lc 'cd /opt/sigla/backend && .venv/bin/alembic upgrade head'
```

O banco começa **vazio**: não rode `python -m app.seed` em produção, porque ele cria os
8 contratos de demonstração. O primeiro acesso pelo navegador fará o cadastro da conta
e a carteira ficará pronta para receber os contratos reais.

Se o seed for executado por engano, remova os exemplos com:

```bash
sudo -u sigla bash -lc 'cd /opt/sigla/backend && .venv/bin/python -m app.manage clear-contracts'
```

## 5. Frontend

```bash
sudo -u sigla bash -lc '
  cd /opt/sigla/frontend
  npm ci
  npm run build
'
```

O resultado fica em `/opt/sigla/frontend/dist`. A URL da API usa o padrão `/api/v1`
(mesmo domínio, via Nginx), então não é necessário arquivo `.env` no frontend.

## 6. Serviço da API (systemd)

```bash
sudo cp /opt/sigla/deploy/sigla-api.service /etc/systemd/system/sigla-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now sigla-api
sudo systemctl status sigla-api --no-pager
sudo journalctl -u sigla-api -n 50 --no-pager
```

## 7. Nginx e HTTPS

```bash
sudo cp /opt/sigla/deploy/nginx.conf /etc/nginx/sites-available/sigla
sudo ln -sfn /etc/nginx/sites-available/sigla /etc/nginx/sites-enabled/sigla
sudo rm -f /etc/nginx/sites-enabled/default
sudo -u sigla nano /etc/nginx/sites-available/sigla   # troque o server_name
sudo nginx -t
sudo systemctl reload nginx
```

Com o DNS já apontando para o servidor, emita o certificado:

```bash
sudo certbot --nginx -d sigla.exemplo.gov.br
```

Aceite o redirecionamento de HTTP para HTTPS. Depois ative o cookie seguro e reinicie
a API:

```bash
sudo -u sigla sed -i 's/SIGLA_SESSION_COOKIE_SECURE=false/SIGLA_SESSION_COOKIE_SECURE=true/' /etc/sigla/sigla.env
sudo systemctl restart sigla-api
```

Firewall (libere o SSH **antes** de ativar):

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

## 8. Primeiro acesso

Abra `https://sigla.exemplo.gov.br`. Como não existe conta, o SIGLA mostra o
**cadastro**. Crie a única conta e use-a nas próximas visitas.

> Enquanto a conta não existir, qualquer visitante que chegue ao site pode fazer o
> cadastro. Publique com o DNS já apontando para o servidor e crie a conta logo depois
> de subir o serviço.

Se perder a senha, apague a conta e faça um novo cadastro:

```bash
sudo -u sigla bash -lc 'cd /opt/sigla/backend && .venv/bin/python -m app.manage reset-account'
```

Isso apaga também as sessões; os contratos **não** são afetados.

## 9. Backup

```bash
sudo install -d -m 700 -o sigla -g sigla /var/backups/sigla
sudo -u sigla /opt/sigla/deploy/backup.sh
```

O script usa a API de backup do SQLite (sem depender do comando `sqlite3`) e mantém 14
dias por padrão. Agende no cron do usuário `sigla`:

```bash
sudo crontab -u sigla -e
```

```cron
15 2 * * * /opt/sigla/deploy/backup.sh >> /var/lib/sigla/sigla-backup.log 2>&1
```

Copie os arquivos de `/var/backups/sigla` para outro lugar (outro disco ou storage
externo); backup no mesmo servidor não protege contra perda da máquina.

Para restaurar: pare a API, copie o arquivo escolhido sobre
`/opt/sigla/backend/sigla.db`, ajuste o dono (`sigla:sigla`) e inicie a API de novo.

## 10. Atualizações

```bash
sudo -u sigla git -C /opt/sigla pull --ff-only
sudo -u sigla bash -lc 'cd /opt/sigla/backend && .venv/bin/pip install -e . && .venv/bin/alembic upgrade head'
sudo -u sigla bash -lc 'cd /opt/sigla/frontend && npm ci && npm run build'
sudo systemctl restart sigla-api
```

## Limites deste formato

- SQLite atende bem **uma pessoa**. Para multiusuário, migre para PostgreSQL (exige o
  driver `psycopg` e ajuste da `SIGLA_DATABASE_URL`).
- O diretório `/opt/sigla/backend` precisa estar em disco persistente (não use disco
  efêmero de PaaS).
- Logs: `journalctl -u sigla-api` para a API e `/var/log/nginx/sigla-*.log` para o
  proxy.
- O Nginx publica apenas `/api/` e o build do frontend; a documentação interativa da
  API (`/docs`) fica acessível somente dentro do servidor, em `127.0.0.1:8000`.
