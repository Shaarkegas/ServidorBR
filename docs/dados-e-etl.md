# Dados e ETL - ServidorBR

## Fontes consultadas

| Conjunto | Documento/repositório | Uso |
|---|---|---|
| Gestão de Pessoas do Executivo Federal - Aposentados | [Dicionário oficial de dados](https://repositorio.dados.gov.br/segrt/1.20180829-DadosRecursos-Aposentados.pdf) | Fonte de registros de aposentados civis; contém nome, CPF mascarado, matrícula, órgão, cargo e outros atributos. |
| Gestão de Pessoas do Executivo Federal - Carreiras/Cargos | [Dicionário oficial de dados](https://repositorio.dados.gov.br/segrt/2.20190709-DadosRecursos-Carreiras.pdf) e [repositório oficial SEGRt](https://repositorio.dados.gov.br/segrt/) | Dados cadastrais de servidores ativos e UF da UPAG de vinculação; importados por `backend/import_ativos.py`. |

## Integração validada em 07/12/2026

A reconstrução isolada carregou 413.990 aposentados do FULL e 1.085.911 ativos de Carreiras/Cargos de 08/2025; duas linhas de ativos sem nome foram rejeitadas. A UF dos ativos representa a unidade pagadora. Os registros não são conciliados entre fontes por nome; fontes diferentes podem mostrar dados aparentemente divergentes. Uma versão reduzida de ativos, com os quatro campos pesquisáveis, foi preparada para acompanhar o repositório; sua importação completa ainda deve ser validada em banco vazio. Não importe a versão reduzida em banco já carregado com o arquivo original de ativos, pois o nome do arquivo participa da identidade e causaria duplicação. Detalhes e hashes em [db/data/README.md](../db/data/README.md).

## Fontes oficiais importadas na medição histórica

Foram usadas duas publicações da competência 08/2025 no [repositório oficial SEGRt](https://repositorio.dados.gov.br/segrt/): a extração mensal [`APOSENTADOS_082025.csv`](https://repositorio.dados.gov.br/segrt/APOSENTADOS_082025.csv) e a fotografia completa [`APOSENTADOS_082025_FULL.csv`](https://repositorio.dados.gov.br/segrt/APOSENTADOS_082025_FULL.csv). O índice lista os arquivos com 327 KB e 163 MB, respectivamente, ambos datados de 24/12/2025.

O [dicionário oficial](https://repositorio.dados.gov.br/segrt/1.20180829-DadosRecursos-Aposentados.pdf) descreve 18 campos. A publicação mensal não tem cabeçalho; sua leitura posicional usa `Nome` (coluna 1), `Nome do órgão` (coluna 4) e `Cargo` (coluna 7). A publicação `_FULL` tem cabeçalho próprio, com `Nome`, `Orgao` e `Cargo emprego`; ela precisa ser lida por esses rótulos, não pelas posições sem cabeçalho. CPF e matrícula nunca entram na consulta de inserção, no hash de identidade ou no schema PostgreSQL. Os arquivos usam separador `;` e CP1252. A fotografia completa tem 127 registros com colunas adicionais e um campo de 280.630 caracteres numa coluna legal não pesquisada; o ETL lê as três colunas necessárias e tolera esses extras.

## Regra de precedência da competência

O [índice oficial](https://repositorio.dados.gov.br/segrt/) publica `APOSENTADOS_082025.csv` (327 KB) e `APOSENTADOS_082025_FULL.csv` (163 MB), ambos datados de 24/12/2025. O dicionário chama o conjunto de aposentados de `MÊS/ANO`, mas não explica a diferença nem fornece uma chave não sensível para conciliar as duas publicações.

**Regra operacional do ServidorBR:** quando houver publicação `_FULL` para uma competência, ela é a fonte canônica da busca ampla de aposentados. O arquivo mensal da mesma competência não é somado ao `_FULL` e não é deduplicado por nome; sem uma chave adequada, isso poderia misturar snapshots ou pessoas homônimas. Se uma competência não tiver `_FULL`, a carga deve ser identificada como cobertura limitada e documentada, sem presumir que o arquivo mensal representa o cadastro completo.

A carga histórica continha os dois arquivos (414.801 linhas) como fixture exploratória dos benchmarks. A reconstrução canônica posterior usa somente os 413.990 registros do `_FULL`.

**Auditoria e reparo de 20/10/2026:** o cabeçalho `_FULL` usa `Cargo emprego` e `Orgao`; o ETL anterior reconhecia `Nome`, mas não esses dois aliases. O mapeamento do importador foi corrigido. A base carregada foi atualizada pela chave `(source_file, source_hash)`, com backup permanente dos quatro campos originais e sem inserir ou excluir registros. Naquele momento a tabela resultante continha 414.801 linhas: 413.990 FULL, das quais 413.920 têm cargo e 413.990 têm órgão, e 811 mensais inalteradas. O procedimento e a reversão estão documentados em [reparo-campos-full-202508.md](reparo-campos-full-202508.md).

| Arquivo | Bytes locais | Linhas lidas | Inseridas | Duplicadas | Rejeitadas | Tempo | Vazão |
|---|---:|---:|---:|---:|---:|---:|---:|
| `APOSENTADOS_082025.csv` | 334.943 | 811 | 811 | 0 | 0 | 0,336 s | 2.414 linhas/s |
| `APOSENTADOS_082025_FULL.csv` | 170.844.864 | 413.990 | 413.990 | 0 | 0 | 93,680 s | 4.419 linhas/s |

A segunda execução da extração mensal inseriu 0 e reconheceu 811 duplicatas em 0,131 s. O volume histórico continha 414.801 registros e hashes únicos: os 811 da extração mensal e os 413.990 da fotografia completa. Os arquivos foram removidos do host e dos containers após aquela carga; o PostgreSQL mantém apenas as colunas pesquisáveis. Hash SHA-256 do arquivo FULL baixado: `CD7AEAF871CBBE006AE7CED659BBF6BB94107AA5FF943EEB2EEDED53B884BDEC`.

## Mapeamento utilizado

| Campo original | Destino | Aplicação | Tratamento |
|---|---|---|---|
| `Nome` | `nome`, `nome_norm` | Busca nominal | Remove diacríticos, maiúsculas e compactação de espaços |
| `Cargo` / `Cargo emprego` | `cargo`, `cargo_norm` | Busca parcial | Mesma normalização; opcional |
| `Nome do órgão` / `Orgao` | `orgao`, `orgao_norm` | Busca parcial | Mesma normalização; opcional |
| `CPF`, `Matrícula do Servidor` | Não armazenados | Nenhum | Descartados pelo ETL |
| `UF da UPAG de vinculação` (ativos) | `uf` nullable | Filtro por UF | Unidade pagadora dos ativos; ausente na fonte de aposentados |

O dicionário de aposentados documenta nome, órgão e cargo, entre outros campos, mas não UF. O dicionário oficial de Carreiras/Cargos declara dados de ativos e lista `UF da UPAG de vinculação` (até duas posições), além de nome, CPF mascarado, carreira, cargo, órgão, mês de referência e remuneração. Essa UF representa a unidade pagadora de vinculação, não residência. O importador de ativos descarta CPF e remuneração, armazena a UF da unidade pagadora e identifica a situação como ativo. Os aposentados são identificados separadamente e não possuem UF nessa fonte; uma busca por UF não os inclui. Não se deduz estado a partir do órgão.

## Importação local

Os comandos para Linux e Windows, inclusive extração das duas bases compactadas e migração de volumes anteriores, estão no [README principal](../README.md#como-executar). Não some a extração mensal dos aposentados à publicação FULL da mesma competência.

ETL aceita `;`, `,` ou tabulação; cabeçalhos normalizados equivalentes a `Nome`, `Cargo`/`Cargo emprego` e `Nome do órgão`/`Orgao`; e o formato mensal oficial sem cabeçalho com ao menos 18 colunas. A detecção de UTF-8 é feita em streaming e usa CP1252 quando a validação UTF-8 falha. O limite de campo é 1.000.000 caracteres; campos acima desse limite falham a transação. Registros sem nome são rejeitados; no formato oficial posicional, linhas com menos de 18 colunas também são rejeitadas. Hash SHA-256 de nome, cargo, órgão e nome do arquivo evita reimportar linhas idênticas do mesmo arquivo. Quando a mesma combinação aparece mais de uma vez no CSV, o ETL acrescenta um ordinal de ocorrência ao hash para preservar cada linha e manter a reimportação idempotente. A primeira ocorrência mantém o hash anterior para compatibilidade com registros já importados. Não faz `TRUNCATE` e não apaga registros anteriores.

## Limitações conhecidas

- A identidade de cada linha idêntica depende da ordem de ocorrência no arquivo; mudanças no conteúdo ou na repetição de linhas podem gerar novas identidades. O ETL é append-only e não reconcilia alterações nem remove registros antigos.
- A importação é append-only; alterações e remoções em novas competências não são reconciliadas automaticamente. Não há chave oficial não sensível para reconciliar pessoas entre arquivos distintos.
- O tempo do FULL foi medido na máquina local e não representa uma carga concorrente ou uma garantia para outros ambientes.
- A aplicação não concilia registros individuais entre Carreiras/Cargos e aposentados; nomes iguais podem ser homônimos ou representar vínculos distintos.
- A UF não está disponível na fonte de aposentados; nos ativos representa a unidade pagadora, não necessariamente residência ou local de trabalho.
