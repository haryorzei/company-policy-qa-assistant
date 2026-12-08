
from sentence_transformers import SentenceTransformer
from chunker import chunk_documents

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings(chunks):
    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(texts)

    return embeddings

# Generate embeddings for our policy chunks
if __name__ == "__main__":
    chunks = chunk_documents()
    embeddings = generate_embeddings(chunks)

    print(f"Total chunks: {len(chunks)}")
    print(f"Embedding shape: {embeddings.shape}")
