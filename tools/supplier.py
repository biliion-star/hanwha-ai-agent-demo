def check_suppliers(order_quantity, suppliers):
    results = []

    for supplier in suppliers:
        results.append({
            "supplier": supplier["name"],
            "order_quantity": order_quantity,
            "unit_price": supplier["unit_price"],
            "available_quantity": supplier["available_quantity"],
            "average_lead_time": supplier["lead_time"],
            "quantity_available": supplier["available_quantity"] >= order_quantity
        })

    return results