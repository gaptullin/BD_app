"""
Проверка и установка зависимостей
"""

import subprocess
import sys

def check_and_install_module(module_name):
    """Проверяет и устанавливает модуль если его нет"""
    try:
        __import__(module_name)
        print(f"✓ {module_name} is installed")
        return True
    except ImportError:
        print(f"✗ {module_name} is NOT installed")
        print(f"  Installing {module_name}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", module_name])
            print(f"✓ {module_name} installed successfully!")
            return True
        except Exception as e:
            print(f"✗ Error installing {module_name}: {e}")
            return False

def main():
    print("=" * 60)
    print("Checking and installing dependencies...")
    print("=" * 60)
    
    modules = [
        'pandas', 'requests', 'beautifulsoup4', 'lxml', 
        'fastapi', 'uvicorn', 'pyarrow', 'streamlit', 
        'plotly', 'pydantic'
    ]
    
    missing = []
    for module in modules:
        if not check_and_install_module(module):
            missing.append(module)
    
    print("\n" + "=" * 60)
    if missing:
        print(f"Failed to install: {', '.join(missing)}")
        print("Please install manually: pip install -r requirements.txt")
    else:
        print("All dependencies are installed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
