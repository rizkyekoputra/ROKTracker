import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Ref } from 'vue'

export interface KingdomSummary {
  activeGovernors: number
  totalAlliances: number
  avgPower: number
  powerChange: string
  avgKillpoints: number
  kpChange: string
  totalT4T5: number
}

export interface GovernorRanking {
  governor_id: string
  name: string
  power: number
  killpoints: number
  alliance: string
  t4_kills: number
  t5_kills: number
}

export interface AllianceStats {
  alliance: string
  members: number
  total_power: number
  avg_power: number
  avg_killpoints: number
  total_t4t5_kills: number
}

export interface PredictionData {
  dates: string[]
  historical_power: number[]
  predicted_power: number[]
  historical_kp: number[]
  predicted_kp: number[]
  daily_power_growth: number
  daily_kp_growth: number
  power_r2: number
  kp_r2: number
}

export interface KingdomTrends {
  dates: string[]
  avgPower: number[]
  avgKillpoints: number[]
  activeGovernors: number[]
  totalT4T5Kills: number[]
}

export interface ActivityScore {
  governor_id: string
  name: string
  alliance: string
  activity_score: number
  power_score: number
  kp_score: number
  help_score: number
  rss_score: number
}

export const useAnalyticsStore = defineStore('analytics', () => {
  const kingdomSummary: Ref<Record<string, number | string> | null> = ref(null)
  const kingdomTrends = ref(null)
  const governorRankings = ref<GovernorRanking[]>([])
  const allianceStats = ref([])
  const predictionData = ref(null)
  const activityScores = ref<ActivityScore[]>([])

  // Actions
  const fetchKingdomSummary = async () => {
    try {
      const result = await window.pywebview.api.GetKingdomSummary()
      kingdomSummary.value = JSON.parse(result)
    } catch (error) {
      console.error('Failed to fetch kingdom summary:', error)
    }
  }

  const fetchKingdomTrends = async (days = 30) => {
    try {
      const result = await window.pywebview.api.GetKingdomTrends(days)
      kingdomTrends.value = JSON.parse(result)
    } catch (error) {
      console.error('Failed to fetch kingdom trends:', error)
    }
  }

  const fetchGovernorRankings = async (metric: string, limit: number) => {
    try {
      const result = await window.pywebview.api.GetGovernorRankings(metric, limit)
      governorRankings.value = JSON.parse(result)
    } catch (error) {
      console.error('Failed to fetch governor rankings:', error)
    }
  }

  const fetchAllianceStats = async () => {
    try {
      const result = await window.pywebview.api.GetAllianceStats()
      allianceStats.value = JSON.parse(result)
    } catch (error) {
      console.error('Failed to fetch alliance stats:', error)
    }
  }

  const generatePrediction = async (governorId: string, days: number) => {
    try {
      const result = await window.pywebview.api.GenerateGovernorPrediction(governorId, days)
      predictionData.value = JSON.parse(result)
    } catch (error) {
      console.error('Failed to generate prediction:', error)
    }
  }

  const fetchActivityScores = async (limit: number = 100) => {
    try {
      const result = await window.pywebview.api.GetGovernorActivityScores(limit)
      activityScores.value = JSON.parse(result)
    } catch (error) {
      console.error('Failed to fetch activity scores:', error)
      activityScores.value = []
    }
  }

  return {
    kingdomSummary,
    kingdomTrends,
    governorRankings,
    allianceStats,
    predictionData,
    activityScores,
    fetchKingdomSummary,
    fetchKingdomTrends,
    fetchGovernorRankings,
    fetchAllianceStats,
    generatePrediction,
    fetchActivityScores
  }
})
