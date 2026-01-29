#!/usr/bin/env python3
"""Check AI Observability Platform setup status."""

import sys
from pathlib import Path


def check_file(path: str, description: str) -> bool:
    """Check if a file exists."""
    if Path(path).exists():
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} (missing: {path})")
        return False


def check_directory(path: str, description: str) -> bool:
    """Check if a directory exists."""
    if Path(path).is_dir():
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} (missing: {path})")
        return False


def main():
    """Run setup checks."""
    print("🔍 AI Observability Platform - Setup Check\n")
    
    checks = []
    
    print("📦 Core Components:")
    checks.append(check_directory(
        "template_mcp_server/src/observability",
        "Observability module"
    ))
    checks.append(check_file(
        "template_mcp_server/src/observability/models.py",
        "Data models"
    ))
    checks.append(check_file(
        "template_mcp_server/src/observability/storage.py",
        "Storage layer"
    ))
    checks.append(check_file(
        "template_mcp_server/src/observability/ai_engine.py",
        "AI analysis engine"
    ))
    checks.append(check_file(
        "template_mcp_server/src/observability/routes.py",
        "API routes"
    ))
    checks.append(check_file(
        "template_mcp_server/src/tools/observability_tools.py",
        "MCP tools"
    ))
    
    print("\n🎨 Dashboard:")
    checks.append(check_directory("dashboard", "Dashboard directory"))
    checks.append(check_file("dashboard/package.json", "Dashboard package.json"))
    checks.append(check_file("dashboard/src/App.tsx", "Dashboard App"))
    checks.append(check_directory("dashboard/src/components", "Dashboard components"))
    
    print("\n📖 Documentation:")
    checks.append(check_file("OBSERVABILITY_README.md", "Main README"))
    checks.append(check_file("PLATFORM_OVERVIEW.md", "Platform overview"))
    
    print("\n🔧 Scripts:")
    checks.append(check_file("examples/generate_test_data.py", "Test data generator"))
    checks.append(check_file("start_platform.sh", "Start script"))
    checks.append(check_file("Makefile", "Makefile"))
    
    print("\n📊 Dependencies:")
    try:
        import numpy
        print("✅ NumPy installed")
        checks.append(True)
    except ImportError:
        print("❌ NumPy not installed (run: pip install numpy)")
        checks.append(False)
    
    try:
        import fastapi
        print("✅ FastAPI installed")
        checks.append(True)
    except ImportError:
        print("❌ FastAPI not installed")
        checks.append(False)
    
    try:
        import pydantic
        print("✅ Pydantic installed")
        checks.append(True)
    except ImportError:
        print("❌ Pydantic not installed")
        checks.append(False)
    
    print("\n" + "="*60)
    passed = sum(checks)
    total = len(checks)
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"\n📈 Setup Status: {passed}/{total} checks passed ({percentage:.1f}%)")
    
    if all(checks):
        print("\n🎉 All checks passed! Your platform is ready to use.")
        print("\n📚 Next steps:")
        print("   1. ./start_platform.sh          # Start the platform")
        print("   2. make test-data               # Generate test data")
        print("   3. Open http://localhost:3001   # View dashboard")
        print("\nOr read PLATFORM_OVERVIEW.md for detailed instructions.")
        return 0
    else:
        print("\n⚠️  Some components are missing. Please review the errors above.")
        print("\n🔧 To fix:")
        print("   make install-dev   # Install all dependencies")
        return 1


if __name__ == "__main__":
    sys.exit(main())
