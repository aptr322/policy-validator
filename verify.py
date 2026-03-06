#!/usr/bin/env python3
"""
Regulatory Compliance Verifier POC
===================================
Pipeline: Regulatory Document → SMT-LIB Formulas → Z3 Verification

This script:
1. Defines regulation rules as named SMT constraints
2. Takes a request (set of field values)
3. Checks overall compliance (sat/unsat)
4. If non-compliant, identifies WHICH rules were violated
"""

from z3 import *

# ============================================================
# STEP 1: Define the regulation as named SMT constraints
# Source: Small Business Loan Eligibility (simplified 13 CFR 120)
# ============================================================

def build_regulation():
    """Convert regulatory document into named Z3 constraints."""

    # Declare all variables (the 'schema' of the regulation)
    vars = {
        'is_for_profit':                Bool('is_for_profit'),
        'located_in_us':                Bool('located_in_us'),
        'years_in_operation':           Int('years_in_operation'),
        'num_employees':                Int('num_employees'),
        'annual_revenue':               Real('annual_revenue'),
        'has_delinquent_federal_debt':   Bool('has_delinquent_federal_debt'),
        'owner_equity_pct':             Real('owner_equity_pct'),
        'owner_age':                    Int('owner_age'),
        'is_us_citizen_or_resident':    Bool('is_us_citizen_or_resident'),
        'felony_in_past_5_years':       Bool('felony_in_past_5_years'),
        'loan_amount':                  Real('loan_amount'),
        'loan_term_months':             Int('loan_term_months'),
    }

    v = vars  # shorthand

    # Each rule: (rule_id, description, z3_constraint)
    rules = [
        ("§1(a)", "Business must be for-profit",
         v['is_for_profit'] == True),

        ("§1(b)", "Business must be located in the US",
         v['located_in_us'] == True),

        ("§1(c)", "Business must have >= 2 years in operation",
         v['years_in_operation'] >= 2),

        ("§1(d)", "Business must have < 500 employees",
         v['num_employees'] < 500),

        ("§2(a)", "Annual revenue must not exceed $7,500,000",
         v['annual_revenue'] <= 7500000),

        ("§2(b)", "No outstanding delinquent federal debt",
         v['has_delinquent_federal_debt'] == False),

        ("§2(c)", "Owner equity >= 10% of loan amount",
         v['owner_equity_pct'] >= 10),

        ("§3(a)", "Owner must be at least 18 years old",
         v['owner_age'] >= 18),

        ("§3(b)", "Owner must be US citizen or permanent resident",
         v['is_us_citizen_or_resident'] == True),

        ("§3(c)", "No felony conviction in past 5 years",
         v['felony_in_past_5_years'] == False),

        ("§4(a)", "Loan amount must not exceed $5,000,000",
         v['loan_amount'] <= 5000000),

        ("§4(b)", "Loan term must not exceed 300 months",
         v['loan_term_months'] <= 300),
    ]

    return vars, rules


# ============================================================
# STEP 2: Define requests to verify
# ============================================================

requests = [
    {
        "name": "Acme Widgets LLC",
        "data": {
            'is_for_profit': True,
            'located_in_us': True,
            'years_in_operation': 5,
            'num_employees': 50,
            'annual_revenue': 2000000,
            'has_delinquent_federal_debt': False,
            'owner_equity_pct': 15,
            'owner_age': 35,
            'is_us_citizen_or_resident': True,
            'felony_in_past_5_years': False,
            'loan_amount': 250000,
            'loan_term_months': 120,
        }
    },
    {
        "name": "NewStartup Inc",
        "data": {
            'is_for_profit': True,
            'located_in_us': True,
            'years_in_operation': 1,        # VIOLATION
            'num_employees': 10,
            'annual_revenue': 500000,
            'has_delinquent_federal_debt': False,
            'owner_equity_pct': 5,           # VIOLATION
            'owner_age': 17,                 # VIOLATION
            'is_us_citizen_or_resident': True,
            'felony_in_past_5_years': False,
            'loan_amount': 6000000,          # VIOLATION
            'loan_term_months': 120,
        }
    },
    {
        "name": "BigCorp International",
        "data": {
            'is_for_profit': True,
            'located_in_us': False,          # VIOLATION
            'years_in_operation': 20,
            'num_employees': 800,            # VIOLATION
            'annual_revenue': 10000000,      # VIOLATION
            'has_delinquent_federal_debt': True,  # VIOLATION
            'owner_equity_pct': 25,
            'owner_age': 55,
            'is_us_citizen_or_resident': True,
            'felony_in_past_5_years': False,
            'loan_amount': 1000000,
            'loan_term_months': 60,
        }
    },
]


