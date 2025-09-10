#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GalHub Pic - Build Script
This script is used to build the GalHub Pic application into an executable file.
"""

import os
import sys
import shutil
import subprocess
import platform
from pathlib import Path


def check_pyinstaller():
    """Check if PyInstaller is installed"""
    try:
        import PyInstaller
        print("PyInstaller is already installed.")
        return True
    except ImportError:
        print("PyInstaller is not installed.")
        return False


def install_pyinstaller():
    """Install PyInstaller"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller installed successfully.")
        return True
    except subprocess.CalledProcessError:
        print("Failed to install PyInstaller.")
        return False


def build_executable():
    """Build the executable using PyInstaller"""
    print("Building executable...")
    
    # Check if spec file exists
    spec_file = "galhub.spec"
    if not os.path.exists(spec_file):
        print(f"Spec file '{spec_file}' not found.")
        return False
    
    # Run PyInstaller with the spec file
    try:
        subprocess.check_call([sys.executable, "-m", "PyInstaller", spec_file])
        print("Build completed successfully.")
        return True
    except subprocess.CalledProcessError:
        print("Failed to build executable.")
        return False


def clean_build():
    """Clean build artifacts"""
    dirs_to_remove = ["build", "dist"]
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Removed directory: {dir_name}")


def main():
    """Main build function"""
    system = platform.system()
    print(f"GalHub Pic Build Script ({system})")
    print("=" * 35)
    
    if len(sys.argv) > 1 and sys.argv[1] == "clean":
        clean_build()
        return
    
    # Check if PyInstaller is installed
    if not check_pyinstaller():
        print("Installing PyInstaller...")
        if not install_pyinstaller():
            print("Cannot proceed without PyInstaller.")
            sys.exit(1)
    
    # Build the executable
    if build_executable():
        print("\nBuild successful!")
        if system == "Windows":
            print("Executable can be found in the 'dist' directory as 'galhub-pic.exe'.")
            print("\nTo run the application, double-click on 'dist/galhub-pic/galhub-pic.exe'")
        else:
            print("Executable can be found in the 'dist' directory as 'galhub-pic'.")
            print("\nTo run the application:")
            print("  ./dist/galhub-pic/galhub-pic")
    else:
        print("\nBuild failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()