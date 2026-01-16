"""
Модуль расчета риска заболевания ОРВИ
На основе исторических данных за 15 лет вычисляет статистику для каждой недели года
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "processed"


class RiskCalculator:
    """Класс для расчета риска заболевания на основе исторических данных"""
    
    def __init__(self, data_file: str = "influenza_data.parquet"):
        """
        Инициализация калькулятора риска
        
        Args:
            data_file: Имя файла с данными в формате Parquet
        """
        self.data_file = DATA_DIR / data_file
        self.df: Optional[pd.DataFrame] = None
        self.statistics_cache: Optional[pd.DataFrame] = None
        self.load_data()
    
    def load_data(self):
        """Загружает данные из Parquet файла"""
        if not self.data_file.exists():
            raise FileNotFoundError(
                f"Файл данных {self.data_file} не найден. "
                f"Сначала запустите ETL pipeline (scraper.py и transformer.py)"
            )
        
        self.df = pd.read_parquet(self.data_file)
        logger.info(f"Загружено {len(self.df)} записей из {self.data_file}")
        self._calculate_statistics()
    
    def _calculate_statistics(self):
        """
        Вычисляет статистику по неделям года на основе всех исторических данных
        """
        if self.df is None or len(self.df) == 0:
            return
        
        # Группируем по неделе года
        stats = []
        
        for week in range(1, 53):
            week_data = self.df[self.df['week'] == week]
            
            if len(week_data) == 0:
                continue
            
            # Фильтруем валидные данные (не NaN)
            valid_morbidity = week_data['morbidity_percentage'].dropna()
            
            stat = {
                'week': week,
                'count': len(week_data),
                'count_valid': len(valid_morbidity),
            }
            
            if len(valid_morbidity) > 0:
                stat.update({
                    'mean': float(valid_morbidity.mean()),
                    'median': float(valid_morbidity.median()),
                    'std': float(valid_morbidity.std()),
                    'min': float(valid_morbidity.min()),
                    'max': float(valid_morbidity.max()),
                    'q25': float(valid_morbidity.quantile(0.25)),
                    'q75': float(valid_morbidity.quantile(0.75)),
                })
                
                # Средний риск
                stat['mean_risk_level'] = self._categorize_risk(stat['mean'])
                stat['median_risk_level'] = self._categorize_risk(stat['median'])
            else:
                stat.update({
                    'mean': None,
                    'median': None,
                    'std': None,
                    'min': None,
                    'max': None,
                    'q25': None,
                    'q75': None,
                    'mean_risk_level': 'UNKNOWN',
                    'median_risk_level': 'UNKNOWN',
                })
            
            # Статистика по процентам диагностирования
            for col in ['flu_detection_pct', 'orvi_nonflu_pct_pcr', 'orvi_nonflu_pct_if']:
                if col in week_data.columns:
                    valid_col = week_data[col].dropna()
                    if len(valid_col) > 0:
                        stat[f'{col}_mean'] = float(valid_col.mean())
                        stat[f'{col}_median'] = float(valid_col.median())
            
            stats.append(stat)
        
        self.statistics_cache = pd.DataFrame(stats)
        logger.info(f"Статистика рассчитана для {len(self.statistics_cache)} недель")
    
    @staticmethod
    def _categorize_risk(percentage: float) -> str:
        """
        Категоризация риска на основе процента заболеваемости
        
        Args:
            percentage: Процент относительно базовой линии
            
        Returns:
            Категория риска
        """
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
    
    def get_current_week(self) -> Tuple[int, int]:
        """
        Определяет текущий год и неделю
        
        Returns:
            Кортеж (год, номер_недели)
        """
        now = datetime.now()
        year = now.year
        # ISO неделя года (1-53)
        week = int(now.strftime('%V'))
        return year, week
    
    def get_risk_for_week(self, year: Optional[int] = None, week: Optional[int] = None) -> Dict:
        """
        Получает оценку риска для указанной недели
        
        Args:
            year: Год (если None, используется текущий)
            week: Номер недели (если None, используется текущая)
            
        Returns:
            Словарь с данными о риске
        """
        if year is None or week is None:
            year, week = self.get_current_week()
        
        # Получаем историческую статистику для этой недели
        if self.statistics_cache is None:
            self._calculate_statistics()
        
        week_stats = self.statistics_cache[self.statistics_cache['week'] == week]
        
        if len(week_stats) == 0:
            return {
                'year': year,
                'week': week,
                'risk_level': 'UNKNOWN',
                'risk_score': None,
                'message': 'Недостаточно данных для этой недели'
            }
        
        stats = week_stats.iloc[0]
        
        # Получаем текущие данные, если они есть
        current_data = None
        if self.df is not None:
            current_data = self.df[(self.df['year'] == year) & (self.df['week'] == week)]
            if len(current_data) > 0:
                current_data = current_data.iloc[0]
        
        # Используем среднее значение за 15 лет как базовый риск
        mean_percentage = stats.get('mean')
        median_percentage = stats.get('median')
        
        # Используем медиану, если среднее недоступно
        base_percentage = mean_percentage if pd.notna(mean_percentage) else median_percentage
        
        # Если есть текущие данные, учитываем их
        if current_data is not None:
            try:
                # Получаем значение из Series/DataFrame напрямую
                # Используем try/except для безопасного доступа
                try:
                    current_percentage = current_data['morbidity_percentage']
                except (KeyError, TypeError):
                    current_percentage = None
                
                # Проверяем, что значение не None и не NaN
                if current_percentage is not None:
                    try:
                        # Конвертируем в число и проверяем на NaN
                        current_percentage_val = float(current_percentage)
                        if pd.notna(current_percentage_val) and pd.notna(base_percentage):
                            # Комбинируем исторический тренд и текущее значение
                            # Вес 70% на историю, 30% на текущее значение
                            base_percentage = 0.7 * float(base_percentage) + 0.3 * current_percentage_val
                    except (ValueError, TypeError):
                        # Если не удалось конвертировать, используем только базовый процент
                        pass
            except (KeyError, TypeError, ValueError, AttributeError):
                # Если не удалось получить значение, используем только базовый процент
                pass
        
        risk_level = self._categorize_risk(base_percentage) if pd.notna(base_percentage) else 'UNKNOWN'
        
        # Вычисляем риск-скор (0-100)
        if pd.notna(base_percentage):
            risk_score = max(0, min(100, 50 + base_percentage))
        else:
            risk_score = None
        
        result = {
            'year': year,
            'week': week,
            'risk_level': risk_level,
            'risk_score': round(risk_score, 1) if risk_score is not None else None,
            'morbidity_percentage': round(base_percentage, 1) if pd.notna(base_percentage) else None,
            'statistics': {
                'mean': round(stats.get('mean', 0), 1) if pd.notna(stats.get('mean')) else None,
                'median': round(stats.get('median', 0), 1) if pd.notna(stats.get('median')) else None,
                'min': round(stats.get('min', 0), 1) if pd.notna(stats.get('min')) else None,
                'max': round(stats.get('max', 0), 1) if pd.notna(stats.get('max')) else None,
                'years_count': int(stats.get('count', 0)),
            },
            'current_data': None
        }
        
        if current_data is not None:
            try:
                # Безопасное получение значений из Series
                morbidity_val = None
                flu_detection_val = None
                
                if isinstance(current_data, pd.Series):
                    morbidity_val = current_data.get('morbidity_percentage', None)
                    flu_detection_val = current_data.get('flu_detection_pct', None)
                elif hasattr(current_data, 'get'):
                    morbidity_val = current_data.get('morbidity_percentage', None)
                    flu_detection_val = current_data.get('flu_detection_pct', None)
                
                # Конвертируем в числа и проверяем на NaN
                morbidity_final = None
                flu_detection_final = None
                
                if morbidity_val is not None:
                    try:
                        val = float(morbidity_val)
                        if pd.notna(val):
                            morbidity_final = round(val, 1)
                    except (ValueError, TypeError):
                        pass
                
                if flu_detection_val is not None:
                    try:
                        val = float(flu_detection_val)
                        if pd.notna(val):
                            flu_detection_final = round(val, 1)
                    except (ValueError, TypeError):
                        pass
                
                result['current_data'] = {
                    'morbidity_percentage': morbidity_final,
                    'flu_detection_pct': flu_detection_final,
                }
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                # Если не удалось получить значения, оставляем None
                result['current_data'] = {
                    'morbidity_percentage': None,
                    'flu_detection_pct': None,
                }
        
        return result
    
    def get_recommendations(self, risk_level: str) -> Dict:
        """
        Получает рекомендации на основе уровня риска
        
        Args:
            risk_level: Уровень риска (LOW, MODERATE, HIGH, CRITICAL)
            
        Returns:
            Словарь с рекомендациями
        """
        return self._get_recommendations_dict(risk_level)
    
    @staticmethod
    def _get_recommendations_dict(risk_level: str) -> Dict:
        """
        Получает словарь с рекомендациями на основе уровня риска
        
        Args:
            risk_level: Уровень риска (LOW, MODERATE, HIGH, CRITICAL)
            
        Returns:
            Словарь с рекомендациями
        """
        recommendations = {
            'LOW': {
                'title': 'Низкий риск',
                'description': 'Уровень заболеваемости ниже базовой линии. Риск заражения минимальный.',
                'actions': [
                    'Соблюдайте базовые правила гигиены',
                    'Регулярно мойте руки',
                    'Проветривайте помещения',
                ]
            },
            'MODERATE': {
                'title': 'Умеренный риск',
                'description': 'Уровень заболеваемости близок к базовой линии. Соблюдайте меры предосторожности.',
                'actions': [
                    'Усильте меры гигиены',
                    'Избегайте массовых скоплений людей при возможности',
                    'Носите маску в общественных местах',
                    'Принимайте витамины и укрепляйте иммунитет',
                    'Регулярно проветривайте и увлажняйте воздух в помещении',
                ]
            },
            'HIGH': {
                'title': 'Высокий риск',
                'description': 'Уровень заболеваемости значительно превышает базовую линию. Повышенные меры защиты.',
                'actions': [
                    'Обязательно носите маску в общественных местах',
                    'Избегайте массовых мероприятий и скоплений людей',
                    'Ограничьте контакты с заболевшими',
                    'Усильте гигиену рук (мытье и дезинфекция)',
                    'Принимайте профилактические витамины (D, C)',
                    'Рассмотрите вакцинацию от гриппа',
                    'Избегайте переохлаждения',
                    'Укрепляйте иммунитет правильным питанием и сном',
                ]
            },
            'CRITICAL': {
                'title': 'Критический риск',
                'description': 'Уровень заболеваемости критически высок. Максимальные меры предосторожности.',
                'actions': [
                    'Обязательное ношение масок в общественных местах',
                    'Избегайте любых массовых мероприятий',
                    'Работайте из дома, если это возможно',
                    'Ограничьте передвижения и контакты',
                    'Соблюдайте строгую гигиену рук и поверхностей',
                    'Пройдите вакцинацию от гриппа',
                    'При первых симптомах обращайтесь к врачу',
                    'Поддерживайте иммунитет: правильное питание, сон, витамины',
                    'Избегайте стрессов и переутомления',
                ]
            },
            'UNKNOWN': {
                'title': 'Недостаточно данных',
                'description': 'Недостаточно данных для оценки риска.',
                'actions': [
                    'Соблюдайте базовые меры профилактики',
                    'Следите за актуальной информацией о заболеваемости',
                ]
            }
        }
        
        return recommendations.get(risk_level, recommendations['UNKNOWN'])


def main():
    """Тестовая функция"""
    try:
        calculator = RiskCalculator()
        
        # Получаем текущий риск
        current_risk = calculator.get_risk_for_week()
        print("\nТекущий риск:")
        print(f"  Неделя: {current_risk['week']}, Год: {current_risk['year']}")
        print(f"  Уровень риска: {current_risk['risk_level']}")
        print(f"  Риск-скор: {current_risk['risk_score']}")
        
        # Получаем рекомендации
        recommendations = calculator.get_recommendations(current_risk['risk_level'])
        print(f"\nРекомендации:")
        print(f"  {recommendations['title']}")
        print(f"  {recommendations['description']}")
        print("  Действия:")
        for action in recommendations['actions']:
            print(f"    - {action}")
        
    except FileNotFoundError as e:
        logger.error(str(e))


if __name__ == "__main__":
    main()
