#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'package.json' <<'FIXTURE'
{
  "name": "shopfront",
  "version": "0.4.0",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "test": "vitest run"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "typescript": "^5.6.0",
    "vite": "^5.4.0",
    "vitest": "^2.1.0"
  }
}
FIXTURE

mkdir -p 'src/ui/checkout'
cat > 'src/ui/checkout/Checkout.tsx' <<'FIXTURE'
import { useState } from "react";
import { PaymentForm } from "./PaymentForm";
import { OrderSummary } from "./OrderSummary";
import { messageFor } from "./errors";
import "./checkout.css";

export function Checkout() {
  const [status, setStatus] = useState<"idle" | "busy" | "done">("idle");
  const [errorCode, setErrorCode] = useState<string | null>(null);

  async function submit(form: FormData) {
    setStatus("busy");
    const res = await fetch("/api/orders", { method: "POST", body: form });
    if (!res.ok) {
      setErrorCode(String(res.status));
      setStatus("idle");
      return;
    }
    setStatus("done");
  }

  // No spinner or disabled state while busy; the page just sits there.
  if (status === "done") return <p className="muted">OK</p>;

  return (
    <div className="checkout">
      <OrderSummary />
      {errorCode && <div className="error">{messageFor(errorCode)}</div>}
      <PaymentForm onSubmit={submit} />
      <div className="actions">
        <a className="icon-btn" href="/cart">x</a>
        <button className="icon-btn" form="payment">&gt;</button>
      </div>
    </div>
  );
}
FIXTURE

cat > 'src/ui/checkout/PaymentForm.tsx' <<'FIXTURE'
type Props = { onSubmit: (form: FormData) => void };

export function PaymentForm({ onSubmit }: Props) {
  return (
    <form
      id="payment"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(new FormData(e.currentTarget));
      }}
    >
      {/* Placeholders stand in for labels. */}
      <input name="name" placeholder="Name" />
      <input name="card" placeholder="Card" />
      <div className="row">
        <input name="exp" placeholder="MM/YY" />
        <input name="cvc" placeholder="CVC" />
      </div>
      <input name="zip" placeholder="Zip" />
      <label className="fine-print">
        <input type="checkbox" name="terms" defaultChecked /> I agree to the terms
        and to recurring charges for Shopfront Plus
      </label>
    </form>
  );
}
FIXTURE

cat > 'src/ui/checkout/OrderSummary.tsx' <<'FIXTURE'
const items = [
  { sku: "TEE-BLK-M", qty: 2, price: 19.0 },
  { sku: "CAP-GRY", qty: 1, price: 14.5 },
];

export function OrderSummary() {
  const total = items.reduce((sum, i) => sum + i.qty * i.price, 0);
  return (
    <section className="summary">
      {items.map((i) => (
        <div key={i.sku} className="line muted">
          {i.sku} x{i.qty} {i.price}
        </div>
      ))}
      <div className="line total">{total}</div>
    </section>
  );
}
FIXTURE

cat > 'src/ui/checkout/errors.ts' <<'FIXTURE'
const MESSAGES: Record<string, string> = {
  "400": "Validation failed (E_FORM_400).",
  "402": "Error 402.",
  "409": "Conflict.",
  "500": "Something went wrong.",
};

export function messageFor(code: string): string {
  return MESSAGES[code] ?? `Unknown error ${code}`;
}
FIXTURE

cat > 'src/ui/checkout/checkout.css' <<'FIXTURE'
.checkout {
  max-width: 420px;
  margin: 0 auto;
  font-size: 13px;
  color: #444;
  background: #fff;
}

.muted {
  color: #bbb;
}

.fine-print {
  font-size: 10px;
  color: #c8c8c8;
}

.error {
  color: #f08080;
  font-size: 11px;
}

.summary .total {
  font-weight: 400;
}

input {
  border: 1px solid #eee;
  padding: 2px 4px;
}

input:focus {
  outline: none;
}

.icon-btn {
  width: 20px;
  height: 20px;
  font-size: 10px;
  padding: 0;
  background: #e6e6e6;
  color: #9a9a9a;
}

.actions {
  display: flex;
  gap: 2px;
}
FIXTURE

mkdir -p 'tests'
cat > 'tests/errors.test.ts' <<'FIXTURE'
import { describe, expect, it } from "vitest";
import { messageFor } from "../src/ui/checkout/errors";

describe("messageFor", () => {
  it("maps known codes", () => {
    expect(messageFor("402")).toBe("Error 402.");
  });
});
FIXTURE
