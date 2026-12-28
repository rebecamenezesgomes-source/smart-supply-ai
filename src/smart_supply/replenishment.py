
def calculate_reorder_point(
    average_daily_demand,
    lead_time_days,
    safety_factor=0.2
):
    """
    Calcula o ponto de reposição do estoque.

    Args:
        average_daily_demand (float): Demanda média diária.
        lead_time_days (int): Prazo de reposição em dias.
        safety_factor (float): Margem percentual de segurança.

    Returns:
        int: Quantidade mínima para iniciar reposição.
    """

    if average_daily_demand < 0:
        raise ValueError("A demanda diária não pode ser negativa.")

    if lead_time_days < 0:
        raise ValueError("O lead time não pode ser negativo.")

    if safety_factor < 0:
        raise ValueError("O fator de segurança não pode ser negativo.")

    reorder_point = (
        average_daily_demand
        * lead_time_days
        * (1 + safety_factor)
    )

    return round(reorder_point)
