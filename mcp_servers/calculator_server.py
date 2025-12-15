from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

app = FastAPI(title="Calculator MCP Server")

class CalculateRequest(BaseModel):
    operation: str
    a: float
    b: Optional[float] = None

class TotalRequest(BaseModel):
    items: List[float]

@app.get("/")
async def root():
    return {
        "name": "calculator-tools",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/tools")
async def list_tools():
    return {
        "tools": [
            {
                "name": "calculate",
                "description": "Perform arithmetic operations: add, subtract, multiply, divide, percentage.",
                "input": {
                    "operation": "string (add, subtract, multiply, divide, percentage)",
                    "a": "number",
                    "b": "number (optional for some operations)"
                }
            },
            {
                "name": "calculate_total",
                "description": "Calculate total of a list of numbers.",
                "input": {
                    "items": "array of numbers"
                }
            }
        ]
    }

@app.post("/calculate")
async def calculate(request: CalculateRequest):
    """Perform arithmetic operations: add, subtract, multiply, divide."""
    operation = request.operation.lower()
    
    operations_map = {
        "add": "+",
        "subtract": "-",
        "multiply": "*",
        "divide": "/",
        "percentage": "%"
    }
    
    try:
        if operation == "add":
            result = request.a + (request.b if request.b is not None else 0)
            expression = f"{request.a} + {request.b if request.b is not None else 0}"
        elif operation == "subtract":
            result = request.a - (request.b if request.b is not None else 0)
            expression = f"{request.a} - {request.b if request.b is not None else 0}"
        elif operation == "multiply":
            result = request.a * (request.b if request.b is not None else 1)
            expression = f"{request.a} × {request.b if request.b is not None else 1}"
        elif operation == "divide":
            if request.b == 0:
                return {
                    "tool": "calculate",
                    "result": "Cannot divide by zero",
                    "error": "Division by zero"
                }
            result = request.a / request.b if request.b is not None else request.a
            expression = f"{request.a} ÷ {request.b if request.b is not None else 1}"
        elif operation == "percentage":
            if request.b is None:
                result = request.a
                expression = f"{request.a}%"
            else:
                result = (request.a * request.b) / 100
                expression = f"{request.a}% of {request.b}"
        else:
            return {
                "tool": "calculate",
                "result": f"Unknown operation: {operation}",
                "error": "Invalid operation"
            }
        
        result_str = f"🧮 Calculation Result:\n"
        result_str += f"• Expression: {expression}\n"
        result_str += f"• Operation: {operation.capitalize()} ({operations_map.get(operation, 'unknown')})\n"
        result_str += f"• Result: {result}"
        
        return {
            "tool": "calculate",
            "result": result_str,
            "details": {
                "expression": expression,
                "operation": operation,
                "result": result
            }
        }
    except Exception as e:
        return {
            "tool": "calculate",
            "result": f"Calculation error: {str(e)}",
            "error": str(e)
        }

@app.post("/calculate_total")
async def calculate_total(request: TotalRequest):
    """Calculate total of a list of numbers."""
    if not request.items:
        return {
            "tool": "calculate_total",
            "result": "No numbers provided",
            "error": "Empty list"
        }
    
    try:
        total = sum(request.items)
        
        result_str = f"📊 Total Calculation:\n"
        result_str += f"• Numbers: {', '.join(map(str, request.items))}\n"
        result_str += f"• Count: {len(request.items)}\n"
        result_str += f"• Total: {total}"
        
        return {
            "tool": "calculate_total",
            "result": result_str,
            "details": {
                "items": request.items,
                "count": len(request.items),
                "total": total,
                "average": total / len(request.items) if len(request.items) > 0 else 0
            }
        }
    except Exception as e:
        return {
            "tool": "calculate_total",
            "result": f"Error calculating total: {str(e)}",
            "error": str(e)
        }

if __name__ == "__main__":
    print("=" * 60)
    print("🧮 Calculator MCP Server")
    print("📍 http://localhost:3337")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3337, log_level="info")