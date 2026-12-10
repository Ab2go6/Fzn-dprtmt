#!/usr/bin/env python3
"""
FOUZANA ERP - Frontend Startup Script
Run with: python run_frontend.py
"""

import os
import sys
import subprocess
import time
from pathlib import Path

FRONTEND_DIR = Path(__file__).parent / "frontend"


def check_node_version():
    """Check Node.js version"""
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"✅ Node.js {version}")
            return True
        else:
            print("❌ Node.js not found")
            return False
    except FileNotFoundError:
        print("❌ Node.js not installed")
        return False


def check_npm_version():
    """Check npm/pnpm/yarn availability"""
    # Try pnpm first (fastest)
    try:
        result = subprocess.run(["pnpm", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ pnpm {result.stdout.strip()}")
            return "pnpm"
    except FileNotFoundError:
        pass

    # Try npm
    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ npm {result.stdout.strip()}")
            return "npm"
    except FileNotFoundError:
        pass

    # Try yarn
    try:
        result = subprocess.run(["yarn", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ yarn {result.stdout.strip()}")
            return "yarn"
    except FileNotFoundError:
        pass

    print("❌ No package manager found (pnpm, npm, or yarn)")
    return None


def install_dependencies(package_manager):
    """Install frontend dependencies"""
    os.chdir(FRONTEND_DIR)

    print("\n📦 Installing frontend dependencies...")

    install_cmd = {
        "pnpm": ["pnpm", "install"],
        "npm": ["npm", "install"],
        "yarn": ["yarn", "install"],
    }.get(package_manager, ["npm", "install"])

    try:
        subprocess.run(install_cmd, check=True)
        print("✅ Dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False


def create_env_file():
    """Create .env file for frontend"""
    env_file = FRONTEND_DIR / ".env"
    if env_file.exists():
        return True

    env_content = """# FOUZANA ERP Frontend Configuration
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_TITLE=FOUZANA ERP
VITE_DEFAULT_LANGUAGE=fr
VITE_DEFAULT_CURRENCY=MAD
"""
    try:
        env_file.write_text(env_content)
        print("✅ Created frontend .env file")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env: {e}")
        return False


def start_dev_server(package_manager):
    """Start Vite dev server"""
    os.chdir(FRONTEND_DIR)

    print("\n🚀 Starting FOUZANA ERP Frontend...")
    print("🌐 Frontend: http://localhost:5173")
    print("🔗 Backend API: http://localhost:8000/api/v1")
    print("🛑 Press Ctrl+C to stop\n")

    dev_cmd = {
        "pnpm": ["pnpm", "dev"],
        "npm": ["npm", "run", "dev"],
        "yarn": ["yarn", "dev"],
    }.get(package_manager, ["npm", "run", "dev"])

    try:
        subprocess.run(dev_cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 Frontend stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start dev server: {e}")


def build_production(package_manager):
    """Build for production"""
    os.chdir(FRONTEND_DIR)

    print("\n🏗️  Building for production...")

    build_cmd = {
        "pnpm": ["pnpm", "build"],
        "npm": ["npm", "run", "build"],
        "yarn": ["yarn", "build"],
    }.get(package_manager, ["npm", "run", "build"])

    try:
        subprocess.run(build_cmd, check=True)
        print("✅ Production build complete in ./dist")
        return True
    except subprocess.CalledProcessError:
        print("❌ Build failed")
        return False


def preview_build(package_manager):
    """Preview production build"""
    os.chdir(FRONTEND_DIR)

    print("\n👀 Previewing production build...")
    print("🌐 Preview: http://localhost:4173")
    print("🛑 Press Ctrl+C to stop\n")

    preview_cmd = {
        "pnpm": ["pnpm", "preview"],
        "npm": ["npm", "run", "preview"],
        "yarn": ["yarn", "preview"],
    }.get(package_manager, ["npm", "run", "preview"])

    try:
        subprocess.run(preview_cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 Preview stopped")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="FOUZANA ERP Frontend")
    parser.add_argument("--build", action="store_true", help="Build for production")
    parser.add_argument("--preview", action="store_true", help="Preview production build")
    parser.add_argument("--install-only", action="store_true", help="Only install dependencies")
    args = parser.parse_args()

    print("=" * 50)
    print("   FOUZANA ERP - Frontend")
    print("=" * 50)

    if not check_node_version():
        print("\n💡 Install Node.js 18+ from https://nodejs.org")
        sys.exit(1)

    package_manager = check_npm_version()
    if not package_manager:
        print("\n💡 Install pnpm (recommended): npm install -g pnpm")
        sys.exit(1)

    if not FRONTEND_DIR.joinpath("node_modules").exists():
        if not install_dependencies(package_manager):
            sys.exit(1)
    else:
        print("✅ Dependencies already installed")

    if not create_env_file():
        sys.exit(1)

    if args.install_only:
        print("\n✅ Installation complete")
        return

    if args.build:
        if not build_production(package_manager):
            sys.exit(1)
        return

    if args.preview:
        preview_build(package_manager)
        return

    print("\n" + "=" * 50)
    start_dev_server(package_manager)


if __name__ == "__main__":
    main()