# 🚀 Быстрое развертывание в 3 шага

## Вариант 1: Streamlit Cloud (рекомендуется)

### Шаг 1: Загрузите проект на GitHub

1. Создайте репозиторий на GitHub
2. Загрузите весь проект
3. **Важно**: Убедитесь, что файл `data/processed/influenza_data.parquet` загружен

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/your-repo.git
git push -u origin main
```

### Шаг 2: Развертывание API на Railway

1. Перейдите на https://railway.app
2. Нажмите "New Project" → "Deploy from GitHub repo"
3. Выберите ваш репозиторий
4. Railway автоматически определит Python и запустит API
5. Скопируйте URL вашего API (например: `https://your-app.railway.app`)

### Шаг 3: Развертывание веб-интерфейса на Streamlit Cloud

1. Перейдите на https://share.streamlit.io
2. Войдите через GitHub
3. Нажмите "New app"
4. Выберите:
   - Repository: ваш репозиторий
   - Branch: main
   - Main file path: `web/streamlit_app.py`
5. В "Advanced settings" → "Secrets" добавьте:
   ```
   API_BASE_URL=https://your-app.railway.app
   ```
6. Нажмите "Deploy"

**Готово!** Ваше приложение доступно по адресу: `https://your-app.streamlit.app`

## Вариант 2: Render (все в одном)

1. Загрузите проект на GitHub (см. Шаг 1 выше)
2. Перейдите на https://render.com
3. Нажмите "New" → "Blueprint"
4. Подключите репозиторий
5. Render автоматически развернет оба сервиса из `render.yaml`

## После развертывания

### Обновите Android приложение

Откройте `android/app/src/main/java/ru/influenza/risk/api/InfluenzaRiskApi.kt`:

```kotlin
private const val BASE_URL = "https://your-app.railway.app/"
```

Пересоберите и переустановите приложение.

### Проверка работы

1. Откройте веб-интерфейс: `https://your-app.streamlit.app`
2. Откройте API документацию: `https://your-app.railway.app/docs`
3. Проверьте здоровье API: `https://your-app.railway.app/health`

## Решение проблем

### API не отвечает

- Проверьте логи на Railway/Render
- Убедитесь, что файл данных существует
- Проверьте переменные окружения

### Веб-интерфейс не подключается к API

- Проверьте правильность `API_BASE_URL` в Streamlit Cloud secrets
- Убедитесь, что API доступен по HTTPS
- Проверьте CORS настройки (уже настроены для всех доменов)

### Данные не загружаются

- Убедитесь, что `data/processed/influenza_data.parquet` в репозитории
- Проверьте размер файла (должен быть < 100MB для GitHub)
- Если файл большой, используйте Git LFS или храните данные отдельно
