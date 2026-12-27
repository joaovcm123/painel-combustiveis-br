# Painel de Preços de Combustíveis — Brasil (ANP)

Dashboard interativo em HTML estático para monitoramento de preços de combustíveis nos **27 estados brasileiros** com dados oficiais da **ANP** (Agência Nacional do Petróleo, Gás Natural e Biocombustíveis).

**Acesso ao vivo:** https://joaovcm123.github.io/painel-combustiveis-br/

## Recursos

- **Mapa coroplético do Brasil** com os 27 estados (contornos simplificados do IBGE, incluindo DF) e tooltip detalhado.
- **Todos os principais combustíveis:** Gasolina, Gasolina Aditivada, Etanol, Diesel S10, Diesel, GNV e GLP (13 kg).
- **27 bandeiras oficiais dos estados** embutidas em base64 (100% offline).
- **Filtros interativos:** seleção de combustível, semana, região, UF e busca rápida.
- **Gráficos:** rosca (coletas e média por combustível), evolução semanal por combustível e ranking Top 5 (mais caros / mais baratos).
- **Visões extras:** tabela completa ordenável com exportação CSV, comparativo por região e **paridade Etanol/Gasolina (regra dos 70%)**.
- **Upload de CSV da ANP:** arraste qualquer arquivo `.csv` oficial direto para a tela para analisar localmente no navegador.

## Atualização automática

O workflow `.github/workflows/atualizar.yml` executa `python atualizar_dados_anp.py` toda segunda-feira às 09:00 (BRT) para baixar as últimas 4 semanas oficiais no portal de dados abertos da ANP e atualizar o `index.html`.

Para atualizar manualmente no computador:

```bash
pip install -r requirements.txt
python atualizar_dados_anp.py
```

## Scripts incluídos

- `index.html`: dashboard completo pronto para GitHub Pages.
- `atualizar_dados_anp.py`: baixa os 3 CSVs oficiais da ANP e atualiza os dados embutidos no HTML.
- `monitor_combustivel.py`: utilitário em linha de comando (`pandas` + `matplotlib`) para gerar resumo e gráfico de barras em PNG.
