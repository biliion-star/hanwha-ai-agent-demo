def generate_purchase_order_draft(
    supplier,
    item_name,
    order_quantity,
    lead_time
):
    return {
        "status": "승인 대기",
        "supplier": supplier,
        "item_name": item_name,
        "order_quantity": order_quantity,
        "lead_time": lead_time,
        "message": "발주서 초안이 생성되었습니다. 실제 발주는 담당자 승인이 필요합니다."
    }