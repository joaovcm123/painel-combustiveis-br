"""Monitor de preços de combustíveis por estado, com dados da ANP.

Uso:
    pip install pandas matplotlib
    python monitor_combustivel.py arquivo_anp.csv GASOLINA
    python monitor_combustivel.py arquivo_anp.csv GASOLINA --no-show
"""
import argparse
import sys

import matplotlib.pyplot as plt
import pandas as pd

ESTADO = "Estado - Sigla"
PRODUTO = "Produto"
DATA = "Data da Coleta"
VALOR = "Valor de Venda"


def carregar(caminho):
    try:
        df = pd.read_csv(caminho, sep=";", decimal=",", encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(caminho, sep=";", decimal=",", encoding="latin-1")

    df.columns = [c.strip() for c in df.columns]
    faltando = {ESTADO, PRODUTO, DATA, VALOR} - set(df.columns)
    if faltando:
        sys.exit(f"Colunas não encontradas: {faltando}\nNo arquivo há: {list(df.columns)}")

    df[ESTADO] = df[ESTADO].astype(str).str.strip().str.upper()
    df[PRODUTO] = df[PRODUTO].astype(str).str.strip()
    df[DATA] = pd.to_datetime(df[DATA], format="%d/%m/%Y", errors="coerce")
    df[VALOR] = pd.to_numeric(df[VALOR], errors="coerce")
    df = df.dropna(subset=[ESTADO, PRODUTO, VALOR])
    return df


def resumo_por_estado(df, produto):
    filtrado = df[df[PRODUTO].str.upper() == produto.upper()]
    if filtrado.empty:
        opcoes = sorted(df[PRODUTO].dropna().unique().tolist())
        sys.exit(f"Produto não encontrado. Opções: {opcoes}")

    resumo = (
        filtrado.groupby(ESTADO)[VALOR]
        .agg(media="mean", minimo="min", maximo="max", coletas="count")
        .sort_values("media")
        .round(2)
    )
    return resumo, filtrado


def gerar_grafico(resumo, filtrado, produto, saida="precos_por_estado.png", show=True):
    media_nacional = filtrado[VALOR].mean()
    cores = ["#16a34a" if m <= media_nacional else "#2563eb" for m in resumo["media"]]

    fig, ax = plt.subplots(figsize=(12, 5.5))
    resumo["media"].plot(kind="bar", color=cores, ax=ax)
    ax.axhline(
        media_nacional,
        color="#d97706",
        linestyle="--",
        linewidth=1.6,
        label=f"Média nacional: R$ {media_nacional:.2f}",
    )

    dt_min = filtrado[DATA].min()
    dt_max = filtrado[DATA].max()
    periodo = f" ({dt_min:%d/%m/%Y} a {dt_max:%d/%m/%Y})" if pd.notna(dt_min) and pd.notna(dt_max) else ""

    ax.set_title(f"Preço médio: {produto.upper()}{periodo}")
    ax.set_xlabel("Estado (UF)")
    ax.set_ylabel("R$")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend()

    plt.tight_layout()
    plt.savefig(saida, dpi=150)
    if show:
        plt.show()
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Monitor de preços de combustíveis por estado (ANP).")
    parser.add_argument("arquivo", help="Caminho para o CSV da ANP.")
    parser.add_argument("produto", nargs="?", default="GASOLINA", help="Nome do produto (padrão: GASOLINA).")
    parser.add_argument("--saida", default="precos_por_estado.png", help="Arquivo PNG de saída.")
    parser.add_argument("--no-show", action="store_true", help="Salva o gráfico sem abrir janela.")
    args = parser.parse_args()

    df = carregar(args.arquivo)
    resumo, filtrado = resumo_por_estado(df, args.produto)

    dt_min = filtrado[DATA].min()
    dt_max = filtrado[DATA].max()
    if pd.notna(dt_min) and pd.notna(dt_max):
        print(f"{args.produto.upper()}: {dt_min:%d/%m/%Y} a {dt_max:%d/%m/%Y}")
    else:
        print(f"{args.produto.upper()}")

    print(f"Média nacional: R$ {filtrado[VALOR].mean():.2f} ({len(filtrado)} coletas)")
    print(resumo.to_string())

    gerar_grafico(resumo, filtrado, args.produto, saida=args.saida, show=not args.no_show)
    print(f"\nGráfico salvo em: {args.saida}")


if __name__ == "__main__":
    main()
