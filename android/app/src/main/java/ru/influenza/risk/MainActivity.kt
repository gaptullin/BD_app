package ru.influenza.risk

import android.graphics.Color
import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.cardview.widget.CardView
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch
import ru.influenza.risk.api.InfluenzaRiskApi
import ru.influenza.risk.databinding.ActivityMainBinding
import ru.influenza.risk.models.RiskResponse

class MainActivity : AppCompatActivity() {
    
    private lateinit var binding: ActivityMainBinding
    private val apiService = InfluenzaRiskApi.create()
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        setupViews()
        loadCurrentRisk()
        
        // Обновление по нажатию кнопки
        binding.buttonRefresh.setOnClickListener {
            loadCurrentRisk()
        }
    }
    
    private fun setupViews() {
        binding.textTitle.text = "🦠 Мониторинг риска ОРВИ"
    }
    
    private fun loadCurrentRisk() {
        binding.progressBar.visibility = android.view.View.VISIBLE
        binding.textError.visibility = android.view.View.GONE
        
        lifecycleScope.launch {
            try {
                val response = apiService.getCurrentRisk()
                updateUI(response)
            } catch (e: Exception) {
                showError("Ошибка загрузки данных: ${e.message}\nУбедитесь, что API сервер запущен на http://YOUR_PC_IP:8000")
            } finally {
                binding.progressBar.visibility = android.view.View.GONE
            }
        }
    }
    
    private fun updateUI(riskData: RiskResponse) {
        // Год и неделя
        binding.textYear.text = "Год: ${riskData.year}"
        binding.textWeek.text = "Неделя: ${riskData.week}"
        
        // Уровень риска с цветом
        val riskLevelText = getRiskLevelText(riskData.riskLevel)
        binding.textRiskLevel.text = riskLevelText
        setRiskLevelColor(riskData.riskLevel)
        
        // Риск-скор
        riskData.riskScore?.let {
            binding.textRiskScore.text = String.format("%.0f", it)
        } ?: run {
            binding.textRiskScore.text = "N/A"
        }
        
        // Процент заболеваемости
        riskData.morbidityPercentage?.let {
            val sign = if (it >= 0) "+" else ""
            binding.textMorbidity.text = "$sign${String.format("%.1f", it)}%"
        } ?: run {
            binding.textMorbidity.text = "N/A"
        }
        
        // Статистика
        updateStatistics(riskData.statistics)
        
        // Текущие данные (если есть)
        updateCurrentData(riskData.currentData)
        
        // Рекомендации
        loadRecommendations(riskData.riskLevel)
    }
    
    private fun updateStatistics(statistics: ru.influenza.risk.models.Statistics) {
        statistics.mean?.let {
            binding.textStatMean.text = String.format("%.1f%%", it)
        } ?: run {
            binding.textStatMean.text = "N/A"
        }
        
        statistics.median?.let {
            binding.textStatMedian.text = String.format("%.1f%%", it)
        } ?: run {
            binding.textStatMedian.text = "N/A"
        }
        
        statistics.min?.let {
            binding.textStatMin.text = String.format("%.1f%%", it)
        } ?: run {
            binding.textStatMin.text = "N/A"
        }
        
        statistics.max?.let {
            binding.textStatMax.text = String.format("%.1f%%", it)
        } ?: run {
            binding.textStatMax.text = "N/A"
        }
    }
    
    private fun updateCurrentData(currentData: ru.influenza.risk.models.CurrentData?) {
        if (currentData != null) {
            binding.cardCurrentData.visibility = android.view.View.VISIBLE
            
            val morbidityText = currentData.morbidityPercentage?.let {
                "Процент заболеваемости: ${String.format("%.1f", it)}%"
            } ?: ""
            
            val fluText = currentData.fluDetectionPct?.let {
                "Процент диагностирования гриппа: ${String.format("%.1f", it)}%"
            } ?: ""
            
            binding.textCurrentMorbidity.text = morbidityText
            binding.textCurrentFlu.text = fluText
        } else {
            binding.cardCurrentData.visibility = android.view.View.GONE
        }
    }
    
    private fun loadRecommendations(riskLevel: String) {
        lifecycleScope.launch {
            try {
                val response = apiService.getRecommendations(riskLevel)
                binding.textRecommendationsTitle.text = response.recommendation.title
                binding.textRecommendationsDescription.text = response.recommendation.description
                
                val actionsText = response.recommendation.actions.joinToString("\n") { "• $it" }
                binding.textRecommendationsActions.text = actionsText
            } catch (e: Exception) {
                binding.textRecommendationsTitle.text = "Не удалось загрузить рекомендации"
                binding.textRecommendationsDescription.text = "Проверьте подключение к API"
            }
        }
    }
    
    private fun getRiskLevelText(riskLevel: String): String {
        return when (riskLevel) {
            "LOW" -> "🟢 Низкий риск"
            "MODERATE" -> "🟡 Умеренный риск"
            "HIGH" -> "🟠 Высокий риск"
            "CRITICAL" -> "🔴 Критический риск"
            else -> "⚪ Неизвестно"
        }
    }
    
    private fun setRiskLevelColor(riskLevel: String) {
        val color = when (riskLevel) {
            "LOW" -> Color.parseColor("#4CAF50")      // Зеленый
            "MODERATE" -> Color.parseColor("#FFC107")  // Желтый
            "HIGH" -> Color.parseColor("#FF9800")     // Оранжевый
            "CRITICAL" -> Color.parseColor("#F44336")  // Красный
            else -> Color.parseColor("#757575")       // Серый
        }
        binding.textRiskLevel.setTextColor(color)
    }
    
    private fun showError(message: String) {
        binding.textError.text = message
        binding.textError.visibility = android.view.View.VISIBLE
        Toast.makeText(this, message, Toast.LENGTH_LONG).show()
    }
}
