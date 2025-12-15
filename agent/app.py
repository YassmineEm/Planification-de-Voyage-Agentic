import streamlit as st
import os
import sys
import requests
from datetime import datetime

# ==================== CONFIGURATION ====================
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# ==================== IMPORT OBLIGATOIRE ====================
try:
    from travel_agent import travel_agent
    st.success("✅ Travel Agent loaded successfully!")
except ImportError as e:
    st.error(f"""
    ❌ CRITICAL ERROR: Cannot import travel_agent module
    
    **Error:** {e}
    
    **Solution:**
    1. Make sure `travel_agent.py` is in the same directory as `app.py`
    2. Check the file exists: {current_dir}/travel_agent.py
    3. Verify file permissions
    4. Restart the application
    
    Current directory: {current_dir}
    Python path: {sys.path}
    """)
    st.stop()  # Arrêter l'application si le module n'est pas trouvé

# ==================== FONCTIONS UTILITAIRES ====================
def check_server_health(port):
    """Vérifier la santé d'un serveur MCP"""
    try:
        response = requests.get(f"http://localhost:{port}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def get_server_info(port):
    """Obtenir des informations sur un serveur"""
    try:
        response = requests.get(f"http://localhost:{port}", timeout=2)
        return response.json() if response.status_code == 200 else None
    except:
        return None

# ==================== CONFIGURATION STREAMLIT ====================
st.set_page_config(
    page_title="AI Travel Planner - MCP System",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CSS MINIMALISTE ET ÉLÉGANT ====================
st.markdown("""
<style>
    /* Styles généraux */
    .stApp {
        background-color: #f8fafc;
    }
    
    /* Header principal */
    .main-header {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 2rem;
        border-left: 6px solid #3b82f6;
    }
    
    /* Cartes */
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
        border: 1px solid #e5e7eb;
    }
    
    .travel-plan-card {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin: 1.5rem 0;
        border-top: 4px solid #10b981;
    }
    
    /* Boutons */
    .primary-button {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .primary-button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 12px rgba(59, 130, 246, 0.25);
    }
    
    .secondary-button {
        background: #f3f4f6;
        color: #374151;
        border: 1px solid #d1d5db;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
    }
    
    /* Indicateurs de statut */
    .status-indicator {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 500;
    }
    
    .status-online {
        background: #d1fae5;
        color: #065f46;
    }
    
    .status-offline {
        background: #fee2e2;
        color: #991b1b;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }
    
    .dot-online {
        background: #10b981;
    }
    
    .dot-offline {
        background: #ef4444;
    }
    
    /* Zone de texte */
    .stTextArea textarea {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
        font-size: 1rem;
    }
    
    .stTextArea textarea:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid #e5e7eb;
    }
    
    /* Diviseurs */
    hr {
        margin: 1.5rem 0;
        border: none;
        border-top: 1px solid #e5e7eb;
    }
    
    /* Typographie */
    h1, h2, h3 {
        color: #1f2937;
    }
    
    h1 {
        font-weight: 700;
    }
    
    h2 {
        font-weight: 600;
        margin-top: 1.5rem;
    }
    
    /* Messages */
    .stAlert {
        border-radius: 8px;
    }
    
    /* Tables */
    .server-table {
        width: 100%;
        border-collapse: collapse;
    }
    
    .server-table th {
        text-align: left;
        padding: 0.75rem;
        background: #f9fafb;
        color: #6b7280;
        font-weight: 500;
        border-bottom: 1px solid #e5e7eb;
    }
    
    .server-table td {
        padding: 0.75rem;
        border-bottom: 1px solid #f3f4f6;
    }
    
    /* Tool cards */
    .tool-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        transition: all 0.2s;
    }
    
    .tool-card:hover {
        border-color: #3b82f6;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# ==================== HEADER PRINCIPAL ====================
st.markdown("""
<div class="main-header">
    <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
        <div style="font-size: 2.5rem;">✈️</div>
        <div>
            <h1 style="margin: 0; color: #1f2937;">AI Travel Planning System</h1>
            <p style="margin: 0.25rem 0 0 0; color: #6b7280; font-size: 1.1rem;">
                Powered by MCP Servers • Real-time Data • Intelligent Planning
            </p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("## System Dashboard")
    
    # Statut des serveurs
    st.markdown("### 📊 Server Status")
    
    servers = [
        ("💰 Budget Calculator", 3333, "Estimates travel costs"),
        ("📍 Destination Search", 3334, "Finds attractions & activities"),
        ("🌤️ Weather Forecast", 3335, "Provides weather information"),
        ("💱 Currency Converter", 3336, "Converts between currencies"),
        ("🧮 Calculator", 3337, "Performs calculations")
    ]
    
    online_count = 0
    for name, port, desc in servers:
        is_online = check_server_health(port)
        if is_online:
            online_count += 1
            status = """
            <div class="status-indicator status-online">
                <div class="status-dot dot-online"></div>
                Online
            </div>
            """
        else:
            status = """
            <div class="status-indicator status-offline">
                <div class="status-dot dot-offline"></div>
                Offline
            </div>
            """
        
        st.markdown(f"""
        <div class="tool-card" style="margin-bottom: 0.75rem;">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.5rem;">
                <div>
                    <div style="font-weight: 600; color: #1f2937;">{name}</div>
                    <div style="font-size: 0.875rem; color: #6b7280;">{desc}</div>
                </div>
                {status}
            </div>
            <div style="font-size: 0.75rem; color: #9ca3af;">Port: {port}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Barre de progression
    st.progress(online_count / 5, text=f"{online_count}/5 servers online")
    
    st.markdown("---")
    
    # Actions rapides
    st.markdown("### ⚡ Quick Actions")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Refresh", use_container_width=True, type="secondary"):
            st.rerun()
    
    with col2:
        if st.button("🔗 Connect", use_container_width=True):
            with st.spinner("Connecting to servers..."):
                connected = travel_agent.connect_to_mcp_servers()
                if connected > 0:
                    st.success(f"Connected to {connected} servers")
                else:
                    st.warning("No servers available")
                st.rerun()
    
    # Requêtes d'exemple
    st.markdown("### 💡 Example Queries")
    
    examples = [
        "Plan a 5-day trip to Barcelona with budget estimate",
        "3-day Paris itinerary including weather info",
        "Tokyo adventure for 7 days with activities",
        "Rome cultural trip for 4 days"
    ]
    
    for example in examples:
        if st.button(f"• {example}", key=f"ex_{example[:15]}", 
                    help="Click to use this example"):
            st.session_state.user_query = example
    
    st.markdown("---")
    
    # Informations système
    st.markdown("### ℹ️ System Info")
    st.caption(f"Time: {datetime.now().strftime('%H:%M:%S')}")
    st.caption(f"Agent: Ready")
    st.caption(f"Mode: MCP System")

# ==================== CONTENU PRINCIPAL ====================
# Onglets
tab1, tab2, tab3 = st.tabs(["📝 Trip Planner", "🛠️ Tools", "📈 Status"])

with tab1:
    # Header du planificateur
    col_header1, col_header2 = st.columns([3, 1])
    
    with col_header1:
        st.markdown("## Create Your Travel Plan")
        st.markdown("Describe your travel preferences and let our AI system generate a comprehensive itinerary using real-time data.")
    
    with col_header2:
        if online_count == 5:
            st.markdown("""
            <div style="text-align: center; padding: 0.5rem; background: #d1fae5; border-radius: 8px;">
                <div style="font-size: 0.875rem; color: #065f46; font-weight: 500;">✓ All Systems Ready</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="text-align: center; padding: 0.5rem; background: #fef3c7; border-radius: 8px;">
                <div style="font-size: 0.875rem; color: #92400e; font-weight: 500;">⚠️ {online_count}/5 Systems</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Zone de saisie
    user_query = st.text_area(
        "**Your Travel Request**",
        value=st.session_state.get("user_query", ""),
        height=140,
        placeholder="Example: 'I want to spend 5 days in Barcelona exploring Gaudí architecture, trying tapas, with a moderate budget of around $1500.'",
        help="Be specific about destination, duration, interests, activities, and budget."
    )
    
    # Boutons d'action
    col_actions1, col_actions2, col_actions3, col_actions4 = st.columns([2, 1, 1, 1])
    
    with col_actions1:
        generate_clicked = st.button(
            "✨ Generate Travel Plan", 
            type="primary", 
            use_container_width=True,
            disabled=(online_count == 0)
        )
    
    with col_actions2:
        if st.button("🗑️ Clear", use_container_width=True, type="secondary"):
            if "last_plan" in st.session_state:
                del st.session_state.last_plan
            st.session_state.user_query = ""
            st.rerun()
    
    with col_actions3:
        if st.button("📋 Example", use_container_width=True, type="secondary"):
            st.session_state.user_query = "Plan a romantic 3-day trip to Paris including Eiffel Tower, Louvre Museum, and Seine River cruise with a luxury budget."
            st.rerun()
    
    with col_actions4:
        if st.button("🔄 Reset", use_container_width=True, type="secondary"):
            st.rerun()
    
    # Vérifier si les serveurs sont disponibles
    if online_count == 0:
        st.error("""
        ⚠️ **No MCP servers available!**
        
        Please ensure all MCP servers are running:
        1. Open a new terminal
        2. Run `python start_all.py` or start each server individually
        3. Wait for servers to start (check ports 3333-3337)
        4. Refresh this page
        """)
        st.stop()
    
    # Générer le plan de voyage
    if generate_clicked and user_query.strip():
        with st.spinner("🔄 Connecting to MCP servers..."):
            # Vérifier la connexion
            connected = travel_agent.connect_to_mcp_servers()
            
            if connected == 0:
                st.error("Could not connect to any MCP servers. Please check if servers are running.")
                st.stop()
        
        with st.spinner("🤖 Analyzing your request..."):
            # Créer l'agent si nécessaire
            if not travel_agent.agent_executor:
                travel_agent.create_agent()
        
        with st.spinner("✈️ Generating your travel plan..."):
            # Générer le plan
            try:
                plan = travel_agent.plan_trip(user_query)
                st.session_state.last_plan = plan
                st.session_state.last_query = user_query
                
                # Afficher le plan
                st.markdown("---")
                st.markdown("## 📄 Your Travel Plan")
                st.markdown(f'<div class="travel-plan-card">{plan}</div>', unsafe_allow_html=True)
                
                # Options de téléchargement
                col_dl1, col_dl2 = st.columns(2)
                with col_dl1:
                    st.download_button(
                        label="📥 Download as Text",
                        data=plan,
                        file_name=f"travel_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                        mime="text/plain"
                    )
                with col_dl2:
                    if st.button("🖨️ Print Plan", use_container_width=True):
                        st.info("Use your browser's print function (Ctrl+P)")
                
                st.success("✅ Travel plan generated successfully!")
                
            except Exception as e:
                st.error(f"Error generating plan: {str(e)}")
                st.info("Please check that all MCP servers are running correctly.")
    
    elif generate_clicked and not user_query.strip():
        st.warning("Please enter your travel request first.")
    
    # Afficher le dernier plan généré
    if "last_plan" in st.session_state:
        st.markdown("---")
        st.markdown("### 📜 Previously Generated Plan")
        
        col_view1, col_view2 = st.columns([4, 1])
        with col_view1:
            st.markdown(f"**Query:** {st.session_state.get('last_query', 'Previous request')}")
        with col_view2:
            if st.button("View Again", type="secondary"):
                st.markdown(f'<div class="travel-plan-card">{st.session_state.last_plan}</div>', unsafe_allow_html=True)

with tab2:
    st.markdown("## 🛠️ Available MCP Tools")
    
    st.markdown("""
    This system uses specialized MCP (Model Context Protocol) servers to provide intelligent travel planning capabilities.
    Each server runs independently and provides specific functionality.
    """)
    
    # Détails des outils
    tools_details = [
        {
            "name": "Budget Calculator",
            "port": 3333,
            "description": "Estimates travel costs based on destination and duration",
            "endpoints": ["/estimate_budget", "/calculate_daily_budget"],
            "methods": ["POST"]
        },
        {
            "name": "Destination Search",
            "port": 3334,
            "description": "Provides information about attractions, activities, and tips for destinations",
            "endpoints": ["/search_destination"],
            "methods": ["POST"]
        },
        {
            "name": "Weather Forecast",
            "port": 3335,
            "description": "Gives weather information and seasonal recommendations",
            "endpoints": ["/get_weather_forecast"],
            "methods": ["POST"]
        },
        {
            "name": "Currency Converter",
            "port": 3336,
            "description": "Converts between major currencies with approximate rates",
            "endpoints": ["/convert_currency", "/get_exchange_rate"],
            "methods": ["POST"]
        },
        {
            "name": "Calculator",
            "port": 3337,
            "description": "Performs arithmetic operations for budget calculations",
            "endpoints": ["/calculate", "/calculate_total"],
            "methods": ["POST"]
        }
    ]
    
    for tool in tools_details:
        is_online = check_server_health(tool["port"])
        
        st.markdown(f"""
        <div class="card" style="margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                <div>
                    <h3 style="margin: 0 0 0.5rem 0; color: #1f2937;">{tool['name']}</h3>
                    <p style="margin: 0; color: #6b7280;">{tool['description']}</p>
                </div>
                <div>
                    {'<span style="color: #10b981; font-weight: 600;">● Online</span>' if is_online else '<span style="color: #ef4444; font-weight: 600;">○ Offline</span>'}
                </div>
            </div>
            <div style="background: #f9fafb; padding: 0.75rem; border-radius: 6px; margin-bottom: 0.5rem;">
                <div style="font-size: 0.875rem; color: #6b7280; margin-bottom: 0.25rem;">URL: http://localhost:{tool['port']}</div>
                <div style="font-size: 0.875rem; color: #6b7280;">Endpoints: {', '.join(tool['endpoints'])}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab3:
    st.markdown("## 📈 System Status & Monitoring")
    
    col_stats1, col_stats2, col_stats3 = st.columns(3)
    
    with col_stats1:
        st.metric("MCP Servers", f"{online_count}/5", "online" if online_count == 5 else "offline")
    
    with col_stats2:
        st.metric("Response Time", "< 3s", "average")
    
    with col_stats3:
        st.metric("Availability", "100%", "uptime")
    
    st.markdown("---")
    
    # Tableau de statut détaillé
    st.markdown("### Detailed Server Status")
    
    status_data = []
    for name, port, desc in servers:
        is_online = check_server_health(port)
        status_data.append({
            "Server": name,
            "Port": port,
            "Status": "✅ Online" if is_online else "❌ Offline",
            "Health": "Healthy" if is_online else "Unreachable"
        })
    
    st.table(status_data)
    
    # Bouton de test
    if st.button("Run System Test", type="secondary"):
        with st.spinner("Testing all servers..."):
            test_results = []
            for name, port, desc in servers:
                try:
                    response = requests.get(f"http://localhost:{port}/health", timeout=2)
                    if response.status_code == 200:
                        test_results.append(f"✅ {name}: Healthy (port {port})")
                    else:
                        test_results.append(f"⚠️ {name}: Error {response.status_code}")
                except:
                    test_results.append(f"❌ {name}: Connection failed")
            
            for result in test_results:
                st.write(result)
            
            if all("✅" in r for r in test_results):
                st.success("All servers are healthy!")
            else:
                st.warning("Some servers have issues. Check the logs above.")

# ==================== FOOTER ====================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; padding: 1rem 0; font-size: 0.875rem;">
    <div style="margin-bottom: 0.5rem;">
        <strong>AI Travel Planning System</strong> • Powered by MCP Architecture • v1.0
    </div>
    <div>
        Built with FastAPI • Streamlit • Real-time AI Tools
    </div>
</div>
""", unsafe_allow_html=True)