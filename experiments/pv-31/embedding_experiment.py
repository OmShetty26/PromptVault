from sentence_transformers import SentenceTransformer, util
import numpy as np

query = "I need help recovering access to my account."

sentences = [
    "How do I reset my password?",
    "I forgot my login credentials.",
    "How can I change my account password?",
    "What are the best ways to improve Python performance?",
    "How do I optimize my Python code?",
    "What is the weather like today?"
]

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
prompt_embeddings = model.encode(sentences)
query_embedding = model.encode(query)


similarities = util.cos_sim(query_embedding, prompt_embeddings).numpy()[0]
ord_sim_ind = np.argsort(similarities)[::-1]

print(f"Search query: {query}")
for i in range(3):
    idx = ord_sim_ind[i]
    print(f"{i+1}. {sentences[idx]}      Score: {similarities[idx]:.4f}")

print("Prompt embeddings shape:", prompt_embeddings.shape)
print("Query embedding shape:", query_embedding.shape)
print("First embedding values:", prompt_embeddings[0][:10])