def calculate_order_quantity(
    production_plan,
    material_per_product,
    current_inventory,
    safety_stock
):
    required_material = production_plan * material_per_product
    usable_inventory = current_inventory - safety_stock
    order_quantity = required_material - usable_inventory

    if order_quantity < 0:
        order_quantity = 0

    return {
        "required_material": required_material,
        "usable_inventory": usable_inventory,
        "order_quantity": order_quantity
    }


def calculate_roi(
    monthly_orders,
    minutes_per_order,
    automation_rate,
    hourly_labor_cost,
    setup_cost,
    monthly_operation_cost
):
    monthly_hours = monthly_orders * minutes_per_order / 60
    saved_hours = monthly_hours * automation_rate

    monthly_labor_saving = saved_hours * hourly_labor_cost
    annual_labor_saving = monthly_labor_saving * 12

    annual_operation_cost = monthly_operation_cost * 12
    first_year_cost = setup_cost + annual_operation_cost

    first_year_net_benefit = annual_labor_saving - first_year_cost

    return {
        "monthly_hours": monthly_hours,
        "saved_hours": saved_hours,
        "monthly_labor_saving": monthly_labor_saving,
        "annual_labor_saving": annual_labor_saving,
        "first_year_cost": first_year_cost,
        "first_year_net_benefit": first_year_net_benefit
    }