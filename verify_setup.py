#!/usr/bin/env python3
"""Verification script for the defensive programming calculator project.

This script checks that key files exist in the current repository layout and
performs a minimal smoke test of the CLI and operations.
"""

import subprocess
import sys
from pathlib import Path


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists and report status."""
    if Path(filepath).exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False


def check_directory_structure():
    """Verify the project directory structure is correct for this repo."""
    print("🔍 Checking Project Structure...")

    required_paths = [
        ("src/__init__.py", "Source package"),
        ("src/main.py", "CLI module"),
        ("src/exceptions.py", "Exceptions module"),
        ("src/operations/__init__.py", "Operations module"),
        ("tests/test_operations.py", "Operations tests"),
        ("tests/test_cli.py", "CLI tests"),
        ("tests/test_exceptions.py", "Exceptions tests"),
        ("pyproject.toml", "Project configuration"),
        ("requirements-dev.txt", "Dev requirements"),
        ("requirements.txt", "Runtime requirements"),
        ("README.md", "Project README"),
    ]

    all_good = True
    for filepath, description in required_paths:
        if not check_file_exists(filepath, description):
            all_good = False

    return all_good


def check_pyproject():
    """Basic sanity check for pyproject content."""
    print("\n⚙️ Checking Configuration Files...")
    ok = True
    try:
        content = Path("pyproject.toml").read_text(encoding="utf-8")
        if "defensive-programming-calculator" in content:
            print("✅ pyproject.toml: Project name present")
        else:
            print("❌ pyproject.toml: Project name missing")
            ok = False
    except Exception as e:
        print(f"❌ pyproject.toml: ERROR - {e}")
        ok = False
    return ok


def test_functionality():
    """Minimal smoke tests for CLI and operations."""
    print("\n🧪 Testing Functionality...")

    tests = [
        (["python3", "-m", "src.main", "add", "2", "3"], "CLI add 2 3 -> 5"),
        (["python3", "-m", "src.main", "divide", "6", "3"], "CLI divide 6 3 -> 2.0"),
    ]

    all_good = True
    for cmd, description in tests:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"✅ {description}: SUCCESS (output: {result.stdout.strip()})")
            else:
                print(f"❌ {description}: FAILED (exit code {result.returncode})")
                if result.stderr:
                    print(f"   Error: {result.stderr.strip()}")
                all_good = False
        except Exception as e:
            print(f"❌ {description}: ERROR - {e}")
            all_good = False

    return all_good


def check_pytest():
    """Basic pytest.ini sanity check."""
    print("\n🧪 Checking pytest.ini...")
    try:
        content = Path("pytest.ini").read_text(encoding="utf-8")
        if "testpaths = tests" in content:
            print("✅ pytest.ini: testpaths configured")
            return True
        print("❌ pytest.ini: testpaths not set to tests")
        return False
    except Exception as e:
        print(f"❌ pytest.ini: ERROR - {e}")
        return False


def main():
    """Run all verification checks."""
    print("🛡️ Defensive Programming Calculator - Configuration Verification")
    print("=" * 70)

    checks = [
        ("Project Structure", check_directory_structure),
        ("pyproject", check_pyproject),
        ("pytest.ini", check_pytest),
        ("Functionality", test_functionality),
    ]

    all_passed = True
    for check_name, check_func in checks:
        try:
            if not check_func():
                all_passed = False
        except Exception as e:
            print(f"❌ {check_name}: ERROR - {e}")
            all_passed = False

    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 All checks PASSED! Project is properly configured.")
        print("\n📚 Next steps:")
        print("   1. Open README.md and follow the Quick Start.")
        print("   2. Run tests: pytest -q")
        print("   3. Explore docs/ and resources/ for learning materials.")
        return 0
    else:
        print("⚠️  Some checks FAILED. Please review the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
