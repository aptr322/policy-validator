# Regulatory Compliance Verification via SMT Solving

A proof-of-concept that encodes regulatory documents as **SMT-LIB formulas** and uses the **Z3 theorem prover** to formally verify whether a request (e.g., a loan application) complies with all applicable rules.

## Motivation

Regulatory documents are written in natural language, which makes automated compliance checking difficult. By translating regulations into formal logic (SMT formulas), we can:

- **Automatically verify** whether a request satisfies all rules
- **Identify exactly which rules** are violated when it doesn't
- **Guarantee correctness** — unlike heuristic or ML-based approaches, SMT solving is mathematically sound
- **Compose rules** — combine multiple regulations and check them together

## How It Works

```
┌─────────────────────┐
│  Regulatory Document │   (natural language)
│  regulation.txt      │
└─────────┬───────────┘
          │  encode
          ▼
┌─────────────────────┐
│  SMT-LIB Formulas   │   (formal logic)
│  rules.smt2         │
└─────────┬───────────┘
          │  combine
          ▼
┌─────────────────────┐
│  Request + Rules     │   (assertions)
│  rules.smt2 +       │
│  req_pass.smt2       │
└─────────┬───────────┘
          │  solve
          ▼
┌─────────────────────┐
│  Z3 Solver           │
│  sat   → compliant   │
│  unsat → violation   │
└─────────────────────┘
```

**Key insight:** a request is compliant if and only if the conjunction of all regulation rules and the request's concrete values is *satisfiable*. If Z3 returns `unsat`, the request violates at least one rule.

## Files

| File | Description |
|---|---|
| `regulation.txt` | Source regulatory document (simplified 13 CFR 120 — Small Business Loan Eligibility) |
| `rules.smt2` | Regulation encoded as SMT-LIB2 constraints — executable directly by Z3 |
| `req_pass.smt2` | Sample compliant request (Acme Widgets LLC) |
| `req_fail.smt2` | Sample non-compliant request with 4 violations (NewStartup Inc) |
| `verify.py` | Python pipeline: loads rules, verifies requests, reports per-rule violations |

## Quick Start

### Prerequisites

```bash
pip install z3-solver
```

### Option 1: Run SMT-LIB files directly with Z3

No Python needed — just concatenate rules + request and pipe to the solver:

```bash
# Compliant request → sat
cat rules.smt2 req_pass.smt2 | z3 -in

# Non-compliant request → unsat
cat rules.smt2 req_fail.smt2 | z3 -in
```

### Option 2: Run the Python verification pipeline

```bash
python verify.py
```

This checks three sample applicants and produces a detailed compliance report with per-rule violation diagnostics.

## Example Output

```
─────────────────────────────────────────────────────────────────
  Applicant: Acme Widgets LLC
─────────────────────────────────────────────────────────────────
  Years in operation: 5    Employees: 50
  Annual revenue: $2,000,000   Loan amount: $250,000

  ✅ RESULT: COMPLIANT (sat)
     All 12 regulatory rules satisfied.

─────────────────────────────────────────────────────────────────
  Applicant: NewStartup Inc
─────────────────────────────────────────────────────────────────
  Years in operation: 1    Employees: 10
  Annual revenue: $500,000   Loan amount: $6,000,000

  ❌ RESULT: NON-COMPLIANT (unsat)
     4 rule(s) violated:
       • §1(c): Business must have >= 2 years in operation
       • §2(c): Owner equity >= 10% of loan amount
       • §3(a): Owner must be at least 18 years old
       • §4(a): Loan amount must not exceed $5,000,000
```

## How the SMT Encoding Works

A regulation like:

> *§1(c): The business must have been in operation for at least 2 years.*

becomes the SMT-LIB assertion:

```smt2
(declare-const years_in_operation Int)
(assert (>= years_in_operation 2))
```

A request that sets `years_in_operation = 1` creates a contradiction with this rule, making the system `unsat`.

The violation diagnostic works by testing each rule individually against the request data. If a single rule + the request data is `unsat`, that specific rule is violated.

## Regulation Covered

The sample regulation is a simplified version of **13 CFR Part 120** (SBA Business Loan Program), covering:

- **§1 Business Requirements** — for-profit, US-located, 2+ years operating, < 500 employees
- **§2 Financial Requirements** — revenue cap, no delinquent federal debt, minimum owner equity
- **§3 Owner Requirements** — age, citizenship/residency, no recent felony
- **§4 Loan Limits** — maximum loan amount and term

## Possible Next Steps

- **Ontology layer** — represent regulations in RDF/Turtle, then translate to SMT-LIB
- **Conditional rules** — handle "if X then Y" patterns (e.g., "if loan > $1M, collateral required")
- **Unsat cores** — use Z3's built-in unsat core extraction instead of per-rule checking
- **Natural language → SMT** — use LLMs to auto-generate SMT formulas from regulatory text
- **Multi-regulation composition** — verify against multiple overlapping regulations simultaneously

## Technology

- **Z3** (v4.16) — Microsoft Research's SMT solver
- **SMT-LIB2** — standard input language for SMT solvers (portable across Z3, CVC5, Yices, etc.)
- **Python 3** with `z3-solver` bindings
