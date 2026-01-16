# 🚀 Развертывание приложения в интернете

## Быстрый старт: Streamlit Cloud (Веб) + Railway (API)

### Шаг 1: Подготовка репозитория GitHub

1. Создайте репозиторий на GitHub
2. Загрузите весь проект в репозиторий
3. **Важно**: Добавьте файл `data/processed/influenza_data.parquet` в репозиторий (это нужно для работы)

### Шаг 2: Развертывание API на Railway

1. Перейдите на https://railway.app
2. Зарегистрируйтесь через GitHub
3. Нажмите "New Project" → "Deploy from GitHub repo"
4. Выберите ваш репозиторий
5. Railway автоматически определит Python проект
6. В настройках переменных окружения добавьте (если нужно):
   ```
   PORT=8000
   ```
7. Railway автоматически запустит API по команде из `Procfile`

**API будет доступен по адресу типа**: `https://your-app-name.railway.app`

### Шаг 3: Развертывание веб-интерфейса на Streamlit Cloud

1. Перейдите на https://share.streamlit.io
2. Войдите через GitHub
3. Нажмите "New app"
4. Выберите репозиторий и ветку
5. Укажите путь к файлу: `web/streamlit_app.py`
6. В настройках переменных окружения добавьте:
   ```
   API_BASE_URL=https://your-app-name.railway.app
   ```
7. Нажмите "Deploy"

**Веб-интерфейс будет доступен по адресу типа**: `https://your-app-name.streamlit.app`

## Альтернативный вариант: Render

### Шаг 1: Создайте репозиторий на GitHub

### Шаг 2: Развертывание на Render

1. Перейдите на https://render.com
2. Зарегистрируйтесь через GitHub
3. Нажмите "New" → "Blueprint"
4. Подключите репозиторий
5. Render автоматически обнаружит `render.yaml` и развернет оба сервиса

## Обновление Android приложения

После развертывания API, обновите URL в Android приложении:

```kotlin
// android/app/src/main/java/ru/influenza/risk/api/InfluenzaRiskApi.kt
private const val BASE_URL = "https://your-app-name.railway.app/"
```

## Важные замечания

1. **Данные**: Файл `data/processed/influenza_data.parquet` должен быть в репозитории
2. **Размер данных**: Убедитесь, что размер файла не превышает лимиты хостинга
3. **CORS**: API уже настроен для приема запросов со всех доменов
4. **Бесплатные планы**: Railway и Streamlit Cloud имеют ограничения по использованию
