import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def run_rebel_simulation():
    # --- 1. SETUP ---
    N_PAPERS_TOTAL = 1000
    PHASE1_ACCEPT_RATE = 0.60
    
    # Market Size
    n_market = int(N_PAPERS_TOTAL * PHASE1_ACCEPT_RATE) # 600
    n_top = int(n_market * 0.20) # 120
    n_mid = int(n_market * 0.60) # 360
    n_bot = int(n_market * 0.20) # 120

    # Reviewer Config
    # Scale reviewers to ensure decent coverage
    N_REVIEWERS = 400
    
    # Rebel Config
    SCAN_CAPACITY = 25      # Reviewer scans 50 abstracts
    PORTFOLIO_SIZE = 10     # Reviewer picks 10 to read/bet on
    BUDGET = 100.0          # Total tokens to spend
    
    print(f"--- IM-REBEL SIMULATION ---")
    print(f"Market: {n_market} Papers. Reviewers: {N_REVIEWERS}")
    print(f"Strategy: Scan {SCAN_CAPACITY}, Pick {PORTFOLIO_SIZE}, Bet {BUDGET} Tokens")
    print("-" * 30)

    # --- 2. GENERATE PAPERS (Truth vs Hype) ---
    papers = []
    
    # Top20: High Truth (10). Hype is mixed (some are sleepers!).
    for _ in range(n_top): 
        hype = np.random.uniform(4, 10) # Some low hype (4), some high (10)
        papers.append({"id": len(papers), "type": "Top20", "true_val": 10.0, "hype": hype})
        
    # Mid60: Mid Truth (6). Hype is HIGH (Shiny increments).
    for _ in range(n_mid): 
        hype = np.random.uniform(7, 10) # All look pretty good
        papers.append({"id": len(papers), "type": "Mid60", "true_val": 6.0, "hype": hype})
        
    # Bot20: Low Truth (4). Hype is Mid.
    for _ in range(n_bot): 
        hype = np.random.uniform(3, 8)
        papers.append({"id": len(papers), "type": "Bot20", "true_val": 4.0, "hype": hype})
        
    df_market = pd.DataFrame(papers)
    true_top_ids = set(df_market[df_market['type'] == 'Top20']['id'])

    # --- 3. THE REBEL LOGIC ---
    
    def run_scenario(ir_dist, label):
        # Reset Scores
        df_market['rebel_score'] = 0.0
        
        # Generate Reviewers
        reviewer_irs = ir_dist(N_REVIEWERS)
        
        for r in range(N_REVIEWERS):
            ir = reviewer_irs[r]
            
            # A. DISCOVERY PHASE (Selection Bias)
            # Reviewer sees a random subset of abstracts
            scan_pool = df_market.sample(n=SCAN_CAPACITY)
            
            # Calculate "Attractiveness"
            # High IR sees Truth. Low IR sees Hype.
            # Attractiveness = (IR * Truth) + ((1-IR) * Hype)
            
            # We use vectorized operations for speed
            attractiveness = (ir * scan_pool['true_val']) + ((1 - ir) * scan_pool['hype'])
            
            # Pick Top K for Portfolio
            # We take the indices of the top papers in this scanned pool
            portfolio_indices = attractiveness.sort_values(ascending=False).head(PORTFOLIO_SIZE).index
            portfolio = df_market.loc[portfolio_indices].copy()
            
            # B. EVALUATION PHASE (Signal Distortion)
            # Now they read the paper.
            # Observation = Truth + Noise
            # Noise is higher for Low IR
            noise_mag = (1.0 - ir) * 4.0 
            portfolio['obs_val'] = portfolio['true_val'] + np.random.normal(0, noise_mag, size=len(portfolio))
            
            # C. BETTING PHASE (Softmax Conviction)
            # They allocate 100 tokens based on observed value.
            # We use Softmax to simulate "Betting Big on Favorites"
            # Formula: exp(score) / sum(exp(scores))
            
            # Scale scores to avoid overflow and control "Temperature"
            # Higher scores = Exponentially more tokens
            # We assume they bet proportional to exp(Value)
            
            # Safety clip
            vals = np.clip(portfolio['obs_val'], 0, 20)
            exp_vals = np.exp(vals / 2.0) # Temperature constant 2.0
            sum_exp = exp_vals.sum()
            
            if sum_exp > 0:
                tokens = (exp_vals / sum_exp) * BUDGET
            else:
                tokens = pd.Series([BUDGET/PORTFOLIO_SIZE]*len(portfolio), index=portfolio.index)

            # D. AGGREGATION
            # Score += Tokens * IR
            # We map the calculated tokens back to the main dataframe
            weighted_tokens = tokens * ir
            df_market.loc[weighted_tokens.index, 'rebel_score'] += weighted_tokens

        # RANKING
        ranked = df_market.sort_values('rebel_score', ascending=False).head(n_top)
        gems_found = len(set(ranked['id']).intersection(true_top_ids))
        return gems_found

    # --- 4. RUN SCENARIOS ---
    
    # Scenario 1: Crisis (Beta 1,3)
    found_crisis = run_scenario(lambda n: np.random.beta(1, 3, n), "IM-Crisis")
    
    # Scenario 2: Normal (Beta 2,2)
    found_normal = run_scenario(lambda n: np.random.beta(2, 2, n), "IM-Normal")
    
    # Scenario 3: Desired (Beta 5,1)
    found_desired = run_scenario(lambda n: np.random.beta(5, 1, n), "IM-Desired")
    
    # Scenario 4: Perfect (All 1.0)
    found_perfect = run_scenario(lambda n: np.ones(n), "IM-Perfect")

    # --- 5. RESULTS ---
    print(f"Top Gems Target: {n_top}")
    print(f"IM-Crisis Found:  {found_crisis}")
    print(f"IM-Normal Found:  {found_normal}")
    print(f"IM-Desired Found: {found_desired}")
    print(f"IM-Perfect Found: {found_perfect}")
    
    # --- PLOT ---
    labels = ['IM-Crisis\n(Current)', 'IM-Normal', 'IM-Desired', 'IM-Perfect']
    vals = [found_crisis, found_normal, found_desired, found_perfect]
    colors = ['salmon', 'navajowhite', 'dodgerblue', 'gold']
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, vals, color=colors)
    plt.axhline(y=n_top, color='green', linestyle='--', label=f'Total Gems ({n_top})')
    plt.ylabel('Gems Found (Recall)')
    plt.title('IM-Rebel: Performance with Reviewer Agency & Hype')
    plt.legend()
    
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 2, f"{yval/n_top:.1%}", ha='center', fontweight='bold')
    plt.savefig("rebel.pdf", format="pdf", bbox_inches="tight")
    
    plt.show()

run_rebel_simulation()
