#!/usr/bin/env python3
"""
SEO Unification Engine - Installation Script
Creates virtual environment and installs dependencies
"""
import sys
import subprocess
import os
from pathlib import Path

def main():
    print("=" * 60)
    print("SEO Unification Engine - Installation")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 10):
        print("âŒ Python 3.10 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    
    print(f"âœ“ Python version: {sys.version.split()[0]}")
    
    # Create venv
    venv_path = Path(__file__).parent / "venv"
    
    if venv_path.exists():
        print(f"âœ“ Virtual environment already exists at: {venv_path}")
    else:
        print(f"Creating virtual environment at: {venv_path}")
        subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)
        print("âœ“ Virtual environment created")
    
    # Determine pip path
    if sys.platform == "win32":
        pip_path = venv_path / "Scripts" / "pip.exe"
        python_path = venv_path / "Scripts" / "python.exe"
    else:
        pip_path = venv_path / "bin" / "pip"
        python_path = venv_path / "bin" / "python"
    
    # Install dependencies
    print("\nInstalling dependencies...")
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("âŒ requirements.txt not found")
        sys.exit(1)
    
    subprocess.run([
        str(pip_path), 
        "install", 
        "--upgrade", 
        "pip"
    ], check=True)
    
    subprocess.run([
        str(pip_path), 
        "install", 
        "-r", 
        str(requirements_file)
    ], check=True)
    
    print("\n" + "=" * 60)
    print("âœ“ Installation complete!")
    print("=" * 60)
    print("\nTo run the engine:")
    print("  python RUN.py")
    print("\nOr activate the virtual environment manually:")
    if sys.platform == "win32":
        print(f"  .\\venv\\Scripts\\activate")
    else:
        print(f"  source venv/bin/activate")
    print(f"  python run_unifier.py")
    print()

if __name__ == "__main__":
    main()
