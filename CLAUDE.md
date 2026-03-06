# CLAUDE.md — Regulatory Compliance Engine

## Project Summary

POC for formal verification of regulatory compliance using SMT solving.
Regulatory documents are encoded as SMT-LIB formulas, requests are JSON,
Z3 checks compliance in-process via Python.

## Architecture

```
Regulatory Document (natural language)
        │
        ├──→ SHACL/Turtle (optional authoring layer)
        │         │
        │         └──→ shacl_to_smt.py (auto-converter)
        │                    │
        ▼                    ▼
   SMT-LIB template (declare-const = schema, assert = rules)
        │
        + JSON request (parameter values)
        │
        ▼
   engine.py → Z3 in-process → sat/unsat + violated rules
```

## Key Decisions Made

1. **SMT-LIB over SHACL for execution** — SMT-LIB is more compact, directly executable,
   supports arithmetic, conditionals, quantifiers. SHACL is ~1.7x more verbose and limited
   to shape validation. See COMPARISON.md for full analysis.

2. **Template approach** — rule file has `declare-const` (schema) and `assert` (rules).
   Engine appends `(assert (= param value))` from JSON. No text substitution.

3. **Free variables** — parameters missing from JSON stay unbound. Z3 finds any valid value.

4. **Conditional rules** — use SMT-LIB `=>` (implies):
   `(assert (=> (> loan_amount 1000000) (= has_collateral true)))`

5. **Violation reporting** — `:named` assertions enable identification of violated rules.
   Per-rule testing (not unsat core) to get ALL violations, not just minimal conflict.

6. **In-process Z3** — `s.from_string(smt)` via z3-solver Python package.
   No subprocess, no temp files, no z3 binary needed.

## Type Contract (Open Issue)

Caller must provide correct JSON types matching template's `declare-const` types.
No schema discovery mechanism yet. Noted as accepted limitation for POC.
JSON type mapping: bool→Bool, int→Int, float→Real, string→String.

## Files

```
engine.py              — compliance engine (~40 lines), reads template + JSON, runs Z3
template.smt2          — sample rule template (loan eligibility with conditionals)
regulation.txt         — source regulatory document (simplified 13 CFR 120)
regulation.shacl.ttl   — same regulation in SHACL
requests.data.ttl      — sample RDF data for SHACL validation
shacl_to_smt.py        — SHACL → SMT-LIB converter
verify.py              — earlier version with Z3 Python API (per-rule diagnostics)
verify_shacl.py        — pySHACL validation script
comply.py              — earlier engine using subprocess (replaced by engine.py)
demo_unknown.py        — demos: free variables, multiple solutions, unsat cores
README.md              — project overview
COMPARISON.md          — SMT-LIB vs SHACL side-by-side
```

## Dependencies

```
pip install z3-solver
pip install pyshacl rdflib   # only for SHACL path
```

## Usage

```bash
python3 engine.py template.smt2 request.json
```

## Experiment Backlog

- [ ] Schema discovery — engine emits parameter schema from template
- [ ] NL → SMT generation — LLM converts regulation text to SMT-LIB
- [ ] Rule composition — multiple regulation files applied to one request
- [ ] Quantified rules — "all owners must be over 18"
- [ ] Temporal rules — "within 5 years", "before expiry date"
- [ ] Unsat core vs per-rule tradeoff — performance at scale
- [ ] SHACL as authoring layer with auto-conversion to SMT
- [ ] API wrapper — REST endpoint for compliance checking
- [ ] Real regulation test — run against actual CFR text

## User Preferences

- Concise discussion, no unnecessary code
- Prefers clean separation: rule file external, request external
- Thinks in terms of architecture first, code second
- Uses Emacs (for future Claude Code integration)
