"""
Start FastAPI Server

Convenience script to start the API server.
"""

import uvicorn
import sys


def main():
    """Start the API server."""
    print("Starting ReplyGrid API Server...")
    print("API Documentation: http://localhost:8000/docs")
    print("API Base URL: http://localhost:8000")
    print("\nPress CTRL+C to stop\n")
    
    # Check if --reload flag is passed
    reload = "--reload" in sys.argv or "-r" in sys.argv
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    main()
