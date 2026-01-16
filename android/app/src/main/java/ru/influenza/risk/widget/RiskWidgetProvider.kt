package ru.influenza.risk.widget

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.widget.RemoteViews
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import ru.influenza.risk.R
import ru.influenza.risk.api.InfluenzaRiskApi
import java.text.SimpleDateFormat
import java.util.*

/**
 * Виджет для отображения риска заболевания ОРВИ на домашнем экране
 */
class RiskWidgetProvider : AppWidgetProvider() {
    
    private val apiService = InfluenzaRiskApi.create()
    
    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        for (appWidgetId in appWidgetIds) {
            updateAppWidget(context, appWidgetManager, appWidgetId)
        }
    }
    
    private fun updateAppWidget(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetId: Int
    ) {
        val views = RemoteViews(context.packageName, R.layout.widget_risk)
        
        // Устанавливаем заголовок
        views.setTextViewText(R.id.widget_title, "🦠 Риск ОРВИ")
        
        // Загружаем данные асинхронно
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val riskData = apiService.getCurrentRisk()
                
                // Обновляем виджет в главном потоке
                views.setTextViewText(R.id.widget_year, "${riskData.year}, неделя ${riskData.week}")
                views.setTextViewText(R.id.widget_risk_level, getRiskLevelText(riskData.riskLevel))
                
                // Устанавливаем фон в зависимости от уровня риска
                val backgroundRes = getBackgroundResource(riskData.riskLevel)
                // Применяем фон к корневому LinearLayout
                views.setInt(R.id.widget_root, "setBackgroundResource", backgroundRes)
                
                riskData.riskScore?.let {
                    views.setTextViewText(R.id.widget_risk_score, String.format("%.0f", it))
                } ?: run {
                    views.setTextViewText(R.id.widget_risk_score, "N/A")
                }
                
                riskData.morbidityPercentage?.let {
                    val sign = if (it >= 0) "+" else ""
                    views.setTextViewText(R.id.widget_morbidity, "$sign${String.format("%.1f", it)}%")
                } ?: run {
                    views.setTextViewText(R.id.widget_morbidity, "N/A")
                }
                
                // Время обновления
                val timeFormat = SimpleDateFormat("HH:mm", Locale.getDefault())
                val updateTime = timeFormat.format(Date())
                views.setTextViewText(R.id.widget_update_time, "Обновлено: $updateTime")
                
                // Обновляем виджет
                appWidgetManager.updateAppWidget(appWidgetId, views)
                
            } catch (e: Exception) {
                // В случае ошибки показываем сообщение
                views.setTextViewText(R.id.widget_risk_level, "Ошибка загрузки")
                views.setTextViewText(R.id.widget_year, "Проверьте API")
                appWidgetManager.updateAppWidget(appWidgetId, views)
            }
        }
    }
    
    private fun getRiskLevelText(riskLevel: String): String {
        return when (riskLevel) {
            "LOW" -> "🟢 Низкий"
            "MODERATE" -> "🟡 Умеренный"
            "HIGH" -> "🟠 Высокий"
            "CRITICAL" -> "🔴 Критический"
            else -> "⚪ Неизвестно"
        }
    }
    
    private fun getBackgroundResource(riskLevel: String): Int {
        return when (riskLevel) {
            "LOW" -> R.drawable.widget_background_low
            "MODERATE" -> R.drawable.widget_background_moderate
            "HIGH" -> R.drawable.widget_background_high
            "CRITICAL" -> R.drawable.widget_background_critical
            else -> R.drawable.widget_background
        }
    }
}
