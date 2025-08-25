#!/usr/bin/env python3
"""
Production Startup Script for CreativeStudio AI Backend
"""

import os
import sys
import subprocess
import signal
import time
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    # Check virtual environment
    venv_path = Path("venv")
    if not venv_path.exists():
        print("❌ Virtual environment not found. Run setup.py first.")
        return False
    
    # Check if waitress is installed
    try:
        import waitress
        print("✅ Waitress WSGI server found")
    except ImportError:
        print("❌ Waitress not installed. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "waitress"], check=True)
    
    # Check environment file
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  .env file not found. Creating template...")
        create_env_template()
    
    print("✅ Requirements check completed")
    return True

def create_env_template():
    """Create .env template file"""
    env_template = """# CreativeStudio AI Backend - Production Environment Variables

# Server Configuration
HOST=0.0.0.0
PORT=8080
THREADS=4

# Flask Configuration
SECRET_KEY=your-secret-key-change-in-production
DEBUG=False

# File Upload Configuration
MAX_CONTENT_LENGTH=1073741824
UPLOAD_FOLDER=uploads
OUTPUT_FOLDER=outputs

# AI Model Configuration
TRANSFORMERS_CACHE=./models_cache
HF_HOME=./models_cache

# API Keys (Required for full functionality)
OPENAI_API_KEY=your_openai_api_key_here
CANVA_API_KEY=your_canva_api_key_here
ABYSS_ASCENDING_API_KEY=your_abyss_api_key_here

# Database Configuration
DATABASE_URL=sqlite:///outputs/projects.db

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Security Configuration
CORS_ORIGINS=*
"""
    
    with open(".env", "w") as f:
        f.write(env_template)
    
    print("✅ .env template created. Please configure your API keys.")

def start_server():
    """Start the production server"""
    print("🚀 Starting CreativeStudio AI Backend Production Server...")
    
    # Get Python executable from virtual environment
    if os.name == 'nt':  # Windows
        python_exe = "venv\\Scripts\\python.exe"
    else:  # Unix/Linux/macOS
        python_exe = "venv/bin/python"
    
    # Start the server
    try:
        process = subprocess.Popen([
            python_exe, 
            "wsgi_server.py"
        ])
        
        print(f"✅ Server started with PID: {process.pid}")
        print("🌐 Server should be available at: http://localhost:8080")
        print("📊 Health check: http://localhost:8080/api/health")
        print("\nPress Ctrl+C to stop the server")
        
        # Wait for the process
        process.wait()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping server...")
        process.terminate()
        process.wait()
        print("✅ Server stopped")
    except Exception as e:
        print(f"❌ Server error: {e}")
        return False
    
    return True

def main():
    """Main function"""
    print("=" * 60)
    print("🎬 CreativeStudio AI Backend - Production Startup")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Start server
    if not start_server():
        sys.exit(1)

if __name__ == "__main__":
    main()
