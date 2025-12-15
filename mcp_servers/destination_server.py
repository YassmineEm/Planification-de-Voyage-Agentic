from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Destination Search MCP Server")

class DestinationRequest(BaseModel):
    destination: str

@app.get("/")
async def root():
    return {
        "name": "destination-tools",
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
                "name": "search_destination",
                "description": "Retrieve tourist attractions, landmarks, and activities for a given destination.",
                "input": {
                    "destination": "string"
                }
            }
        ]
    }

@app.post("/search_destination")
async def search_destination(request: DestinationRequest):
    """Retrieve tourist attractions, landmarks, and activities for a given destination."""
    
    destinations_info = {
        "barcelona": {
            "attractions": ["Sagrada Familia", "Park Güell", "La Rambla", "Gothic Quarter", "Casa Batlló"],
            "activities": ["Visit Gaudí's masterpieces", "Tapas tour", "Beach day at Barceloneta", "Montjuïc cable car"],
            "tips": ["Buy tickets in advance for major attractions", "Try paella in local restaurants"],
            "description": "Cosmopolitan city known for architecture, beaches, and vibrant culture."
        },
        "paris": {
            "attractions": ["Eiffel Tower", "Louvre Museum", "Notre-Dame", "Montmartre", "Champs-Élysées"],
            "activities": ["Seine River cruise", "Visit art museums", "Café hopping", "Shopping in Le Marais"],
            "tips": ["Get a museum pass for multiple entries", "Avoid tourist trap restaurants"],
            "description": "Romantic city famous for art, fashion, and gastronomy."
        },
        "tokyo": {
            "attractions": ["Shibuya Crossing", "Tokyo Skytree", "Senso-ji Temple", "Meiji Shrine", "Akihabara"],
            "activities": ["Sushi making class", "Visit teamLab Planets", "Harajuku fashion district", "Onsen experience"],
            "tips": ["Get a Suica card for transportation", "Try convenience store food"],
            "description": "High-tech metropolis blending tradition and modernity."
        },
        "rome": {
            "attractions": ["Colosseum", "Roman Forum", "Vatican City", "Trevi Fountain", "Pantheon"],
            "activities": ["Historical walking tour", "Pasta making class", "Visit Trastevere district"],
            "tips": ["Book Colosseum tickets online", "Try authentic gelato"],
            "description": "Eternal city with ancient ruins and rich history."
        }
    }
    
    dest_lower = request.destination.lower()
    if dest_lower in destinations_info:
        info = destinations_info[dest_lower]
        result = f"""Destination: {request.destination.title()}

🏛️ Main Attractions: {', '.join(info['attractions'][:3])}
🎯 Suggested Activities: {', '.join(info['activities'][:3])}
💡 Travel Tips: {', '.join(info['tips'])}
📝 Description: {info['description']}

Other attractions: {', '.join(info['attractions'][3:]) if len(info['attractions']) > 3 else 'None listed'}"""
        return {
            "tool": "search_destination",
            "result": result,
            "details": info
        }
    else:
        result = f"""Information for {request.destination}:

🌍 General Information:
• Popular attractions include historical sites, museums, and local landmarks
• Try local cuisine and cultural experiences
• Consider visiting city centers, markets, and parks

💡 Recommendations:
• Research specific attractions for your destination
• Check local events and festivals
• Consider guided tours for better experience"""
        return {
            "tool": "search_destination",
            "result": result,
            "details": {"note": "Generic information for unknown destination"}
        }

if __name__ == "__main__":
    print("=" * 60)
    print("📍 Destination Search MCP Server")
    print("📍 http://localhost:3334")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=3334, log_level="info")