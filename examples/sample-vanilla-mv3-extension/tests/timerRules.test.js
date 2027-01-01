import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  computeRemainingSeconds,
  isValidDurationMinutes,
} from "../src/domain/timerRules.js";

describe("computeRemainingSeconds", () => {
  it("returns floored remaining seconds when endEpochMs is in the future", () => {
    assert.equal(computeRemainingSeconds(10_500, 5_000), 5);
    assert.equal(computeRemainingSeconds(65_000, 5_000), 60);
  });

  it("returns 0 when endEpochMs equals or precedes nowEpochMs", () => {
    assert.equal(computeRemainingSeconds(5_000, 5_000), 0);
    assert.equal(computeRemainingSeconds(4_000, 5_000), 0);
  });
});

describe("isValidDurationMinutes", () => {
  it("accepts integer durations between 1 and 120 inclusive", () => {
    assert.equal(isValidDurationMinutes(1), true);
    assert.equal(isValidDurationMinutes(25), true);
    assert.equal(isValidDurationMinutes(120), true);
  });

  it("rejects out-of-range or non-integer durations", () => {
    assert.equal(isValidDurationMinutes(0), false);
    assert.equal(isValidDurationMinutes(-5), false);
    assert.equal(isValidDurationMinutes(121), false);
    assert.equal(isValidDurationMinutes(25.5), false);
    assert.equal(isValidDurationMinutes(Number.NaN), false);
  });
});