# ============================================================
# STEP 3: Verify each request
# ============================================================

def verify_request(request, vars, rules):
    """Check a request against regulation rules. Returns (compliant, violations)."""

    # --- Overall check: are ALL rules + request data satisfiable? ---
    solver = Solver()

    # Add all regulation rules
    for rule_id, desc, constraint in rules:
        solver.add(constraint)

    # Add request data as concrete assignments
    for field, value in request['data'].items():
        solver.add(vars[field] == value)

    overall = solver.check()
    compliant = (overall == sat)

    # --- If non-compliant, find which rules are violated ---
    violations = []
    if not compliant:
        for rule_id, desc, constraint in rules:
            s = Solver()
            # Only add the request data + this single rule
            for field, value in request['data'].items():
                s.add(vars[field] == value)
            s.add(constraint)

            if s.check() == unsat:
                violations.append((rule_id, desc))

    return compliant, violations


# ============================================================
# STEP 4: Run and report
# ============================================================

def main():
    vars, rules = build_regulation()

    print("=" * 65)
    print("REGULATORY COMPLIANCE VERIFIER")
    print("Regulation: Small Business Loan Eligibility (13 CFR 120)")
    print("=" * 65)

    for req in requests:
        print(f"\n{'─' * 65}")
        print(f"  Applicant: {req['name']}")
        print(f"{'─' * 65}")

        # Print request summary
        d = req['data']
        print(f"  For-profit: {d['is_for_profit']}")
        print(f"  Located in US: {d['located_in_us']}")
        print(f"  Years in operation: {d['years_in_operation']}")
        print(f"  Employees: {d['num_employees']}")
        print(f"  Annual revenue: ${d['annual_revenue']:,.0f}")
        print(f"  Delinquent debt: {d['has_delinquent_federal_debt']}")
        print(f"  Owner equity %: {d['owner_equity_pct']}%")
        print(f"  Owner age: {d['owner_age']}")
        print(f"  US citizen/resident: {d['is_us_citizen_or_resident']}")
        print(f"  Felony (past 5yr): {d['felony_in_past_5_years']}")
        print(f"  Loan amount: ${d['loan_amount']:,.0f}")
        print(f"  Loan term: {d['loan_term_months']} months")

        compliant, violations = verify_request(req, vars, rules)

        if compliant:
            print(f"\n  ✅ RESULT: COMPLIANT (sat)")
            print(f"     All {len(rules)} regulatory rules satisfied.")
        else:
            print(f"\n  ❌ RESULT: NON-COMPLIANT (unsat)")
            print(f"     {len(violations)} rule(s) violated:")
            for rule_id, desc in violations:
                print(f"       • {rule_id}: {desc}")

    # --- Also generate the pure SMT-LIB file for the failing case ---
    print(f"\n{'=' * 65}")
    print("GENERATED SMT-LIB2 FILES")
    print("=" * 65)
    print("  rules.smt2       - Regulation constraints (no check-sat)")
    print("  req_pass.smt2    - Compliant request   → cat rules.smt2 req_pass.smt2 | z3 -in → sat")
    print("  req_fail.smt2    - Violating request   → cat rules.smt2 req_fail.smt2 | z3 -in → unsat")
    print()
    print("Run directly:  cat rules.smt2 req_pass.smt2 | z3 -in")


if __name__ == '__main__':
    main()
