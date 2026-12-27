from decimal import Decimal, ROUND_HALF_UP


def calculate_delivery_charge(base_charge, additional_per_kg, weight):

    total = base_charge + (additional_per_kg * weight)

    return total.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )