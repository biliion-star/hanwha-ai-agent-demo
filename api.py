from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path

from agent import run_agent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 메인 페이지
@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "index.html")


# AI Agent 분석
@app.post("/analyze")
def analyze(data: dict):

    result = run_agent(
        production_plan=data.get("production_plan", 1000),
        material_per_product=data.get("material_per_product", 2),
        current_inventory=data.get("current_inventory", 1200),
        safety_stock=data.get("safety_stock", 300),
        suppliers=data.get(
            "suppliers",
            [
                {
                    "name": "테스트업체A",
                    "unit_price": 10000,
                    "available_quantity": 5000,
                    "lead_time": 7
                },
                {
                    "name": "테스트업체B",
                    "unit_price": 8000,
                    "available_quantity": 1500,
                    "lead_time": 3
                },
                {
                    "name": "테스트업체C",
                    "unit_price": 7000,
                    "available_quantity": 10000,
                    "lead_time": 10
                }
            ]
        )
    )

    return {
        "result": result
    }