"""Baixa os dados oficiais mais recentes da ANP e atualiza painel_combustiveis_brasil.html.

Uso:
    python atualizar_dados_anp.py
"""
import json
import pathlib
import re
import urllib.request

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent
DATA_DIR = ROOT / "dados_anp"
HTML_TARGETS = [ROOT / "index.html", ROOT / "painel_combustiveis_brasil.html"]

URLS = {
    "ultimas-4-semanas-gasolina-etanol.csv": (
        "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/qus/ultimas-4-semanas-gasolina-etanol.csv"
    ),
    "ultimas-4-semanas-diesel-gnv.csv": (
        "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/qus/ultimas-4-semanas-diesel-gnv.csv"
    ),
    "ultimas-4-semanas-glp.csv": (
        "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/qus/ultimas-4-semanas-glp.csv"
    ),
}


def baixar_csvs():
    DATA_DIR.mkdir(exist_ok=True)
    for nome, url in URLS.items():
        destino = DATA_DIR / nome
        print(f"Baixando {nome}...")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp, open(destino, "wb") as f:
            f.write(resp.read())
        print(f"  OK ({destino.stat().st_size:,} bytes)")


def consolidar_dados():
    dfs = []
    for nome in URLS:
        p = DATA_DIR / nome
        try:
            df = pd.read_csv(p, sep=";", decimal=",", encoding="utf-8-sig", low_memory=False)
        except UnicodeDecodeError:
            df = pd.read_csv(p, sep=";", decimal=",", encoding="latin-1", low_memory=False)
        df.columns = [c.strip() for c in df.columns]
        df = df[["Estado - Sigla", "Produto", "Data da Coleta", "Valor de Venda"]].copy()
        df["Estado - Sigla"] = df["Estado - Sigla"].astype(str).str.strip().str.upper()
        df["Produto"] = df["Produto"].astype(str).str.strip().str.upper()
        df["Data da Coleta"] = pd.to_datetime(df["Data da Coleta"], format="%d/%m/%Y", errors="coerce")
        df["Valor de Venda"] = pd.to_numeric(df["Valor de Venda"], errors="coerce")
        dfs.append(df.dropna(subset=["Estado - Sigla", "Produto", "Data da Coleta", "Valor de Venda"]))

    all_df = pd.concat(dfs, ignore_index=True)
    all_df["semana"] = (
        all_df["Data da Coleta"] - pd.to_timedelta(all_df["Data da Coleta"].dt.weekday, unit="D")
    ).dt.strftime("%Y-%m-%d")

    grp = (
        all_df.groupby(["Estado - Sigla", "Produto", "semana"])["Valor de Venda"]
        .agg(sum="sum", min="min", max="max", count="count")
        .reset_index()
    )
    records = [
        {
            "uf": r[0],
            "produto": r[1],
            "ano": int(r[2][:4]),
            "bucket": r[2],
            "sum": round(float(r[3]), 4),
            "min": round(float(r[4]), 2),
            "max": round(float(r[5]), 2),
            "count": int(r[6]),
        }
        for r in grp.itertuples(index=False)
    ]

    dt_min = all_df["Data da Coleta"].min()
    dt_max = all_df["Data da Coleta"].max()
    return {
        "sourceLabel": "ANP Oficial · Últimas 4 semanas",
        "periodText": f"{dt_min:%d/%m/%Y} a {dt_max:%d/%m/%Y}",
        "totalRows": int(len(all_df)),
        "buckets": sorted(all_df["semana"].unique().tolist()),
        "records": records,
    }


def atualizar_html(payload):
    novo_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    atualizados = []
    for path in HTML_TARGETS:
        if not path.exists():
            continue
        html = path.read_text(encoding="utf-8")
        novo_html, count = re.subn(
            r"const ANP_REAL = .*?;",
            lambda _: f"const ANP_REAL = {novo_json};",
            html,
            count=1,
            flags=re.S,
        )
        if count != 1:
            raise RuntimeError(f"Não foi possível localizar `const ANP_REAL = ...;` em {path.name}.")
        path.write_text(novo_html, encoding="utf-8")
        atualizados.append(path.name)
    if not atualizados:
        raise FileNotFoundError("Nenhum arquivo HTML alvo encontrado (index.html ou painel_combustiveis_brasil.html).")
    print(
        f"Painel atualizado! {payload['totalRows']:,} coletas reais "
        f"({payload['periodText']}) -> {', '.join(atualizados)}"
    )


if __name__ == "__main__":
    baixar_csvs()
    atualizar_html(consolidar_dados())
