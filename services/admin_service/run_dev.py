import os
import sys
from pathlib import Path

import uvicorn

current_path = Path(os.getcwd())
sys.path.append(str(current_path.parents[1]))
print(f"Current working directory: {sys.path}")

# Import settings after path setup
from src.settings import settings


def main():
    try:

        # Start the server
        print(f"\n🌐 Starting server at http://{settings.host}:{settings.port}")
        print("   Press CTRL+C to quit")

        uvicorn.run(
            "src.main:app",
            host=settings.host,
            port=settings.port,
            reload=settings.reload,
            log_level=settings.log_level,
        )
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
