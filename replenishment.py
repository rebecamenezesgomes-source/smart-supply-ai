def calculate_reorder_point(
    average_daily_demand,
    lead_time_days,
    safety_factor=0.2
):
    if average_daily_demand < 0:
        raise ValueError("A demanda não pode ser negativa.")

    if lead_time_days < 0:
        raise ValueError("O lead time não pode ser negativo.")

    if safety_factor < 0:
        raise ValueError("O fator de segurança não pode ser negativo.")

    lead_time_demand = (
        average_daily_demand * lead_time_days
    )

    safety_stock = (
        lead_time_demand * safety_factor
    )

    return round(lead_time_demand + safety_stock)
