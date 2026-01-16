"""
Веб-интерфейс для мониторинга риска заболевания ОРВИ
Streamlit приложение с визуализацией данных
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Добавляем корневую директорию в путь
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scripts.analysis.risk_calculator import RiskCalculator

# Конфигурация страницы
st.set_page_config(
    page_title="Риск заболевания ОРВИ",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Настройка API URL
import os

# Пытаемся получить URL из переменных окружения (для продакшена)
DEFAULT_API_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

API_BASE_URL = st.sidebar.text_input(
    "API URL", 
    value=DEFAULT_API_URL,
    help="URL API сервера (по умолчанию из переменной окружения API_BASE_URL)"
)

# Кэширование калькулятора риска
@st.cache_resource
def get_risk_calculator():
    """Получает экземпляр калькулятора риска"""
    try:
        return RiskCalculator()
    except FileNotFoundError as e:
        st.error(f"Ошибка загрузки данных: {e}")
        return None

# Функции для работы с API
def fetch_from_api(endpoint: str):
    """Выполняет запрос к API"""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Ошибка подключения к API: {e}")
        st.info("Убедитесь, что API сервер запущен: `python api/main.py` или `uvicorn api.main:app`")
        return None

def get_color_for_risk(risk_level: str) -> str:
    """Возвращает цвет для уровня риска"""
    colors = {
        'LOW': '#28a745',      # Зеленый
        'MODERATE': '#ffc107',  # Желтый
        'HIGH': '#fd7e14',      # Оранжевый
        'CRITICAL': '#dc3545',  # Красный
        'UNKNOWN': '#6c757d'    # Серый
    }
    return colors.get(risk_level, '#6c757d')

def get_emoji_for_risk(risk_level: str) -> str:
    """Возвращает эмодзи для уровня риска"""
    emojis = {
        'LOW': '🟢',
        'MODERATE': '🟡',
        'HIGH': '🟠',
        'CRITICAL': '🔴',
        'UNKNOWN': '⚪'
    }
    return emojis.get(risk_level, '⚪')

# Заголовок
st.title("🦠 Мониторинг риска заболевания ОРВИ")
st.markdown("---")

# Используем локальный калькулятор, если API недоступен
use_api = st.sidebar.checkbox("Использовать API", value=False)

if use_api:
    # Попытка получить данные через API
    current_risk = fetch_from_api("/api/risk/current")
    if current_risk:
        st.sidebar.success("✅ Подключено к API")
    else:
        st.sidebar.warning("⚠️ API недоступен, используется локальный режим")
        use_api = False
else:
    current_risk = None

# Получаем калькулятор для локального режима
if not use_api:
    calculator = get_risk_calculator()
    if calculator:
        current_risk_data = calculator.get_risk_for_week()
    else:
        st.error("Не удалось загрузить данные. Убедитесь, что запущен ETL pipeline.")
        st.stop()
else:
    calculator = None
    current_risk_data = current_risk

# Текущий риск
if current_risk_data:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        risk_level = current_risk_data.get('risk_level', 'UNKNOWN')
        emoji = get_emoji_for_risk(risk_level)
        st.metric("Текущий риск", f"{emoji} {risk_level}")
    
    with col2:
        year = current_risk_data.get('year', datetime.now().year)
        week = current_risk_data.get('week', 1)
        st.metric("Год", year)
    
    with col3:
        st.metric("Неделя года", week)
    
    with col4:
        risk_score = current_risk_data.get('risk_score')
        if risk_score is not None:
            st.metric("Риск-скор", f"{risk_score:.1f}/100")
        else:
            st.metric("Риск-скор", "N/A")
    
    st.markdown("---")
    
    # Детальная информация
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("📊 Информация о риске")
        
        # Процент заболеваемости
        morbidity = current_risk_data.get('morbidity_percentage')
        if morbidity is not None:
            st.metric(
                "Процент заболеваемости", 
                f"{morbidity:+.1f}%",
                help="Относительно базовой линии (отрицательное = ниже базовой линии)"
            )
        
        # Статистика
        if 'statistics' in current_risk_data:
            stats = current_risk_data['statistics']
            st.markdown("**Историческая статистика (15 лет):**")
            st.write(f"- Среднее значение: {stats.get('mean', 'N/A')}%")
            st.write(f"- Медиана: {stats.get('median', 'N/A')}%")
            st.write(f"- Минимум: {stats.get('min', 'N/A')}%")
            st.write(f"- Максимум: {stats.get('max', 'N/A')}%")
            st.write(f"- Лет в выборке: {stats.get('years_count', 0)}")
        
        # Текущие данные
        if 'current_data' in current_risk_data and current_risk_data['current_data']:
            current_data = current_risk_data['current_data']
            st.markdown("**Текущие данные:**")
            if current_data.get('morbidity_percentage'):
                st.write(f"- Процент заболеваемости: {current_data['morbidity_percentage']}%")
            if current_data.get('flu_detection_pct'):
                st.write(f"- Процент диагностирования гриппа: {current_data['flu_detection_pct']}%")
    
    with col_right:
        st.subheader("💡 Рекомендации")
        
        # Получаем рекомендации
        if use_api:
            recommendations_data = fetch_from_api(f"/api/recommendations?risk_level={risk_level}")
            if recommendations_data:
                rec = recommendations_data.get('recommendation', {})
        else:
            rec_dict = calculator.get_recommendations(risk_level)
            rec = rec_dict
        
        if rec:
            st.info(f"**{rec.get('title', 'Рекомендации')}**")
            st.write(rec.get('description', ''))
            st.markdown("**Действия:**")
            for action in rec.get('actions', []):
                st.write(f"• {action}")
    
    st.markdown("---")
    
    # Интерактивная визуализация
    st.subheader("📈 Визуализация данных")
    
    tab1, tab2, tab3 = st.tabs(["Историческая статистика", "Тренд по неделям", "Уровни риска"])
    
    with tab1:
        if not use_api and calculator and calculator.statistics_cache is not None:
            stats_df = calculator.statistics_cache.copy()
            
            # Фильтруем недели с данными
            stats_df = stats_df[stats_df['mean'].notna()]
            
            if len(stats_df) > 0:
                # График средних значений по неделям
                fig = px.line(
                    stats_df, 
                    x='week', 
                    y='mean',
                    title='Средний процент заболеваемости по неделям года (15 лет)',
                    labels={'week': 'Неделя года', 'mean': 'Процент заболеваемости (%)'},
                    markers=True
                )
                
                # Добавляем текущую неделю
                fig.add_vline(
                    x=week, 
                    line_dash="dash", 
                    line_color="red",
                    annotation_text=f"Текущая неделя: {week}"
                )
                
                # Добавляем зоны риска
                fig.add_hrect(y0=-100, y1=0, fillcolor="green", opacity=0.1, layer="below")
                fig.add_hrect(y0=0, y1=25, fillcolor="yellow", opacity=0.1, layer="below")
                fig.add_hrect(y0=25, y1=50, fillcolor="orange", opacity=0.1, layer="below")
                fig.add_hrect(y0=50, y1=100, fillcolor="red", opacity=0.1, layer="below")
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Таблица статистики
                st.markdown("**Детальная статистика:**")
                display_df = stats_df[['week', 'mean', 'median', 'min', 'max', 'count']].round(1)
                st.dataframe(display_df, use_container_width=True)
            else:
                st.warning("Нет данных для визуализации")
        else:
            st.info("Локальный режим: используйте API для получения статистики")
    
    with tab2:
        st.info("Функция в разработке. Используйте API для получения исторических данных.")
    
    with tab3:
        # Визуализация уровня риска
        risk_levels = ['LOW', 'MODERATE', 'HIGH', 'CRITICAL']
        risk_colors = [get_color_for_risk(rl) for rl in risk_levels]
        
        current_risk_index = risk_levels.index(risk_level) if risk_level in risk_levels else 0
        
        # Простая визуализация
        fig = go.Figure()
        fig.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=risk_score if risk_score else 0,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Уровень риска"},
            delta={'reference': 50},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': get_color_for_risk(risk_level)},
                'steps': [
                    {'range': [0, 25], 'color': "lightgray"},
                    {'range': [25, 50], 'color': "gray"},
                    {'range': [50, 75], 'color': "lightyellow"},
                    {'range': [75, 100], 'color': "lightcoral"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)

# Футер
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Данные: ФГБУ «НИИ гриппа им. А.А. Смородинцева» Минздрава России | "
    "Период: 2010-2025"
    "</div>",
    unsafe_allow_html=True
)
