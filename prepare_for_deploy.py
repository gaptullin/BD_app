"""
Скрипт для подготовки проекта к развертыванию
Создает данные и проверяет готовность к деплою
"""

import sys
from pathlib import Path

def check_data():
    """Проверяет наличие данных"""
    data_file = Path("data/processed/influenza_data.parquet")
    
    if not data_file.exists():
        print("⚠️  Данные не найдены!")
        print("Создание тестовых данных...")
        
        try:
            import setup_data
            print("✅ Тестовые данные созданы")
            return True
        except Exception as e:
            print(f"❌ Ошибка создания данных: {e}")
            return False
    else:
        # Проверяем размер файла
        size_mb = data_file.stat().st_size / (1024 * 1024)
        print(f"✅ Данные найдены: {data_file}")
        print(f"   Размер: {size_mb:.2f} MB")
        
        if size_mb > 100:
            print("⚠️  ВНИМАНИЕ: Размер файла больше 100MB!")
            print("   GitHub имеет лимит 100MB на файл")
            print("   Streamlit Cloud: 200MB на файл")
            print("   Рассмотрите использование Git LFS для больших файлов")
        
        return True

def check_requirements():
    """Проверяет requirements.txt"""
    req_file = Path("requirements.txt")
    
    if not req_file.exists():
        print("❌ requirements.txt не найден!")
        return False
    
    print(f"✅ requirements.txt найден")
    return True

def check_api_files():
    """Проверяет наличие файлов API"""
    api_main = Path("api/main.py")
    
    if not api_main.exists():
        print("❌ api/main.py не найден!")
        return False
    
    print(f"✅ API файлы найдены")
    return True

def check_web_files():
    """Проверяет наличие файлов веб-интерфейса"""
    web_app = Path("web/streamlit_app.py")
    
    if not web_app.exists():
        print("❌ web/streamlit_app.py не найден!")
        return False
    
    print(f"✅ Веб-интерфейс найден")
    return True

def main():
    print("=" * 60)
    print("Проверка готовности к развертыванию")
    print("=" * 60)
    print()
    
    checks = [
        ("Данные", check_data),
        ("Requirements", check_requirements),
        ("API файлы", check_api_files),
        ("Веб-интерфейс", check_web_files),
    ]
    
    all_ok = True
    for name, check_func in checks:
        print(f"Проверка {name}...")
        if not check_func():
            all_ok = False
        print()
    
    print("=" * 60)
    if all_ok:
        print("✅ Проект готов к развертыванию!")
        print()
        print("Следующие шаги:")
        print("1. Загрузите проект на GitHub")
        print("2. Разверните API на Railway: https://railway.app")
        print("3. Разверните веб на Streamlit Cloud: https://share.streamlit.io")
        print()
        print("Подробная инструкция: QUICK_DEPLOY.md")
    else:
        print("❌ Проект не готов к развертыванию")
        print("Исправьте указанные ошибки и попробуйте снова")
    print("=" * 60)

if __name__ == "__main__":
    main()
