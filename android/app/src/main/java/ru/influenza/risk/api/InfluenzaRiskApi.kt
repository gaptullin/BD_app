package ru.influenza.risk.api

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.GET
import retrofit2.http.Path
import retrofit2.http.Query
import ru.influenza.risk.models.RiskResponse
import ru.influenza.risk.models.RecommendationResponse

interface InfluenzaRiskApi {
    
    @GET("api/risk/current")
    suspend fun getCurrentRisk(): RiskResponse
    
    @GET("api/risk/{year}/{week}")
    suspend fun getRiskForWeek(
        @Path("year") year: Int,
        @Path("week") week: Int
    ): RiskResponse
    
    @GET("api/recommendations")
    suspend fun getRecommendations(
        @Query("risk_level") riskLevel: String
    ): RecommendationResponse
    
    companion object {
        private const val BASE_URL = "http://10.0.2.2:8000/"  // Для эмулятора
        // Для реального устройства используйте: "http://YOUR_PC_IP:8000/"
        
        fun create(): InfluenzaRiskApi {
            val retrofit = Retrofit.Builder()
                .baseUrl(BASE_URL)
                .addConverterFactory(GsonConverterFactory.create())
                .build()
            
            return retrofit.create(InfluenzaRiskApi::class.java)
        }
    }
}
