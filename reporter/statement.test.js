import test from "node:test";
import assert from "node:assert/strict";
import { buildStatementRows, exportStatementCsv } from "./statement.js";

test("computes accurate running balances for credits and debits", () => {
  const rows = buildStatementRows(100, [
    { id: "tx-1", description: "Payout credit", amount: 50.25 },
    { id: "tx-2", description: "Processing fee", amount: -3.2 },
  ]);
  assert.equal(rows[0].balance, "150.25");
  assert.equal(rows[1].balance, "147.05");
});

test("exports RFC-4180 CSV quoting commas and escaping double quotes", () => {
  const csv = exportStatementCsv(0, [
    { id: "tx-9", description: 'Acme, Inc. "Pro" Plan', amount: 25 },
  ]);
  assert.equal(
    csv,
    'id,description,amount,balance\ntx-9,"Acme, Inc. ""Pro"" Plan",25.00,25.00'
  );
});
