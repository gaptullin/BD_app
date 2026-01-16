"""
Скрипт установки зависимостей и запуска проекта
"""

import subprocess
import sys
import os

def install_dependencies():
    """Устанавливает зависимости из requirements.txt"""
    print("Checking dependencies...")
    
    required_modules = [
        'pandas', 'requests', 'beautifulsoup4', 'lxml', 
        'fastapi', 'uvicorn', 'pyarrow', 'streamlit', 
        'plotly', 'pydantic'
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    if missing:
        print(f"Missing modules: {', '.join(missing)}")
        print("Installing dependencies from requirements.txt...")
        
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✓ Dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ Error installing dependencies: {e}")
            print("\nPlease install dependencies manually:")
            print("  pip install -r requirements.txt")
            return False
    else:
        print("✓ All dependencies are installed!")
        return True

def create_data():
    """Создает тестовые данные"""
    print("\nCreating test data...")
    try:
        import setup_data
        return True
    except Exception as e:
        print(f"✗ Error creating data: {e}")
        return False

def main():
    print("=" * 60)
    print("ORVI Risk Project - Setup and Run")
    print("=" * 60)
    
    # Устанавливаем зависимости
    if not install_dependencies():
        print("\nPlease install dependencies first, then run again.")
        return
    
    # Создаем данные
    if not create_data():
        print("\nFailed to create test data.")
        return
    
    print("\n" + "=" * 60)
    print("Setup complete! Now you can run:")
    print("  1. API: python api/main.py")
    print("  2. Web: streamlit run web/streamlit_app.py")
    print("  Or use start.bat for automatic start")
    print("=" * 60)

if __name__ == "__main__":
    main()
