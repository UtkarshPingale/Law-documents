import pandas as pd

# Load parquet file from Hugging Face dataset
df = pd.read_parquet("hf://datasets/mratanusarkar/Indian-Laws/data/indian_law_bare_acts_dataset.parquet")

# Save as CSV
df.to_csv("indian_laws_dataset.csv", index=False)
print("✅ Saved as indian_laws_dataset.csv")
