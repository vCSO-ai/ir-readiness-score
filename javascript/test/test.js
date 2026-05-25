/**
 * Tests for ir-readiness-score JavaScript package.
 * Uses Node.js built-in assert module (no external dependencies).
 */

"use strict";

const assert = require("assert");
const {
  getAssessmentChecklist,
  readinessGrade,
  scoreReadiness,
  generatePriorities,
  estimateResponseTime,
  CHECKLIST,
  PHASES,
  PHASE_LABELS,
} = require("../index");

// ── Helpers ────────────────────────────────────────────────────────────────

function allIds() {
  return CHECKLIST.map((item) => item.id);
}

function makeResponses(score) {
  const responses = {};
  for (const id of allIds()) {
    responses[id] = score;
  }
  return responses;
}

let passed = 0;
let failed = 0;

function test(name, fn) {
  try {
    fn();
    passed++;
    console.log(`  PASS  ${name}`);
  } catch (err) {
    failed++;
    console.log(`  FAIL  ${name}`);
    console.log(`        ${err.message}`);
  }
}

function assertThrows(fn, pattern) {
  let threw = false;
  try {
    fn();
  } catch (err) {
    threw = true;
    if (pattern && !pattern.test(err.message)) {
      throw new Error(
        `Expected error matching ${pattern}, got: "${err.message}"`
      );
    }
  }
  if (!threw) {
    throw new Error("Expected function to throw, but it did not");
  }
}

// ── getAssessmentChecklist ─────────────────────────────────────────────────

console.log("\ngetAssessmentChecklist");

test("returns six phases", () => {
  const checklist = getAssessmentChecklist();
  assert.strictEqual(checklist.length, 6);
});

test("phase order matches NIST", () => {
  const checklist = getAssessmentChecklist();
  const phases = checklist.map((p) => p.phase);
  assert.deepStrictEqual(phases, PHASES);
});

test("total items is 28", () => {
  const checklist = getAssessmentChecklist();
  const total = checklist.reduce((sum, p) => sum + p.items.length, 0);
  assert.strictEqual(total, 28);
});

test("each item has required fields", () => {
  const checklist = getAssessmentChecklist();
  for (const phaseGroup of checklist) {
    assert.ok("phase" in phaseGroup);
    assert.ok("label" in phaseGroup);
    assert.ok("items" in phaseGroup);
    for (const item of phaseGroup.items) {
      assert.ok("id" in item);
      assert.ok("title" in item);
      assert.ok("description" in item);
      assert.ok("scoring" in item);
      const scoringKeys = Object.keys(item.scoring)
        .map(Number)
        .sort();
      assert.deepStrictEqual(scoringKeys, [0, 1, 2, 3]);
    }
  }
});

test("phase labels are human readable", () => {
  const checklist = getAssessmentChecklist();
  const labels = checklist.map((p) => p.label);
  assert.ok(labels.includes("Preparation"));
  assert.ok(labels.includes("Detection & Analysis"));
  assert.ok(labels.includes("Lessons Learned"));
});

// ── readinessGrade ─────────────────────────────────────────────────────────

console.log("\nreadinessGrade");

test("grade A", () => {
  assert.strictEqual(readinessGrade(90), "A");
  assert.strictEqual(readinessGrade(95), "A");
  assert.strictEqual(readinessGrade(100), "A");
});

test("grade B", () => {
  assert.strictEqual(readinessGrade(80), "B");
  assert.strictEqual(readinessGrade(89), "B");
  assert.strictEqual(readinessGrade(89.9), "B");
});

test("grade C", () => {
  assert.strictEqual(readinessGrade(70), "C");
  assert.strictEqual(readinessGrade(79), "C");
});

test("grade D", () => {
  assert.strictEqual(readinessGrade(60), "D");
  assert.strictEqual(readinessGrade(69), "D");
});

test("grade F", () => {
  assert.strictEqual(readinessGrade(0), "F");
  assert.strictEqual(readinessGrade(59), "F");
  assert.strictEqual(readinessGrade(59.9), "F");
});

// ── scoreReadiness ─────────────────────────────────────────────────────────

