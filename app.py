# app.py
import streamlit as st
import torch
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import easyocr
from PIL import Image
import numpy as np

# Title
st.title("📸 Legal Document Assistant (Image Upload)")

# Load model
@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

@st.cache_resource
def load_embeddings():
    embeddings = torch.load("law_embeddings.pt", map_location="cpu")  # tensor
    df = pd.read_csv("law_dataset_processed.csv")
    return embeddings, df

model = load_model()
law_embeddings, df = load_embeddings()

# Initialize OCR reader
@st.cache_resource
def load_ocr():
    return easyocr.Reader(["en"])

reader = load_ocr()

# File uploader (image only)
uploaded_file = st.file_uploader("📷 Upload a legal document image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    # Show uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Document", use_column_width=True)

    # OCR to extract text
    result = reader.readtext(np.array(image), detail=0)  # extract text only
    extracted_text = " ".join(result)

    if extracted_text.strip():
        st.subheader("📝 Extracted Text (Preview)")
        st.write(extracted_text[:500] + "...")

        # Encode extracted text
        query_embedding = model.encode(extracted_text, convert_to_tensor=True)

        # Semantic search
        hits = util.semantic_search(query_embedding, law_embeddings, top_k=5)[0]

        st.subheader("🔎 Most Relevant Laws")
        for hit in hits:
            idx = hit["corpus_id"]
            st.markdown(f"""
            **Act:** {df.iloc[idx]['act_title']}  
            **Section:** {df.iloc[idx]['section']}  
            **Law:** {df.iloc[idx]['law'][:300]}...  
            **Score:** {hit['score']:.4f}
            """)
    else:
        st.error("❌ Could not extract text from the uploaded image.")
