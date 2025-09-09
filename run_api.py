#!/usr/bin/env python3
"""Launch script for the MySQL Agent API server."""

import sys
import os
import uvicorn
from pathlib import Path

def main():
    """Launch the FastAPI server."""
    # Add src to Python path
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    
    # Set up environment
    os.environ.setdefault("API_HOST", "0.0.0.0")
    os.environ.setdefault("API_PORT", "8000")
    
    # Launch FastAPI server
    try:
        uvicorn.run(
            "src.interfaces.fastapi_app:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nShutting down API server...")
        sys.exit(0)
    except Exception as e:
        print(f"Error launching API server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
