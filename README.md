# ServidorBR

Aplicação full stack para consulta de dados públicos de servidores ativos e aposentados do Poder Executivo Federal, com PostgreSQL, API Flask/Gunicorn e interface React com Vite e Tailwind CSS 4, servida por Nginx.

Uma instalação nova começa com o banco vazio e requer a importação das duas bases de 08/2025 incluídas no projeto. A fonte de aposentados não informa UF; nos ativos, a UF se refere à unidade pagadora. A atividade anterior exigia equipe de três ou quatro integrantes; a atividade posterior de deploy é individual.


## Objetivos

- Consultar servidores por nome, cargo/profissão, UF e órgão/instituição.
- Permitir filtros combinados, paginação e busca por similaridade de nome.
- Proteger a API com validação, consultas parametrizadas, rate limiting e timeout.
- Manter dados tratados em PostgreSQL, com índices para buscas eficientes.
- Oferecer uma interface responsiva que consome exclusivamente a API REST.

## Arquitetura

![Diagrama da arquitetura: GitHub publica o serviço com frontend e backend no Render, conectado ao PostgreSQL no Neon; localmente, Docker Compose executa três serviços separados.](docs/assets/arquitetura-servidorbr.svg)

Na nuvem, o Render compila a interface e executa o frontend e a API no mesmo serviço; os dados ficam no PostgreSQL do Neon. Localmente, o Docker Compose inicia frontend, backend e banco em contêineres separados. A carga inicial das bases é manual. Veja o [guia de deploy](docs/deploy-render-neon.md) e a [arquitetura local](docs/arquitetura.md).

## Tecnologias

**Interface**

