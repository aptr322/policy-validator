Here's where we are and where this could go:

## What We Built

**Concept:** Regulatory document → formal SMT formulas → automated compliance verification

**Working pieces:**

1. **SMT-LIB rule template** — regulation encoded as constraints with `declare-const` as schema and `:named` assertions as rules
2. **Compliance engine** (~40 lines Python) — reads template + JSON request, binds values, runs Z3 in-process, reports sat/unsat + violated rules
3. **SHACL encoding** of same regulation — validated with pySHACL
4. **SHACL → SMT-LIB converter** — automatic translation
5. **Conditional rules** — working via `=>` (implies)
6. **Free variables** — missing JSON params stay unbound, Z3 finds valid values

## Open Questions / Next Experiments

- **Type contract** — caller must know parameter types. Need a schema discovery mechanism or separate schema file
- **Unsat core vs all violations** — Z3's unsat core gives minimal conflict, not all violations. Per-rule testing gives all but is slower. Which matters more?
- **Complex rule patterns** — nested conditionals, quantifiers ("all owners must..."), temporal rules ("within 5 years")
- **NL → SMT generation** — can an LLM reliably convert regulation text to SMT-LIB?
- **Rule composition** — multiple regulation files applied to one request
- **SHACL as authoring layer** — author in SHACL (friendlier), auto-convert to SMT for execution
- **Production concerns** — error handling, validation of JSON against schema, logging, API wrapper

## What to experiment next?

What's most interesting to you — the NL→SMT pipeline, rule composition, or hardening what we have?
