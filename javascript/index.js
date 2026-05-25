/**
 * ir-readiness-score -- NIST SP 800-61 Incident Response Readiness Scorer.
 *
 * Scores incident response preparedness across the 6 NIST phases and
 * provides prioritized remediation guidance.
 */

"use strict";

const {
  CHECKLIST,
  MTTC_BENCHMARKS,
  PHASES,
  PHASE_LABELS,
  SCORE_LABELS,
  REMEDIATION_EFFORTS,
} = require("./lib/checklist");

/**
 * Return the 28 checklist items grouped by NIST phase.
 *
 * @returns {Array<{phase: string, label: string, items: Array}>}
 */
function getAssessmentChecklist() {
  const grouped = {};
  for (const item of CHECKLIST) {
    const phase = item.phase;
    if (!grouped[phase]) {
      grouped[phase] = [];
    }
    grouped[phase].push(item);
  }

  return PHASES.map((phase) => ({
    phase,
    label: PHASE_LABELS[phase],
    items: grouped[phase] || [],
  }));
}

/**
 * Map a readiness percentage (0-100) to a letter grade.
 *
 * @param {number} score - Overall readiness percentage.
 * @returns {string} Letter grade A/B/C/D/F.
 */
function readinessGrade(score) {
  if (score >= 90) return "A";
  if (score >= 80) return "B";
  if (score >= 70) return "C";
  if (score >= 60) return "D";
  return "F";
}

/**
 * Score incident response readiness from phase responses.
 *
 * @param {Object<string, number>} responses - Mapping of checklist item IDs to scores (0-3).
 * @returns {{phaseScores: Object<string, number>, overallScore: number, grade: string}}
 * @throws {Error} If a response references an unknown checklist item or uses a score outside 0-3.
 */
function scoreReadiness(responses) {
  const validIds = new Set(CHECKLIST.map((item) => item.id));

  for (const [itemId, score] of Object.entries(responses)) {
    if (!validIds.has(itemId)) {
      throw new Error(`Unknown checklist item: ${itemId}`);
    }
    if (typeof score !== "number" || score < 0 || score > 3) {
      throw new Error(`Score for ${itemId} must be 0-3, got ${score}`);
    }
  }

  // Group items by phase and compute per-phase scores
  const phaseItems = {};
  for (const item of CHECKLIST) {
    const phase = item.phase;
    if (!phaseItems[phase]) {
      phaseItems[phase] = [];
    }
    phaseItems[phase].push(item.id);
  }

  const phaseScores = {};
  let totalEarned = 0;
  let totalPossible = 0;

  for (const phase of PHASES) {
    const items = phaseItems[phase] || [];
    const phasePossible = items.length * 3; // max score per item is 3
    const phaseEarned = items.reduce(
      (sum, itemId) => sum + (responses[itemId] || 0),
      0
    );

    if (phasePossible > 0) {
      phaseScores[phase] = Math.round(((phaseEarned / phasePossible) * 100) * 10) / 10;
    } else {
      phaseScores[phase] = 0.0;
    }

    totalEarned += phaseEarned;
    totalPossible += phasePossible;
  }

  const overallScore =
    totalPossible > 0
      ? Math.round(((totalEarned / totalPossible) * 100) * 10) / 10
      : 0.0;

  return {
    phaseScores,
    overallScore,
    grade: readinessGrade(overallScore),
  };
}

/**
 * Identify gaps and return prioritized remediation actions.
 *
 * Items are prioritized by: high-impact items first, then by gap size
 * (largest gap first), then by effort (quickest wins first).
 *
 * @param {Object<string, number>} responses - Same format as scoreReadiness.
 * @returns {Array<{id: string, title: string, phase: string, phaseLabel: string,
 *   currentScore: number, gap: number, effortDays: number, impact: string,
 *   recommendation: string}>}
 */
function generatePriorities(responses) {
  const priorities = [];

  for (const item of CHECKLIST) {
    const itemId = item.id;
    const current = responses[itemId] || 0;
    const gap = 3 - current;

    if (gap <= 0) {
      continue;
    }

    const effortInfo = REMEDIATION_EFFORTS[itemId] || {
      effort_days: 7,
      impact: "medium",
    };

    // Generate recommendation based on current score
    const nextLevel = current + 1;
    const recommendation =
      item.scoring[nextLevel] || item.scoring[3] || "";

    priorities.push({
      id: itemId,
      title: item.title,
      phase: item.phase,
      phaseLabel: PHASE_LABELS[item.phase],
      currentScore: current,
      gap,
      effortDays: effortInfo.effort_days,
      impact: effortInfo.impact,
      recommendation: `Next step: ${recommendation}`,
    });
  }

  // Sort: high impact first, then largest gap, then quickest effort
  const impactOrder = { high: 0, medium: 1, low: 2 };
  priorities.sort((a, b) => {
    const impactDiff =
      (impactOrder[a.impact] ?? 1) - (impactOrder[b.impact] ?? 1);
    if (impactDiff !== 0) return impactDiff;

    const gapDiff = b.gap - a.gap; // largest gap first
    if (gapDiff !== 0) return gapDiff;

    return a.effortDays - b.effortDays; // quickest effort first
  });

  return priorities;
}

/**
 * Estimate mean time to contain (MTTC) based on readiness level.
 *
 * Uses industry benchmark data (IBM X-Force, Ponemon, SANS composites)
 * mapped to readiness score bands.
 *
 * @param {number} readinessScore - Overall readiness percentage (0-100).
 * @returns {{mttcHours: number, mttcDays: number, readinessBand: string, benchmarkComparison: string}}
 */
function estimateResponseTime(readinessScore) {
  // Clamp to 0-100
  const clamped = Math.max(0, Math.min(100, readinessScore));

  let matched = MTTC_BENCHMARKS[MTTC_BENCHMARKS.length - 1]; // default to worst band
  for (const band of MTTC_BENCHMARKS) {
    if (band.min_score <= clamped && clamped <= band.max_score) {
      matched = band;
      break;
    }
  }

  const mttcHours = matched.mttc_hours;
  const mttcDays = Math.round((mttcHours / 24) * 10) / 10;

  // Industry average MTTC is ~73 days / ~1752 hours (IBM 2024 report for
  // breach containment). Organizations with tested IR plans and teams
  // average significantly lower.
  const industryAvgHours = 1752;
  let benchmarkComparison;
  if (mttcHours < industryAvgHours) {
    const pctBetter = Math.round(
      ((industryAvgHours - mttcHours) / industryAvgHours) * 100
    );
    benchmarkComparison = `${pctBetter}% faster than the industry average of ${industryAvgHours} hours`;
  } else {
    benchmarkComparison = `At or above the industry average of ${industryAvgHours} hours — significant improvement needed`;
  }

  return {
    mttcHours,
    mttcDays,
    readinessBand: matched.label,
    benchmarkComparison,
  };
}

module.exports = {
  getAssessmentChecklist,
  readinessGrade,
  scoreReadiness,
  generatePriorities,
  estimateResponseTime,
  // Re-export data for advanced usage
  CHECKLIST,
  PHASES,
  PHASE_LABELS,
  SCORE_LABELS,
  MTTC_BENCHMARKS,
  REMEDIATION_EFFORTS,
};
