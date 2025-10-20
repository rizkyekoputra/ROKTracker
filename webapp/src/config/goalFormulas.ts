/**
 * Goal Formulas Configuration
 *
 * This file contains formulas for calculating individual governor goals
 * based on their power level. Goals are used to track progress during wars.
 */

export interface GoalFormulas {
  /** Formula for calculating Death goal based on power */
  deaths: (power: number) => number;
  /** Formula for calculating Kill Points goal based on power */
  killpoints: (power: number) => number;
}

/**
 * Default goal formulas
 *
 * You can customize these formulas based on your kingdom's requirements
 */
export const defaultGoalFormulas: GoalFormulas = {
  /**
   * Deaths Goal Formula
   *
   * Examples:
   * - 100M power → 600,000 deaths
   * - 80M power → 480,000 deaths
   * - 50M power → 300,000 deaths
   *
   * Formula: power * 0.006
   */
  deaths: (power: number): number => {
    return Math.round(power * 0.006);
  },

  /**
   * Kill Points Goal Formula
   *
   * Examples:
   * - 100M power → 50,000,000 kill points
   * - 80M power → 40,000,000 kill points
   * - 50M power → 25,000,000 kill points
   *
   * Formula: power * 0.5
   */
  killpoints: (power: number): number => {
    return Math.round(power * 0.5);
  },
};

/**
 * Calculate goals for a governor based on their power
 */
export function calculateGoals(power: number): { deaths: number; killpoints: number } {
  return {
    deaths: defaultGoalFormulas.deaths(power),
    killpoints: defaultGoalFormulas.killpoints(power),
  };
}

/**
 * Calculate progress percentage
 */
export function calculateProgress(current: number, goal: number): number {
  if (goal === 0) return 0;
  return (current / goal) * 100;
}
