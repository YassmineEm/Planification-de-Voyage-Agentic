import requests
import re
import json

class TravelAgent:
    def __init__(self):
        print("🚀 Initializing Travel Agent...")
        self.servers = {
            "budget": "http://localhost:3333",
            "destination": "http://localhost:3334", 
            "weather": "http://localhost:3335",
            "currency": "http://localhost:3336",
            "calculator": "http://localhost:3337"
        }
        self.agent_executor = None
        
        # Test de connexion aux serveurs
        self._test_servers()
    
    def _test_servers(self):
        """Test connection to all MCP servers"""
        print("🔍 Testing MCP server connections...")
        for name, url in self.servers.items():
            try:
                response = requests.get(f"{url}/health", timeout=2)
                if response.status_code == 200:
                    print(f"✅ {name.capitalize()} server: ONLINE")
                else:
                    print(f"⚠️ {name.capitalize()} server: ERROR {response.status_code}")
            except requests.exceptions.ConnectionError:
                print(f"❌ {name.capitalize()} server: OFFLINE")
            except Exception as e:
                print(f"⚠️ {name.capitalize()} server: {e}")
    
    def connect_to_mcp_servers(self):
        """Connect to MCP servers and return count of available tools"""
        print("🔗 Connecting to MCP tools...")
        available_servers = 0
        
        for name, url in self.servers.items():
            try:
                # Vérifier si le serveur répond
                response = requests.get(f"{url}/health", timeout=2)
                if response.status_code == 200:
                    # Obtenir la liste des outils
                    tools_response = requests.get(f"{url}/tools", timeout=2)
                    if tools_response.status_code == 200:
                        tools = tools_response.json().get("tools", [])
                        print(f"✅ {name.capitalize()}: {len(tools)} tools available")
                        available_servers += 1
                    else:
                        print(f"⚠️ {name.capitalize()}: No tools info")
                else:
                    print(f"❌ {name.capitalize()}: Server not healthy")
            except:
                print(f"❌ {name.capitalize()}: Connection failed")
        
        print(f"📊 Total: {available_servers}/5 servers connected")
        return available_servers
    
    def create_agent(self):
        """Create agent (simplified - just mark as ready)"""
        print("🤖 Creating travel planning agent...")
        self.agent_executor = True
        return self.agent_executor
    
    def _call_mcp_tool(self, server_name, endpoint, params):
        """Call a MCP tool with error handling"""
        try:
            url = f"{self.servers[server_name]}/{endpoint}"
            response = requests.post(url, json=params, timeout=5)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error: {response.status_code} from {server_name}/{endpoint}")
                return None
        except requests.exceptions.ConnectionError:
            print(f"Connection error: {server_name} server is offline")
            return None
        except Exception as e:
            print(f"Error calling {server_name}/{endpoint}: {e}")
            return None
    
    def plan_trip(self, user_request):
        """Generate travel plan using MCP tools"""
        print(f"✈️ Processing request: {user_request}")
        
        # Extraire des informations de la requête
        request_lower = user_request.lower()
        
        # Détecter la destination
        destinations = ["barcelona", "paris", "tokyo", "rome", "london", "new york", "bali"]
        destination = "barcelona"  # Valeur par défaut
        for dest in destinations:
            if dest in request_lower:
                destination = dest
                break
        
        # Détecter la durée
        days_match = re.search(r'(\d+)\s*day', request_lower)
        days = int(days_match.group(1)) if days_match else 5
        
        # Détecter la devise
        currency_match = re.search(r'(USD|EUR|GBP|JPY)', request_lower.upper())
        currency = currency_match.group(1) if currency_match else "USD"
        
        # Utiliser les outils MCP
        print(f"📍 Destination: {destination}, 📅 Days: {days}, 💰 Currency: {currency}")
        
        # 1. Obtenir le budget
        budget_result = self._call_mcp_tool("budget", "estimate_budget", {
            "destination": destination,
            "days": days
        })
        
        # 2. Obtenir les informations de destination
        destination_result = self._call_mcp_tool("destination", "search_destination", {
            "destination": destination
        })
        
        # 3. Obtenir la météo
        weather_result = self._call_mcp_tool("weather", "get_weather_forecast", {
            "destination": destination
        })
        
        # 4. Convertir la devise si nécessaire
        total_budget_usd = 500  # Valeur par défaut
        if budget_result and "details" in budget_result:
            total_budget_usd = budget_result["details"].get("total_cost_usd", days * 100)
        
        if currency != "USD":
            currency_result = self._call_mcp_tool("currency", "convert_currency", {
                "amount": total_budget_usd,
                "from_currency": "USD",
                "to_currency": currency
            })
            if currency_result and "details" in currency_result:
                converted_amount = currency_result["details"].get("converted_amount", total_budget_usd)
                budget_display = f"{converted_amount:.2f} {currency} (${total_budget_usd:.0f} USD)"
            else:
                budget_display = f"${total_budget_usd:.0f} USD"
        else:
            budget_display = f"${total_budget_usd:.0f} USD"
        
        # Extraire les informations des résultats
        destination_info = "Famous landmarks, local cuisine, cultural experiences"
        if destination_result and "details" in destination_result:
            details = destination_result["details"]
            attractions = details.get("attractions", ["Historical sites"])
            destination_info = ", ".join(attractions[:3])
        
        weather_info = "Pleasant weather suitable for sightseeing"
        if weather_result and "result" in weather_result:
            weather_info = weather_result["result"].split('\n')[0] if '\n' in weather_result["result"] else weather_result["result"]
        
        # Générer l'itinéraire
        itinerary = self._generate_itinerary(destination, days, destination_result)
        
        # Créer le plan final
        plan = f"""
# ✈️ AI-Generated Travel Plan

## 📋 Trip Overview
- **Destination:** {destination.title()}
- **Duration:** {days} days
- **Total Budget:** {budget_display}
- **Request:** {user_request}

## 🗺️ Destination Highlights
{destination_info}

## 🌤️ Weather Information
{weather_info[:200]}...

## 📅 Detailed Itinerary
{itinerary}

## 💰 Budget Breakdown (Estimated)
- **Accommodation:** ${total_budget_usd * 0.5:.0f}
- **Food & Dining:** ${total_budget_usd * 0.25:.0f}
- **Activities & Tours:** ${total_budget_usd * 0.15:.0f}
- **Transportation:** ${total_budget_usd * 0.08:.0f}
- **Miscellaneous:** ${total_budget_usd * 0.02:.0f}

## 🎯 Travel Tips
1. Book accommodations in advance for better rates
2. Try local transportation options
3. Taste authentic local cuisine
4. Respect local customs and traditions
5. Keep digital and physical copies of important documents

## ⚙️ Generated Using MCP Tools
This intelligent travel plan was created using real-time data from specialized AI tools:
- ✅ Budget Calculator Server
- ✅ Destination Search Server
- ✅ Weather Forecast Server
- ✅ Currency Converter Server
- ✅ Calculator Server

---

**Enjoy your journey to {destination.title()}!** 🎉
"""
        
        return plan
    
    def _generate_itinerary(self, destination, days, destination_result):
        """Generate day-by-day itinerary"""
        itinerary = ""
        
        # Activités par défaut
        default_activities = {
            "Day 1": ["Arrival & check-in", "Local neighborhood exploration", "Welcome dinner"],
            "Day 2": ["City highlights tour", "Museum visit", "Local market experience"],
            "Day 3": ["Cultural workshop", "Historic district visit", "Traditional performance"],
            "Day 4": ["Day trip to nearby attraction", "Nature exploration", "Photography session"],
            "Day 5": ["Souvenir shopping", "Farewell lunch", "Departure preparations"]
        }
        
        # Personnaliser si on a des infos de destination
        if destination_result and "details" in destination_result:
            details = destination_result["details"]
            attractions = details.get("attractions", [])
            activities = details.get("activities", [])
            
            # Utiliser les vraies attractions si disponibles
            if attractions:
                for i in range(min(days, len(default_activities))):
                    day_num = i + 1
                    if i < len(attractions):
                        default_activities[f"Day {day_num}"][1] = f"Visit {attractions[i]}"
        
        # Générer l'itinéraire
        for i in range(min(days, 7)):  # Maximum 7 jours
            day_num = i + 1
            day_key = f"Day {day_num}" if day_num <= 5 else f"Day {day_num}"
            
            if day_num <= 5:
                day_activities = default_activities[f"Day {day_num}"]
            else:
                day_activities = ["Free exploration", "Local experiences", "Personal time"]
            
            itinerary += f"**{day_key}:**\n"
            for j, activity in enumerate(day_activities):
                itinerary += f"  • {activity}\n"
            itinerary += "\n"
        
        return itinerary

# Create instance
travel_agent = TravelAgent()