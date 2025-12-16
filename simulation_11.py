import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def run_four_scenario_simulation():
    # --- 1. CONFIGURATION ---
    # Total submissions
    N_PAPERS_TOTAL = 1000
    
    # Protocol Constants
    PHASE1_ACCEPT_RATE = 0.60  # 60% pass Phase 1 (The Market)
    LAZY_SELECT_RATE   = 0.40  # CP randomly picks 40% of survivors
    TARGET_ACCEPT_RATE = 0.20  # CP final acceptance (20% of total)
    
    # Reviewer/Market Constants
    REVIEWS_PER_PAPER = 10
    PAPERS_PER_REVIEWER = 30
    MARKET_TOKEN_BUDGET = 500.0
    W_TOP, W_MID, W_BOT = 2.5, 1.5, 1.0

    # --- 2. DERIVED COUNTS ---
    # Phase 1 Survivors (The Market)
    n_market = int(N_PAPERS_TOTAL * PHASE1_ACCEPT_RATE) # 600
    n_rejects = N_PAPERS_TOTAL - n_market               # 400
    
    # Distribution within Market (600 papers)
    # Implied distribution: Top 20%, Mid 60%, Bot 20% of the Survivors
    n_top = int(n_market * 0.20) # 120 Gems
    n_mid = int(n_market * 0.60) # 360 Mid
    n_bot = int(n_market * 0.20) # 120 Bot
    
    # CP Kill Logic
    n_cp_init = int(n_market * LAZY_SELECT_RATE)    # 240 selected
    n_cp_final = int(N_PAPERS_TOTAL * TARGET_ACCEPT_RATE) # 200 target
    n_kill_total = n_cp_init - n_cp_final           # 40 to kill
    n_kill_per_class = int(n_kill_total / 3)        # ~13 per class
    
    # Reviewer Count for Fixed Graph
    n_reviewers = int((n_market * REVIEWS_PER_PAPER) / PAPERS_PER_REVIEWER)

    print(f"--- SIMULATION SETUP ---")
    print(f"Market Papers: {n_market} (Gems: {n_top})")
    print(f"Reviewers: {n_reviewers} (Fixed Graph)")
    print(f"CP Target Acceptance: {n_cp_final} papers")
    print("-" * 30)

    # --- 3. DATA GENERATION ---
    papers = []
    for _ in range(n_top): papers.append({"id": len(papers), "type": "Top20"})
    for _ in range(n_mid): papers.append({"id": len(papers), "type": "Mid60"})
    for _ in range(n_bot): papers.append({"id": len(papers), "type": "Bot20"})
    
    df_market = pd.DataFrame(papers)
    true_top_ids = set(df_market[df_market['type'] == 'Top20']['id'])

    # --- 4. CURRENT PROTOCOL (Hard Rejection) ---
    # A. Lazy Select
    cp_selected = df_market.sample(n=n_cp_init, random_state=42)
    
    # B. Turf War (Even distribution kill)
    final_cp_ids = []
    for p_type in ['Top20', 'Mid60', 'Bot20']:
        subset = cp_selected[cp_selected['type'] == p_type]
        if len(subset) > n_kill_per_class:
            survivors = subset.sample(n=len(subset) - n_kill_per_class, random_state=42)
            final_cp_ids.extend(survivors['id'].tolist())
            
    cp_found = len(set(final_cp_ids).intersection(true_top_ids))
    cp_lost  = n_top - cp_found
    
    print(f"[CP Baseline]")
    print(f"  Gems Found: {cp_found}/{n_top}")
    print(f"  Gems KILLED: {cp_lost} (Hard Rejection)")

    # --- 5. IMPACT MARKET (Soft Rejection / Ranking) ---
    
    # Build Fixed Assignment Graph
    paper_nodes = np.repeat(np.arange(n_market), REVIEWS_PER_PAPER)
    reviewer_nodes = np.repeat(np.arange(n_reviewers), PAPERS_PER_REVIEWER)
    np.random.shuffle(reviewer_nodes)
    
    rev_to_papers = {r: [] for r in range(n_reviewers)}
    for p, r in zip(paper_nodes, reviewer_nodes):
        rev_to_papers[r].append(p)

    def run_im(ir_values, label):
        df_market['im_tokens'] = 0.0
        
        for r in range(n_reviewers):
            ir = ir_values[r]
            assigned = rev_to_papers[r]
            
            bins = {'Top': [], 'Mid': [], 'Bot': []}
            
            for pid in assigned:
                ptype = df_market.iloc[pid]['type']
                
                # Classification
                if np.random.random() < ir:
                    # Correct
                    if ptype == 'Top20': bins['Top'].append(pid)
                    elif ptype == 'Mid60': bins['Mid'].append(pid)
                    else: bins['Bot'].append(pid)
                else:
                    # Error
                    opts = ['Top', 'Mid', 'Bot']
                    if ptype == 'Top20': opts.remove('Top')
                    elif ptype == 'Mid60': opts.remove('Mid')
                    else: opts.remove('Bot')
                    bins[np.random.choice(opts)].append(pid)
            
            # Token Spend
            denom = len(bins['Bot'])*W_BOT + len(bins['Mid'])*W_MID + len(bins['Top'])*W_TOP
            if denom > 0:
                z = MARKET_TOKEN_BUDGET / denom
                weighted_z = z * ir
                
                for pid in bins['Bot']: df_market.at[pid, 'im_tokens'] += weighted_z * W_BOT
                for pid in bins['Mid']: df_market.at[pid, 'im_tokens'] += weighted_z * W_MID
                for pid in bins['Top']: df_market.at[pid, 'im_tokens'] += weighted_z * W_TOP
        
        # RANKING
        ranked_ids = df_market.sort_values('im_tokens', ascending=False).head(n_top)['id']
        im_found = len(set(ranked_ids).intersection(true_top_ids))
        im_lost = n_top - im_found
        
        print(f"[{label}]")
        print(f"  Gems Ranked Top: {im_found}/{n_top}")
        print(f"  Gems Lost: {im_lost}")
        return im_found, im_lost

    # --- RUN 4 SCENARIOS ---
    # 1. IM-Crisis (Low Skill, Beta 1,3)
    im_crisis_found, im_crisis_lost = run_im(np.random.beta(1, 3, n_reviewers), "IM-Crisis")

    # 2. IM-Normal (Bell Curve, Beta 2,2)
    im_norm_found, im_norm_lost = run_im(np.random.beta(2, 2, n_reviewers), "IM-Normal")

    # 3. IM-Desired (High Skill, Beta 5,1)
    im_des_found, im_des_lost = run_im(np.random.beta(5, 1, n_reviewers), "IM-Desired")

    # 4. IM-Perfect (All 1.0)
    im_perf_found, im_perf_lost = run_im(np.ones(n_reviewers), "IM-Perfect")

    # --- PLOT ---
    labels = ['CP', 'IM-Crisis\n(Current)', 'IM-Normal', 'IM-Desired\n(1980s)', 'IM-Perfect']
    found = [cp_found, im_crisis_found, im_norm_found, im_des_found, im_perf_found]
    lost  = [cp_lost, im_crisis_lost, im_norm_lost, im_des_lost, im_perf_lost]
    
    # Colors: CP=Gray, Crisis=Red, Normal=Orange, Desired=Blue, Perfect=Gold
    bar_colors = ['gray', 'salmon', 'navajowhite', 'dodgerblue', 'gold']
    
    plt.figure(figsize=(11, 6))
    
    # Stacked Bar Chart
    plt.bar(labels, found, color=bar_colors, label='Gems Found')
#    plt.bar(labels, lost, bottom=found, color='black',  hatch='//', label='Gems Lost')
    plt.bar(labels, lost, bottom=found, color=['black', 'red', 'lightgray', 'green', 'silver'],  hatch='//', label='Gems Lost')

    
    plt.axhline(y=n_top, color='green', linestyle='--', label=f'Total Gems ({n_top})')
    plt.ylabel('Number of Gems')
    plt.title('Protocol Performance: Gems Found vs Lost')
    plt.legend(loc='lower right')
    
    # Text Labels
    for i, v in enumerate(found):
        plt.text(i, v/2, f"{v}", ha='center', color='black', fontweight='bold', fontsize=11)
    for i, v in enumerate(lost):
        if v > 0:
            plt.text(i, found[i] + v/2, f"-{v}", ha='center', color='black', fontweight='bold', fontsize=11)
            
    plt.tight_layout()
    plt.savefig("cp_vs_im_simple.pdf", format="pdf", bbox_inches="tight")

    plt.show()

if __name__ == "__main__":
    run_four_scenario_simulation()
