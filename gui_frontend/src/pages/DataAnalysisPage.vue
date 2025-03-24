<template>
  <q-page class="column q-pa-md">
    <div class="text-h5 q-mb-md">Kingdom Data Analysis</div>

    <q-tabs v-model="tab" align="justify" class="col-auto">
      <q-tab name="kingdom" label="Kingdom Overview" />
      <q-tab name="governors" label="Governor Rankings" />
      <q-tab name="alliances" label="Alliance Stats" />
      <q-tab name="predictions" label="Growth Predictions" />
      <q-tab name="activity" label="Activity Scores" />
    </q-tabs>

    <q-separator />

    <q-tab-panels v-model="tab" animated class="col">
      <!-- Kingdom Overview Panel -->
      <q-tab-panel name="kingdom">
        <div class="row q-col-gutter-md">
          <!-- Summary Card -->
          <q-card flat bordered class="col-12 col-md-4">
            <q-card-section>
              <div class="text-h6">Kingdom Summary</div>
              <q-list>
                <q-item v-for="(value, key) in kingdomSummary" :key="key">
                  <q-item-section>
                    <q-item-label>{{ formatLabel(key) }}</q-item-label>
                    <q-item-label caption>{{ formatValue(value) }}</q-item-label>
                  </q-item-section>
                </q-item>
              </q-list>
            </q-card-section>
          </q-card>

          <!-- Trends Chart -->
          <q-card flat bordered class="col-12 col-md-8">
            <q-card-section>
              <div class="text-h6">Kingdom Trends</div>
              <div class="row items-center q-gutter-sm q-mt-sm">
                <q-btn-toggle
                  v-model="selectedTrend"
                  :options="[
                    { label: 'Power & KP', value: 'powerkp' },
                    { label: 'Active Governors', value: 'governors' },
                    { label: 'T4/T5 Kills', value: 't4t5' }
                  ]"
                  spread
                  no-caps
                  unelevated
                  toggle-color="primary"
                />
              </div>
              <div class="chart-container q-mt-md" style="height: 300px">
                <Line
                  v-if="analyticsStore.kingdomTrends"
                  :data="trendChartData"
                  :options="chartOptions"
                />
                <div v-else class="flex flex-center full-height text-grey-6">
                  No trend data available
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </q-tab-panel>

      <!-- Governor Rankings Panel -->
      <q-tab-panel name="governors">
        <div class="row q-col-gutter-md">
          <div class="col-12">
            <q-card flat bordered>
              <q-card-section>
                <div class="row items-center q-gutter-md">
                  <div class="text-h6">Top Governors</div>
                  <q-select
                    v-model="rankingMetric"
                    :options="rankingOptions"
                    label="Rank By"
                    outlined
                    dense
                    class="col-grow"
                    style="max-width: 200px"
                  />
                  <q-input
                    v-model.number="rankingLimit"
                    type="number"
                    label="Show Top"
                    outlined
                    dense
                    style="max-width: 120px"
                  />
                </div>
              </q-card-section>

              <q-card-section>
                <q-table
                  :rows="governorRankings"
                  :columns="governorColumns"
                  row-key="governor_id"
                  :pagination="{ rowsPerPage: 0 }"
                  :loading="!governorRankings.length"
                >
                  <template v-slot:no-data>
                    <div class="full-width text-center text-grey-6 q-pa-md">
                      No governor data available
                    </div>
                  </template>
                </q-table>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </q-tab-panel>

      <!-- Alliance Stats Panel -->
      <q-tab-panel name="alliances">
        <div class="row q-col-gutter-md">
          <div class="col-12">
            <q-card flat bordered>
              <q-card-section>
                <div class="text-h6">Alliance Statistics</div>
              </q-card-section>

              <q-card-section>
                <q-table
                  :rows="allianceStats"
                  :columns="allianceColumns"
                  row-key="alliance"
                  :pagination="{ rowsPerPage: 0 }"
                  :loading="!allianceStats.length"
                >
                  <template v-slot:no-data>
                    <div class="full-width text-center text-grey-6 q-pa-md">
                      No alliance data available
                    </div>
                  </template>
                </q-table>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </q-tab-panel>

      <!-- Growth Predictions Panel -->
      <q-tab-panel name="predictions">
        <div class="row q-col-gutter-md">
          <q-card flat bordered class="col-12">
            <q-card-section>
              <div class="text-h6">Governor Growth Predictions</div>
              <div class="row q-gutter-md items-center q-mt-md">
                <q-input
                  v-model="governorId"
                  type="text"
                  label="Governor ID"
                  outlined
                  class="col-grow"
                  style="max-width: 200px"
                />
                <q-input
                  v-model.number="daysToPredict"
                  type="number"
                  label="Days to Predict"
                  outlined
                  class="col-grow"
                  style="max-width: 150px"
                />
                <q-btn
                  color="primary"
                  label="Generate Prediction"
                  :loading="generatingPrediction"
                  :disable="!governorId"
                  @click="generatePrediction"
                />
              </div>
            </q-card-section>

            <q-card-section v-if="predictionData">
              <div class="chart-container" style="height: 300px">
                <Line :data="predictionChartData" :options="chartOptions" />
              </div>
              <div class="row q-gutter-md q-mt-md">
                <div class="col">
                  <div class="text-subtitle2">Power Growth</div>
                  <div class="text-h6">{{ formatNumber(predictionData.daily_power_growth) }}M/day</div>
                  <div class="text-caption">R² = {{ (predictionData.power_r2 * 100).toFixed(1) }}%</div>
                </div>
                <div class="col">
                  <div class="text-subtitle2">Kill Points Growth</div>
                  <div class="text-h6">{{ formatNumber(predictionData.daily_kp_growth) }}M/day</div>
                  <div class="text-caption">R² = {{ (predictionData.kp_r2 * 100).toFixed(1) }}%</div>
                </div>
              </div>
            </q-card-section>

            <q-card-section v-else class="text-center text-grey-6">
              Enter a governor ID and generate predictions to see their growth analysis
            </q-card-section>
          </q-card>
        </div>
      </q-tab-panel>

      <!-- Activity Scores Panel -->
      <q-tab-panel name="activity">
        <div class="row q-col-gutter-md">
          <div class="col-12">
            <q-card flat bordered>
              <q-card-section>
                <div class="text-h6">Governor Activity Scores</div>
                <div class="row items-center q-gutter-md q-mt-sm">
                  <q-input
                    v-model.number="activityLimit"
                    type="number"
                    label="Show Top"
                    outlined
                    dense
                    style="max-width: 120px"
                  />
                </div>
              </q-card-section>

              <q-card-section>
                <q-table
                  :rows="activityScores"
                  :columns="activityColumns"
                  row-key="governor_id"
                  :pagination="{ rowsPerPage: 0 }"
                  :loading="!activityScores.length"
                >
                  <template v-slot:no-data>
                    <div class="full-width text-center text-grey-6 q-pa-md">
                      No activity data available
                    </div>
                  </template>
                </q-table>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </q-tab-panel>
    </q-tab-panels>
  </q-page>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, watch, onUnmounted } from 'vue'
