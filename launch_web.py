#!/usr/bin/env python3
"""Launch script for the MySQL Agent web interface with dependency checking."""

import sys
import subprocess
from pathlib import Path

def check_and_install_dependencies():
    """Check and install missing dependencies."""
    required_packages = [
        'streamlit',
        'pymysql',
        'sqlalchemy',
        'google-generativeai',
        'langchain',
        'langchain-community',
        'langchain-core',
        'langgraph',
        'fastapi',
        'uvicorn',
        'pydantic',
        'python-dotenv',
        'pyyaml',
        'pandas',
        'numpy',
        'structlog'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Installing missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install'
            ] + missing_packages)
            print("✅ All dependencies installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            print("Please install manually: pip install -r requirements.txt")
            return False
    
    return True

def main():
    """Main launcher function."""
    print("🚀 Starting MySQL Agent Web Interface...")
    
    # Check and install dependencies
    if not check_and_install_dependencies():
        sys.exit(1)
    
    # Add project root to Python path
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    
    # Launch Streamlit
    try:
        print("🌐 Launching Streamlit web interface...")
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "src/interfaces/streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error launching Streamlit: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
        sys.exit(0)

if __name__ == "__main__":
    main()
