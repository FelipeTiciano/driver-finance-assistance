
def calculate_fuel_cost(km_driven, consumption, fuel_price):
    """
    Calcula o consumo de combustível e seu custo.
    """
    if consumption <= 0 or fuel_price < 0 or km_driven < 0:
        raise ValueError("Valores inválidos para o cálculo.")

    liters_used = km_driven / consumption
    fuel_cost = liters_used * fuel_price

    return {
        "liters_used": liters_used,
        "fuel_cost": fuel_cost
    }


def calculate_daily_result(gross_income, km_driven, consumption,
                           fuel_price, other_expenses=0):
    """
    Calcula o resultado financeiro da diária.
    """

    if gross_income < 0 or other_expenses < 0:
        raise ValueError("Os valores financeiros não podem ser negativos.")

    fuel = calculate_fuel_cost(
        km_driven,
        consumption,
        fuel_price
    )

    total_expenses = fuel["fuel_cost"] + other_expenses
    net_income = gross_income - total_expenses

    return {
        "gross_income": gross_income,
        "km_driven": km_driven,
        "liters_used": fuel["liters_used"],
        "fuel_cost": fuel["fuel_cost"],
        "other_expenses": other_expenses,
        "total_expenses": total_expenses,
        "net_income": net_income,
        "cost_per_km": fuel["fuel_cost"] / km_driven if km_driven > 0 else 0,
        "income_per_km": net_income / km_driven if km_driven > 0 else 0
    }
