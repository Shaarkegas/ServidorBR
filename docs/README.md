# Documentação ServidorBR

Documentação operacional atualizada para as bases de ativos e aposentados. Relatórios e benchmarks históricos identificam as datas e dados das respectivas medições; não presumem desempenho da base integrada.

| Arquivo | Conteúdo/estado |
|---|---|
| [Deploy Render e Neon](deploy-render-neon.md) | Reprodução e validação da publicação |
| [`arquitetura.md`](arquitetura.md) | Serviços Docker, portas, rede e limites |
| [`dados-e-etl.md`](dados-e-etl.md) | Dicionário, mapeamento, importação e semântica da UF |
| [`reparo-campos-full-202508.md`](reparo-campos-full-202508.md) | Backfill FULL 08/2025, verificações, backup e reversão |
| [Aplicativo desktop](../desktop/README.md) | Execução e empacotamento Windows com Electron |
| [`aplicativo-desktop.md`](aplicativo-desktop.md) | Arquitetura, uso, segurança e limites do app desktop |
| [`api.md`](api.md) | Rotas, parâmetros, respostas e erros |
| [`seguranca.md`](seguranca.md) | Controles efetivos e próximos controles |
| [`testes-e-carga.md`](testes-e-carga.md) | Comandos executados e lacuna de benchmark |
| [`analise-busca-similaridade.md`](analise-busca-similaridade.md) | EXPLAIN ANALYZE do filtro trigram, COUNT e ordenação |
| [`relatorio-final.md`](relatorio-final.md) | Estado, autoria, prazos, evidências e pendências de aceitação |
| [Relatório final em PDF](../output/pdf/relatorio-final-servidorbr.pdf) | PDF histórico de 20/10/2026, não atualizado com a integração posterior; pode ser recriado com `python scripts/export_final_report_pdf.py` (requer ReportLab) |
| [`burndown.csv`](burndown.csv) | Histórico real disponível, atualizado somente até 26/09/2026 |
| [`sprint-01-board.md`](sprint-01-board.md) | Snapshot do quadro de Sprint 1 |

Os espaços de equipe, métricas e atividades sem evidência permanecem em aberto; não são preenchidos por estimativa retroativa.
