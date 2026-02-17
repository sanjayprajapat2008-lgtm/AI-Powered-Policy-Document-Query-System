#!/usr/bin/env python3
"""
Abhaya Server Startup Script
This script helps you start the Abhaya server and find your PC's IP address
so you can access it from your phone.
"""

import socket
import subprocess
import sys
import os

def get_local_ip():
    """Get the local IP address of this machine"""
    try:
        # Connect to a remote server to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

def get_network_info():
    """Get network information"""
    try:
        # Try to get network info using ipconfig (Windows) or ifconfig (Linux/Mac)
        if os.name == 'nt':  # Windows
            result = subprocess.run(['ipconfig'], capture_output=True, text=True)
            return result.stdout
        else:  # Linux/Mac
            result = subprocess.run(['ifconfig'], capture_output=True, text=True)
            return result.stdout
    except Exception:
        return "Unable to get network information"

def main():
    print("🚀 Abhaya Server Startup")
    print("=" * 50)
    
    # Get local IP
    local_ip = get_local_ip()
    
    print(f"📍 Your PC's IP Address: {local_ip}")
    print(f"🌐 Access from PC: http://localhost:5000")
    print(f"📱 Access from Phone: http://{local_ip}:5000")
    print()
    
    # Check if app.py exists
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found!")
        print("Please make sure you're running this script from the Abhaya project directory.")
        sys.exit(1)
    
    # Check if virtual environment exists
    if os.path.exists('venv'):
        print("✅ Virtual environment found")
        if os.name == 'nt':  # Windows
            python_exe = os.path.join('venv', 'Scripts', 'python.exe')
        else:  # Linux/Mac
            python_exe = os.path.join('venv', 'bin', 'python')
        
        if os.path.exists(python_exe):
            print("✅ Using virtual environment")
            cmd = [python_exe, 'app.py']
        else:
            print("⚠️  Virtual environment found but python executable not found")
            cmd = [sys.executable, 'app.py']
    else:
        print("⚠️  No virtual environment found, using system Python")
        cmd = [sys.executable, 'app.py']
    
    print()
    print("🔧 Network Information:")
    print("-" * 30)
    network_info = get_network_info()
    print(network_info[:500] + "..." if len(network_info) > 500 else network_info)
    print()
    
    print("🚀 Starting Abhaya server...")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        # Start the Flask app
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
