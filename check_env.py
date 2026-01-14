#!/usr/bin/env python3
"""Check Python environment and dependencies"""

import sys
import subprocess

print("=" * 60)
print("Environment Check")
print("=" * 60)

print(f"\nPython: {sys.version}")
print(f"Executable: {sys.executable}")

print("\n" + "=" * 60)
print("Required Packages")
print("=" * 60)

packages = [
    'fastapi',
    'uvicorn',
    'jinja2',
    'cryptography',
    'twilio',
    'python-multipart',
]

for package in packages:
    try:
        __import__(package)
        print(f"✓ {package}")
    except ImportError:
        print(f"✗ {package} - NOT INSTALLED")

print("\n" + "=" * 60)
print("To install missing packages, run:")
print("  pip install -r requirements.txt")
print("=" * 60)
