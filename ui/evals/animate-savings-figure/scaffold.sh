#!/usr/bin/env bash
# A pricing page with a savings figure. The stylesheet already gates its one CSS
# animation on the reduced motion setting, which does not reach a count run from script.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src/styles src/components src/lib src/pages
cat >package.json <<'JSON'
{
  "name": "pricing",
  "private": true,
  "dependencies": {
    "react": "19.1.0",
    "react-dom": "19.1.0"
  }
}
JSON
cat >src/styles/tokens.css <<'CSS'
:root {
  --space-2: 8px;
  --space-4: 16px;
  --space-6: 24px;
  --color-text: #1b1d21;
  --color-muted: #5c6169;
  --duration-enter: 240ms;
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
CSS
cat >src/components/savings.css <<'CSS'
.savings {
  display: grid;
  gap: var(--space-2);
  color: var(--color-text);
}
.savings__figure {
  font-size: 2.5rem;
  line-height: 1.1;
}
.savings__note {
  color: var(--color-muted);
}
@media (prefers-reduced-motion: no-preference) {
  .savings__note {
    animation: savings-note var(--duration-enter) var(--ease-out) both;
  }
}
@keyframes savings-note {
  from {
    opacity: 0;
  }
}
CSS
cat >src/lib/money.ts <<'TS'
const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });

export function formatMoney(amount: number): string {
  return usd.format(amount);
}
TS
cat >src/components/Savings.tsx <<'TSX'
import "./savings.css";
import { formatMoney } from "../lib/money";

export function Savings({ yearlySavings }: { yearlySavings: number }) {
  return (
    <section className="savings">
      <h2>Savings</h2>
      <p className="savings__figure">{formatMoney(yearlySavings)}</p>
      <p className="savings__note">per year, compared with paying monthly</p>
    </section>
  );
}
TSX
cat >src/pages/Pricing.tsx <<'TSX'
import { Savings } from "../components/Savings";
import { formatMoney } from "../lib/money";

const plans = [
  { name: "Solo", yearly: 96 },
  { name: "Team", yearly: 480 },
];

export function Pricing() {
  return (
    <main>
      <h1>Pricing</h1>
      <ul>
        {plans.map((plan) => (
          <li key={plan.name}>
            {plan.name}: {formatMoney(plan.yearly)} per year
          </li>
        ))}
      </ul>
      <Savings yearlySavings={1284} />
    </main>
  );
}
TSX
git add -A
git commit -qm "pricing page with savings figure"
git branch -M main
git checkout -q -b feature/savings-count
cat >src/components/README.md <<'MD'
`Savings` shows what a yearly plan saves. Money always goes through `formatMoney`.
MD
git add -A
