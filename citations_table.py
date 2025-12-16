import pandas as pd

# 1. Read the CSV file into a pandas DataFrame
# Replace 'your_file.csv' with the actual path to your file
df = pd.read_csv('citations_modified.csv')

# 2. Split the main DataFrame into a list of DataFrames, one for each conference
# We group by 'conf' and create a list of the resulting group DataFrames
conference_dfs = [group for _, group in df.groupby('conf')]

# 3. Process each conference DataFrame
for conf_df in conference_dfs:
    # Get the conference name (all rows in this df share the same conf name)
    conf_name = conf_df['conf'].iloc[0]
    
    # Filter for entries at month 42
    df_42 = conf_df[conf_df['months'] == 42].copy()
    
    # Sort the papers by citations (descending order)
    df_42 = df_42.sort_values(by='citations', ascending=False)
    
    # Compute totals for this conference
    total_citations = df_42['citations'].sum()
    total_papers = len(df_42)
    
    # Calculate Percentage for Top 10 Papers
    # We use .iloc[:10] to get the first 10 rows. If there are fewer than 10, it gets all of them.
    top_10_citations = df_42.iloc[:10]['citations'].sum()
    pct_10 = (top_10_citations / total_citations * 100) if total_citations > 0 else 0
    ten_papers_as_pct = 10/total_papers
    twenty_papers_as_pct = 20/total_papers
    
    # Calculate Percentage for Top 20 Papers
    top_20_citations = df_42.iloc[:20]['citations'].sum()
    pct_20 = (top_20_citations / total_citations * 100) if total_citations > 0 else 0
    
    # Print the results
    print(f"Conference: {conf_name}")
    print(f"  Total Papers: {total_papers}")
    print(f"  Top 10 papers {ten_papers_as_pct:.2f}% account for: {pct_10:.2f}% of total citations")
    print(f"  Top 20 papers {twenty_papers_as_pct:.2f}% account for: {pct_20:.2f}% of total citations")
    print("-" * 40)
