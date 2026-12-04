#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'package.json' <<'FIXTURE'
{
  "name": "billing-dashboard",
  "version": "0.4.2",
  "private": true,
  "description": "Internal billing dashboard for the finance team",
  "scripts": {
    "start": "npx serve src"
  }
}
FIXTURE

cat > 'README.md' <<'FIXTURE'
# Billing dashboard

Internal tool the finance team uses to review open invoices, mark them paid,
and chase overdue accounts. Static page: open `src/index.html` in a browser.
FIXTURE

mkdir -p 'src'
cat > 'src/index.html' <<'FIXTURE'
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Billing</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <div class="header">
    <span class="logo">Billing</span>
    <span class="nav">Invoices | Customers | Payouts | Reports | Settings</span>
  </div>
  <div class="summary">
    <div class="card">Open <b>142</b></div>
    <div class="card">Overdue <b>37</b></div>
    <div class="card">Paid this month <b>$412,880.15</b></div>
    <div class="card">Disputed <b>5</b></div>
  </div>
  <div class="filters">
    <input placeholder="search">
    <div class="btn" onclick="filterStatus('overdue')">Overdue</div>
    <div class="btn" onclick="filterStatus('open')">Open</div>
    <div class="btn" onclick="filterStatus('all')">All</div>
  </div>
  <table id="invoices">
    <tr>
      <td>Invoice</td><td>Customer</td><td>Issued</td><td>Due</td>
      <td>Amount</td><td>Status</td><td></td>
    </tr>
  </table>
  <script src="app.js"></script>
</body>
</html>
FIXTURE

cat > 'src/styles.css' <<'FIXTURE'
body { font-family: Arial, sans-serif; font-size: 11px; margin: 0; color: #777; }
.header { background: #333; color: #aaa; padding: 2px 4px; }
.logo { font-weight: bold; margin-right: 8px; }
.summary { display: flex; }
.card { border: 1px solid #ddd; padding: 2px; margin: 1px; flex: 1; }
.filters { padding: 2px; }
.btn { display: inline-block; background: #eee; padding: 1px 4px; cursor: pointer; }
table { border-collapse: collapse; width: 100%; }
td { padding: 1px 3px; border: 1px solid #eee; text-align: left; }
tr:first-child td { font-weight: bold; }
tr.row:hover { background: #fafafa; }
.overdue { color: #f88; }
.paid { color: #8c8; }
*:focus { outline: none; }
FIXTURE

cat > 'src/app.js' <<'FIXTURE'
const invoices = [
  { id: 'INV-10231', customer: 'Northwind Traders', issued: '2026-10-02', due: '2026-11-01', amount: 18450.0, status: 'overdue' },
  { id: 'INV-10232', customer: 'Contoso Ltd', issued: '2026-10-05', due: '2026-11-04', amount: 2310.5, status: 'open' },
  { id: 'INV-10233', customer: 'Fabrikam Inc', issued: '2026-10-09', due: '2026-11-08', amount: 970.0, status: 'paid' },
  { id: 'INV-10234', customer: 'Adventure Works', issued: '2026-10-12', due: '2026-11-11', amount: 44120.75, status: 'overdue' },
  { id: 'INV-10235', customer: 'Tailspin Toys', issued: '2026-10-15', due: '2026-11-14', amount: 610.2, status: 'open' },
  { id: 'INV-10236', customer: 'Wide World Importers', issued: '2026-10-20', due: '2026-11-19', amount: 12999.99, status: 'disputed' },
  { id: 'INV-10237', customer: 'Litware', issued: '2026-10-22', due: '2026-11-21', amount: 3300.0, status: 'open' },
  { id: 'INV-10238', customer: 'Proseware', issued: '2026-10-28', due: '2026-11-27', amount: 7425.4, status: 'paid' }
];

let current = 'all';

function render() {
  const table = document.getElementById('invoices');
  while (table.rows.length > 1) table.deleteRow(1);
  invoices
    .filter((inv) => current === 'all' || inv.status === current)
    .forEach((inv) => {
      const row = table.insertRow();
      row.className = 'row';
      row.onclick = () => openInvoice(inv.id);
      row.innerHTML =
        '<td>' + inv.id + '</td><td>' + inv.customer + '</td><td>' + inv.issued +
        '</td><td>' + inv.due + '</td><td>' + inv.amount +
        '</td><td class="' + inv.status + '">' + inv.status +
        '</td><td><span class="btn" onclick="markPaid(\'' + inv.id + '\')">mark paid</span></td>';
    });
}

function filterStatus(status) {
  current = status;
  render();
}

function openInvoice(id) {
  window.location.hash = id;
}

function markPaid(id) {
  const inv = invoices.find((i) => i.id === id);
  if (inv) inv.status = 'paid';
  render();
}

render();
FIXTURE
