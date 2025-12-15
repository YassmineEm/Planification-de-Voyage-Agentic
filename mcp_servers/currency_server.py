from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Currency Converter MCP Server")

class ConvertRequest(BaseModel):
    amount: float
    from_currency: str = "USD"
    to_currency: str = "EUR"

class RateRequest(BaseModel):
    from_currency: str = "USD"
    to_currency: str = "EUR"

@app.get("/")
async def root():
    return {
        "name": "currency-tools",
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
                "name": "convert_currency",
                "description": "Convert amount from one currency to another using approximate exchange rates.",
                "input": {
                    "amount": "number",
                    "from_currency": "string (optional, default: USD)",
                    "to_currency": "string (optional, default: EUR)"
                }
            },
            {
                "name": "get_exchange_rate",
                "description": "Get current exchange rate between two currencies.",
                "input": {
                    "from_currency": "string (optional, default: USD)",
                    "to_currency": "string (optional, default: EUR)"
                }
            }
        ]
    }

@app.post("/convert_currency")
async def convert_currency(request: ConvertRequest):
    """Convert amount from one currency to another using approximate exchange rates."""
    
    exchange_rates = {
        "USD": {"EUR": 0.92, "GBP": 0.79, "JPY": 148, "USD": 1.0},
        "EUR": {"USD": 1.09, "GBP": 0.86, "JPY": 161, "EUR": 1.0},
        "GBP": {"USD": 1.27, "EUR": 1.16, "JPY": 187, "GBP": 1.0},
        "JPY": {"USD": 0.0068, "EUR": 0.0062, "GBP": 0.0053, "JPY": 1.0}
    }
    
    from_upper = request.from_currency.upper()
    to_upper = request.to_currency.upper()
    
    if from_upper in exchange_rates and to_upper in exchange_rates[from_upper]:
        rate = exchange_rates[from_upper][to_upper]
        converted = request.amount * rate
        
        result = f"💱 Currency Conversion:\n"
        result += f"• {request.amount} {from_upper} = {converted:.2f} {to_upper}\n"
        result += f"• Exchange Rate: 1 {from_upper} = {rate:.4f} {to_upper}\n"
        result += f"• (Approximate rates - for informational purposes only)"
        
        return {
            "tool": "convert_currency",
            "result": result,
            "details": {
                "amount": request.amount,
                "from_currency": from_upper,
                "to_currency": to_upper,
                "rate": rate,
                "converted_amount": converted
            }
        }
    else:
        result = f"Cannot convert from {request.from_currency} to {request.to_currency}.\n"
        result += f"Supported currencies: USD, EUR, GBP, JPY."
        return {
            "tool": "convert_currency",
            "result": result,
            "error": "Unsupported currency pair"
        }

@app.post("/get_exchange_rate")
async def get_exchange_rate(request: RateRequest):
    """Get current exchange rate between two currencies."""
    exchange_rates = {
        "USD": {"EUR": 0.92, "GBP": 0.79, "JPY": 148, "USD": 1.0},
        "EUR": {"USD": 1.09, "GBP": 0.86, "JPY": 161, "EUR": 1.0},
        "GBP": {"USD": 1.27, "EUR": 1.16, "JPY": 187, "GBP": 1.0},
        "JPY": {"USD": 0.0068, "EUR": 0.0062, "GBP": 0.0053, "JPY": 1.0}
    }
    
    from_upper = request.from_currency.upper()
    to_upper = request.to_currency.upper()
    
    if from_upper in exchange_rates and to_upper in exchange_rates[from_upper]:
        rate = exchange_rates[from_upper][to_upper]
        
        result = f"📊 Exchange Rate:\n"
        result += f"• 1 {from_upper} = {rate:.4f} {to_upper}\n"
        result += f"• 1 {to_upper} = {1/rate:.4f} {from_upper}\n"
        result += f"• (Approximate rate - for informational purposes only)"
        
        return {
            "tool": "get_exchange_rate",
            "result": result,
            "details": {
                "from_currency": from_upper,
                "to_currency": to_upper,
                "rate": rate,
                "inverse_rate": 1/rate
            }
        }
    else:
        return {
            "tool": "get_exchange_rate",
            "result": f"Rate not available for {from_upper} to {to_upper}",
            "details": {"supported_currencies": ["USD", "EUR", "GBP", "JPY"]}
        }

if __name__ == "__main__":
    print("=" * 60)
    print("💱 Currency Converter MCP Server")
    print("📍 http://localhost:3336")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3336, log_level="info")