import { Line } from 'vue-chartjs'
import { useAnalyticsStore } from 'src/stores/analytics-store'
import type { GovernorRanking, KingdomTrends, PredictionData, ActivityScore } from 'src/stores/analytics-store'
import type {
  ChartData,
  ChartOptions,
  TooltipItem,
  Scale,
  CoreScaleOptions,
  Tick
} from 'chart.js'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import type { QTableColumn } from 'quasar'

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

const analyticsStore = useAnalyticsStore()
const tab = ref('kingdom')
const rankingMetric = ref('power')
const rankingLimit = ref(10)
const governorId = ref('')
const daysToPredict = ref(30)
const selectedTrend = ref('powerkp')
const generatingPrediction = ref(false)
const activityLimit = ref(10)

const rankingOptions = [
  { label: 'Power', value: 'power' },
  { label: 'Kill Points', value: 'killpoints' },
  { label: 'T4/T5 Kills', value: 't4t5_kills' }
]

// Kingdom trends chart data - now responds to selectedTrend
const trendChartData = computed((): ChartData<'line'> => {
  if (!analyticsStore.kingdomTrends) return { labels: [], datasets: [] }

  const trends = analyticsStore.kingdomTrends as KingdomTrends
  const datasets = []

  switch (selectedTrend.value) {
    case 'powerkp':
      datasets.push(
        {
          label: 'Average Power',
          data: trends.avgPower.map((v: number) => v / 1_000_000),
          borderColor: '#1976D2',
          tension: 0.4
        },
        {
          label: 'Average Kill Points',
          data: trends.avgKillpoints.map((v: number) => v / 1_000_000),
          borderColor: '#E91E63',
          tension: 0.4
        }
      )
      break
    case 'governors':
      datasets.push({
        label: 'Active Governors',
        data: trends.activeGovernors,
        borderColor: '#26A69A',
        tension: 0.4
      })
      break
    case 't4t5':
      datasets.push({
        label: 'T4/T5 Kills',
        data: trends.totalT4T5Kills.map((v: number) => v / 1_000_000),
        borderColor: '#FFA000',
        tension: 0.4
      })
      break
  }

  return {
    labels: trends.dates,
    datasets
  }
})

