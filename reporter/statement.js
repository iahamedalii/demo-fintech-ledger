/**
 * Node.js 20 statement builder and RFC-4180 CSV exporter.
 */

function escapeCsvCell(value) {
  const str = String(value ?? "");
  // BUG: does not wrap/escape values containing commas, quotes, or newlines per RFC-4180
  return str;
}

/**
 * Compute running balance across transactions starting from openingBalance.
 * Each tx has { id, description, amount } where positive amount is a credit and negative is a debit.
 */
export function buildStatementRows(openingBalance, transactions) {
  let running = Number(openingBalance);
  return transactions.map((tx) => {
    // BUG: subtracts tx.amount instead of adding tx.amount to running balance
    running = Number((running - Number(tx.amount)).toFixed(2));
    return {
      id: tx.id,
      description: tx.description,
      amount: Number(tx.amount).toFixed(2),
      balance: running.toFixed(2),
    };
  });
}

/**
 * Export statement rows to RFC-4180 CSV string with header row.
 */
export function exportStatementCsv(openingBalance, transactions) {
  const rows = buildStatementRows(openingBalance, transactions);
  const lines = ["id,description,amount,balance"];
  for (const r of rows) {
    lines.push(
      [r.id, r.description, r.amount, r.balance].map(escapeCsvCell).join(",")
    );
  }
  return lines.join("\n");
}
