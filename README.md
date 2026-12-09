Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using Kestrel Nova Ltd’s company policy documents. The assistant provides supporting citations and refuses to answer when the available documents do not contain the requested information.

Features

* Loads and processes Markdown policy documents.
* Splits documents into sections for retrieval.
* Uses semantic search to find relevant policy information.
* Generates answers using Google Gemini.
* Provides citations containing the document ID, section and supporting quotation.
* Refuses unsupported questions rather than guessing.
* Exposes the assistant through a FastAPI REST API.

Technologies and Models

* Python — Core programming language.
* FastAPI — REST API framework.
* Sentence Transformers — Text embeddings.
* all-MiniLM-L6-v2 — Embedding model.
* Google Gemini (gemini-3.5-flash-lite) — Answer generation.
* NumPy — Similarity calculations.
* python-dotenv — Environment variable management.

Project Structure

* policies/ — Company policy Markdown documents.
* app.py — FastAPI application.
* document_loader.py — Loads policy documents.
* chunker.py — Splits documents into sections.
* embedding_model.py — Generates text embeddings.
* retriever.py — Retrieves relevant policy sections.
* answer_generator.py — Generates answers and validates citations.
* evaluate.py — Runs the evaluation questions.
* results.csv — Evaluation results.
* .env.example — Example environment configuration.

Setup and Installation

1. Clone the repository
git clone https://github.com/haryorzei/company-policy-qa-assistant
cd company-policy-qa-assistant

2. Create a virtual environment

python -m venv venv

Activate it:

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

3. Install dependencies

pip install fastapi uvicorn sentence-transformers google-genai python-dotenv numpy

4. Configure the API key

Create a .env file in the project root and add:

GEMINI_API_KEY=your_api_key_here

Never commit your actual API key to the repository.

5. Start the API

uvicorn app:app --host 0.0.0.0 --port 8000

The API will be available at:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

API Usage

Health Check

GET /health

Example response:

{
  "status": "ok"
}

Ask a Question

POST /ask

Request:

{
  "question": "How many days of annual leave do I get after my probation ends?"
}

The response contains:

* The original question.
* Whether the question was answered.
* The generated answer.
* Supporting citations.

If the policy documents do not contain the requested information, the assistant returns answered: false with an empty citations array.

Design Choices

Document Chunking

Policy documents are split using their top-level Markdown section headings. This preserves policy section context and makes citations easier to identify.

Embeddings and Retrieval

The all-MiniLM-L6-v2 model converts policy sections and user questions into numerical embeddings.

Cosine similarity is used to identify relevant sections. The system retrieves the most relevant chunks and includes targeted section retrieval for certain policy questions.

Answer Generation

Google Gemini generates answers using the retrieved policy content. The prompt instructs the model to use only the provided documents and return structured JSON containing the answer and citations.

Citation Validation and Refusal

Every generated citation is checked against the original policy content. Unsupported or invalid citations cause the system to refuse the answer rather than return unverified information.

The system also retries transient Gemini server errors before reporting a failed request.

Evaluation Results

The assistant was evaluated against all 15 supplied test questions.

Evaluation outcome	Count
Correct answers	12
Correct refusals	3
Failures	0
Total questions	15

The assistant successfully answered questions supported by the policy documents and correctly refused questions about information not covered by the documents.

Limitations

* Answer generation depends on the availability of the Gemini API.
* Retrieval quality depends on the relevance of the policy sections retrieved.
* The assistant can only answer questions supported by the available policy documents.
* Changes to policy documents require the retrieval data to be refreshed.

Future Improvements

* Improve retrieval accuracy for more complex questions.
* Add more robust evaluation and testing.
* Explore alternative embedding and language models.
* Improve handling of multi-part questions.

⸻

Note: Kestrel Nova Ltd and its policy documents are fictional and are provided for this project.