import subprocess
import time
import os
import sys

def start_server(script_name, port, name):
    """Start a server in a new console window"""
    print(f"🚀 Starting {name} on port {port}...")
    
    script_path = os.path.join("mcp_servers", script_name)
    
    if not os.path.exists(script_path):
        print(f"❌ Error: {script_path} not found!")
        return None
    
    try:
        # Start in new console window (Windows)
        cmd = f'start cmd /k "title {name} && python "{script_path}""'
        process = subprocess.Popen(cmd, shell=True)
        print(f"✅ {name} started successfully")
        return process
    except Exception as e:
        print(f"❌ Failed to start {name}: {e}")
        return None

def main():
    servers = [
        ("budget_server.py", 3333, "💰 Budget Server"),
        ("destination_server.py", 3334, "📍 Destination Server"),
        ("weather_server.py", 3335, "🌤️ Weather Server"),
        ("currency_server.py", 3336, "💱 Currency Server"),
        ("calculator_server.py", 3337, "🧮 Calculator Server")
    ]
    
    print("=" * 60)
    print("MCP SERVER LAUNCHER")
    print("=" * 60)
    
    processes = []
    for script, port, name in servers:
        process = start_server(script, port, name)
        if process:
            processes.append((process, name, port))
        time.sleep(2)  # Wait between starts
    
    print("\n" + "=" * 60)
    print("✅ SERVERS STARTED!")
    print("=" * 60)
    
    print("\n📊 Server Status:")
    for _, name, port in processes:
        print(f"   • {name}: http://localhost:{port}")
    
    print("\n⚠️  IMPORTANT:")
    print("1. Keep ALL console windows open")
    print("2. Don't close any server windows")
    print("3. Run Streamlit app in a separate terminal")
    print("4. To stop servers, close each console window")
    print("=" * 60)
    
    try:
        input("\nPress Enter to exit this launcher (servers will continue running)...")
    except KeyboardInterrupt:
        print("\n\nExiting...")
    
    print("✅ Launcher exited. Servers are still running.")

if __name__ == "__main__":
    main()