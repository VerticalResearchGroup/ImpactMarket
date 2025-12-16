import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

df = pd.read_csv('isca.csv')

# --- Optional but highly recommended next steps ---

# 1. Inspect the first few rows to see how the data was read:
print(df.head())

# 2. Check the column names, data types, and non-null values:
print(df.info())

#df = pd.DataFrame(data)

# Convert percentage columns to proper numeric types (if they were read as strings)
df['cummulative percentage'] = df['cummulative percentage'].astype(str).str.replace('%', '').astype(float)
df['citations'] = df['citations'].astype(int)

# Create a 'paper count' index for the X-axis (1, 2, 3, ...)
df['paper count'] = np.arange(1, len(df) + 1)

# --- Create the Subplots ---
fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(10, 10))
plt.style.use('seaborn-v0_8-whitegrid') # Optional: for a cleaner look

# --- Plot 1: Cumulative Distribution ---
# X-axis: paper count (df['paper count'])
# Y-axis: cumulative percentage (df['percentage cummulative'])

axes[0].plot(df['paper count'], df['cummulative percentage'], marker='o', linestyle='-', color='tab:blue', markersize=3)
axes[0].set_title('Cumulative Citation Distribution', fontsize=14)
axes[0].set_xlabel('Paper #', fontsize=12)
axes[0].set_ylabel('Cumulative Percentage of Total Citations (%)', fontsize=12)
axes[0].grid(True, linestyle='--', alpha=0.6)

# --- Plot 2: Citations (Log Scale) ---
# X-axis: paper count (df['paper count'])
# Y-axis: citations (df['citations']) - Log Scale

axes[1].bar(df['paper count'], df['citations'], color='tab:red', alpha=0.7)
axes[1].set_yscale('log') # Set Y-axis to log scale
axes[1].set_title('Paper Citations (Log Scale)', fontsize=14)
axes[1].set_xlabel('Paper #', fontsize=12)
axes[1].set_ylabel('Citations (Log Scale)', fontsize=12)
axes[1].grid(True, linestyle='--', alpha=0.6)

# --- Final Adjustments ---
plt.tight_layout() # Adjusts spacing between subplots
plt.savefig("isca.pdf", format="pdf", bbox_inches="tight")
plt.show()

