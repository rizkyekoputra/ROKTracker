<template>
  <q-page class="column q-pa-md">
    <q-tabs v-model="tab" align="justify" class="col-auto">
      <q-tab name="basic" label="Basic" />
      <q-tab name="advanced" label="Advanced" />
    </q-tabs>

    <q-separator />

    <q-tab-panels v-model="tab" animated class="col">
      <q-tab-panel name="basic">
        <div class="row q-col-gutter-md">
          <!-- Training Calculator -->
          <q-card flat bordered class="col-12 col-md-6">
            <q-card-section>
              <div class="text-h6">Training Calculator</div>
              <div class="q-gutter-y-md q-mt-md">
                <q-input
                  v-model.number="training.troops"
                  type="number"
                  label="Number of Troops"
                  outlined
                />
                <q-select
                  v-model="training.tier"
                  :options="[1,2,3,4,5]"
                  label="Troop Tier"
                  outlined
                />
                <q-select
                  v-model="training.type"
                  :options="['Infantry', 'Cavalry', 'Archers', 'Siege']"
                  label="Troop Type"
                  outlined
                />
                <q-input
                  v-model.number="training.speedBonus"
                  type="number"
                  label="Training Speed Bonus (%)"
                  outlined
                />
                <div class="text-subtitle1">Required Resources:</div>
                <div class="row q-gutter-x-sm">
                  <div>Food: {{ calculatedResources.food }}</div>
                  <div>Wood: {{ calculatedResources.wood }}</div>
                  <div>Stone: {{ calculatedResources.stone }}</div>
                  <div>Gold: {{ calculatedResources.gold }}</div>
                </div>
                <div class="text-subtitle1">Training Stats:</div>
                <div class="row q-gutter-x-sm">
                  <div>MGE Points: {{ calculatedResources.mgePoints }}</div>
                  <div>Power: {{ calculatedResources.power }}</div>
                  <div>KvK Crusade Points: {{ calculatedResources.kvkCrusadePoints }}</div>
                </div>
                <div>Training Time: {{ calculatedTime }}</div>
              </div>
            </q-card-section>
          </q-card>

          <!-- Speedup Calculator -->
          <q-card flat bordered class="col-12 col-md-6">
            <q-card-section>
              <div class="text-h6">Speedup Calculator</div>
              <div class="q-gutter-y-md q-mt-md">
                <div class="row q-col-gutter-sm">
                  <q-input
                    v-model.number="speedup.days"
                    type="number"
                    label="Days"
                    class="col"
                    outlined
                  />
                  <q-input
                    v-model.number="speedup.hours"
                    type="number"
                    label="Hours"
                    class="col"
                    outlined
                  />
                  <q-input
                    v-model.number="speedup.minutes"
                    type="number"
                    label="Minutes"
                    class="col"
                    outlined
                  />
                </div>
                <div class="text-subtitle1">Recommended Speedups:</div>
                <div v-for="(count, type) in recommendedSpeedups" :key="type">
                  {{ type }}: {{ count }}
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </q-tab-panel>

      <q-tab-panel name="advanced">
        <div class="row q-col-gutter-md">
          <!-- Kill Points Calculator -->
          <q-card flat bordered class="col-12 col-md-6">
            <q-card-section>
              <div class="text-h6">Kill Points Calculator</div>
              <div class="q-gutter-y-md q-mt-md">
                <div v-for="tier in [1,2,3,4,5]" :key="tier">
                  <q-input
                    :model-value="getKillPointsForTier(tier)"
                    @update:model-value="updateKillPointsForTier(tier, $event)"
                    type="number"
                    :label="'T' + tier + ' Kills'"
                    outlined
                  />
                </div>
                <div class="text-subtitle1">
                  Total Kill Points: {{ totalKillPoints }}
                </div>
              </div>
            </q-card-section>
          </q-card>

          <!-- Resource Tax Calculator -->
          <q-card flat bordered class="col-12 col-md-6">
            <q-card-section>
              <div class="text-h6">Resource Tax Calculator</div>
              <div class="q-gutter-y-md q-mt-md">
                <div class="row q-col-gutter-sm items-center">
                  <div class="col">
                    <q-select
                      v-model="resourceTax.tradingPostLevel"
                      :options="Array.from({ length: 25 }, (_, i) => i + 1)"
                      label="Trading Post Level"
                      outlined
                    >
                      <template v-slot:append>
                        <q-tooltip>
                          Tax rate decreases with Trading Post level
                        </q-tooltip>
                      </template>
                    </q-select>
                  </div>
                  <div class="col">
                    <q-select
                      v-model="resourceTax.calculationDirection"
                      :options="[
                        { label: 'Amount to Send → Received', value: 'forward' },
                        { label: 'Desired Amount → Send', value: 'reverse' }
                      ]"
                      label="Calculation Type"
                      outlined
                      emit-value
                      map-options
                    >
                      <template v-slot:append>
                        <q-tooltip>
                          Forward: Calculate received amount from what you send<br>
                          Reverse: Calculate how much to send for desired amount
                        </q-tooltip>
                      </template>
                    </q-select>
                  </div>
                </div>

                <div class="row q-col-gutter-sm items-center">
                  <div class="col">
                    <q-input
                      v-model="resourceTax.amount"
                      type="number"
                      :label="resourceTax.calculationDirection === 'forward' ? 'Amount to Send' : 'Desired Amount'"
                      outlined
                    >
                      <template v-slot:append>
                        <q-btn-dropdown flat dense>
                          <q-list>
                            <q-item
                              v-for="preset in resourcePresets"
                              :key="preset"
                              clickable
                              v-close-popup
                              @click="resourceTax.amount = (preset * 1000000).toString()"
                            >
                              <q-item-section>
                                {{ preset }}M
                              </q-item-section>
                            </q-item>
                          </q-list>
                        </q-btn-dropdown>
                      </template>
                    </q-input>
                  </div>
                  <div class="col">
                    <q-select
                      v-model="resourceTax.resourceType"
                      :options="['Food', 'Wood', 'Stone', 'Gold']"
                      label="Resource Type"
                      outlined
                    />
                  </div>
                </div>

                <q-checkbox
                  v-model="resourceTax.roundUp"
                  label="Round Up (ensures minimum received amount)"
                />

                <q-card flat bordered>
                  <q-card-section>
                    <div class="text-subtitle2">Results:</div>
                    <div class="row q-col-gutter-md">
                      <div class="col-12">
                        <div class="text-body1">Tax Rate: {{ taxCalculations.taxRate }}</div>
                        <q-separator class="q-my-sm" />
                        <div class="row items-center">
                          <div class="col text-body1">Send: {{ taxCalculations.grossAmount }}</div>
                          <q-btn
                            flat
                            round
                            size="sm"
                            icon="content_copy"
                            @click="() => copyToClipboard(taxCalculations.grossAmount.replace(/,/g, ''))"
                          >
                            <q-tooltip>Copy amount</q-tooltip>
                          </q-btn>
                        </div>
                        <div class="text-body1">Tax: {{ taxCalculations.taxAmount }}</div>
                        <div class="row items-center">
                          <div class="col text-body1">Received: {{ taxCalculations.netAmount }}</div>
                          <q-btn
                            flat
                            round
                            size="sm"
                            icon="content_copy"
                            @click="() => copyToClipboard(taxCalculations.netAmount.replace(/,/g, ''))"
                          >
                            <q-tooltip>Copy amount</q-tooltip>
                          </q-btn>
                        </div>
                      </div>
                    </div>

                    <q-banner v-if="taxCalculations.isOverLimit" class="bg-negative text-white q-mt-sm">
                      Warning: Amount exceeds maximum sendable resources ({{ maxSendableResources.toLocaleString() }})
                    </q-banner>
                  </q-card-section>
                </q-card>

                <div class="row justify-end">
                  <q-btn
                    color="primary"
                    label="Reset"
                    @click="resetTaxCalculator"
                  />
                </div>
              </div>
            </q-card-section>
          </q-card>

          <!-- Healing Calculator -->
          <q-card flat bordered class="col-12">
            <q-card-section>
              <div class="text-h6">Healing Calculator</div>
              <div class="q-gutter-y-md q-mt-md">
                <!-- Healing Bonuses -->
                <div class="row q-col-gutter-sm">
                  <q-input
                    v-model.number="healing.healingSpeedBonus"
                    type="number"
                    label="Healing Speed Bonus (%)"
                    outlined
                    class="col"
                    :min="0"
                  />
                  <q-input
                    v-model.number="healing.healingResourceReduction"
                    type="number"
                    label="Healing Resource Reduction (%)"
                    outlined
                    class="col"
                    :min="0"
                    :max="100"
                  />
                </div>

                <q-input
                  v-model.number="healing.allianceHelpCount"
                  type="number"
                  label="Alliance Help Count"
                  outlined
                  :min="0"
                  :max="30"
                />

                <!-- Wounded Troops Input -->
                <div class="text-subtitle2">Wounded Troops</div>
                <div v-for="troopType in ['Infantry', 'Cavalry', 'Archers', 'Siege'] as const" :key="troopType">
                  <div class="text-subtitle1 q-mb-sm">{{ troopType }}</div>
                  <div class="row q-col-gutter-sm q-mb-md">
                    <q-input
                      v-for="tier in [1,2,3,4,5] as const"
                      :key="tier"
                      v-model="woundedTroops[troopType][tier]"
                      type="number"
                      :label="`T${tier}`"
                      outlined
                      dense
                      class="col"
                      :min="0"
                    />
                  </div>
                </div>

                <!-- Results Display -->
                <q-separator />

                <div class="text-subtitle2">Healing Requirements</div>
                <div class="row q-col-gutter-md">
                  <div class="col-12">
                    <div class="text-body1 q-mb-sm">Initial Time: {{ healingCalculations.originalTime }}</div>
                    <div class="text-body1 q-mb-sm">Final Time: {{ healingCalculations.finalTime }}</div>
                    <div class="text-body1 q-mb-sm">Time Saved: {{ healingCalculations.timeSaved }} ({{ healingCalculations.timeSavedPercentage }}%)</div>

                    <div v-if="healing.allianceHelpCount > 0" class="q-mt-md">
                      <div class="text-subtitle2">Help Breakdown:</div>
                      <div v-for="(reduction, index) in healingCalculations.helpBreakdown" :key="index">
                        Help {{ index + 1 }}: Reduced by {{ reduction }}
                      </div>
                    </div>

                    <q-separator class="q-my-md" />

                    <div class="text-subtitle2">Resources Needed:</div>
                    <div class="row q-gutter-x-md">
                      <div>Food: {{ healingCalculations.resources.food }}</div>
                      <div>Wood: {{ healingCalculations.resources.wood }}</div>
                      <div>Stone: {{ healingCalculations.resources.stone }}</div>
                      <div>Gold: {{ healingCalculations.resources.gold }}</div>
                    </div>

                    <div class="text-subtitle2 q-mt-sm">Required Speedups:</div>
                    <div class="row q-gutter-x-md wrap">
                      <div v-for="(count, type) in healingCalculations.speedups" :key="type" class="col-auto">
                        <div v-if="count > 0">{{ type }}: {{ count }}</div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Reset Button -->
                <div class="row justify-end">
                  <q-btn
                    color="primary"
                    label="Reset Calculator"
                    @click="resetHealingCalculator"
                  />
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </q-tab-panel>
    </q-tab-panels>
  </q-page>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'

