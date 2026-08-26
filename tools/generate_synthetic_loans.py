"""
Synthetic Loan Data Generator for LPIE (Loan Performance Intelligence Engine)
Generates realistic LendingClub-style financial loan data with intentional real-world messiness:
- missing values (annual_inc, emp_length)
- currency/percentage formatted strings ("$65,000", "13.5%")
- duplicate loan IDs
- impossible outliers (DTI > 100%, negative balances)
- inconsistent categorical text ("10+ years", "10 years", "10yr", "Fully Paid", "FULLY PAID")
- anomalous observations (high salary + subprime rate, ultra-high loan + zero DTI)
"""

import argparse
import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_synthetic_loans(n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    
    # 1. Primary Identifiers
    base_ids = np.random.choice(np.arange(1000000, 9999999), size=n_rows, replace=False)
    loan_ids = [f"LN-{uid}" for uid in base_ids]
    
    # Inject 3% duplicate loan IDs to simulate upstream ingestion duplicates
    n_duplicates = int(n_rows * 0.03)
    if n_duplicates > 0:
        dup_indices = np.random.choice(n_rows, size=n_duplicates, replace=False)
        source_indices = np.random.choice(n_rows, size=n_duplicates, replace=False)
        for d_idx, s_idx in zip(dup_indices, source_indices):
            if d_idx != s_idx:
                loan_ids[d_idx] = loan_ids[s_idx]
                
    # 2. Loan Amounts & Terms
    loan_amnts = np.round(np.random.lognormal(mean=9.6, sigma=0.6, size=n_rows), -2)
    loan_amnts = np.clip(loan_amnts, 1000, 40000)
    
    # Funded amount (98% equal to loan_amnt, 2% partially funded)
    funded_amnts = loan_amnts.copy()
    partial_mask = np.random.rand(n_rows) < 0.02
    funded_amnts[partial_mask] = np.round(funded_amnts[partial_mask] * np.random.uniform(0.8, 0.99, size=np.sum(partial_mask)), -2)
    
    terms = np.random.choice(["36 months", "60 months"], size=n_rows, p=[0.72, 0.28])
    
    # 3. Credit Grades & Interest Rates
    grades = np.random.choice(
        ["A", "B", "C", "D", "E", "F", "G"],
        size=n_rows,
        p=[0.18, 0.29, 0.26, 0.15, 0.07, 0.03, 0.02]
    )
    
    grade_subgrades = {
        "A": ["A1", "A2", "A3", "A4", "A5"],
        "B": ["B1", "B2", "B3", "B4", "B5"],
        "C": ["C1", "C2", "C3", "C4", "C5"],
        "D": ["D1", "D2", "D3", "D4", "D5"],
        "E": ["E1", "E2", "E3", "E4", "E5"],
        "F": ["F1", "F2", "F3", "F4", "F5"],
        "G": ["G1", "G2", "G3", "G4", "G5"]
    }
    sub_grades = [np.random.choice(grade_subgrades[g]) for g in grades]
    
    grade_rate_means = {"A": 7.5, "B": 11.0, "C": 14.5, "D": 18.5, "E": 23.0, "F": 27.5, "G": 31.0}
    int_rates = np.array([np.random.normal(grade_rate_means[g], 1.2) for g in grades])
    int_rates = np.clip(int_rates, 5.0, 35.0)
    int_rates = np.round(int_rates, 2)
    
    # Calculate Installment = P * r * (1+r)^n / ((1+r)^n - 1)
    installments = []
    for p, r, t in zip(loan_amnts, int_rates, terms):
        n_months = 36 if "36" in t else 60
        r_month = (r / 100.0) / 12.0
        inst = p * (r_month * (1 + r_month)**n_months) / ((1 + r_month)**n_months - 1)
        installments.append(round(inst, 2))
    installments = np.array(installments)
    
    # 4. Borrower Financial Attributes
    annual_incs = np.round(np.random.lognormal(mean=11.1, sigma=0.55, size=n_rows), -2)
    annual_incs = np.clip(annual_incs, 15000, 1200000)
    
    emp_length_categories = [
        "< 1 year", "1 year", "2 years", "3 years", "4 years",
        "5 years", "6 years", "7 years", "8 years", "9 years", "10+ years"
    ]
    emp_lengths = np.random.choice(emp_length_categories, size=n_rows, p=[0.08, 0.07, 0.09, 0.08, 0.06, 0.07, 0.05, 0.04, 0.04, 0.03, 0.39])
    
    home_ownerships = np.random.choice(["MORTGAGE", "RENT", "OWN", "OTHER"], size=n_rows, p=[0.50, 0.39, 0.10, 0.01])
    verification_statuses = np.random.choice(["Source Verified", "Verified", "Not Verified"], size=n_rows, p=[0.38, 0.32, 0.30])
    
    purposes = np.random.choice(
        ["debt_consolidation", "credit_card", "home_improvement", "major_purchase", "small_business", "medical", "car", "other"],
        size=n_rows,
        p=[0.58, 0.22, 0.07, 0.04, 0.03, 0.02, 0.02, 0.02]
    )
    
    # DTI ratio (debt to income)
    dtis = np.round(np.random.normal(loc=18.5, scale=7.5, size=n_rows), 2)
    dtis = np.clip(dtis, 0.0, 48.0)
    
    # FICO Score
    grade_fico_means = {"A": 760, "B": 715, "C": 685, "D": 660, "E": 640, "F": 625, "G": 610}
    fico_lows = np.array([int(np.random.normal(grade_fico_means[g], 22)) for g in grades])
    fico_lows = np.clip(fico_lows, 580, 845)
    fico_highs = fico_lows + 4
    
    # Delinquencies & Inquiries
    delinq_2yrs = np.random.poisson(lam=0.25, size=n_rows)
    inq_last_6mths = np.random.poisson(lam=0.65, size=n_rows)
    open_accs = np.random.poisson(lam=11.5, size=n_rows)
    open_accs = np.clip(open_accs, 1, 60)
    total_accs = open_accs + np.random.poisson(lam=14.0, size=n_rows)
    pub_recs = np.random.poisson(lam=0.15, size=n_rows)
    
    revol_bals = np.round(np.random.lognormal(mean=9.3, sigma=0.9, size=n_rows), -1)
    revol_utils = np.round(np.random.normal(loc=52.0, scale=24.0, size=n_rows), 1)
    revol_utils = np.clip(revol_utils, 0.0, 105.0)
    
    # 5. Origination Dates (2018 to 2023)
    start_date = datetime(2018, 1, 1)
    date_offsets = np.random.randint(0, 365 * 6, size=n_rows)
    issue_dates = [(start_date + timedelta(days=int(offset))).strftime("%Y-%m-%d") for offset in date_offsets]
    
    # States
    us_states = ["CA", "TX", "NY", "FL", "IL", "PA", "OH", "GA", "NC", "MI", "NJ", "VA", "WA", "AZ", "MA", "CO", "TN", "MO", "MD", "WI"]
    state_probs = [0.14, 0.10, 0.09, 0.08, 0.05, 0.04, 0.04, 0.04, 0.04, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.02, 0.02, 0.10]
    addr_states = np.random.choice(us_states, size=n_rows, p=state_probs)
    
    # 6. Target Variable Calculation (Ground Truth Latent Default Risk)
    # Log-odds of default based on realistic credit risk determinants
    log_odds = (
        -4.2
        + (int_rates * 0.12)
        + (dtis * 0.045)
        - ((fico_lows - 600) * 0.012)
        + (delinq_2yrs * 0.45)
        + (inq_last_6mths * 0.22)
        + (pub_recs * 0.35)
        + (revol_utils * 0.015)
        + ((loan_amnts / annual_incs) * 2.5)
        + (np.array([1 if "60" in t else 0 for t in terms]) * 0.40)
    )
    true_pd = 1.0 / (1.0 + np.exp(-log_odds))
    default_flags = (np.random.rand(n_rows) < true_pd).astype(int)
    
    loan_statuses = []
    for d in default_flags:
        if d == 1:
            loan_statuses.append(np.random.choice(["Charged Off", "Default", "Late (31-120 days)"], p=[0.75, 0.15, 0.10]))
        else:
            loan_statuses.append(np.random.choice(["Fully Paid", "Current"], p=[0.82, 0.18]))
            
    # Post-origination fields (for leakage detection demo)
    total_pymnts = []
    recoveries = []
    for p, d in zip(loan_amnts, default_flags):
        if d == 1:
            pymnt = round(p * np.random.uniform(0.1, 0.6), 2)
            rec = round(p * np.random.uniform(0.0, 0.2), 2)
        else:
            pymnt = round(p * np.random.uniform(1.05, 1.35), 2)
            rec = 0.0
        total_pymnts.append(pymnt)
        recoveries.append(rec)
        
    df = pd.DataFrame({
        "loan_id": loan_ids,
        "loan_amnt": loan_amnts,
        "funded_amnt": funded_amnts,
        "term": terms,
        "int_rate": int_rates,
        "installment": installments,
        "grade": grades,
        "sub_grade": sub_grades,
        "emp_length": emp_lengths,
        "home_ownership": home_ownerships,
        "annual_inc": annual_incs,
        "verification_status": verification_statuses,
        "issue_date": issue_dates,
        "loan_status": loan_statuses,
        "purpose": purposes,
        "dti": dtis,
        "delinq_2yrs": delinq_2yrs,
        "fico_range_low": fico_lows,
        "fico_range_high": fico_highs,
        "inq_last_6mths": inq_last_6mths,
        "open_acc": open_accs,
        "pub_rec": pub_recs,
        "revol_bal": revol_bals,
        "revol_util": revol_utils,
        "total_acc": total_accs,
        "addr_state": addr_states,
        "total_pymnt": total_pymnts,
        "recoveries": recoveries,
        "loan_performance": default_flags
    })
    
    # 7. INJECT REALISTIC MESSINESS (Logged & Documented)
    # A. Missing values (8% in annual_inc, 5% in emp_length)
    inc_null_idx = np.random.choice(n_rows, size=int(n_rows * 0.08), replace=False)
    df.loc[inc_null_idx, "annual_inc"] = np.nan
    
    emp_null_idx = np.random.choice(n_rows, size=int(n_rows * 0.05), replace=False)
    df.loc[emp_null_idx, "emp_length"] = np.nan
    
    # B. Inconsistent string formats in 5% rows
    str_inc_idx = np.random.choice(n_rows, size=int(n_rows * 0.05), replace=False)
    for idx in str_inc_idx:
        val = df.loc[idx, "annual_inc"]
        if pd.notna(val):
            df.loc[idx, "annual_inc"] = f"${val:,.2f}"
            
    str_rate_idx = np.random.choice(n_rows, size=int(n_rows * 0.04), replace=False)
    for idx in str_rate_idx:
        df.loc[idx, "int_rate"] = f"{df.loc[idx, 'int_rate']}%"
        
    # C. Inconsistent categorical labels (emp_length & loan_status casing)
    emp_dirty_idx = np.random.choice(n_rows, size=int(n_rows * 0.06), replace=False)
    for idx in emp_dirty_idx:
        val = df.loc[idx, "emp_length"]
        if pd.notna(val):
            if "10" in str(val):
                df.loc[idx, "emp_length"] = "10yrs+"
            elif "1" in str(val):
                df.loc[idx, "emp_length"] = "1yr"
                
    status_dirty_idx = np.random.choice(n_rows, size=int(n_rows * 0.04), replace=False)
    for idx in status_dirty_idx:
        df.loc[idx, "loan_status"] = df.loc[idx, "loan_status"].upper()
        
    # D. Inconsistent date formats (5% MM/DD/YYYY instead of YYYY-MM-DD)
    date_dirty_idx = np.random.choice(n_rows, size=int(n_rows * 0.05), replace=False)
    for idx in date_dirty_idx:
        try:
            dt = datetime.strptime(df.loc[idx, "issue_date"], "%Y-%m-%d")
            df.loc[idx, "issue_date"] = dt.strftime("%m/%d/%Y")
        except:
            pass
            
    # E. Outliers & Impossible values (DTI > 100, negative revol_bal)
    dti_outlier_idx = np.random.choice(n_rows, size=max(1, int(n_rows * 0.02)), replace=False)
    df.loc[dti_outlier_idx, "dti"] = np.random.uniform(110.0, 240.0, size=len(dti_outlier_idx))
    
    neg_bal_idx = np.random.choice(n_rows, size=max(1, int(n_rows * 0.01)), replace=False)
    df.loc[neg_bal_idx, "revol_bal"] = -1 * np.random.uniform(100.0, 2500.0, size=len(neg_bal_idx))
    
    # F. Anomalous Loan Profiles (3% distinct statistical outliers)
    anomaly_idx = np.random.choice(n_rows, size=int(n_rows * 0.03), replace=False)
    for idx in anomaly_idx:
        coin = np.random.rand()
        if coin < 0.33:
            # Ultra high salary but Grade G subprime rate
            df.loc[idx, "annual_inc"] = 750000.0
            df.loc[idx, "grade"] = "G"
            df.loc[idx, "sub_grade"] = "G5"
            df.loc[idx, "int_rate"] = 32.5
        elif coin < 0.66:
            # Perfect credit score (840) but 12 delinquencies
            df.loc[idx, "fico_range_low"] = 840
            df.loc[idx, "fico_range_high"] = 844
            df.loc[idx, "delinq_2yrs"] = 10
        else:
            # $40k loan with stated income of $12k
            df.loc[idx, "loan_amnt"] = 40000.0
            df.loc[idx, "funded_amnt"] = 40000.0
            df.loc[idx, "annual_inc"] = 12000.0
            
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic loan dataset for LPIE")
    parser.add_argument("--rows", type=int, default=1000, help="Number of loan records to generate")
    parser.add_argument("--output", type=str, default="data/demo/demo_loans.csv", help="Output file path (.csv or .parquet)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    args = parser.parse_args()
    
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    print(f"Generating {args.rows} synthetic loan records with intentional messiness (Seed: {args.seed})...")
    
    df = generate_synthetic_loans(n_rows=args.rows, seed=args.seed)
    
    if args.output.endswith(".parquet"):
        # For parquet, ensure clean strings for storage
        df.to_parquet(args.output, index=False)
    else:
        df.to_csv(args.output, index=False)
        
    print(f"[OK] Generated {len(df)} rows saved to {args.output}")
    print(f"     Default Rate: {df['loan_performance'].mean():.2%}")
    print(f"     Null Annual Inc: {df['annual_inc'].isna().sum()} ({df['annual_inc'].isna().mean():.1%})")
    print(f"     Columns: {list(df.columns)}")
