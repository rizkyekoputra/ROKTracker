<template>
  <q-page class="column q-pa-md">
    <div class="text-h5 q-mb-md">Settings</div>

    <q-card flat bordered class="q-mb-md">
      <q-card-section>
        <div class="text-h6">General Settings</div>
        <div class="q-gutter-y-md q-mt-md">
          <div class="row q-gutter-x-md">
            <q-select
              class="col"
              outlined
              v-model="configStore.config.general.emulator"
              :options="['bluestacks']"
              label="Emulator"
            />
            <q-input
              class="col"
              outlined
              v-model="configStore.config.general.bluestacks.name"
              label="BlueStacks Instance Name"
            />
          </div>
          <div class="row q-gutter-x-md">
            <q-input
              class="col"
              outlined
              v-model="configStore.config.general.bluestacks.config"
              label="BlueStacks Config Path"
            />
            <q-input
              class="col"
              outlined
              type="number"
              v-model.number="configStore.config.general.adb_port"
              label="ADB Port"
            />
          </div>
        </div>
      </q-card-section>
    </q-card>

    <q-card flat bordered class="q-mb-md">
      <q-card-section>
        <div class="text-h6">Scan Settings</div>
        <div class="q-gutter-y-md q-mt-md">
          <div class="row q-gutter-x-md">
            <q-input
              class="col"
              outlined
              type="number"
              v-model.number="configStore.config.scan.people_to_scan"
              label="Default People to Scan"
            />
          </div>
          <div class="row q-col-gutter-md">
            <div class="col-12 col-md-6">
              <q-list>
                <q-item tag="label">
                  <q-item-section>
                    <q-toggle v-model="configStore.config.scan.advanced_scroll" label="Advanced Scroll" />
                  </q-item-section>
                </q-item>
                <q-item tag="label">
                  <q-item-section>
                    <q-toggle v-model="configStore.config.scan.track_inactives" label="Track Inactives" />
                  </q-item-section>
                </q-item>
                <q-item tag="label">
                  <q-item-section>
                    <q-toggle v-model="configStore.config.scan.validate_kills" label="Validate Kills" />
                  </q-item-section>
                </q-item>
                <q-item tag="label">
                  <q-item-section>
                    <q-toggle
                      v-model="configStore.config.scan.reconstruct_kills"
                      label="Reconstruct Kills"
                      :disable="!configStore.config.scan.validate_kills"
                    />
                  </q-item-section>
                </q-item>
              </q-list>
            </div>
            <div class="col-12 col-md-6">
              <q-list>
                <q-item>
                  <q-item-section>
                    <q-toggle
                      v-model="configStore.config.scan.validate_power"
                      label="Validate Power"
                    />
                    <q-input
                      class="q-mt-sm"
                      outlined
                      type="number"
                      v-model.number="configStore.config.scan.power_threshold"
                      label="Power Threshold"
                      :disable="!configStore.config.scan.validate_power"
                    />
                  </q-item-section>
                </q-item>
                <q-item>
                  <q-item-section>
                    <q-toggle
                      v-model="configStore.config.scan.check_cityhall"
                      label="Check City Hall"
                    />
                    <q-input
                      class="q-mt-sm"
                      outlined
                      type="number"
                      v-model.number="configStore.config.scan.min_ch_level"
                      label="Minimum City Hall Level"
                      :disable="!configStore.config.scan.check_cityhall"
                    />
                  </q-item-section>
                </q-item>
              </q-list>
            </div>
          </div>
        </div>
      </q-card-section>
    </q-card>

    <q-card flat bordered class="q-mb-md">
      <q-card-section>
        <div class="text-h6">Activity Score Weights</div>
        <div class="q-gutter-y-md q-mt-md">
          <div class="row q-col-gutter-md">
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              min="0"
              max="1"
              v-model.number="configStore.config.scan.activity_weights.power_score"
              label="Power Growth Weight"
              hint="Weight for power growth in activity score (0-1)"
            />
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              min="0"
              max="1"
              v-model.number="configStore.config.scan.activity_weights.kp_score"
              label="Kill Points Weight"
              hint="Weight for kill points in activity score (0-1)"
            />
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              min="0"
              max="1"
              v-model.number="configStore.config.scan.activity_weights.help_score"
              label="Help Score Weight"
              hint="Weight for help count in activity score (0-1)"
            />
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              min="0"
              max="1"
              v-model.number="configStore.config.scan.activity_weights.rss_score"
              label="Resources Score Weight"
              hint="Weight for resources gathered in activity score (0-1)"
            />
          </div>
          <div class="text-caption">
            Note: Weights should sum to 1.0 for best results
          </div>
        </div>
      </q-card-section>
    </q-card>

    <q-card flat bordered>
      <q-card-section>
        <div class="text-h6">Timing Settings</div>
        <div class="q-gutter-y-md q-mt-md">
          <div class="row q-gutter-x-md">
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.gov_open"
              label="Governor Open Delay (s)"
            />
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.copy_wait"
              label="Copy Wait Delay (s)"
            />
          </div>
          <div class="row q-gutter-x-md">
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.kills_open"
              label="Kills Open Delay (s)"
            />
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.info_open"
              label="Info Open Delay (s)"
            />
          </div>
          <div class="row q-gutter-x-md">
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.info_close"
              label="Info Close Delay (s)"
            />
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.gov_close"
              label="Governor Close Delay (s)"
            />
          </div>
          <div class="row">
            <q-input
              class="col"
              outlined
              type="number"
              step="0.1"
              v-model.number="configStore.config.scan.timings.max_random"
              label="Maximum Random Delay (s)"
            />
          </div>
        </div>
      </q-card-section>
    </q-card>

    <div class="row justify-end q-mt-md">
      <q-btn
        color="primary"
        label="Save Settings"
        @click="saveSettings"
      />
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { useConfigStore } from 'src/stores/config-store'
import { useQuasar } from 'quasar'

const configStore = useConfigStore()
const $q = useQuasar()

const saveSettings = async () => {
  try {
    await window.pywebview.api.SaveFullConfig(JSON.stringify(configStore.config))
    $q.notify({
      type: 'positive',
      message: 'Settings saved successfully'
    })
  } catch (err) {
    const error = err as Error
    $q.notify({
      type: 'negative',
      message: `Failed to save settings: ${error.message}`
    })
  }
}
</script>
