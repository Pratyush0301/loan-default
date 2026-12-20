import test from "node:test";
import assert from "node:assert/strict";
import { argmax, pct, profits, STATUS } from "./format.js";

test("profit follows income minus funding minus loss", () => {
  const c = { decline_share: [0, 0.5], income: [100, 40], balance_months: [1200, 600], loss_exposure: [50, 10] };
  const p = profits(c, 0.5, 0.06, 10);
  assert.ok(Math.abs(p[0] - (100 - 0.005 * 1200 - 25) / 10) < 1e-9);
  assert.ok(Math.abs(p[1] - (40 - 0.005 * 600 - 5) / 10) < 1e-9);
  assert.equal(argmax([1, 3, 2]), 1);
});
test("formatting", () => {
  assert.equal(pct(0.1234, 1), "12.3%");
  assert.equal(pct(null), "–");
  assert.equal(STATUS(0.3), "significant");
  assert.equal(STATUS(0.15), "moderate");
  assert.equal(STATUS(0.01), "stable");
});
