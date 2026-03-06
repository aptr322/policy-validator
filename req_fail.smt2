; REQUEST 2: "NewStartup Inc" - multiple violations
(assert (= is_for_profit true))
(assert (= located_in_us true))
(assert (= years_in_operation 1))       ; VIOLATION: < 2 years
(assert (= num_employees 10))
(assert (= annual_revenue 500000.0))
(assert (= has_delinquent_federal_debt false))
(assert (= owner_equity_pct 5.0))       ; VIOLATION: < 10%
(assert (= owner_age 17))               ; VIOLATION: < 18
(assert (= is_us_citizen_or_resident true))
(assert (= felony_in_past_5_years false))
(assert (= loan_amount 6000000.0))      ; VIOLATION: > $5M
(assert (= loan_term_months 120))
(check-sat)
