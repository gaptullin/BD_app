"""
FastAPI приложение для получения данных о риске заболевания ОРВИ
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import sys
from pathlib import Path

# Добавляем корневую директорию проекта в путь
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scripts.analysis.risk_calculator import RiskCalculator
from api.models import RiskResponse, RecommendationResponse, Recommendation, HealthResponse

# Инициализация приложения
app = FastAPI(
    title="ОРВИ Risk API",
    description="API для получения информации о риске заболевания ОРВИ на основе данных НИИ гриппа",
    version="1.0.0"
)

# Настройка CORS для работы с веб-интерфейсом и Android приложением
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене ограничить конкретными доменами
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация калькулятора риска
try:
    risk_calculator = RiskCalculator()
except FileNotFoundError as e:
    print(f"ВНИМАНИЕ: {e}")
    print("Запустите ETL pipeline для создания данных.")
    risk_calculator = None


@app.get("/", response_model=HealthResponse)
async def root():
    """Корневой эндпоинт"""
    return HealthResponse(status="ok", version="1.0.0")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка здоровья API"""
    if risk_calculator is None:
        return HealthResponse(status="error", version="1.0.0")
    return HealthResponse(status="ok", version="1.0.0")


@app.get("/api/risk/current", response_model=RiskResponse)
async def get_current_risk():
    """
    Получает оценку риска для текущей недели года
    
    Returns:
        RiskResponse с данными о риске
    """
    if risk_calculator is None:
        raise HTTPException(status_code=503, detail="Данные не загружены. Запустите ETL pipeline.")
    
    try:
        risk_data = risk_calculator.get_risk_for_week()
        return RiskResponse(**risk_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при расчете риска: {str(e)}")


@app.get("/api/risk/{year}/{week}", response_model=RiskResponse)
async def get_risk_for_week(year: int, week: int):
    """
    Получает оценку риска для указанной недели и года
    
    Args:
        year: Год (2010-2025)
        week: Номер недели (1-52)
        
    Returns:
        RiskResponse с данными о риске
    """
    if risk_calculator is None:
        raise HTTPException(status_code=503, detail="Данные не загружены. Запустите ETL pipeline.")
    
    if year < 2010 or year > 2025:
        raise HTTPException(status_code=400, detail="Год должен быть в диапазоне 2010-2025")
    
    if week < 1 or week > 52:
        raise HTTPException(status_code=400, detail="Неделя должна быть в диапазоне 1-52")
    
    try:
        risk_data = risk_calculator.get_risk_for_week(year=year, week=week)
        return RiskResponse(**risk_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при расчете риска: {str(e)}")


@app.get("/api/statistics/{week}", response_model=dict)
async def get_statistics_for_week(week: int):
    """
    Получает статистику за 15 лет для указанной недели года
    
    Args:
        week: Номер недели (1-52)
        
    Returns:
        Словарь со статистикой
    """
    if risk_calculator is None:
        raise HTTPException(status_code=503, detail="Данные не загружены. Запустите ETL pipeline.")
    
    if week < 1 or week > 52:
        raise HTTPException(status_code=400, detail="Неделя должна быть в диапазоне 1-52")
    
    try:
        if risk_calculator.statistics_cache is None:
            risk_calculator._calculate_statistics()
        
        week_stats = risk_calculator.statistics_cache[
            risk_calculator.statistics_cache['week'] == week
        ]
        
        if len(week_stats) == 0:
            raise HTTPException(status_code=404, detail=f"Нет данных для недели {week}")
        
        stats = week_stats.iloc[0].to_dict()
        
        # Конвертируем numpy типы в нативные Python типы
        result = {}
        for key, value in stats.items():
            if hasattr(value, 'item'):  # numpy типы
                result[key] = value.item()
            else:
                result[key] = value
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении статистики: {str(e)}")


@app.get("/api/recommendations", response_model=RecommendationResponse)
async def get_recommendations(risk_level: str = None):
    """
    Получает рекомендации по профилактике на основе уровня риска
    
    Args:
        risk_level: Уровень риска (LOW/MODERATE/HIGH/CRITICAL). 
                   Если не указан, используется уровень для текущей недели.
        
    Returns:
        RecommendationResponse с рекомендациями
    """
    if risk_calculator is None:
        raise HTTPException(status_code=503, detail="Данные не загружены. Запустите ETL pipeline.")
    
    try:
        if risk_level is None:
            # Получаем текущий риск
            current_risk = risk_calculator.get_risk_for_week()
            risk_level = current_risk['risk_level']
        
        if risk_level not in ['LOW', 'MODERATE', 'HIGH', 'CRITICAL', 'UNKNOWN']:
            raise HTTPException(status_code=400, detail="Неверный уровень риска")
        
        recommendations = risk_calculator.get_recommendations(risk_level)
        
        return RecommendationResponse(
            risk_level=risk_level,
            recommendation=Recommendation(**recommendations)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении рекомендаций: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
