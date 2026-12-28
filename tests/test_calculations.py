
import pytest

from core.calculations import (
    calculate_fuel_cost,
    calculate_daily_result
)


class TestCalculateFuelCost:

    def test_calculate_fuel_cost_correctly(self):
        result = calculate_fuel_cost(
            km_driven=100,
            consumption=10,
            fuel_price=6
        )

        assert result["liters_used"] == pytest.approx(10)
        assert result["fuel_cost"] == pytest.approx(60)

    def test_zero_distance(self):
        result = calculate_fuel_cost(0, 10, 6)

        assert result["liters_used"] == 0
        assert result["fuel_cost"] == 0

    @pytest.mark.parametrize(
        "km, consumption, price",
        [
            (-10, 10, 6),
            (100, 0, 6),
            (100, -10, 6),
            (100, 10, -6),
        ]
    )
    def test_invalid_values(self, km, consumption, price):
        with pytest.raises(ValueError):
            calculate_fuel_cost(km, consumption, price)


class TestCalculateDailyResult:

    def test_calculate_daily_result_correctly(self):
        result = calculate_daily_result(
            gross_income=200,
            km_driven=100,
            consumption=10,
            fuel_price=6,
            other_expenses=20
        )

        assert result["gross_income"] == 200
        assert result["liters_used"] == pytest.approx(10)
        assert result["fuel_cost"] == pytest.approx(60)
        assert result["maintenance_cost"] == 0
        assert result["wear_cost"] == 0
        assert result["other_expenses"] == 20
        assert result["total_expenses"] == pytest.approx(80)
        assert result["net_income"] == pytest.approx(120)
        assert result["cost_per_km"] == pytest.approx(0.60)
        assert result["total_cost_per_km"] == pytest.approx(0.80)
        assert result["income_per_km"] == pytest.approx(1.20)

    def test_daily_result_with_loss(self):
        result = calculate_daily_result(
            gross_income=50,
            km_driven=100,
            consumption=10,
            fuel_price=6,
            other_expenses=20
        )

        assert result["net_income"] == pytest.approx(-30)

    def test_zero_distance(self):
        result = calculate_daily_result(
            gross_income=100,
            km_driven=0,
            consumption=10,
            fuel_price=6
        )

        assert result["cost_per_km"] == 0
        assert result["total_cost_per_km"] == 0
        assert result["income_per_km"] == 0

    def test_maintenance_and_wear_calculation(self):
        result = calculate_daily_result(
            gross_income=200,
            km_driven=100,
            consumption=10,
            fuel_price=6,
            other_expenses=20,
            maintenance_per_km=0.10,
            wear_per_km=0.05
        )

        assert result["fuel_cost"] == pytest.approx(60)
        assert result["maintenance_cost"] == pytest.approx(10)
        assert result["wear_cost"] == pytest.approx(5)
        assert result["total_expenses"] == pytest.approx(95)
        assert result["net_income"] == pytest.approx(105)
        assert result["total_cost_per_km"] == pytest.approx(0.95)
        assert result["income_per_km"] == pytest.approx(1.05)

    def test_maintenance_and_wear_with_zero_distance(self):
        result = calculate_daily_result(
            gross_income=100,
            km_driven=0,
            consumption=10,
            fuel_price=6,
            maintenance_per_km=0.10,
            wear_per_km=0.05
        )

        assert result["maintenance_cost"] == 0
        assert result["wear_cost"] == 0
        assert result["total_cost_per_km"] == 0

    @pytest.mark.parametrize(
        "gross_income, other_expenses",
        [
            (-100, 0),
            (100, -20),
            (-100, -20),
        ]
    )
    def test_invalid_financial_values(self, gross_income, other_expenses):
        with pytest.raises(ValueError):
            calculate_daily_result(
                gross_income=gross_income,
                km_driven=100,
                consumption=10,
                fuel_price=6,
                other_expenses=other_expenses
            )

    @pytest.mark.parametrize(
        "maintenance, wear",
        [
            (-0.10, 0),
            (0, -0.05),
            (-0.10, -0.05),
        ]
    )
    def test_invalid_operational_costs(self, maintenance, wear):
        with pytest.raises(ValueError):
            calculate_daily_result(
                gross_income=200,
                km_driven=100,
                consumption=10,
                fuel_price=6,
                maintenance_per_km=maintenance,
                wear_per_km=wear
            )
