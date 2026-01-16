"""
ETL Pipeline: Трансформация и загрузка данных в Parquet формат
Обрабатывает сырые данные и сохраняет в эффективном формате для Big Data анализа
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import Optional
import pyarrow as pa
import pyarrow.parquet as pq

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent.parent.parent / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


class DataTransformer:
    """Класс для трансформации и загрузки данных в Parquet"""
    
    def __init__(self):
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    def load_raw_data(self, filename: str = "influenza_raw_data.csv") -> pd.DataFrame:
        """
        Загружает сырые данные из CSV
        
        Args:
            filename: Имя CSV файла
            
        Returns:
            DataFrame с данными
        """
        filepath = RAW_DATA_DIR / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Файл {filepath} не найден. Запустите scraper.py сначала.")
        
        df = pd.read_csv(filepath, encoding='utf-8-sig')
        logger.info(f"Загружено {len(df)} записей из {filepath}")
        return df
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Очищает и нормализует данные
        
        Args:
            df: Исходный DataFrame
            
        Returns:
            Очищенный DataFrame
        """
        df = df.copy()
        
        # Убеждаемся, что year и week имеют правильный тип
        df['year'] = df['year'].astype(int)
        df['week'] = df['week'].astype(int)
        
        # Обработка процентных значений
        numeric_columns = [
            'morbidity_percentage', 'flu_detection_pct', 'flu_type_h1',
            'flu_type_h3', 'flu_type_b', 'flu_type_unknown',
            'orvi_nonflu_pct_pcr', 'orvi_nonflu_pct_if'
        ]
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Добавляем метаданные
        df['date'] = pd.to_datetime(df['year'].astype(str) + '-' + 
                                    df['week'].astype(str) + '-1', 
                                    format='%Y-%W-%w', errors='coerce')
        
        # Добавляем поле week_of_year для группировки
        df['week_of_year'] = df['week']
        
        # Удаляем дубликаты по year+week
        initial_count = len(df)
        df = df.drop_duplicates(subset=['year', 'week'], keep='last')
        removed = initial_count - len(df)
        if removed > 0:
            logger.info(f"Удалено {removed} дубликатов")
        
        # Сортировка
        df = df.sort_values(['year', 'week']).reset_index(drop=True)
        
        return df
    
    def calculate_derived_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Вычисляет производные метрики
        
        Args:
            df: DataFrame с очищенными данными
            
        Returns:
            DataFrame с дополнительными метриками
        """
        df = df.copy()
        
        # Риск на основе процента заболеваемости относительно базовой линии
        def categorize_risk(percentage):
            if pd.isna(percentage):
                return 'UNKNOWN'
            if percentage < 0:
                return 'LOW'
            elif percentage < 25:
                return 'MODERATE'
            elif percentage < 50:
                return 'HIGH'
            else:
                return 'CRITICAL'
        
        df['risk_level'] = df['morbidity_percentage'].apply(categorize_risk)
        
        # Нормализованный риск (0-100)
        # Конвертируем процент заболеваемости в шкалу 0-100
        df['risk_score'] = df['morbidity_percentage'].apply(
            lambda x: max(0, min(100, 50 + x)) if pd.notna(x) else None
        )
        
        # Общий процент заболеваемости (если процент относительно базовой линии есть, используем его)
        # Иначе пытаемся оценить по другим метрикам
        df['overall_morbidity_estimate'] = df.apply(
            lambda row: row['morbidity_percentage'] if pd.notna(row['morbidity_percentage']) 
            else (row['orvi_nonflu_pct_pcr'] if pd.notna(row['orvi_nonflu_pct_pcr']) else None),
            axis=1
        )
        
        return df
    
    def save_to_parquet(self, df: pd.DataFrame, filename: str = "influenza_data.parquet"):
        """
        Сохраняет данные в формате Parquet
        
        Args:
            df: DataFrame для сохранения
            filename: Имя файла
        """
        filepath = PROCESSED_DATA_DIR / filename
        
        # Сохранение в Parquet
        table = pa.Table.from_pandas(df)
        pq.write_table(table, filepath, compression='snappy')
        
        logger.info(f"Данные сохранены в Parquet: {filepath}")
        logger.info(f"Размер файла: {filepath.stat().st_size / 1024 / 1024:.2f} MB")
    
    def transform_and_save(self, input_filename: str = "influenza_raw_data.csv",
                          output_filename: str = "influenza_data.parquet") -> pd.DataFrame:
        """
        Полный цикл трансформации: загрузка -> очистка -> сохранение
        
        Args:
            input_filename: Имя входного CSV файла
            output_filename: Имя выходного Parquet файла
            
        Returns:
            Трансформированный DataFrame
        """
        # Загрузка
        df = self.load_raw_data(input_filename)
        
        # Очистка
        df = self.clean_data(df)
        
        # Вычисление метрик
        df = self.calculate_derived_metrics(df)
        
        # Сохранение
        self.save_to_parquet(df, output_filename)
        
        # Статистика
        logger.info(f"\nСтатистика данных:")
        logger.info(f"  Всего записей: {len(df)}")
        logger.info(f"  Период: {df['year'].min()}-{df['year'].max()}")
        logger.info(f"  Записей с процентом заболеваемости: {df['morbidity_percentage'].notna().sum()}")
        logger.info(f"  Распределение рисков:")
        logger.info(f"    {df['risk_level'].value_counts().to_dict()}")
        
        return df


def main():
    """Основная функция"""
    transformer = DataTransformer()
    
    try:
        df = transformer.transform_and_save()
        print(f"\nТрансформация завершена успешно!")
        print(f"Данные сохранены в {PROCESSED_DATA_DIR / 'influenza_data.parquet'}")
        print(f"\nПример данных:")
        print(df[['year', 'week', 'morbidity_percentage', 'risk_level']].head(10))
    except FileNotFoundError as e:
        logger.error(str(e))
        logger.info("Сначала запустите scraper.py для сбора данных")


if __name__ == "__main__":
    main()
