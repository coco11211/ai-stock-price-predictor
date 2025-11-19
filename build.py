"""Build script for creating Windows executable."""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def clean_build_artifacts():
    """Clean previous build artifacts."""
    print("Cleaning build artifacts...")

    artifacts = ['build', 'dist', '__pycache__']

    for artifact in artifacts:
        path = Path(artifact)
        if path.exists():
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            print(f"  Removed: {artifact}")


def build_executable():
    """Build Windows executable using PyInstaller."""
    print("\nBuilding Windows executable...")

    cmd = [
        'pyinstaller',
        '--clean',
        '--noconfirm',
        'build.spec'
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print("\nBuild successful!")
        print(f"Executable location: {Path('dist/StockPredictor').absolute()}")
        return True
    else:
        print("\nBuild failed!")
        print(result.stderr)
        return False


def create_installer():
    """Create installer (optional - requires NSIS)."""
    print("\nTo create an installer:")
    print("1. Install NSIS (Nullsoft Scriptable Install System)")
    print("2. Create an NSIS script")
    print("3. Run: makensis installer.nsi")


def main():
    """Main build process."""
    print("=" * 60)
    print("AI Stock Price Predictor - Windows Build Script")
    print("=" * 60)

    # Check if PyInstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("\nError: PyInstaller not found!")
        print("Install it with: pip install pyinstaller")
        sys.exit(1)

    # Clean artifacts
    clean_build_artifacts()

    # Build executable
    success = build_executable()

    if success:
        print("\n" + "=" * 60)
        print("Build completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Test the executable in: dist/StockPredictor/")
        print("2. Run: dist/StockPredictor/StockPredictor.exe")
        print("3. Optionally create an installer using NSIS")
    else:
        print("\nBuild failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
