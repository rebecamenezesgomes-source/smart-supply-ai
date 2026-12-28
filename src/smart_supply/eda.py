
import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from smart_supply.repositories.inventory_repository import (
    InventoryRepository
)


OUTPUT_DIR = Path("reports/figures")


def load_data(run_id):
    """Carrega os dados de uma simulação do SQLite."""

    records = InventoryRepository.get_movements_by_run(run_id)

    if not records:
        raise ValueError(
            f"Nenhuma movimentação encontrada para a simulação {run_id}"
        )

    df = pd.DataFrame(records)

    df["date"] = pd.to_datetime(df["date"])

    return df


def analyze_demand(df):
    """Analisa a demanda por produto."""

    result = df.groupby("sku").agg(
        total_demand=("demand_units", "sum"),
        average_demand=("demand_units", "mean"),
        total_sales=("units_sold", "sum")
    )

    print("\nDEMANDA POR PRODUTO")
    print(result.round(2))

    return result


def analyze_stock(df):
    """Analisa o comportamento do estoque."""

    result = df.groupby("sku").agg(
        average_stock=("closing_stock", "mean"),
        minimum_stock=("closing_stock", "min"),
        maximum_stock=("closing_stock", "max")
    )

    print("\nANÁLISE DE ESTOQUE")
    print(result.round(2))

    return result


def analyze_lost_sales(df):
    """Calcula as vendas perdidas por produto."""

    result = df.groupby("sku").agg(
        lost_units=("lost_sales_units", "sum"),
        stockout_days=("stockout", "sum")
    )

    result["stockout_days"] = result["stockout_days"].astype(int)

    print("\nVENDAS PERDIDAS")
    print(result)

    return result


def analyze_promotions(df):
    """Compara a demanda em dias com e sem promoção."""

    result = df.groupby("promotion").agg(
        average_demand=("demand_units", "mean"),
        total_records=("demand_units", "count")
    )

    print("\nANÁLISE DE PROMOÇÕES")
    print(result.round(2))

    return result


def plot_demand(df):
    """Gera gráfico de demanda diária por produto."""

    daily = df.pivot_table(
        index="date",
        columns="sku",
        values="demand_units",
        aggfunc="sum"
    )

    ax = daily.plot(
        figsize=(12, 6),
        marker="o",
        title="Demanda diária por produto"
    )

    ax.set_xlabel("Data")
    ax.set_ylabel("Unidades demandadas")
    ax.grid(True)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "demanda_diaria.png")
    plt.close()


def plot_stock(df):
    """Gera gráfico de evolução do estoque."""

    daily = df.pivot_table(
        index="date",
        columns="sku",
        values="closing_stock",
        aggfunc="sum"
    )

    ax = daily.plot(
        figsize=(12, 6),
        title="Evolução do estoque"
    )

    ax.set_xlabel("Data")
    ax.set_ylabel("Unidades em estoque")
    ax.grid(True)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "evolucao_estoque.png")
    plt.close()


def plot_lost_sales(df):
    """Gera gráfico de vendas perdidas."""

    lost = df.groupby("sku")["lost_sales_units"].sum()

    ax = lost.plot(
        kind="bar",
        figsize=(10, 5),
        title="Vendas perdidas por produto"
    )

    ax.set_xlabel("Produto")
    ax.set_ylabel("Unidades perdidas")
    ax.grid(axis="y")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "vendas_perdidas.png")
    plt.close()


def run_analysis(run_id):
    """Executa a análise exploratória completa."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data(run_id)

    print("=" * 45)
    print("SMART SUPPLY AI - ANÁLISE EXPLORATÓRIA")
    print("=" * 45)

    print(f"\nSimulação: {run_id}")
    print(f"Registros: {len(df)}")
    print(f"Produtos: {df['sku'].nunique()}")
    print(f"Período: {df['date'].min().date()} até "
          f"{df['date'].max().date()}")

    analyze_demand(df)
    analyze_stock(df)
    analyze_lost_sales(df)
    analyze_promotions(df)

    plot_demand(df)
    plot_stock(df)
    plot_lost_sales(df)

    print("\nGráficos salvos em:", OUTPUT_DIR)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--run-id",
        type=int,
        default=1,
        help="Identificador da simulação"
    )

    args = parser.parse_args()

    run_analysis(args.run_id)
