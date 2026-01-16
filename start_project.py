"""
Скрипт для запуска всего проекта: создание данных, API и веб-интерфейса
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def create_test_data():
    """Создает тестовые данные если их нет"""
    data_dir = Path("data/processed")
    parquet_file = data_dir / "influenza_data.parquet"
    
    if parquet_file.exists():
        print(f"Data file exists: {parquet_file}")
        return True
    
    print("Creating test data...")
    try:
        import setup_data
        return True
    except Exception as e:
        print(f"Error creating data: {e}")
        return False

def start_api():
    """Запускает API сервер"""
    print("\nStarting API server...")
    print("API will be available at http://localhost:8000")
    print("API docs at http://localhost:8000/docs\n")
    
    api_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)  # Даем время API запуститься
    
    if api_process.poll() is None:
        print("✓ API server started")
        return api_process
    else:
        print("✗ Failed to start API server")
        stdout, stderr = api_process.communicate()
        print(stderr.decode() if stderr else stdout.decode())
        return None

def start_web():
    """Запускает веб-интерфейс"""
    print("\nStarting web interface...")
    print("Web interface will be available at http://localhost:8501\n")
    
    web_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "web/streamlit_app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)
    
    if web_process.poll() is None:
        print("✓ Web interface started")
        return web_process
    else:
        print("✗ Failed to start web interface")
        stdout, stderr = web_process.communicate()
        print(stderr.decode() if stderr else stdout.decode())
        return None

def main():
    print("=" * 60)
    print("Starting ORVI Risk Project")
    print("=" * 60)
    
    # Создаем данные
    if not create_test_data():
        print("Failed to create test data. Exiting.")
        return
    
    # Запускаем API
    api_process = start_api()
    if not api_process:
        print("Failed to start API. Exiting.")
        return
    
    # Запускаем веб
    web_process = start_web()
    if not web_process:
        print("Failed to start web interface.")
        api_process.terminate()
        return
    
    print("\n" + "=" * 60)
    print("Project started successfully!")
    print("=" * 60)
    print("\nServices:")
    print("  - API: http://localhost:8000")
    print("  - API Docs: http://localhost:8000/docs")
    print("  - Web Interface: http://localhost:8501")
    print("\nPress Ctrl+C to stop all services")
    print("=" * 60)
    
    try:
        # Ждем завершения
        while True:
            time.sleep(1)
            if api_process.poll() is not None or web_process.poll() is not None:
                print("\nOne of the services stopped. Shutting down...")
                break
    except KeyboardInterrupt:
        print("\n\nShutting down services...")
    finally:
        if api_process:
            api_process.terminate()
        if web_process:
            web_process.terminate()
        print("All services stopped.")

if __name__ == "__main__":
    main()
