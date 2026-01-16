"""
Скрипт быстрого запуска ETL pipeline
Выполняет сбор и обработку данных в один клик
"""

import sys
from pathlib import Path

# Добавляем scripts в путь
scripts_dir = Path(__file__).parent / "scripts"
sys.path.insert(0, str(scripts_dir.parent))

from scripts.etl.scraper import InfluenzaScraper
from scripts.etl.transformer import DataTransformer
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Основная функция для запуска ETL pipeline"""
    
    print("=" * 60)
    print("ETL Pipeline: Сбор и обработка данных ОРВИ")
    print("=" * 60)
    print()
    
    # Шаг 1: Сбор данных
    print("Шаг 1: Сбор данных с influenza.spb.ru")
    print("-" * 60)
    scraper = InfluenzaScraper()
    
    # Можно изменить период сбора, если нужно протестировать на малом объеме
    # Для полного сбора используйте: start_year=2010, end_year=2025
    print("\nНачинаем сбор данных (это может занять длительное время)...")
    print("Для тестирования можно ограничить период в скрипте.\n")
    
    df = scraper.scrape_period(start_year=2010, end_year=2025, start_week=1, end_week=52)
    scraper.save_to_csv(df)
    
    print(f"\n✓ Собрано {len(df)} записей")
    print(f"✓ Данные сохранены в data/raw/influenza_raw_data.csv")
    print()
    
    # Шаг 2: Обработка данных
    print("Шаг 2: Обработка и трансформация данных")
    print("-" * 60)
    transformer = DataTransformer()
    
    processed_df = transformer.transform_and_save()
    
    print(f"\n✓ Обработано {len(processed_df)} записей")
    print(f"✓ Данные сохранены в data/processed/influenza_data.parquet")
    print()
    
    # Статистика
    print("=" * 60)
    print("Статистика обработанных данных:")
    print("=" * 60)
    print(f"  Всего записей: {len(processed_df)}")
    print(f"  Период: {processed_df['year'].min()}-{processed_df['year'].max()}")
    print(f"  Записей с процентом заболеваемости: {processed_df['morbidity_percentage'].notna().sum()}")
    print(f"  Распределение рисков:")
    risk_counts = processed_df['risk_level'].value_counts()
    for risk_level, count in risk_counts.items():
        print(f"    {risk_level}: {count}")
    print()
    
    print("=" * 60)
    print("ETL Pipeline завершен успешно!")
    print("=" * 60)
    print("\nСледующие шаги:")
    print("  1. Запустите API: python api/main.py")
    print("  2. Запустите веб-интерфейс: streamlit run web/streamlit_app.py")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПрервано пользователем")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Ошибка при выполнении ETL: {e}", exc_info=True)
        sys.exit(1)