console.log("\nscoreReadiness");

test("perfect score", () => {
  const result = scoreReadiness(makeResponses(3));
  assert.strictEqual(result.overallScore, 100.0);
  assert.strictEqual(result.grade, "A");
  for (const score of Object.values(result.phaseScores)) {
    assert.strictEqual(score, 100.0);
  }
});

test("zero score", () => {
  const result = scoreReadiness(makeResponses(0));
  assert.strictEqual(result.overallScore, 0.0);
  assert.strictEqual(result.grade, "F");
  for (const score of Object.values(result.phaseScores)) {
    assert.strictEqual(score, 0.0);
  }
});

test("partial scores", () => {
  const result = scoreReadiness(makeResponses(1));
  const expected = Math.round(((1 / 3) * 100) * 10) / 10;
  assert.strictEqual(result.overallScore, expected);
  assert.strictEqual(result.grade, "F");
});

test("half scores give grade D", () => {
  const result = scoreReadiness(makeResponses(2));
  const expected = Math.round(((2 / 3) * 100) * 10) / 10;
  assert.strictEqual(result.overallScore, expected);
  assert.strictEqual(result.grade, "D");
});

test("empty responses treated as zero", () => {
  const result = scoreReadiness({});
  assert.strictEqual(result.overallScore, 0.0);
  assert.strictEqual(result.grade, "F");
});

test("partial responses", () => {
  const result = scoreReadiness({ "prep-01": 3, "prep-02": 3 });
  assert.ok(result.overallScore > 0);
  assert.ok(result.overallScore < 100);
});

test("invalid item id throws", () => {
  assertThrows(
    () => scoreReadiness({ "fake-item": 2 }),
    /Unknown checklist item/
  );
});

test("invalid score value throws", () => {
  assertThrows(
    () => scoreReadiness({ "prep-01": 5 }),
    /must be 0-3/
  );
});

test("negative score throws", () => {
  assertThrows(
    () => scoreReadiness({ "prep-01": -1 }),
    /must be 0-3/
  );
});

test("phase scores keys match PHASES", () => {
  const result = scoreReadiness(makeResponses(2));
  const keys = Object.keys(result.phaseScores).sort();
  assert.deepStrictEqual(keys, [...PHASES].sort());
});

test("mixed scores across phases", () => {
  const responses = {};
  for (const item of CHECKLIST) {
    responses[item.id] = item.phase === "preparation" ? 3 : 0;
  }
  const result = scoreReadiness(responses);
  assert.strictEqual(result.phaseScores.preparation, 100.0);
  assert.strictEqual(result.phaseScores.detection_and_analysis, 0.0);
  assert.ok(result.overallScore > 0);
  assert.ok(result.overallScore < 100);
});

// ── generatePriorities ─────────────────────────────────────────────────────

console.log("\ngeneratePriorities");

test("perfect score no priorities", () => {
  const priorities = generatePriorities(makeResponses(3));
  assert.strictEqual(priorities.length, 0);
});

test("zero score returns all items", () => {
  const priorities = generatePriorities(makeResponses(0));
  assert.strictEqual(priorities.length, 28);
});

test("priorities have required fields", () => {
  const priorities = generatePriorities(makeResponses(1));
  for (const p of priorities) {
    assert.ok("id" in p);
    assert.ok("title" in p);
    assert.ok("phase" in p);
    assert.ok("phaseLabel" in p);
    assert.ok("currentScore" in p);
    assert.ok("gap" in p);
    assert.ok("effortDays" in p);
    assert.ok("impact" in p);
    assert.ok("recommendation" in p);
  }
});

test("high impact items come first", () => {
  const priorities = generatePriorities(makeResponses(0));
  assert.strictEqual(priorities[0].impact, "high");
  let firstMedium = null;
  for (let i = 0; i < priorities.length; i++) {
    if (priorities[i].impact === "medium") {
      firstMedium = i;
      break;
    }
  }
  if (firstMedium !== null) {
    for (let i = 0; i < firstMedium; i++) {
      assert.strictEqual(priorities[i].impact, "high");
    }
  }
});

