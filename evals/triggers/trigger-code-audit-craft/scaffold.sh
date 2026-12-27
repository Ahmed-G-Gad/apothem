#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/billing'

: > 'src/billing/__init__.py'

cat > 'src/billing/invoice.py' <<'FIXTURE'
def calc(l, d, t):
    # loop over l
    x = 0
    for i in l:
        x = x + i[1] * i[2]
    if d:
        x = x - x * d
    return x + x * t


def save(inv, p):
    try:
        f = open(p, "w")
        f.write(str(inv))
    except:
        pass
FIXTURE

cat > 'src/billing/reminders.py' <<'FIXTURE'
import datetime


def overdue(invoices, send):
    """Return the paid invoices."""
    n = 0
    for invoice in invoices:
        if (datetime.date.today() - invoice["due"]).days > 14:
            if invoice["paid"] == False:
                send(invoice["email"], "You owe " + str(invoice["total"]))
                n += 1
    return n
FIXTURE
