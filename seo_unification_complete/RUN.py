#!/usr/bin/env python3
"""
SEO Unification Engine - Run Script
Executes the engine using the virtual environment
"""
import sys
import subprocess
from pathlib import Path

def main():
    venv_path = Path(__file__).parent / "venv"
    
    if not venv_path.exists():
        print("❌ Virtual environment not found!")
        print("   Run: python INSTALL.py")
        sys.exit(1)
    
    # Determine python path
    if sys.platform == "win32":
        python_path = venv_path / "Scripts" / "python.exe"
    else:
        python_path = venv_path / "bin" / "python"
    
    if not python_path.exists():
        print("❌ Python executable not found in virtual environment")
        sys.exit(1)
    
    # Run the main script
    run_script = Path(__file__).parent / "run_unifier.py"
    
    if not run_script.exists():
        print("❌ run_unifier.py not found")
        sys.exit(1)
    
    print("🚀 Starting SEO Unification Engine...")
    print()
    
    subprocess.run([str(python_path), str(run_script)] + sys.argv[1:])

if __name__ == "__main__":
    main()
