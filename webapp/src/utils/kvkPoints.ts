/**
 * KvK Points Calculation Utilities
 */

import { getKvKConfig } from '../config/kvkPoints';

export interface GovernorKvKData {
  t4_kills?: number;
  t5_kills?: number;
  deads?: number;
}

/**
 * Calculate KvK Points for a governor based on the configured formula
 *
 * Formula: Total Points = (T5_Kills × t5Weight) + (T4_Kills × t4Weight) + (Deaths × deathWeight)
 *
 * @param governor - Governor data containing t4_kills, t5_kills, and deads
 * @returns Calculated KvK points (0 if calculation is disabled or data is missing)
 */
export function calculateKvKPoints(governor: GovernorKvKData): number {
  const config = getKvKConfig();

  if (!config.enabled) {
    return 0;
  }

  const t4Kills = governor.t4_kills || 0;
  const t5Kills = governor.t5_kills || 0;
  const deaths = governor.deads || 0;

  const kvkPoints =
    (t4Kills * config.t4Weight) +
    (t5Kills * config.t5Weight) +
    (deaths * config.deathWeight);

  return Math.round(kvkPoints);
}

/**
 * Get the current formula description
 */
export function getFormulaDescription(): string {
  const config = getKvKConfig();
  return config.formulaDescription;
}

/**
 * Get the display name for KvK Points
 */
export function getKvKDisplayName(): string {
  const config = getKvKConfig();
  return config.displayName;
}

/**
 * Check if KvK Points calculation is enabled
 */
export function isKvKEnabled(): boolean {
  const config = getKvKConfig();
  return config.enabled;
}