const chartOptions = computed((): ChartOptions<'line'> => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    intersect: false,
    mode: 'index' as const
  },
  scales: {
    y: {
      beginAtZero: true,
      ticks: {
        callback: function(
          this: Scale<CoreScaleOptions>,
          tickValue: number | string,
          // eslint-disable-next-line @typescript-eslint/no-unused-vars
          _index: number,
          // eslint-disable-next-line @typescript-eslint/no-unused-vars
          _ticks: Tick[]
        ): string | number {
          const value = Number(tickValue)
          if (selectedTrend.value !== 'governors') {
            return `${value}M`
          }
          return value
        }
      }
    }
  },
  plugins: {
    tooltip: {
      callbacks: {
        label: (context: TooltipItem<'line'>) => {
          const value = context.parsed.y
          if (selectedTrend.value !== 'governors') {
            return `${context.dataset.label}: ${value.toFixed(1)}M`
          }
          return `${context.dataset.label}: ${value.toLocaleString()}`
        }
      }
    }
  }
}))

// Prediction chart data
const predictionChartData = computed((): ChartData<'line'> => {
  if (!analyticsStore.predictionData) {
    return {
      labels: [],
      datasets: []
    }
  }

  const data = analyticsStore.predictionData as PredictionData
  return {
    labels: data.dates,
    datasets: [
      {
        label: 'Historical Power',
        data: data.historical_power.map((v: number) => v / 1_000_000),
        borderColor: '#1976D2',
        pointStyle: 'circle'
      },
      {
        label: 'Predicted Power',
        data: data.predicted_power.map((v: number) => v / 1_000_000),
        borderColor: '#1976D2',
        borderDash: [5, 5],
        pointStyle: false
      },
      {
        label: 'Historical Kill Points',
        data: data.historical_kp.map((v: number) => v / 1_000_000),
        borderColor: '#E91E63',
        pointStyle: 'circle'
      },
      {
        label: 'Predicted Kill Points',
        data: data.predicted_kp.map((v: number) => v / 1_000_000),
        borderColor: '#E91E63',
        borderDash: [5, 5],
        pointStyle: false
      }
    ]
  }
})

// Table columns with proper types
const governorColumns = computed((): QTableColumn[] => [
  {
    name: 'rank',
    label: 'Rank',
    field: (row: GovernorRanking) => governorRankings.value.findIndex(r => r === row) + 1,
    align: 'left'
  },
  {
    name: 'name',
    label: 'Name',
    field: 'name',
    align: 'left'
  },
  {
    name: 'power',
    label: 'Power',
    field: 'power',
    format: formatNumber,
    align: 'right'
  },
  {
    name: 'killpoints',
    label: 'Kill Points',
    field: 'killpoints',
    format: formatNumber,
    align: 'right'
  },
  {
    name: 'alliance',
    label: 'Alliance',
    field: 'alliance',
    align: 'left'
  },
  {
    name: 't4t5_kills',
    label: 'T4/T5 Kills',
    field: (row: GovernorRanking) => row.t4_kills + row.t5_kills,
    format: formatNumber,
    align: 'right'
  }
])

