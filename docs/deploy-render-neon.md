# Deploy do ServidorBR no Render com PostgreSQL no Neon

Este guia descreve como reproduzir a publicação da aplicação a partir do repositório, usando um projeto Neon e um serviço Render próprios. Os nomes, regiões e planos podem ser escolhidos de acordo com a conta; nunca coloque a string de conexão ou senhas no GitHub, neste documento ou no relatório entregue.

**Exemplo em operação na validação de 07/12/2026:** [aplicação](https://servidorbr-t77y.onrender.com) · [repositório](https://github.com/dreyvinixz/ServidorBR) · [API de saúde](https://servidorbr-t77y.onrender.com/api/health). Os endereços de uma reprodução serão diferentes.

## 1. Preparar a aplicação e as bases localmente

1. Clone o repositório e siga o [passo a passo do README](../README.md#como-executar) para Linux ou Windows, incluindo a extração e importação de **ativos e aposentados**. Inicie o banco e o backend com Docker Compose.
2. Confirme os totais no banco local. Em uma carga nova dos arquivos de 08/2025 fornecidos no projeto, espere 413.990 aposentados e 1.085.911 ativos. Duas linhas dos ativos não têm nome e são rejeitadas. Outros resultados indicam uma carga diferente, anterior ou incompleta; não prossiga presumindo que é a base validada.

   ```bash
   docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT situacao, count(*) FROM servidores GROUP BY situacao ORDER BY situacao;"'
   ```

3. Confira se existe espaço suficiente no Neon. A restauração limpa local ficou em torno de 908 MiB; a instalação real no Neon ocupou aproximadamente 996 milhões de bytes, incluindo índices. O limite observado no projeto de demonstração era 1 GiB: há pouca margem e o tamanho varia com o ambiente e as cargas.

## 2. Criar o PostgreSQL no Neon

1. Entre no [Neon](https://console.neon.tech/) e crie um projeto PostgreSQL. Neste trabalho foi usado o PostgreSQL 16, na região AWS Ohio. Crie ou selecione um **banco novo e vazio** para a aplicação.
2. No painel do projeto, obtenha a string de conexão **direta** do banco criado, com TLS conforme indicado pelo Neon. Ela será usada apenas no terminal para a restauração; para a aplicação web, obtenha a conexão com pool quando estiver disponível.
3. O esquema necessário é o de [`db/init.sql`](../db/init.sql), incluindo a extensão `pg_trgm`, a tabela e os índices. No procedimento abaixo, o backup lógico do banco local já contém esse esquema e os dados, portanto **não execute `db/init.sql` antes de restaurar o backup no mesmo banco vazio**.

## 3. Restaurar as bases no Neon

O exemplo abaixo usa **Bash no Linux**, Docker Compose, `pg_dump` 16 dentro do container local e `psql` instalado na máquina (cliente PostgreSQL 16 ou compatível). Execute a partir da raiz do projeto, com o banco local já preenchido conforme a seção 1. Use um banco Neon novo: restaurar sobre um banco existente pode falhar ou misturar dados. Não envie o backup ou a conexão para o repositório.

```bash
# Solicita a conexão sem exibi-la nem incluí-la no histórico do shell.
read -r -s -p 'Cole a URL direta do banco Neon vazio: ' DATABASE_URL
printf '\n'
export DATABASE_URL

# Confirme o banco de destino antes da restauração; a tabela deve estar ausente.
psql -X -v ON_ERROR_STOP=1 "$DATABASE_URL" -c "SELECT current_database(), to_regclass('public.servidores');"
```

Se `to_regclass` retornar um nome de tabela, pare e verifique o destino: este procedimento foi preparado para um banco vazio. Com o destino correto, execute:

```bash
set -o pipefail
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --no-privileges' | \
  psql -X -v ON_ERROR_STOP=1 "$DATABASE_URL"

# Confira dados, índices e tamanho no destino.
psql -X -v ON_ERROR_STOP=1 "$DATABASE_URL" -c 'SELECT situacao, count(*) FROM servidores GROUP BY situacao ORDER BY situacao;'
psql -X -v ON_ERROR_STOP=1 "$DATABASE_URL" -c "SELECT indexname FROM pg_indexes WHERE tablename = 'servidores' ORDER BY indexname;"
psql -X -v ON_ERROR_STOP=1 "$DATABASE_URL" -c 'SELECT pg_size_pretty(pg_database_size(current_database()));'
unset DATABASE_URL
```

O backup lógico restaura a tabela e depois os índices, reduzindo o espaço temporário em relação à importação com índices já existentes. Se a carga falhar, não repita sobre o banco parcialmente restaurado sem antes verificar o estado e decidir como recuperar um destino vazio. Esse procedimento de reprodução não foi executado integralmente no Neon durante a validação descrita abaixo: a carga utilizada na publicação foi transferida por `COPY` do banco local, com os índices criados em seguida.

## 4. Criar o serviço web no Render

1. No [Render](https://dashboard.render.com/), conecte a conta GitHub e dê acesso ao repositório `ServidorBR`.
2. Crie um **Web Service** a partir desse repositório. Escolha a branch que contenha `Dockerfile.render` (na reprodução, pode ser a `main` após integração do PR #56).
3. Configure o runtime **Docker**, o caminho do Dockerfile `./Dockerfile.render` e o contexto `.` (raiz do repositório). A imagem compila o frontend e serve a aplicação React e a API Flask/Gunicorn no mesmo endereço. O Gunicorn usa a variável `PORT` fornecida pelo Render.
4. Em **Environment**, crie a variável `DATABASE_URL` com a conexão do banco Neon utilizado. Cole o valor diretamente no painel; não o inclua em commits, capturas de tela ou no PDF. A aplicação configura o timeout da consulta dentro da transação, compatível com o pool do Neon.
5. Escolha região e plano de acordo com a conta e crie o serviço. Na demonstração foi usado o plano Free, região Ohio. Aguarde o deploy ficar **Live** e abra a URL fornecida pelo Render.

## 5. Validar

- A página inicial deve carregar a interface.
- `https://SEU-SERVICO.onrender.com/api/health` deve retornar `status: ok` e `database: ok`.
- `https://SEU-SERVICO.onrender.com/api/fontes` deve identificar as fontes e competências carregadas.
- Na interface, consulte nome, cargo, órgão e UF; a UF dos ativos representa a unidade pagadora e não está disponível na fonte de aposentados.
- Confirme que o serviço permanece acessível durante o período exigido pelo professor. O [plano Free do Render](https://render.com/docs/free) pode suspender a instância após 15 minutos sem acesso, causando espera no próximo acesso; isso não garante disponibilidade contínua.

## 6. Resultado efetivamente observado

Em 07/12/2026, a publicação foi feita no serviço Render `servidorbr`, com Neon PostgreSQL 16. A transferência por `COPY` dos 1.499.901 registros durou 42,2 segundos; os índices foram criados depois. A API de saúde respondeu com banco `ok` e uma busca combinada por `GERSON ALBERTO LEIRIA NUNES`, professor, órgão Pampa e UF RS retornou o registro esperado. O ajuste da aplicação para o Render e o pool Neon foi integrado no [PR #56](https://github.com/dreyvinixz/ServidorBR/pull/56). Na verificação, o serviço Render ainda acompanhava a branch `feat/deploy-render-neon`; confirme a branch configurada antes de depender de deploys futuros da `main`.
