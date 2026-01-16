package ru.influenza.risk.models

import com.google.gson.annotations.SerializedName

data class Statistics(
    val mean: Double?,
    val median: Double?,
    val min: Double?,
    val max: Double?,
    @SerializedName("years_count")
    val yearsCount: Int
)

data class CurrentData(
    @SerializedName("morbidity_percentage")
    val morbidityPercentage: Double?,
    @SerializedName("flu_detection_pct")
    val fluDetectionPct: Double?
)

data class RiskResponse(
    val year: Int,
    val week: Int,
    @SerializedName("risk_level")
    val riskLevel: String,
    @SerializedName("risk_score")
    val riskScore: Double?,
    @SerializedName("morbidity_percentage")
    val morbidityPercentage: Double?,
    val statistics: Statistics,
    @SerializedName("current_data")
    val currentData: CurrentData?,
    val message: String?
)

data class Recommendation(
    val title: String,
    val description: String,
    val actions: List<String>
)

data class RecommendationResponse(
    @SerializedName("risk_level")
    val riskLevel: String,
    val recommendation: Recommendation
)
