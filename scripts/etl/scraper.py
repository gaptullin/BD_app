"""
ETL Pipeline: Web Scraper для сбора данных с influenza.spb.ru
Извлекает данные из HTML страниц бюллетеней за период 2010-2025
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from pathlib import Path
from typing import Dict, Optional
import logging
import re

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_URL = "https://www.influenza.spb.ru/surveillance/flu-bulletin/"
DATA_DIR = Path(__file__).parent.parent.parent / "data" / "raw"


class InfluenzaScraper:
    """Класс для парсинга данных о заболеваемости гриппом и ОРВИ"""
    
    def __init__(self, base_url: str = BASE_URL, delay: float = 1.0):
        """
        Инициализация скрапера
        
        Args:
            base_url: Базовый URL сайта
            delay: Задержка между запросами (секунды)
        """
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    def fetch_bulletin(self, year: int, week: int) -> Optional[BeautifulSoup]:
        """
        Загружает HTML страницу бюллетеня
        
        Args:
            year: Год
            week: Номер недели
            
        Returns:
            BeautifulSoup объект или None при ошибке
        """
        url = f"{self.base_url}?year={year}&week={week}"
        try:
            logger.info(f"Загрузка данных: {year}, неделя {week}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Проверка на редирект или пустую страницу
            if len(response.content) < 1000:
                logger.warning(f"Слишком маленький ответ для {year}-W{week}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            time.sleep(self.delay)  # Вежливая задержка
            return soup
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка при загрузке {year}-W{week}: {e}")
            return None
    
    def extract_percentage_from_text(self, text: str) -> Optional[float]:
        """
        Извлекает процентное значение из текста
        
        Args:
            text: Текст для парсинга
            
        Returns:
            Числовое значение процента или None
        """
        if not text or text == '-':
            return None
        
        # Удаляем пробелы и ищем число с знаком минус или плюс
        text = text.strip().replace(',', '.')
        
        # Поиск паттернов: "-37.2%", "37.2%", "-37,2%" и т.д.
        pattern = r'([+-]?\d+\.?\d*)%?'
        matches = re.findall(pattern, text)
        
        if matches:
            try:
                return float(matches[0])
            except ValueError:
                pass
        
        return None
    
    def parse_bulletin_data(self, soup: BeautifulSoup, year: int, week: int) -> Dict:
        """
        Извлекает структурированные данные из HTML страницы
        
        Args:
            soup: BeautifulSoup объект
            year: Год
            week: Номер недели
            
        Returns:
            Словарь с извлеченными данными
        """
        data = {
            'year': year,
            'week': week,
            'morbidity_percentage': None,
            'flu_detection_pct': None,
            'flu_type_h1': None,
            'flu_type_h3': None,
            'flu_type_b': None,
            'flu_type_unknown': None,
            'orvi_nonflu_pct_pcr': None,
            'orvi_nonflu_pct_if': None,
            'conclusion_text': None
        }
        
        if not soup:
            return data
        
        try:
            # Ищем заключение - обычно содержит процент относительно базовой линии
            conclusion_section = soup.find(string=re.compile(r'уровень заболеваемости|превышение эпидемических порогов'))
            if conclusion_section:
                conclusion_text = conclusion_section.strip()
                data['conclusion_text'] = conclusion_text
                
                # Извлекаем процент заболеваемости из заключения
                # Пример: "был ниже базовой линии для России в целом на 37.2%"
                pattern = r'(?:ниже|выше|на)\s+([+-]?\d+\.?\d*)%'
                matches = re.findall(pattern, conclusion_text, re.IGNORECASE)
                if matches:
                    data['morbidity_percentage'] = float(matches[0])
            
            # Поиск в таблицах
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) < 2:
                        continue
                    
                    cell_text = ' '.join([cell.get_text(strip=True) for cell in cells])
                    
                    # Поиск процента диагностирования гриппа
                    if 'грипп' in cell_text.lower() or 'диагностированных случаев гриппа' in cell_text.lower():
                        for cell in cells:
                            text = cell.get_text(strip=True)
                            pct = self.extract_percentage_from_text(text)
                            if pct is not None and data['flu_detection_pct'] is None:
                                data['flu_detection_pct'] = abs(pct)
                    
                    # Поиск процента ОРВИ негриппозной этиологии
                    if 'орви негриппозной' in cell_text.lower() or 'негриппозной этиологии' in cell_text.lower():
                        # Ищем проценты в этой строке
                        for cell in cells:
                            text = cell.get_text(strip=True)
                            pct = self.extract_percentage_from_text(text)
                            if pct is not None:
                                if data['orvi_nonflu_pct_pcr'] is None:
                                    data['orvi_nonflu_pct_pcr'] = abs(pct)
                                elif data['orvi_nonflu_pct_if'] is None:
                                    data['orvi_nonflu_pct_if'] = abs(pct)
            
            # Альтернативный поиск в тексте страницы
            page_text = soup.get_text()
            
            # Поиск процент заболеваемости относительно базовой линии
            if data['morbidity_percentage'] is None:
                patterns = [
                    r'ниже базовой линии.*?на\s+(\d+\.?\d*)%',
                    r'выше базовой линии.*?на\s+(\d+\.?\d*)%',
                    r'превышение.*?на\s+(\d+\.?\d*)%',
                ]
                for pattern in patterns:
                    matches = re.findall(pattern, page_text, re.IGNORECASE)
                    if matches:
                        value = float(matches[0])
                        # Определяем знак на основе контекста
                        context = re.search(pattern, page_text, re.IGNORECASE)
                        if context and 'ниже' in context.group(0).lower():
                            value = -value
                        data['morbidity_percentage'] = value
                        break
            
            # Поиск процента диагностирования ОРВИ
            if data['orvi_nonflu_pct_pcr'] is None:
                pattern = r'негриппозной этиологии составила\s+(\d+\.?\d*)%'
                matches = re.findall(pattern, page_text, re.IGNORECASE)
                if matches:
                    data['orvi_nonflu_pct_pcr'] = float(matches[0])
                    if len(matches) > 1:
                        data['orvi_nonflu_pct_if'] = float(matches[1])
            
        except Exception as e:
            logger.error(f"Ошибка при парсинге данных для {year}-W{week}: {e}")
        
        return data
    
    def scrape_period(self, start_year: int = 2010, end_year: int = 2025, 
                     start_week: int = 1, end_week: int = 52) -> pd.DataFrame:
        """
        Собирает данные за указанный период
        
        Args:
            start_year: Начальный год
            end_year: Конечный год (включительно)
            start_week: Начальная неделя
            end_week: Конечная неделя
            
        Returns:
            DataFrame с собранными данными
        """
        all_data = []
        
        for year in range(start_year, end_year + 1):
            # Определяем количество недель в году
            weeks_in_year = 52
            if year == end_year:
                weeks_in_year = min(end_week, 52)
            
            for week in range(1, weeks_in_year + 1):
                if year == start_year and week < start_week:
                    continue
                
                soup = self.fetch_bulletin(year, week)
                data = self.parse_bulletin_data(soup, year, week)
                all_data.append(data)
                
                # Сохраняем промежуточные результаты каждые 10 недель
                if len(all_data) % 10 == 0:
                    logger.info(f"Собрано данных: {len(all_data)} записей")
        
        df = pd.DataFrame(all_data)
        logger.info(f"Всего собрано данных: {len(df)} записей")
        
        return df
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = "influenza_raw_data.csv"):
        """
        Сохраняет данные в CSV файл
        
        Args:
            df: DataFrame для сохранения
            filename: Имя файла
        """
        filepath = DATA_DIR / filename
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"Данные сохранены в {filepath}")


def main():
    """Основная функция для запуска скрапера"""
    scraper = InfluenzaScraper()
    
    # Собираем данные за период 2010-2025
    df = scraper.scrape_period(start_year=2010, end_year=2025, start_week=1, end_week=52)
    
    # Сохраняем результаты
    scraper.save_to_csv(df)
    
    print(f"\nСобрано данных: {len(df)} записей")
    print(f"Данные с процентом заболеваемости: {df['morbidity_percentage'].notna().sum()}")
    print(f"\nПервые 5 записей:")
    print(df.head())


if __name__ == "__main__":
    main()
