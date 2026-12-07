# Arquitetura - ServidorBR

## Topologia executável

```text
Navegador -> frontend (Nginx + HTML/CSS/JS) -> /api -> backend (Flask + Gunicorn) -> db (PostgreSQL + pg_trgm)
```

`docker-compose.yml` define a rede interna, volume persistente para PostgreSQL, healthchecks e ordem de inicialização. O frontend publica a porta 3000 no host; o backend também publica a porta 8000, restrita a `127.0.0.1`, e é acessado pelo proxy Nginx.

## Serviços

| Serviço | Função | Porta | Saúde/persistência |
|---|---|---|---|
| `frontend` | Interface e proxy `/api` | host 3000 -> 80 | Nginx |
| `backend` | API REST e ETL | host 127.0.0.1:8000 -> 8000 | healthcheck HTTP |
| `db` | Persistência e índices | interna 5432 | volume `postgres_data`, `pg_isready` |

## Configuração

| Variável | Padrão local | Uso |
|---|---|---|
| `POSTGRES_DB` | `servidorbr` | Banco |
| `POSTGRES_USER` | `servidorbr` | Usuário |
| `POSTGRES_PASSWORD` | `local-dev-only` | Senha local descartável |
| `WEB_PORT` | `3000` | Porta HTTP publicada |
| `API_PORT` | `8000` | Porta da API no host local |
| `RATE_LIMIT` | `120 per minute` | Limite por IP |

## Decisões e limites

- PostgreSQL 16 com `pg_trgm`; texto normalizado também possui índices B-Tree.
- Gunicorn usa 2 workers, 4 threads e timeout de 15 segundos. O PostgreSQL cancela uma consulta após 8 segundos.
- Rate limit reside em memória. Réplicas independentes não compartilham contadores; não é controle distribuído para produção.
- CSV não é incorporado à imagem nem montado por padrão. O operador fornece o arquivo no momento da importação.
- O SQL de inicialização é executado pelo entrypoint PostgreSQL somente quando o volume é criado. Atualizações futuras exigem migração explícita.
- Um volume PostgreSQL novo inicia vazio e exige importação manual. O repositório inclui a fonte FULL de aposentados em partes e a fonte reduzida de ativos, ambas compactadas. A carga integrada validada contém 413.990 aposentados e 1.085.911 ativos de 08/2025; outras instalações podem ter volumes diferentes.

## Evidência

Validações locais em 20/10/2026: `docker compose config -q` passou; os três containers iniciaram; backend e banco reportaram estado saudável; `GET /api/health` respondeu `{"database":"ok","status":"ok"}` pelo proxy. A interface retornou HTTP 200. Com a amostra importada, buscas por cargo e similaridade retornaram HTTP 200; contagens e latências estão em `docs/testes-e-carga.md`.
