/**
 * KvK Points Configuration
 *
 * This file contains the formula weights for calculating KvK (Kingdom vs Kingdom) Points.
 *
 * Formula: Total Points = (T5_Kills × t5Weight) + (T4_Kills × t4Weight) + (Deaths × deathWeight)
 *
 * Edit the weights below to customize the point calculation:
 * - t4Weight: Points awarded per T4 kill
 * - t5Weight: Points awarded per T5 kill
 * - deathWeight: Points awarded per death (deaths contribute positively)
 */

export interface KvKPointsConfig {
  /** Points awarded per T4 kill */
  t4Weight: number;
  /** Points awarded per T5 kill */
  t5Weight: number;
  /** Points awarded per death (positive contribution) */
  deathWeight: number;
  /** Whether KvK points calculation is enabled */
  enabled: boolean;
  /** Display name for the points column */
  displayName: string;
  /** Description of the formula */
  formulaDescription: string;
}

/**
 * Default KvK Points Configuration
 *
 * EDIT THESE VALUES to customize the point calculation:
 */
export const defaultKvKConfig: KvKPointsConfig = {
  t4Weight: 4,         // 4 points per T4 kill
  t5Weight: 10,        // 10 points per T5 kill
  deathWeight: 20,     // 20 points per death
  enabled: true,
  displayName: 'Total Points',
  formulaDescription: 'Total Points = (T5 Kills × 10) + (T4 Kills × 4) + (Deaths × 20)',
};

/**
 * Get the current KvK configuration
 */
export function getKvKConfig(): KvKPointsConfig {
  return defaultKvKConfig;
}
