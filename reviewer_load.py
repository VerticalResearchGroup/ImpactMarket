import math

def model_conference_scenarios(N=1000, X=0.25, IM_accept_ratio=0.5,  l=0.33, target_pc_load=6):
    """
    N: Total Papers
    X: Acceptance Rate (Fraction of papers surviving to phase 2 / accepted)
    IM_accept_rate: Acceptance Rate for IM
    l: Load Ratio (ERC Load / PC Load). 0.33 means ERC does 1/3rd work of PC.
    target_pc_load: Desired papers per PC member in Standard Model
    """
    
    print(f"===========================================================")
    print(f"INPUTS: N={N}, X={X}, Ratio(l)={l}, Target PC Load={target_pc_load}")
    print(f"===========================================================\n")

    # ---------------------------------------------------------
    # PART 1: SOLVE FOR COMMITTEE SIZE (Standard Model - Late ERC)
    # ---------------------------------------------------------
    # Logic:
    # Phase 1: N papers get 3 PC reviews
    # Phase 2: (X*N) papers get +1 PC and +1 ERC review
    
    # 1. Calculate Demand (Volume of reviews needed)
    vol_pc_standard = (3 * N) + (1 * X * N)
    vol_erc_standard = (1 * X * N)
    
    # 2. Solve for PC Size (P)
    P = vol_pc_standard / target_pc_load
    
    # 3. Solve for ERC Size (E)
    # Target ERC Load is defined by the ratio l
    target_erc_load = l * target_pc_load
    E = vol_erc_standard / target_erc_load
    
    print(f"--- [PHASE 1] STANDARD MODEL RESULTS ---")
    print(f"Required PC Size  (P): {int(P)}")
    print(f"Required ERC Size (E): {int(E)}")
    print(f" > PC Load:  {target_pc_load:.2f} papers")
    print(f" > ERC Load: {vol_erc_standard/E:.2f} papers (Target was {target_erc_load:.2f})")
    print(f"Ratio Check (P/E): {P/E:.2f} (Approx {int(P/E)} PCs per ERC)")
    print(f"\n")

    # ---------------------------------------------------------
    # PART 2: IMPACT MARKET PROTOCOL
    # ---------------------------------------------------------
    # Logic:
    # Uses P and E from above.
    # Rule A: Accept/Reject needs 2 PC + 1 ERC (for ALL N papers)
    # Rule B: Token Phase needs PC to read 10 papers each.
    
    # 1. Accept/Reject (AR) Phase Loads
    ar_reviews_pc_total = 2 * N
    ar_reviews_erc_total = 1 * N  # ERC reads ALL papers now!
    
    # 2. Token Phase Loads
    # Constraint: Every PC member reads exactly 10 papers
    token_reviews_pc_total = 10 * P
    
    # 3. Total PC Stats
    total_pc_demand = ar_reviews_pc_total + token_reviews_pc_total
    new_pc_load = total_pc_demand / P
    
    # 4. ERC Stats (The Bottleneck Check)
    new_erc_load = ar_reviews_erc_total / E
    load_increase_factor = new_erc_load / target_erc_load
    
    # 5. Unique Eyes Calculation
    # Base Eyes: 2 (PC) + 1 (ERC) = 3
    # Additional Eyes: The token reviews distributed among ACCEPTED papers.
    # We assume token reviews are only meaningful for accepted papers (X * N).
    n_accepted = IM_accept_ratio * N
    avg_token_reviews_per_paper = token_reviews_pc_total / n_accepted
    total_eyes = 3 + avg_token_reviews_per_paper
    
    print(f"--- [PHASE 2] IMPACT MARKET MODEL RESULTS ---")
    print(f"(Using P={int(P)} and E={int(E)})")
    
    print(f"\n1. PC Workload Breakdown")
    print(f"   Accept/Reject Reviews: {int(ar_reviews_pc_total)}")
    print(f"   Token Assign Reviews:  {int(token_reviews_pc_total)}")
    print(f"   ---------------------------")
    print(f"   Total PC Reviews:      {int(total_pc_demand)}")
    print(f"   New PC Load per user:  {new_pc_load:.2f} papers (increased from {target_pc_load})")

    print(f"\n2. ERC Workload Analysis (CRITICAL)")
    print(f"   Total ERC Reviews:     {int(ar_reviews_erc_total)}")
    print(f"   New ERC Load per user: {new_erc_load:.2f} papers")
    print(f"   WARNING: ERC Load increased {load_increase_factor:.1f}x compared to Std Model.")
    print(f"   (Reason: In Std model, ERC only read top {int(X*100)}%. Here they read 100%.)")

    print(f"\n3. Unique Eyes on Accepted Papers")
    print(f"   Base Reviews (A/R):    3.0 (2 PC, 1 ERC)")
    print(f"   Token Reviews (Avg):   {avg_token_reviews_per_paper:.1f}")
    print(f"   ---------------------------")
    print(f"   TOTAL UNIQUE EYES:     {total_eyes:.1f}")

# Run the model
model_conference_scenarios(N=850, X=0.6, IM_accept_ratio=0.5, l=0.33, target_pc_load=23)
