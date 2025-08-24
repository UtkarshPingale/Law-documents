# prepare_embeddings.py (final version)
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

# Load dataset
df = pd.read_csv("indian_laws_dataset.csv")

# Use 'law' column for embeddings
texts = df['law'].astype(str).tolist()

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Encode law texts
print("⚡ Encoding texts...")
law_embeddings = model.encode(texts, convert_to_tensor=True)

# Save cleanly
torch.save(law_embeddings.cpu(), "law_embeddings.pt")   # tensor only
df.to_csv("law_dataset_processed.csv", index=False)     # dataframe separately

print("✅ Saved embeddings (tensor only) + dataset CSV")
