"""
Модели данных для API (Pydantic)
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List


class RiskLevel(str):
    """Уровни риска"""
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class Statistics(BaseModel):
    """Статистика за исторический период"""
    mean: Optional[float] = Field(None, description="Среднее значение")
    median: Optional[float] = Field(None, description="Медиана")
    min: Optional[float] = Field(None, description="Минимальное значение")
    max: Optional[float] = Field(None, description="Максимальное значение")
    years_count: int = Field(..., description="Количество лет в выборке")


class CurrentData(BaseModel):
    """Текущие данные за неделю"""
    morbidity_percentage: Optional[float] = Field(None, description="Процент заболеваемости")
    flu_detection_pct: Optional[float] = Field(None, description="Процент диагностирования гриппа")


class RiskResponse(BaseModel):
    """Ответ API с информацией о риске"""
    year: int = Field(..., description="Год")
    week: int = Field(..., description="Номер недели")
    risk_level: str = Field(..., description="Уровень риска (LOW/MODERATE/HIGH/CRITICAL)")
    risk_score: Optional[float] = Field(None, ge=0, le=100, description="Риск-скор от 0 до 100")
    morbidity_percentage: Optional[float] = Field(None, description="Процент заболеваемости относительно базовой линии")
    statistics: Statistics = Field(..., description="Историческая статистика")
    current_data: Optional[CurrentData] = Field(None, description="Текущие данные")
    message: Optional[str] = Field(None, description="Дополнительное сообщение")


class Recommendation(BaseModel):
    """Рекомендации по профилактике"""
    title: str = Field(..., description="Название уровня риска")
    description: str = Field(..., description="Описание")
    actions: List[str] = Field(..., description="Список рекомендаций")


class RecommendationResponse(BaseModel):
    """Ответ API с рекомендациями"""
    risk_level: str = Field(..., description="Уровень риска")
    recommendation: Recommendation = Field(..., description="Рекомендации")


class HealthResponse(BaseModel):
    """Ответ для health check"""
    status: str = "ok"
    version: str = "1.0.0"