const tab = ref('basic')

// Type definitions
type TroopType = 'Infantry' | 'Cavalry' | 'Archers' | 'Siege'
type SpeedupType = '30 days' | '7 days' | '3 days' | '24 hours' | '8 hours' | '3 hours' | '60 minutes' | '15 minutes' | '5 minutes' | '1 minute'
type SpeedupValues = Record<SpeedupType, number>
type TierKills = { t1: string; t2: string; t3: string; t4: string; t5: string }

// Add the missing type definition
type ResourceCost = {
  food: number;
  wood: number;
  stone: number;
  gold: number;
  mgePoints: number;
  power: number;
  kvkCrusadePoints: number;
  trainingTime: number;
}
type TroopCosts = Record<TroopType, Record<1 | 2 | 3 | 4 | 5, ResourceCost>>

// Training Calculator
const training = ref({
  troops: 0,
  tier: 1 as 1 | 2 | 3 | 4 | 5,
  type: 'Infantry' as TroopType,
  speedBonus: 0 // Added training speed bonus parameter
})

const troopParameters: TroopCosts = {
  Infantry: {
    1: { food: 50, wood: 50, stone: 0, gold: 0, mgePoints: 5, power: 1, kvkCrusadePoints: 1, trainingTime: 15 },
    2: { food: 100, wood: 100, stone: 0, gold: 0, mgePoints: 10, power: 2, kvkCrusadePoints: 4, trainingTime: 30 },
    3: { food: 150, wood: 150, stone: 0, gold: 10, mgePoints: 20, power: 3, kvkCrusadePoints: 4, trainingTime: 60 },
    4: { food: 300, wood: 300, stone: 0, gold: 20, mgePoints: 40, power: 4, kvkCrusadePoints: 8, trainingTime: 80 },
    5: { food: 800, wood: 800, stone: 0, gold: 400, mgePoints: 100, power: 10, kvkCrusadePoints: 20, trainingTime: 120 }
  },
  Archers: {
    1: { food: 40, wood: 60, stone: 0, gold: 0, mgePoints: 5, power: 1, kvkCrusadePoints: 1, trainingTime: 15 },
    2: { food: 0, wood: 100, stone: 75, gold: 0, mgePoints: 10, power: 2, kvkCrusadePoints: 4, trainingTime: 30 },
    3: { food: 0, wood: 150, stone: 112, gold: 10, mgePoints: 20, power: 3, kvkCrusadePoints: 4, trainingTime: 60 },
    4: { food: 0, wood: 300, stone: 225, gold: 20, mgePoints: 40, power: 4, kvkCrusadePoints: 8, trainingTime: 80 },
    5: { food: 0, wood: 800, stone: 600, gold: 400, mgePoints: 100, power: 10, kvkCrusadePoints: 20, trainingTime: 120 }
  },
  Cavalry: {
    1: { food: 60, wood: 40, stone: 0, gold: 0, mgePoints: 5, power: 1, kvkCrusadePoints: 1, trainingTime: 15 },
    2: { food: 100, wood: 0, stone: 75, gold: 0, mgePoints: 10, power: 2, kvkCrusadePoints: 4, trainingTime: 30 },
    3: { food: 150, wood: 0, stone: 112, gold: 10, mgePoints: 20, power: 3, kvkCrusadePoints: 4, trainingTime: 60 },
    4: { food: 300, wood: 0, stone: 225, gold: 20, mgePoints: 40, power: 4, kvkCrusadePoints: 8, trainingTime: 80 },
    5: { food: 800, wood: 0, stone: 600, gold: 400, mgePoints: 100, power: 10, kvkCrusadePoints: 20, trainingTime: 120 }
  },
  Siege: {
    1: { food: 60, wood: 60, stone: 0, gold: 0, mgePoints: 5, power: 1, kvkCrusadePoints: 1, trainingTime: 15 },
    2: { food: 65, wood: 65, stone: 50, gold: 0, mgePoints: 10, power: 2, kvkCrusadePoints: 4, trainingTime: 30 },
    3: { food: 100, wood: 100, stone: 75, gold: 10, mgePoints: 20, power: 3, kvkCrusadePoints: 4, trainingTime: 60 },
    4: { food: 200, wood: 200, stone: 150, gold: 20, mgePoints: 40, power: 4, kvkCrusadePoints: 8, trainingTime: 80 },
    5: { food: 500, wood: 500, stone: 400, gold: 400, mgePoints: 100, power: 10, kvkCrusadePoints: 20, trainingTime: 120 }
  }
}