const allianceColumns = computed((): QTableColumn[] => [
  {
    name: 'alliance',
    label: 'Alliance',
    field: 'alliance',
    align: 'left'
  },
  {
    name: 'members',
    label: 'Members',
    field: 'members',
    align: 'right'
  },
  {
    name: 'total_power',
    label: 'Total Power',
    field: 'total_power',
    format: formatNumber,
    align: 'right'
  },
  {
    name: 'avg_power',
    label: 'Avg Power',
    field: 'avg_power',
    format: formatNumber,
    align: 'right'
  },
  {
    name: 'avg_killpoints',
    label: 'Avg KP',
    field: 'avg_killpoints',
    format: formatNumber,
    align: 'right'
  },
  {
    name: 'total_t4t5_kills',
    label: 'T4/T5 Kills',
    field: 'total_t4t5_kills',
    format: formatNumber,
    align: 'right'
  }
])

const activityColumns = computed((): QTableColumn[] => [
  {
    name: 'rank',
    label: 'Rank',
    field: (row: ActivityScore) => activityScores.value.findIndex(r => r.governor_id === row.governor_id) + 1,
    align: 'left'
  },
  {
    name: 'name',
    label: 'Name',
    field: 'name',
    align: 'left'
  },
  {
    name: 'activity_score',
    label: 'Activity Score',
    field: 'activity_score',
    format: (val: number) => val.toFixed(1),
    align: 'right'
  },
  {
    name: 'alliance',
    label: 'Alliance',
    field: 'alliance',
    align: 'left'
  }
])

// Computed properties from store
const kingdomSummary = computed(() => analyticsStore.kingdomSummary)
const governorRankings = computed(() => analyticsStore.governorRankings)
const allianceStats = computed(() => analyticsStore.allianceStats)
const predictionData = computed(() => {
  if (!analyticsStore.predictionData) return null
  return analyticsStore.predictionData as PredictionData
})
const activityScores = computed(() => analyticsStore.activityScores)

function formatLabel(key: string): string {
  return key.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase())
}

function formatNumber(value: number): string {
  if (value >= 1_000_000) {
    return `${(value / 1_000_000).toFixed(1)}M`
  }
  if (value >= 1_000) {
    return `${(value / 1_000).toFixed(1)}K`
  }
  return value.toLocaleString()
}

function formatValue(value: number | string): string {
  if (typeof value === 'number') {
    return formatNumber(value)
  }
  return value.toString()
}

// Load data functions
async function loadKingdomSummary() {
  await analyticsStore.fetchKingdomSummary()
}

async function loadKingdomTrends() {
  await analyticsStore.fetchKingdomTrends()
}

async function loadGovernorRankings() {
  await analyticsStore.fetchGovernorRankings(rankingMetric.value, rankingLimit.value)
}

async function loadAllianceStats() {
  await analyticsStore.fetchAllianceStats()
}

async function generatePrediction() {
  if (!governorId.value) return
  generatingPrediction.value = true
  try {
    await analyticsStore.generatePrediction(governorId.value, daysToPredict.value)
  } finally {
    generatingPrediction.value = false
  }
}

async function loadActivityScores() {
  await analyticsStore.fetchActivityScores(activityLimit.value)
}

// Watch for ranking changes
watch([rankingMetric, rankingLimit], () => {
  loadGovernorRankings()
})

// Watch for activity limit changes
watch(activityLimit, () => {
  loadActivityScores()
})

// Refresh data periodically
let refreshInterval: number | undefined
onMounted(() => {
  // Initial data load
  Promise.all([
    loadKingdomSummary(),
    loadKingdomTrends(),
    loadGovernorRankings(),
    loadAllianceStats(),
    loadActivityScores()
  ])

  // Set up periodic refresh every 5 minutes
  refreshInterval = window.setInterval(() => {
    if (tab.value === 'kingdom') {
      loadKingdomSummary()
      loadKingdomTrends()
    }
  }, 5 * 60 * 1000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>
