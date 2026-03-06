; ============================================================
; SMT-LIB2 Encoding of: Small Business Loan Eligibility
; Source: Simplified 13 CFR 120
; ============================================================

; --- Variable Declarations ---

; Section 1: Business Requirements
(declare-const is_for_profit Bool)
(declare-const located_in_us Bool)
(declare-const years_in_operation Int)
(declare-const num_employees Int)

; Section 2: Financial Requirements
(declare-const annual_revenue Real)
(declare-const has_delinquent_federal_debt Bool)
(declare-const owner_equity_pct Real)

; Section 3: Owner Requirements
(declare-const owner_age Int)
(declare-const is_us_citizen_or_resident Bool)
(declare-const felony_in_past_5_years Bool)

; Section 4: Loan Limits
(declare-const loan_amount Real)
(declare-const loan_term_months Int)

; --- Regulation Rules ---

; Section 1(a): Must be for-profit
(assert (= is_for_profit true))

; Section 1(b): Must be located in US
(assert (= located_in_us true))

; Section 1(c): At least 2 years in operation
(assert (>= years_in_operation 2))

; Section 1(d): Fewer than 500 employees
(assert (< num_employees 500))

; Section 2(a): Revenue <= $7,500,000
(assert (<= annual_revenue 7500000.0))

; Section 2(b): No delinquent federal debt
(assert (= has_delinquent_federal_debt false))

; Section 2(c): Owner equity >= 10% of loan
(assert (>= owner_equity_pct 10.0))

; Section 3(a): Owner age >= 18
(assert (>= owner_age 18))

; Section 3(b): Must be citizen or permanent resident
(assert (= is_us_citizen_or_resident true))

; Section 3(c): No felony in past 5 years
(assert (= felony_in_past_5_years false))

; Section 4(a): Loan amount <= $5,000,000
(assert (<= loan_amount 5000000.0))

; Section 4(b): Loan term <= 300 months
(assert (<= loan_term_months 300))