const calculatedResources = computed(() => {
  const params = troopParameters[training.value.type][training.value.tier]
  const count = training.value.troops

  return {
    food: (params.food * count).toLocaleString(),
    wood: (params.wood * count).toLocaleString(),
    stone: (params.stone * count).toLocaleString(),
    gold: (params.gold * count).toLocaleString(),
    mgePoints: (params.mgePoints * count).toLocaleString(),
    power: (params.power * count).toLocaleString(),
    kvkCrusadePoints: (params.kvkCrusadePoints * count).toLocaleString()
  }
})

const calculatedTime = computed(() => {
  const params = troopParameters[training.value.type][training.value.tier]
  const baseTimeTotal = params.trainingTime * training.value.troops
  const speedBonus = training.value.speedBonus / 100 // Convert percentage to decimal
  const totalSeconds = Math.ceil(baseTimeTotal / (1 + speedBonus))

  const days = Math.floor(totalSeconds / (24 * 3600))
  const hours = Math.floor((totalSeconds % (24 * 3600)) / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = Math.floor(totalSeconds % 60)

  // Only include days in output if there are any
  if (days > 0) {
    return `${days}d ${hours}h ${minutes}m ${seconds}s`
  }
  return `${hours}h ${minutes}m ${seconds}s`
})

// Speedup Calculator
const speedup = ref({
  days: 0,
  hours: 0,
  minutes: 0
})

const totalMinutes = computed(() => {
  return speedup.value.days * 24 * 60 +
         speedup.value.hours * 60 +
         speedup.value.minutes
})

const recommendedSpeedups = computed(() => {
  let remaining = totalMinutes.value
  const result: Record<SpeedupType, number> = {
    '30 days': 0,
    '7 days': 0,
    '3 days': 0,
    '24 hours': 0,
    '8 hours': 0,
    '3 hours': 0,
    '60 minutes': 0,
    '15 minutes': 0,
    '5 minutes': 0,
    '1 minute': 0
  }

  const speedupValues: SpeedupValues = {
    '30 days': 43200,
    '7 days': 10080,
    '3 days': 4320,
    '24 hours': 1440,
    '8 hours': 480,
    '3 hours': 180,
    '60 minutes': 60,
    '15 minutes': 15,
    '5 minutes': 5,
    '1 minute': 1
  }

  for (const [type, minutes] of Object.entries(speedupValues)) {
    while (remaining >= minutes) {
      result[type as SpeedupType]++
      remaining -= minutes
    }
  }

  return result
})

// Kill Points Calculator
const killPoints = ref<TierKills>({
  t1: '',
  t2: '',
  t3: '',
  t4: '',
  t5: ''
})

const getKillPointsForTier = (tier: number): string => {
  return killPoints.value[`t${tier}` as keyof TierKills]
}

const updateKillPointsForTier = (tier: number, value: string | number | null) => {
  const key = `t${tier}` as keyof TierKills
  killPoints.value[key] = value?.toString() || ''
}

const totalKillPoints = computed(() => {
  const multipliers = {
    t1: 0.2,
    t2: 2,
    t3: 4,
    t4: 10,
    t5: 20
  }

  return Object.entries(killPoints.value).reduce((total, [tier, kills]) => {
    const numKills = Number(kills) || 0
    return total + (numKills * multipliers[tier as keyof typeof multipliers])
  }, 0).toLocaleString()
})

// Healing Calculator
type HealingCost = {
  time: number; // seconds
  food: number;
  wood: number;
  stone: number;
  gold: number;
}

type TroopHealing = Record<TroopType, Record<1 | 2 | 3 | 4 | 5, HealingCost>>

const healing = ref({
  healingSpeedBonus: 0,
  healingResourceReduction: 0,
  allianceHelpCount: 0
})

const healingParameters: TroopHealing = {
  Infantry: {
    1: { time: 3, food: 20, wood: 20, stone: 0, gold: 0 },
    2: { time: 1, food: 40, wood: 40, stone: 0, gold: 0 },
    3: { time: 2, food: 60, wood: 60, stone: 0, gold: 4 },
    4: { time: 3, food: 120, wood: 120, stone: 0, gold: 8 },
    5: { time: 4, food: 320, wood: 320, stone: 0, gold: 160 }
  },
  Cavalry: {
    1: { time: 3, food: 24, wood: 16, stone: 0, gold: 0 },
    2: { time: 1, food: 40, wood: 0, stone: 30, gold: 0 },
    3: { time: 2, food: 60, wood: 0, stone: 44, gold: 4 },
    4: { time: 3, food: 120, wood: 0, stone: 90, gold: 8 },
    5: { time: 4, food: 320, wood: 0, stone: 240, gold: 160 }
  },
  Archers: {
    1: { time: 3, food: 16, wood: 24, stone: 0, gold: 0 },
    2: { time: 1, food: 0, wood: 40, stone: 30, gold: 0 },
    3: { time: 2, food: 0, wood: 60, stone: 44, gold: 4 },
    4: { time: 3, food: 0, wood: 120, stone: 90, gold: 8 },
    5: { time: 4, food: 0, wood: 320, stone: 240, gold: 160 }
  },
  Siege: {
    1: { time: 3, food: 24, wood: 24, stone: 0, gold: 0 },
    2: { time: 1, food: 26, wood: 26, stone: 20, gold: 0 },
    3: { time: 2, food: 40, wood: 40, stone: 30, gold: 4 },
    4: { time: 3, food: 80, wood: 80, stone: 60, gold: 8 },
    5: { time: 4, food: 200, wood: 200, stone: 160, gold: 160 }
  }
}

// Wounded troops input
const woundedTroops = ref<Record<TroopType, Record<1 | 2 | 3 | 4 | 5, string>>>({
  Infantry: { 1: '', 2: '', 3: '', 4: '', 5: '' },
  Cavalry: { 1: '', 2: '', 3: '', 4: '', 5: '' },
  Archers: { 1: '', 2: '', 3: '', 4: '', 5: '' },
  Siege: { 1: '', 2: '', 3: '', 4: '', 5: '' }
})

const healingCalculations = computed(() => {
  let totalTime = 0
  let totalFood = 0
  let totalWood = 0
  let totalStone = 0
  let totalGold = 0

  // Calculate raw healing time and resources
  Object.entries(woundedTroops.value).forEach(([troopType, tiers]) => {
    Object.entries(tiers).forEach(([tier, count]) => {
      const numCount = Number(count) || 0
      if (numCount > 0) {
        const params = healingParameters[troopType as TroopType][Number(tier) as 1|2|3|4|5]
        totalTime += params.time * numCount
        totalFood += params.food * numCount
        totalWood += params.wood * numCount
        totalStone += params.stone * numCount
        totalGold += params.gold * numCount
      }
    })
  })

  // Apply healing speed bonus first
  const speedBonus = healing.value.healingSpeedBonus / 100
  const timeAfterSpeedBonus = Math.ceil(totalTime / (1 + speedBonus))

  // Store original time for display
  const originalTime = timeAfterSpeedBonus

  // Calculate and apply alliance help reductions
  let remainingTime = timeAfterSpeedBonus
  const helpCount = healing.value.allianceHelpCount
  const helpBreakdown = []

  // Process each help one at a time
  for (let i = 0; i < helpCount && remainingTime > 0; i++) {
    const onePercentReduction = Math.ceil(originalTime * 0.01)
    const reduction = Math.max(onePercentReduction, 180) // 180 seconds = 3 minutes
    const actualReduction = Math.min(reduction, remainingTime) // Don't reduce below 0
    remainingTime -= actualReduction
    helpBreakdown.push(actualReduction)
  }

  // Calculate total time saved
  const totalTimeSaved = originalTime - remainingTime
  const timeSavedPercentage = Math.round((totalTimeSaved / originalTime) * 100)

  // Convert times to d/h/m/s format
  const formatTime = (seconds: number) => {
    const d = Math.floor(seconds / (24 * 3600))
    const h = Math.floor((seconds % (24 * 3600)) / 3600)
    const m = Math.floor((seconds % 3600) / 60)
    const s = Math.floor(seconds % 60)
    return d > 0 ? `${d}d ${h}h ${m}m ${s}s` : `${h}h ${m}m ${s}s`
  }

  // Apply resource reduction
  const resourceReduction = healing.value.healingResourceReduction / 100
  const adjustedResources = {
    food: Math.ceil(totalFood * (1 - resourceReduction)),
    wood: Math.ceil(totalWood * (1 - resourceReduction)),
    stone: Math.ceil(totalStone * (1 - resourceReduction)),
    gold: Math.ceil(totalGold * (1 - resourceReduction))
  }

  // Calculate required speedups based on remaining time
  let speedupMinutes = Math.ceil(remainingTime / 60)
  const speedups: Record<SpeedupType, number> = {
    '30 days': 0,
    '7 days': 0,
    '3 days': 0,
    '24 hours': 0,
    '8 hours': 0,
    '3 hours': 0,
    '60 minutes': 0,
    '15 minutes': 0,
    '5 minutes': 0,
    '1 minute': 0
  }

  const speedupValues: SpeedupValues = {
    '30 days': 43200,
    '7 days': 10080,
    '3 days': 4320,
    '24 hours': 1440,
    '8 hours': 480,
    '3 hours': 180,
    '60 minutes': 60,
    '15 minutes': 15,
    '5 minutes': 5,
    '1 minute': 1
  }

  for (const [type, minutes] of Object.entries(speedupValues)) {
    while (speedupMinutes >= minutes) {
      speedups[type as SpeedupType]++
      speedupMinutes -= minutes
    }
  }

  return {
    originalTime: formatTime(originalTime),
    finalTime: formatTime(remainingTime),
    timeSaved: formatTime(totalTimeSaved),
    timeSavedPercentage,
    helpBreakdown: helpBreakdown.map(time => formatTime(time)),
    resources: {
      food: adjustedResources.food.toLocaleString(),
      wood: adjustedResources.wood.toLocaleString(),
      stone: adjustedResources.stone.toLocaleString(),
      gold: adjustedResources.gold.toLocaleString()
    },
    speedups
  }
})

// Reset function for healing calculator
const resetHealingCalculator = () => {
  healing.value.healingSpeedBonus = 0;
  healing.value.healingResourceReduction = 0;
  healing.value.allianceHelpCount = 0;

  (Object.keys(woundedTroops.value) as TroopType[]).forEach(type => {
    [1, 2, 3, 4, 5].forEach(tier => {
      woundedTroops.value[type][tier as 1|2|3|4|5] = '';
    });
  });
}

// Add new types for Resource Tax Calculator
type ResourceType = 'Food' | 'Wood' | 'Stone' | 'Gold'

// Trading Post tax rates lookup table
const tradingPostTaxRates: Record<number, number> = {
  1: 0.35, 2: 0.34, 3: 0.33, 4: 0.32, 5: 0.31,
  6: 0.30, 7: 0.29, 8: 0.28, 9: 0.27, 10: 0.26,
  11: 0.25, 12: 0.24, 13: 0.23, 14: 0.22, 15: 0.21,
  16: 0.20, 17: 0.19, 18: 0.18, 19: 0.17, 20: 0.16,
  21: 0.15, 22: 0.14, 23: 0.12, 24: 0.10, 25: 0.08
}

// Resource Tax Calculator state
const resourceTax = ref({
  tradingPostLevel: 25,
  calculationDirection: 'forward' as 'forward' | 'reverse',
  amount: '',
  resourceType: 'Food' as ResourceType,
  roundUp: true
})

// Resource presets in millions
const resourcePresets = [1, 5, 10, 50]

// Maximum sendable resources based on tier (simplified for now)
const maxSendableResources = 50_000_000

const taxCalculations = computed(() => {
  const amount = Number(resourceTax.value.amount) || 0
  const taxRate = tradingPostTaxRates[resourceTax.value.tradingPostLevel] || 0
  let grossAmount = 0
  let netAmount = 0

  if (resourceTax.value.calculationDirection === 'forward') {
    grossAmount = amount
    netAmount = Math.floor(amount * (1 - taxRate))
  } else {
    grossAmount = resourceTax.value.roundUp
      ? Math.ceil(amount / (1 - taxRate))
      : amount / (1 - taxRate)
    netAmount = amount
  }

  const taxAmount = grossAmount - netAmount

  return {
    grossAmount: grossAmount.toLocaleString(),
    netAmount: netAmount.toLocaleString(),
    taxAmount: taxAmount.toLocaleString(),
    taxRate: `${(taxRate * 100).toFixed(0)}%`,
    isOverLimit: grossAmount > maxSendableResources
  }
})

// Add clipboard function
const copyToClipboard = (text: string) => {
  window.navigator.clipboard.writeText(text)
}

// Add reset function for tax calculator
const resetTaxCalculator = () => {
  resourceTax.value = {
    tradingPostLevel: 25,
    calculationDirection: 'forward',
    amount: '',
    resourceType: 'Food',
    roundUp: true
  }
}

</script>
