
"""
Smart Supply AI
Modulo: Gerador de dados sinteticos de estoque.

Responsabilidades:
- Simular demanda diaria.
- Simular vendas e rupturas.
- Controlar movimentacoes de estoque.
- Simular pedidos e recebimentos.
- Exportar os dados para CSV.
"""

import argparse
import csv
import random

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple


# ==========================================================
# 1. CONFIGURACAO DOS PRODUTOS
# ==========================================================

@dataclass
class Product:
    sku: str
    name: str
    category: str
    base_daily_demand: int
    unit_price: float
    initial_stock: int
    lead_time_days: int


PRODUCTS = [
    Product(
        sku="TEN-001",
        name="Tenis esportivo",
        category="Calcados",
        base_daily_demand=20,
        unit_price=299.90,
        initial_stock=250,
        lead_time_days=5
    ),
    Product(
        sku="CAM-002",
        name="Camiseta esportiva",
        category="Vestuario",
        base_daily_demand=35,
        unit_price=89.90,
        initial_stock=400,
        lead_time_days=3
    ),
    Product(
        sku="MOH-003",
        name="Mochila esportiva",
        category="Acessorios",
        base_daily_demand=12,
        unit_price=159.90,
        initial_stock=180,
        lead_time_days=7
    )
]


# ==========================================================
# 2. CONFIGURACAO DA SIMULACAO
# ==========================================================

WEEKDAY_FACTORS = [
    0.90,  # Segunda-feira
    0.95,  # Terca-feira
    1.00,  # Quarta-feira
    1.05,  # Quinta-feira
    1.15,  # Sexta-feira
    1.30,  # Sabado
    0.85   # Domingo
]

MONTH_FACTORS = {
    1: 0.95,
    2: 0.90,
    3: 1.00,
    4: 1.02,
    5: 1.08,
    6: 1.05,
    7: 1.00,
    8: 1.02,
    9: 1.08,
    10: 1.12,
    11: 1.35,
    12: 1.50
}


# ==========================================================
# 3. CALCULO DA DEMANDA
# ==========================================================

def calculate_demand(
    product: Product,
    current_date: date,
    rng: random.Random
) -> Tuple[int, bool]:

    weekday_factor = WEEKDAY_FACTORS[current_date.weekday()]

    month_factor = MONTH_FACTORS[current_date.month]

    promotion = rng.random() < 0.08

    promotion_factor = 1.35 if promotion else 1.0

    random_factor = rng.gauss(1.0, 0.18)

    expected_demand = (
        product.base_daily_demand
        * weekday_factor
        * month_factor
        * promotion_factor
        * random_factor
    )

    demand = max(0, round(expected_demand))

    return demand, promotion


# ==========================================================
# 4. GERACAO DAS MOVIMENTACOES
# ==========================================================

def generate_data(
    days: int = 90,
    start_date: date = date(2026, 1, 1),
    seed: int = 42
) -> List[Dict]:

    if days <= 0:
        raise ValueError("O numero de dias deve ser positivo.")

    rng = random.Random(seed)

    records = []

    for product in PRODUCTS:

        stock = product.initial_stock

        pending_deliveries = {}

        reorder_point = round(
            product.base_daily_demand
            * product.lead_time_days
            * 1.2
        )

        target_stock = round(
            product.base_daily_demand
            * (product.lead_time_days + 10)
        )

        for day_number in range(days):

            current_date = start_date + timedelta(
                days=day_number
            )

            opening_stock = stock

            # Recebimento de pedidos anteriores
            inbound_units = pending_deliveries.pop(
                current_date, 0
            )

            stock += inbound_units

            # Demanda diaria
            demand, promotion = calculate_demand(
                product,
                current_date,
                rng
            )

            # Vendas limitadas pelo estoque disponivel
            units_sold = min(demand, stock)

            lost_sales = demand - units_sold

            stock -= units_sold

            closing_stock = stock

            # Quantidade ainda aguardando recebimento
            outstanding = sum(
                pending_deliveries.values()
            )

            inventory_position = (
                closing_stock + outstanding
            )

            order_placed = 0

            # Politica simplificada de reposicao
            if inventory_position <= reorder_point:

                order_placed = max(
                    0,
                    target_stock - inventory_position
                )

                if order_placed > 0:

                    arrival_date = (
                        current_date
                        + timedelta(
                            days=product.lead_time_days
                        )
                    )

                    pending_deliveries[arrival_date] = (
                        pending_deliveries.get(
                            arrival_date, 0
                        ) + order_placed
                    )

            # Registro da movimentacao
            record = {
                "date": current_date.isoformat(),
                "sku": product.sku,
                "product": product.name,
                "category": product.category,
                "unit_price": product.unit_price,
                "promotion": promotion,
                "demand_units": demand,
                "units_sold": units_sold,
                "lost_sales_units": lost_sales,
                "opening_stock": opening_stock,
                "inbound_units": inbound_units,
                "closing_stock": closing_stock,
                "lead_time_days": product.lead_time_days,
                "order_placed_units": order_placed,
                "stockout": lost_sales > 0
            }

            records.append(record)

    return records


# ==========================================================
# 5. EXPORTACAO DOS DADOS PARA CSV
# ==========================================================

def export_csv(
    records: List[Dict],
    output_path: Path
) -> None:

    if not records:
        raise ValueError("Nao existem registros para exportar.")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = list(records[0].keys())

    with output_path.open(
        mode="w",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(records)


# ==========================================================
# 6. EXECUCAO PELO TERMINAL
# ==========================================================

def main():

    parser = argparse.ArgumentParser(
        description="Gerador de dados sinteticos do Smart Supply AI"
    )

    parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="Quantidade de dias simulados"
    )

    parser.add_argument(
        "--start-date",
        type=date.fromisoformat,
        default=date(2026, 1, 1),
        help="Data inicial no formato AAAA-MM-DD"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semente para reproducao dos dados"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/movimentacoes_estoque.csv"),
        help="Caminho do arquivo CSV"
    )

    args = parser.parse_args()

    records = generate_data(
        days=args.days,
        start_date=args.start_date,
        seed=args.seed
    )

    export_csv(
        records=records,
        output_path=args.output
    )

    print("\nSMART SUPPLY AI")
    print("------------------------------")
    print("Geracao concluida!")
    print("Produtos:", len(PRODUCTS))
    print("Dias simulados:", args.days)
    print("Registros gerados:", len(records))
    print("Arquivo:", args.output)


if __name__ == "__main__":
    main()
