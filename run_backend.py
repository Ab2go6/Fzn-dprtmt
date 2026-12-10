#!/usr/bin/env python3
"""
FOUZANA ERP - Backend Startup Script
Run with: python run_backend.py
"""

import os
import sys
import subprocess
import time
from pathlib import Path

# Add backend to path
BACKEND_DIR = Path(__file__).parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))


def check_python_version():
    """Check Python version is 3.11+"""
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")


def check_dependencies():
    """Check if dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import pydantic
        import alembic
        print("✅ Core dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        return False


def install_dependencies():
    """Install dependencies using uv or pip"""
    requirements = BACKEND_DIR / "requirements.txt"
    if not requirements.exists():
        print("❌ requirements.txt not found")
        return False

    # Try uv first (faster)
    try:
        subprocess.run(["uv", "pip", "install", "-r", str(requirements)], check=True, capture_output=True)
        print("✅ Dependencies installed with uv")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    # Fallback to pip
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements)], check=True)
        print("✅ Dependencies installed with pip")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False


def run_migrations():
    """Run database migrations"""
    try:
        os.chdir(BACKEND_DIR)
        result = subprocess.run(["alembic", "upgrade", "head"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Database migrations applied")
            return True
        else:
            print(f"❌ Migration failed: {result.stderr}")
            return False
    except FileNotFoundError:
        print("❌ Alembic not found")
        return False


def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = BACKEND_DIR / ".env"
    env_example = BACKEND_DIR / ".env.example"

    if env_file.exists():
        return True

    # Default configuration
    env_content = """# FOUZANA ERP Configuration
ENVIRONMENT=development
DEBUG=true

# Database (SQLite for dev, PostgreSQL for production)
DATABASE_URL=sqlite+aiosqlite:///./fouzana.db
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/fouzana

# Security
SECRET_KEY=dev-secret-key-change-in-production-please-use-strong-random-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]

# Localization
DEFAULT_LANGUAGE=fr
DEFAULT_TIMEZONE=Africa/Casablanca
DEFAULT_CURRENCY=MAD

# File Upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760

# Email (configure for production)
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
EMAIL_FROM=fouzana@yourdomain.com

# Redis (optional, for caching/sessions)
REDIS_URL=redis://localhost:6379/0
"""
    try:
        env_file.write_text(env_content)
        print("✅ Created .env file with default configuration")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env: {e}")
        return False


def start_server():
    """Start the FastAPI server"""
    os.chdir(BACKEND_DIR)

    print("\n🚀 Starting FOUZANA ERP Backend...")
    print("📖 API Docs: http://localhost:8000/docs")
    print("🔧 Health Check: http://localhost:8000/health")
    print("🛑 Press Ctrl+C to stop\n")

    try:
        # Import and run uvicorn directly
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info",
        )
    except KeyboardInterrupt:
        print("\n👋 Backend stopped")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")


def main():
    print("=" * 50)
    print("   FOUZANA ERP - Backend Startup")
    print("=" * 50)

    check_python_version()

    if not check_dependencies():
        print("\n📦 Installing dependencies...")
        if not install_dependencies():
            sys.exit(1)

    if not create_env_file():
        sys.exit(1)

    print("\n🗄️  Running database migrations...")
    run_migrations()

    print("\n" + "=" * 50)
    start_server()


if __name__ == "__main__":
    main()