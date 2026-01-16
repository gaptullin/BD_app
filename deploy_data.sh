#!/bin/bash
# Скрипт для подготовки данных для деплоя
# Копирует данные в место, доступное для веб-интерфейса

echo "Preparing data for deployment..."

# Создаем директорию для данных, если её нет
mkdir -p data/processed

# Проверяем наличие данных
if [ ! -f "data/processed/influenza_data.parquet" ]; then
    echo "Data file not found. Creating test data..."
    python setup_data.py
fi

# Проверяем размер файла
FILE_SIZE=$(du -h data/processed/influenza_data.parquet | cut -f1)
echo "Data file size: $FILE_SIZE"

# Для GitHub: данные должны быть в репозитории
echo "Make sure data/processed/influenza_data.parquet is committed to git!"
echo "GitHub file size limit: 100MB"
echo "Streamlit Cloud file size limit: 200MB per file"
