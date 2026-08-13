import json
import traceback
from google import genai

from tools.calculator import calculate_order_quantity, calculate_roi
from tools.supplier import check_suppliers
from tools.purchase_order import generate_purchase_order_draft

client = genai.Client()


def run_agent(
    production_plan,
    material_per_product,
    current_inventory,
    safety_stock,
    suppliers,
    monthly_orders=100,
    minutes_per_order=20,
    automation_rate=0.7,
    hourly_labor_cost=15000,
    setup_cost=10000000,
    monthly_operation_cost=500000
):
    print("=== AI Agent 시작 ===")

    order_result = calculate_order_quantity(
        production_plan=production_plan,
        material_per_product=material_per_product,
        current_inventory=current_inventory,
        safety_stock=safety_stock
    )

    print("발주량 계산 결과:", order_result)

    order_quantity = order_result["order_quantity"]

    supplier_result = check_suppliers(
        order_quantity=order_quantity,
        suppliers=suppliers
    )

    print("공급업체 확인 결과:", supplier_result)

    available_suppliers = [
        supplier
        for supplier in supplier_result
        if supplier["quantity_available"]
    ]

    if not available_suppliers:
        supplier_choice = None
        purchase_order_result = {
            "status": "생성 불가",
            "message": "필요한 수량을 공급할 수 있는 업체가 없습니다."
        }
    else:
        supplier_choice = min(
            available_suppliers,
            key=lambda x: (
                x["unit_price"],
                x["average_lead_time"]
            )
        )

        purchase_order_result = generate_purchase_order_draft(
            supplier=supplier_choice["supplier"],
            item_name="생산용 자재",
            order_quantity=order_quantity,
            lead_time=supplier_choice["average_lead_time"]
        )

    print("선정 업체:", supplier_choice)
    print("발주서 초안:", purchase_order_result)

    roi_result = calculate_roi(
        monthly_orders=monthly_orders,
        minutes_per_order=minutes_per_order,
        automation_rate=automation_rate,
        hourly_labor_cost=hourly_labor_cost,
        setup_cost=setup_cost,
        monthly_operation_cost=monthly_operation_cost
    )

    print("ROI 결과:", roi_result)

    final_input = f"""
당신은 생산관리 AI Agent이다.

아래는 Python Tool을 통해 실제 계산한 결과다.
이 결과를 임의로 변경하지 말고 한국어 최종 보고서를 작성하라.

[생산 데이터]
생산계획: {production_plan}개
제품 1개당 자재: {material_per_product}개
현재 재고: {current_inventory}개
안전재고: {safety_stock}개

[발주량 계산 결과]
{json.dumps(order_result, ensure_ascii=False)}

[공급업체 비교 결과]
{json.dumps(supplier_result, ensure_ascii=False)}

[선정 업체]
{json.dumps(supplier_choice, ensure_ascii=False)}

[발주서 초안]
{json.dumps(purchase_order_result, ensure_ascii=False)}

[ROI 결과]
{json.dumps(roi_result, ensure_ascii=False)}

다음 형식으로 최종 결과를 작성하라.

1. 자재 발주 분석
2. 추천 공급업체
3. 추천 이유
4. 발주서 초안
5. AI Agent 도입 비용 효과
6. 최종 승인 필요 여부

반드시 명시할 것:
실제 발주는 실행되지 않았으며 최종 발주는 담당자 승인이 필요하다.

계산값은 위 Python Tool 결과를 그대로 사용하라.
"""

    final_response = None
    final_text = None

    try:
        final_response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=final_input
        )
        final_text = final_response.text

    except Exception as e:
        print("=== Gemini 호출 중 예외 발생 ===")
        traceback.print_exc()
        final_text = f"[AI 리포트 생성 실패] {type(e).__name__}: {e}"

    if not final_text:
        finish_reason = None
        try:
            finish_reason = final_response.candidates[0].finish_reason
        except Exception:
            pass
        print(f"=== Gemini 응답에 텍스트가 없습니다 (finish_reason={finish_reason}) ===")
        final_text = f"[AI 리포트 없음] finish_reason={finish_reason}"

    print("=== 최종 Agent 결과 ===")
    print(final_text)

    return {
        "order_result": order_result,
        "supplier_result": supplier_result,
        "supplier_choice": supplier_choice,
        "purchase_order": purchase_order_result,
        "roi_result": roi_result,
        "report": final_text
    }