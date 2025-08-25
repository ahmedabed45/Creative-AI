#!/usr/bin/env python3
"""
CreativeStudio AI Backend Setup Script
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def create_virtual_environment():
    """Create virtual environment"""
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("✅ Virtual environment already exists")
        return
    
    print("🔄 Creating virtual environment...")
    subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
    print("✅ Virtual environment created")

def get_pip_command():
    """Get the correct pip command for the platform"""
    if os.name == 'nt':  # Windows
        return str(Path("venv/Scripts/pip.exe"))
    else:  # Unix/Linux/macOS
        return str(Path("venv/bin/pip"))

def install_dependencies():
    """Install Python dependencies"""
    print("🔄 Installing dependencies...")
    
    pip_cmd = get_pip_command()
    
    # Upgrade pip first
    subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
    
    # Install requirements
    subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], check=True)
    
    print("✅ Dependencies installed")

def download_spacy_model():
    """Download spaCy English model"""
    print("🔄 Downloading spaCy English model...")
    
    pip_cmd = get_pip_command()
    
    try:
        subprocess.run([pip_cmd, "install", "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl"], check=True)
        print("✅ spaCy model downloaded")
    except subprocess.CalledProcessError:
        print("⚠️  spaCy model download failed, will download at runtime")

def create_directories():
    """Create necessary directories"""
    print("🔄 Creating directories...")
    
    directories = [
        "uploads",
        "outputs",
        "outputs/projects",
        "outputs/characters",
        "outputs/videos",
        "outputs/canva_designs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ Directories created")

def create_env_file():
    """Create .env file from example"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("🔄 Creating .env file...")
        shutil.copy(env_example, env_file)
        print("✅ .env file created (please configure your API keys)")
    else:
        print("✅ .env file already exists")

def check_system_dependencies():
    """Check for system dependencies"""
    print("🔄 Checking system dependencies...")
    
    # Check for ffmpeg (for video processing)
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        print("✅ FFmpeg found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  FFmpeg not found - video generation may not work properly")
        print("   Install FFmpeg: https://ffmpeg.org/download.html")

def main():
    """Main setup function"""
    print("🚀 Setting up CreativeStudio AI Backend...")
    print("=" * 50)
    
    try:
        check_python_version()
        create_virtual_environment()
        install_dependencies()
        download_spacy_model()
        create_directories()
        create_env_file()
        check_system_dependencies()
        
        print("\n" + "=" * 50)
        print("✅ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Configure your API keys in the .env file")
        print("2. Run: python app.py")
        print("3. Visit: http://localhost:5000")
        print("\n🎉 CreativeStudio AI Backend is ready!")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Setup failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
