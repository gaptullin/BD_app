# 🚀 Быстрый старт

## Краткая инструкция по запуску проекта

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Сбор данных (первый запуск)

**Важно:** Сбор данных может занять 13-15 часов из-за большого объема (780 недель за 15 лет).

```bash
# Вариант 1: Полный ETL pipeline (рекомендуется)
python run_etl.py

# Вариант 2: Пошаговый запуск
python scripts/etl/scraper.py      # Сбор данных (долго!)
python scripts/etl/transformer.py  # Обработка данных
```

### 3. Запуск API сервера

```bash
python api/main.py
# или
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

API будет доступен на http://localhost:8000
Документация: http://localhost:8000/docs

### 4. Запуск веб-интерфейса

В новом терминале:

```bash
streamlit run web/streamlit_app.py
```

Веб-интерфейс будет доступен на http://localhost:8501

### 5. Android приложение

1. Откройте проект в Android Studio
2. Измените `BASE_URL` в `InfluenzaRiskApi.kt` на IP вашего компьютера
3. Соберите и установите приложение
4. Добавьте виджет на домашний экран

## 📊 Использование API

### Получить текущий риск:

```bash
curl http://localhost:8000/api/risk/current
```

### Получить риск для конкретной недели:

```bash
curl http://localhost:8000/api/risk/2024/37
```

### Получить рекомендации:

```bash
curl http://localhost:8000/api/recommendations?risk_level=HIGH
```

## 🔧 Тестирование на малом объеме

Для быстрого тестирования измените в `scripts/etl/scraper.py`:

```python
# Тест на последнем году
df = scraper.scrape_period(start_year=2024, end_year=2025, start_week=1, end_week=52)

# Или только последние 10 недель
df = scraper.scrape_period(start_year=2025, end_year=2025, start_week=40, end_week=52)
```

## ❓ Проблемы и решения

### API недоступен для Android

1. Убедитесь, что API запущен на `0.0.0.0`, а не на `localhost`
2. Проверьте, что фаервол разрешает подключения к порту 8000
3. Используйте IP адрес компьютера в локальной сети, а не `localhost`

### Данные не загружаются

1. Проверьте подключение к интернету
2. Убедитесь, что сайт influenza.spb.ru доступен
3. Проверьте логи в консоли

### Виджет не обновляется

Виджет обновляется автоматически каждый час. Для немедленного обновления:
1. Удалите виджет с экрана
2. Добавьте его заново