![React](https://img.shields.io/badge/React-0D1117?style=for-the-badge&logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-0D1117?style=for-the-badge&logo=vite&logoColor=BD34FE)
![Node.js](https://img.shields.io/badge/Node.js-0D1117?style=for-the-badge&logo=nodedotjs&logoColor=5FA04E)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-0D1117?style=for-the-badge&logo=tailwindcss&logoColor=06B6D4)
![Nginx](https://img.shields.io/badge/Nginx-0D1117?style=for-the-badge&logo=nginx&logoColor=009639)

**API e dados**

![Python](https://img.shields.io/badge/Python-0D1117?style=for-the-badge&logo=python&logoColor=3776AB)
![Flask](https://img.shields.io/badge/Flask-0D1117?style=for-the-badge&logo=flask&logoColor=white)
![Gunicorn](https://img.shields.io/badge/Gunicorn-0D1117?style=for-the-badge&logo=gunicorn&logoColor=499848)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-0D1117?style=for-the-badge&logo=postgresql&logoColor=4169E1)

**Infraestrutura e publicação**

![Docker](https://img.shields.io/badge/Docker-0D1117?style=for-the-badge&logo=docker&logoColor=2496ED)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-0D1117?style=for-the-badge&logo=githubactions&logoColor=2088FF)
![Render](https://img.shields.io/badge/Render-0D1117?style=for-the-badge&logo=render&logoColor=white)
![Neon](https://img.shields.io/badge/Neon-0D1117?style=for-the-badge&logo=neon&logoColor=00E599)

**Conexão ao banco:** Psycopg. **Busca:** extensão `pg_trgm` e índices PostgreSQL. **Desktop:** Electron para Windows.

## Funcionalidades implementadas no MVP

- Busca exata por nome;
- busca parcial e por similaridade, limitada a 100 registros;
- busca por cargo/profissão e órgão/instituição;
- filtro por UF da unidade pagadora para registros de ativos; aposentados sem UF não aparecem em buscas por UF;
- combinação de filtros;
- paginação de resultados;
- cartões responsivos para resultados e paginação;
- endpoint de saúde: `GET /api/health`;
- respostas JSON e erros HTTP padronizados;
- validação de parâmetros, proteção contra SQL injection, rate limiting e timeout.

## Planejamento e equipe

O plano prevê duas sprints de 15 dias. As tarefas devem ser executadas e registradas com datas, commits e Pull Requests reais.

- [Roadmap](ROADMAP.md): visão do produto, sprints, especificações, documentação e critérios de aceite.
- [Tasks](TASK.md): divisão rotativa para três desenvolvedores, tasks `SB-01` a `SB-21`, branches e revisão obrigatória.
- [Guia de contribuição](CONTRIBUTING.md): fluxo de Issues, branches, Pull Requests e revisão.
- [Documentação](docs/README.md): índice dos documentos técnicos e evidências do projeto.

## Fluxo de desenvolvimento

Branches do fluxo solo atual:

```text
main
  └── feat/SB-XX-nome-da-task -> PR -> main
```

No fluxo solo atual, cada task é desenvolvida em uma branch criada a partir de `main`, como `feat/SB-07-api-filtros`, e integrada por PR para `main`. Todo Pull Request deverá:

1. estar vinculado a uma Issue `SB-XX`;
2. descrever validação e limitações;
3. ter o check obrigatório `backend` aprovado;
4. receber revisão independente quando houver outro colaborador disponível;
5. atualizar a documentação quando necessário.

A proteção atual de `main` não exige aprovação, pois o projeto está sendo desenvolvido por uma só pessoa; force push e exclusão continuam bloqueados.

Padrão de commit:

```text
tipo(escopo): resumo objetivo [SB-XX]
```

Exemplo: `feat(api): add validated UF filter [SB-07]`.

## Estrutura do projeto

```text
servidorbr/
├── backend/              # Flask, Gunicorn, ETL, testes e Dockerfile
├── frontend/             # HTML/CSS/JS, Nginx e Dockerfile
├── db/                   # scripts SQL, ETL e arquivos de dados locais
├── docs/                 # arquitetura, API, ETL, segurança e relatório
├── ROADMAP.md            # planejamento das sprints
├── TASK.md               # tarefas e responsáveis
├── docker-compose.yml    # criado na Sprint 1
└── README.md
```

## Publicação no Render e Neon

A aplicação está disponível em [https://servidorbr-front.onrender.com](https://servidorbr-front.onrender.com). Para reproduzir a criação do banco e do serviço, consulte o [guia de deploy Render e Neon](docs/deploy-render-neon.md).

## Como executar

### Passo a passo para avaliação no Linux

Os comandos abaixo usam um terminal Linux (por exemplo, Bash). A primeira execução precisa de internet e espaço para as imagens Docker, os arquivos das bases e o banco de dados. Os arquivos originais contêm dados pessoais: mantenha-os fora do Git. O importador salva apenas os campos necessários à consulta.

1. **Confira os pré-requisitos:** Git, Docker Engine com o plugin Docker Compose e Python 3.11 ou superior. Inicie o serviço Docker conforme sua distribuição e confirme que seu usuário tem permissão para utilizá-lo:

   ```bash
   git --version
   docker compose version
   docker info
   python3 --version
   ```

   Se o Docker exigir privilégios administrativos, configure o acesso conforme a instalação da distribuição ou execute os comandos Docker com `sudo`.

2. **Clone o repositório e entre na pasta:**

   ```bash
   git clone https://github.com/dreyvinixz/ServidorBR.git
   cd ServidorBR
   ```

   Se já tiver o repositório, entre na pasta que contém `docker-compose.yml`.

3. **Crie a configuração local e inicie o banco e a API:**

   ```bash
   cp -n .env.example .env
   docker compose up -d --build db backend
   docker compose ps
   ```

   O arquivo `.env` contém credenciais de desenvolvimento local; `cp -n` preserva uma configuração existente. Aguarde `db` e `backend` ficarem saudáveis. A API responde em [http://localhost:8000/api/health](http://localhost:8000/api/health).

4. **Extraia e carregue os aposentados:**

   ```bash
   python3 db/data/extract_csv.py
   docker compose cp db/data/APOSENTADOS_082025_FULL.csv backend:/tmp/APOSENTADOS_082025_FULL.csv
   docker compose exec backend python etl.py /tmp/APOSENTADOS_082025_FULL.csv
   ```

   O extrator reúne as partes incluídas no repositório e verifica o SHA-256. Aguarde o resumo do ETL. Em um banco novo, a fonte FULL contém 413.990 registros; não some a extração mensal da mesma competência.

5. **Extraia e carregue os ativos incluídos no projeto:**

   ```bash
   python3 db/data/extract_ativos.py
   docker compose cp db/data/CARREIRA_082025_reduzido.csv backend:/tmp/CARREIRA_082025_reduzido.csv
   docker compose exec backend python import_ativos.py /tmp/CARREIRA_082025_reduzido.csv
   ```

   A base compactada acompanha o repositório e reúne somente nome, cargo, órgão e UF da publicação oficial de 08/2025. O extrator verifica a integridade da cópia reduzida. Na carga validada foram lidas 1.085.913 linhas, com 1.085.911 inseridas e duas sem nome rejeitadas. A importação pode demorar alguns minutos. Em banco que já tenha recebido o arquivo original de ativos, não importe também a versão reduzida: arquivos com nomes diferentes são tratados como fontes distintas e gerariam registros duplicados.

   Em um volume antigo que contenha **somente aposentados**, aplique primeiro a migração abaixo. Ela classifica todos os registros existentes como aposentados, portanto confirme a origem dos dados antes de executá-la. Em um banco novo criado a partir da versão atual do projeto, esta etapa não é necessária.

   ```bash
   docker compose cp db/migrate_ativos.sql db:/tmp/migrate_ativos.sql
   docker compose exec db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /tmp/migrate_ativos.sql'
   ```

6. **Inicie a interface e teste:**

   ```bash
   docker compose up -d --build frontend
   docker compose ps
   ```

   Abra [http://localhost:3000](http://localhost:3000). Pesquise, por exemplo, `GERSON ALBERTO LEIRIA NUNES`, ou combine cargo, órgão e UF `RS`. A UF dos ativos é a da unidade pagadora; a fonte de aposentados não informa UF. A interface apresenta a origem e a competência de cada registro. A saúde da API também pode ser consultada em [http://localhost:3000/api/health](http://localhost:3000/api/health).

7. **Pare e reinicie quando necessário:**

   ```bash
   docker compose down
   # Para iniciar novamente na raiz do projeto:
   docker compose up -d
   ```

   O volume preserva os dados. Não use `docker compose down -v` se quiser mantê-los. O comando `docker compose up --build` inicia os serviços, mas a carga inicial dos arquivos continua manual.

### Passo a passo para avaliação no Windows

Execute os comandos abaixo no **PowerShell**, na ordem indicada. A primeira instalação baixa imagens e dependências e pode demorar. É necessário acesso à internet e espaço para as imagens, o banco e o CSV descompactado (aproximadamente 171 MB, além dos dados importados).

1. **Instale os pré-requisitos:** Git, Docker Desktop com suporte a Linux containers e Python 3.11 ou superior. Abra o Docker Desktop e aguarde o mecanismo ficar ativo. Confira no PowerShell:

   ```powershell
   git --version
   docker compose version
   docker info
   python --version
   ```

   Se `python` não funcionar no Windows, experimente `py -3.11` nos comandos que usam Python.

2. **Baixe o projeto e entre na pasta:**

   ```powershell
   git clone https://github.com/Shaarkegas/ServidorBR
   cd servidorbr
   ```

   Se já baixou o projeto, abra o PowerShell na pasta que contém `docker-compose.yml`.

3. **Crie a configuração local:**

   ```powershell
   Copy-Item .env.example .env
   ```

   As credenciais são para uso local. Se o arquivo `.env` já existir, preserve-o e confira seus valores antes de continuar. As portas padrão são 3000 para a interface e 8000 para a API.

4. **Inicie o banco e o backend:**

   ```powershell
   docker compose up -d --build db backend
   docker compose ps
   ```

   Aguarde os dois serviços ficarem `healthy`. Confira a API no navegador em [http://localhost:8000/api/health](http://localhost:8000/api/health). Se ainda estiver iniciando, aguarde e execute `docker compose ps` novamente.

5. **Extraia e importe os dados:**

   ```powershell
   python db/data/extract_csv.py
   docker compose cp db/data/APOSENTADOS_082025_FULL.csv backend:/tmp/APOSENTADOS_082025_FULL.csv
   docker compose exec backend python etl.py /tmp/APOSENTADOS_082025_FULL.csv
   ```

   O script reúne as duas partes incluídas no repositório e verifica o SHA-256. Aguarde o ETL mostrar os totais de linhas lidas e inseridas. Em um banco novo, a fonte FULL contém 413.990 registros; uma nova importação do mesmo arquivo reconhece duplicatas. Não importe também o arquivo mensal da mesma competência. O CSV descompactado é ignorado pelo Git e contém dados originais sensíveis; o ETL armazena apenas os campos usados na consulta. Detalhes em [dados e ETL](docs/dados-e-etl.md).

6. **Inicie o frontend e abra a aplicação:**

   ```powershell
   docker compose up -d --build frontend
   docker compose ps
   ```

   Para importar também os ativos incluídos no repositório:

   ```powershell
   python db/data/extract_ativos.py
   docker compose cp db/data/CARREIRA_082025_reduzido.csv backend:/tmp/CARREIRA_082025_reduzido.csv
   docker compose exec backend python import_ativos.py /tmp/CARREIRA_082025_reduzido.csv
   ```

   A base reduzida mantém apenas nome, cargo, órgão e UF. Não a importe em um banco que já recebeu o arquivo original de ativos: seriam consideradas fontes distintas e haveria duplicação.

   Para volumes já existentes que contenham apenas aposentados, confira a origem dos registros e aplique a migração antes da importação:

   ```powershell
   docker compose cp db/migrate_ativos.sql db:/tmp/migrate_ativos.sql
   docker compose exec db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /tmp/migrate_ativos.sql'
   ```

   A migração classifica os registros existentes como aposentados; use-a somente se essa classificação estiver correta. A UF é da unidade pagadora, não de residência. O comando `docker compose up --build` inicia os serviços, mas não faz a carga automaticamente.

   Acesse [http://localhost:3000](http://localhost:3000), pesquise por um nome, cargo ou órgão e confira os resultados. A interface também encaminha a API em [http://localhost:3000/api/health](http://localhost:3000/api/health). O filtro de UF abrange somente registros com essa informação; a fonte de aposentados não a fornece.

7. **Para encerrar e voltar depois:**

   ```powershell
   docker compose down
   # Para iniciar novamente, na pasta do projeto:
   docker compose up -d
   ```

   Os dados permanecem no volume do PostgreSQL. Não use `docker compose down -v` se quiser mantê-los.

### Solução de problemas

- **Docker não conecta:** no Windows, abra o Docker Desktop; no Linux, confira se o serviço Docker está ativo e se seu usuário tem permissão. Execute `docker info` novamente.
- **Porta ocupada:** altere `WEB_PORT` ou adicione `API_PORT` no `.env`, reinicie os serviços com `docker compose up -d`, e use a porta escolhida no navegador.
- **Serviço não fica saudável ou a página não abre:** examine `docker compose ps` e `docker compose logs db backend frontend`.
- **Busca sem resultados:** confirme que o ETL terminou sem erro; uma instalação nova começa com o banco vazio. Tente uma parte de cargo ou órgão presente na base.
- **Arquivo CSV existente com conteúdo diferente:** o extrator não o substitui; mova esse arquivo para outro local e execute a extração novamente.

### Desenvolvimento do frontend

O Docker Compose compila o frontend com Node e serve os arquivos otimizados pelo Nginx. Para usar o Vite localmente, deixe o banco e a API do Compose ativos e então inicie o servidor de desenvolvimento no host:

```bash
docker compose up -d backend
cd frontend
npm ci
npm run dev
```

O Compose publica a API apenas em `127.0.0.1:8000`; o proxy do Vite encaminha `/api` para esse endereço. Se você mudar a porta da API com `API_PORT`, ajuste também `API_PROXY_TARGET` antes de iniciar o Vite. Em produção, o proxy continua no Nginx.

### Aplicativo desktop para Windows

O desktop abre a mesma interface em uma janela Electron e usa a API local. Primeiro inicie o banco e backend com `docker compose up -d db backend`. Depois, em `desktop`, execute `npm ci` e `npm start`. Para gerar a pasta portátil com `ServidorBR.exe`, use `npm run package:win`; os detalhes estão em [`desktop/README.md`](desktop/README.md) e [`docs/aplicativo-desktop.md`](docs/aplicativo-desktop.md). O pacote não inclui PostgreSQL nem dados; o backend precisa estar ativo.

### API

```text
GET /api/servidores?nome=JOAO%20DA%20SILVA
GET /api/servidores?cargo=PROFESSOR&orgao=UNIVERSIDADE&page=1&per_page=25
GET /api/servidores?similar=JOAO%25SILVA&limit=100
```

Nome é exato após normalização; cargo e órgão aceitam trecho. O filtro `uf` retorna registros cuja UF da unidade pagadora corresponde ao valor informado. Veja o contrato completo em [docs/api.md](docs/api.md).

## Fontes de dados

- [Gestão de Pessoas do Executivo Federal - Aposentados](https://dados.gov.br/dados/conjuntos-dados/gestao-de-pessoas-executivo-federal--aposentados)
- [Gestão de Pessoas do Executivo Federal - Carreiras/Cargos](https://dados.gov.br/dados/conjuntos-dados/gestao-de-pessoas-executivo-federal---carreiras--cargos)

Os arquivos originais não devem ser enviados ao Git. O mapeamento e as limitações estão em [docs/dados-e-etl.md](docs/dados-e-etl.md).

## Licença

Projeto acadêmico desenvolvido para a disciplina de Desenvolvimento de Sistemas.
