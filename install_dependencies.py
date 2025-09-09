#!/usr/bin/env python3
"""Install all required dependencies for MySQL Agent."""

import subprocess
import sys
from pathlib import Path

def install_dependencies():
    """Install all required dependencies."""
    print("🔧 Installing MySQL Agent dependencies...")
    
    # Core dependencies
    packages = [
        "streamlit",
        "pymysql",
        "sqlalchemy",
        "cryptography",
        "google-generativeai",
        "langchain",
        "langchain-community", 
        "langchain-core",
        "langgraph",
        "fastapi",
        "uvicorn",
        "pydantic",
        "python-dotenv",
        "pyyaml",
        "pandas",
        "numpy",
        "structlog"
    ]
    
    print(f"Installing {len(packages)} packages...")
    
    try:
        # Install packages one by one for better error handling
        for package in packages:
            print(f"Installing {package}...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", package
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
            else:
                print(f"✅ {package} installed successfully")
        
        print("\n🎉 All dependencies installed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def main():
    """Main installation function."""
    print("MySQL Agent - Dependency Installer")
    print("=" * 40)
    
    if install_dependencies():
        print("\n✅ Installation complete! You can now run:")
        print("   python launch_web.py    # Start web interface")
        print("   python run_api.py       # Start API server")
        print("   python test_imports.py  # Test imports")
    else:
        print("\n❌ Installation failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
