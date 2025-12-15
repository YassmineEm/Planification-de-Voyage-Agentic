from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import uvicorn

app = FastAPI(title="Weather Forecast MCP Server")

class WeatherRequest(BaseModel):
    destination: str
    month: str = None

@app.get("/")
async def root():
    return {
        "name": "weather-tools",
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
                "name": "get_weather_forecast",
                "description": "Get typical weather conditions for a destination. If month is provided, give specific forecast.",
                "input": {
                    "destination": "string",
                    "month": "string (optional)"
                }
            }
        ]
    }

@app.post("/get_weather_forecast")
async def get_weather_forecast(request: WeatherRequest):
    """Get typical weather conditions for a destination. If month is provided, give specific forecast."""
    
    weather_data = {
        "barcelona": {
            "spring": "Mild temperatures (15-20°C), occasional rain",
            "summer": "Hot and sunny (25-30°C), perfect for beach",
            "autumn": "Warm (18-23°C), ideal for sightseeing",
            "winter": "Cool (8-15°C), rarely snows",
            "best_season": "Spring (April-June) or Autumn (September-October)",
            "packing_tips": ["Light clothing", "Sunglasses", "Comfortable shoes", "Light jacket for evenings"]
        },
        "paris": {
            "spring": "Cool to mild (10-18°C), frequent showers",
            "summer": "Warm (20-25°C), occasionally hot",
            "autumn": "Cool (10-16°C), colorful foliage",
            "winter": "Cold (2-8°C), chance of snow",
            "best_season": "Spring (April-June)",
            "packing_tips": ["Umbrella", "Layered clothing", "Waterproof jacket", "Comfortable walking shoes"]
        },
        "tokyo": {
            "spring": "Mild (12-20°C), cherry blossom season (March-April)",
            "summer": "Hot and humid (25-30°C), rainy season in June",
            "autumn": "Cool (15-20°C), clear skies",
            "winter": "Cold (2-10°C), dry with occasional snow",
            "best_season": "Spring (March-April) for cherry blossoms or Autumn (October-November)",
            "packing_tips": ["Light clothing for summer", "Warm layers for winter", "Umbrella for rainy season", "Comfortable shoes"]
        },
        "rome": {
            "spring": "Mild to warm (15-22°C), pleasant",
            "summer": "Hot (25-32°C), dry",
            "autumn": "Mild (16-24°C), occasional rain",
            "winter": "Cool (5-12°C), relatively mild",
            "best_season": "Spring (April-June) or Autumn (September-October)",
            "packing_tips": ["Sun protection", "Light clothing", "Comfortable sandals", "Light sweater for evenings"]
        }
    }
    
    dest_lower = request.destination.lower()
    if dest_lower in weather_data:
        data = weather_data[dest_lower]
        
        if request.month:
            month = request.month.lower()
            if month in ["dec", "jan", "feb", "december", "january", "february"]:
                season = "winter"
            elif month in ["mar", "apr", "may", "march", "april", "may"]:
                season = "spring"
            elif month in ["jun", "jul", "aug", "june", "july", "august"]:
                season = "summer"
            else:
                season = "autumn"
            
            forecast = f"Weather forecast for {request.destination.title()} in {month.capitalize()}:\n"
            forecast += f"• Season: {season.capitalize()}\n"
            forecast += f"• Conditions: {data.get(season, 'Mild conditions')}\n"
            forecast += f"• Best time to visit: {data.get('best_season', 'Spring or Autumn')}"
        else:
            forecast = f"🌤️ Typical Weather in {request.destination.title()}:\n\n"
            for season, desc in data.items():
                if season not in ["best_season", "packing_tips"]:
                    forecast += f"• {season.capitalize()}: {desc}\n"
        
        forecast += f"\n🎒 Packing Tips:\n"
        for tip in data.get("packing_tips", ["Check weather forecast before packing"]):
            forecast += f"• {tip}\n"
        
        return {
            "tool": "get_weather_forecast",
            "result": forecast,
            "details": {
                "destination": request.destination,
                "month": request.month,
                "best_season": data.get("best_season", "Spring or Autumn")
            }
        }
    else:
        result = f"""Weather information for {request.destination}:

🌍 General Climate Advice:
• Check local weather forecast before traveling
• Pack layers for variable temperatures
• Consider seasonal patterns

💡 Recommendations:
• Research typical climate for your travel dates
• Prepare for possible rain or temperature changes
• Pack appropriate footwear for your activities"""
        return {
            "tool": "get_weather_forecast",
            "result": result,
            "details": {"note": "Generic weather advice for unknown destination"}
        }

if __name__ == "__main__":
    print("=" * 60)
    print("🌤️ Weather Forecast MCP Server")
    print("📍 http://localhost:3335")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3335, log_level="info")