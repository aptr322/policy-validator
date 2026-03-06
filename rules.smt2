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
(assert (! (= is_for_profit true) :named s1a_for_profit))

; Section 1(b): Must be located in US
(assert (! (= located_in_us true) :named s1b_located_in_us))

; Section 1(c): At least 2 years in operation
(assert (! (>= years_in_operation 2) :named s1c_min_2_years_operation))

; Section 1(d): Fewer than 500 employees
(assert (! (< num_employees 500) :named s1d_max_employees))

; Section 2(a): Revenue <= $7,500,000
(assert (! (<= annual_revenue 7500000.0) :named s2a_revenue_cap))

; Section 2(b): No delinquent federal debt
(assert (! (= has_delinquent_federal_debt false) :named s2b_no_delinquent_debt))

; Section 2(c): Owner equity >= 10% of loan
(assert (! (>= owner_equity_pct 10.0) :named s2c_owner_equity_min))

; Section 3(a): Owner age >= 18
(assert (! (>= owner_age 18) :named s3a_owner_min_age))

; Section 3(b): Must be citizen or permanent resident
(assert (! (= is_us_citizen_or_resident true) :named s3b_citizen_or_resident))

; Section 3(c): No felony in past 5 years
(assert (! (= felony_in_past_5_years false) :named s3c_no_recent_felony))

; Section 4(a): Loan amount <= $5,000,000
(assert (! (<= loan_amount 5000000.0) :named s4a_loan_amount_cap))

; Section 4(b): Loan term <= 300 months
(assert (! (<= loan_term_months 300) :named s4b_loan_term_cap))
