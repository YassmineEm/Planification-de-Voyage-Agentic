from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Budget Calculator MCP Server")

# Request models
class EstimateBudgetRequest(BaseModel):
    destination: str
    days: int

class DailyBudgetRequest(BaseModel):
    total_budget: float
    days: int

@app.get("/")
async def root():
    return {
        "name": "budget-tools",
        "version": "1.0.0",
        "status": "running",
        "endpoints": ["/estimate_budget", "/calculate_daily_budget", "/tools", "/health"]
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/tools")
async def list_tools():
    return {
        "tools": [
            {
                "name": "estimate_budget",
                "description": "Estimate travel budget in USD based on destination and number of days.",
                "input": {
                    "destination": "string",
                    "days": "integer"
                }
            },
            {
                "name": "calculate_daily_budget",
                "description": "Calculate daily budget from total budget.",
                "input": {
                    "total_budget": "number",
                    "days": "integer"
                }
            }
        ]
    }

@app.post("/estimate_budget")
async def estimate_budget(request: EstimateBudgetRequest):
    """Estimate travel budget in USD based on destination and number of days."""
    base_costs = {
        "barcelona": 150,
        "paris": 180,
        "tokyo": 200,
        "new york": 250,
        "rome": 160,
        "london": 190,
        "bali": 120,
        "default": 100
    }
    
    dest_lower = request.destination.lower()
    daily_cost = base_costs.get(dest_lower, base_costs["default"])
    total_budget = daily_cost * request.days
    
    return {
        "tool": "estimate_budget",
        "result": total_budget,
        "details": {
            "destination": request.destination,
            "days": request.days,
            "daily_cost_usd": daily_cost,
            "total_cost_usd": total_budget,
            "currency": "USD"
        }
    }

@app.post("/calculate_daily_budget")
async def calculate_daily_budget(request: DailyBudgetRequest):
    """Calculate daily budget from total budget."""
    if request.days <= 0:
        return {
            "tool": "calculate_daily_budget",
            "result": 0,
            "error": "Days must be greater than 0"
        }
    
    daily_budget = request.total_budget / request.days
    
    return {
        "tool": "calculate_daily_budget",
        "result": daily_budget,
        "details": {
            "total_budget": request.total_budget,
            "days": request.days,
            "daily_budget": daily_budget
        }
    }

if __name__ == "__main__":
    print("=" * 60)
    print("💰 Budget Calculator MCP Server")
    print("📍 http://localhost:3333")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3333, log_level="info")