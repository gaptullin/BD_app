"""
Создание тестового набора данных для быстрой демонстрации проекта
"""

import pandas as pd
import numpy as np
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

# Создаем директории
DATA_DIR = Path("data")
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

print("Creating test dataset...")

# Генерируем синтетические данные для демонстрации
# Данные для периода 2010-2025, 52 недели в году
data = []

for year in range(2010, 2026):
    for week in range(1, 53):
        # Имитация сезонных колебаний
        # Зима (недели 1-12, 48-52) - выше заболеваемость
        # Лето (недели 20-35) - ниже заболеваемость
        
        if week in range(1, 13) or week in range(48, 53):
            # Зима - выше риск
            base_morbidity = np.random.uniform(-10, 40)
        elif week in range(20, 36):
            # Лето - ниже риск
            base_morbidity = np.random.uniform(-30, 10)
        else:
            # Весна/Осень - средний риск
            base_morbidity = np.random.uniform(-20, 20)
        
        # Добавляем небольшую случайность
        morbidity_percentage = base_morbidity + np.random.uniform(-5, 5)
        
        data.append({
            'year': year,
            'week': week,
            'morbidity_percentage': round(morbidity_percentage, 1),
            'flu_detection_pct': round(np.random.uniform(0, 5), 1) if np.random.random() > 0.3 else None,
            'flu_type_h1': round(np.random.uniform(0, 2), 1) if np.random.random() > 0.5 else None,
            'flu_type_h3': round(np.random.uniform(0, 2), 1) if np.random.random() > 0.5 else None,
            'flu_type_b': round(np.random.uniform(0, 1.5), 1) if np.random.random() > 0.5 else None,
            'flu_type_unknown': None,
            'orvi_nonflu_pct_pcr': round(np.random.uniform(5, 20), 1) if np.random.random() > 0.2 else None,
            'orvi_nonflu_pct_if': round(np.random.uniform(10, 25), 1) if np.random.random() > 0.2 else None,
            'conclusion_text': None
        })

df = pd.DataFrame(data)

# Сохраняем в CSV
csv_file = RAW_DATA_DIR / "influenza_raw_data.csv"
df.to_csv(csv_file, index=False, encoding='utf-8-sig')
print(f"Created test CSV: {csv_file} ({len(df)} records)")

# Трансформируем данные
from scripts.etl.transformer import DataTransformer

transformer = DataTransformer()
processed_df = transformer.transform_and_save()

print(f"Created Parquet file: {PROCESSED_DATA_DIR / 'influenza_data.parquet'}")
print(f"Total records: {len(processed_df)}")
print(f"Period: {processed_df['year'].min()}-{processed_df['year'].max()}")
print("\nTest data ready! You can now start API and web interface.")