test("partial responses only show gaps", () => {
  const responses = makeResponses(3);
  responses["prep-01"] = 1;
  const priorities = generatePriorities(responses);
  assert.strictEqual(priorities.length, 1);
  assert.strictEqual(priorities[0].id, "prep-01");
  assert.strictEqual(priorities[0].gap, 2);
});

test("effort days are positive", () => {
  for (const p of generatePriorities(makeResponses(0))) {
    assert.ok(p.effortDays > 0);
  }
});

test("recommendation contains next step", () => {
  const priorities = generatePriorities({ "prep-01": 0 });
  const prepPriority = priorities.find((p) => p.id === "prep-01");
  assert.ok(prepPriority.recommendation.includes("Next step"));
});

// ── estimateResponseTime ───────────────────────────────────────────────────

console.log("\nestimateResponseTime");

test("excellent band", () => {
  const result = estimateResponseTime(95);
  assert.strictEqual(result.mttcHours, 24);
  assert.strictEqual(result.readinessBand, "Excellent");
});

test("strong band", () => {
  const result = estimateResponseTime(85);
  assert.strictEqual(result.mttcHours, 48);
  assert.strictEqual(result.readinessBand, "Strong");
});

test("moderate band", () => {
  const result = estimateResponseTime(75);
  assert.strictEqual(result.mttcHours, 96);
  assert.strictEqual(result.readinessBand, "Moderate");
});

test("weak band", () => {
  const result = estimateResponseTime(65);
  assert.strictEqual(result.mttcHours, 168);
  assert.strictEqual(result.readinessBand, "Weak");
});

test("critical band", () => {
  const result = estimateResponseTime(30);
  assert.strictEqual(result.mttcHours, 336);
  assert.strictEqual(result.readinessBand, "Critical");
});

test("zero score", () => {
  const result = estimateResponseTime(0);
  assert.strictEqual(result.mttcHours, 336);
  assert.strictEqual(result.readinessBand, "Critical");
});

test("perfect score", () => {
  const result = estimateResponseTime(100);
  assert.strictEqual(result.mttcHours, 24);
  assert.strictEqual(result.readinessBand, "Excellent");
});

test("mttc days calculated", () => {
  const result = estimateResponseTime(95);
  assert.strictEqual(result.mttcDays, 1.0);
});

test("benchmark comparison present", () => {
  const result = estimateResponseTime(85);
  assert.ok("benchmarkComparison" in result);
  assert.ok(result.benchmarkComparison.length > 0);
});

test("clamping above 100", () => {
  const result = estimateResponseTime(150);
  assert.strictEqual(result.readinessBand, "Excellent");
});

test("clamping below 0", () => {
  const result = estimateResponseTime(-10);
  assert.strictEqual(result.readinessBand, "Critical");
});

test("boundary 90", () => {
  const result = estimateResponseTime(90);
  assert.strictEqual(result.readinessBand, "Excellent");
});

test("boundary 89", () => {
  const result = estimateResponseTime(89);
  assert.strictEqual(result.readinessBand, "Strong");
});

// ── Integration ────────────────────────────────────────────────────────────

console.log("\nintegration");

test("full workflow: score -> priorities -> MTTC", () => {
  const responses = {};
  for (const item of CHECKLIST) {
    responses[item.id] = 2;
  }
  responses["prep-01"] = 0;
  responses["detect-01"] = 1;
  responses["contain-01"] = 0;

  const result = scoreReadiness(responses);
  assert.ok(result.overallScore > 0);
  assert.ok(result.overallScore < 100);

  const priorities = generatePriorities(responses);
  assert.ok(priorities.length > 0);
  const gapIds = new Set(priorities.map((p) => p.id));
  assert.ok(gapIds.has("prep-01"));
  assert.ok(gapIds.has("detect-01"));
  assert.ok(gapIds.has("contain-01"));

  const mttc = estimateResponseTime(result.overallScore);
  assert.ok(mttc.mttcHours > 0);
});

// ── Summary ────────────────────────────────────────────────────────────────

console.log(`\n${passed + failed} tests: ${passed} passed, ${failed} failed\n`);

if (failed > 0) {
  process.exit(1);
}
