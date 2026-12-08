
import numpy as np
from sentence_transformers import util
from chunker import chunk_documents
from embedding_model import model, generate_embeddings

# Load policy chunks and generate their embeddings
chunks = chunk_documents()
embeddings = generate_embeddings(chunks)


def search_documents(question, top_k=3):
    # Convert the question into an embedding
    question_embedding = model.encode(question)

    # Compare the question with policy embeddings
    scores = util.cos_sim(question_embedding, embeddings)[0]

    # Get the most relevant results
    best_results = np.argsort(scores.numpy())[::-1][:top_k]

    results = []

    for index in best_results:
        result = chunks[index].copy()
        result["score"] = float(scores[index])
        results.append(result)

    return results


# Test the search
results = search_documents("How many days of annual leave do I get?")

for result in results:
    print(result["doc_id"], result["section"], result["score"])
