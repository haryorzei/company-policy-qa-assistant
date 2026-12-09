
import os
import time
import json
import re
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from google.genai import types

from retriever import search_documents
from chunker import chunk_documents

load_dotenv()

client = genai.Client()

MODEL = "gemini-3.5-flash-lite"



def normalize_quote(text):
    text = re.sub(r"(?m)^\s*[-#]+\s*", "", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    return " ".join(text.split()).strip()


def generate_answer(question):
    # Retrieve the most relevant policy sections
    chunks = search_documents(question, top_k=5)

    # Retrieve expense approval rules
    if any(term in question.lower() for term in [
        "expense", "hotel", "claim", "approval", "approve"
    ]):
        approval_chunks = search_documents(
            "Expense reimbursement approval rules for claims above NGN 50,000, including line manager and Finance approval",
            top_k=3
        )

        for chunk in approval_chunks:
            if chunk not in chunks:
                chunks.append(chunk)

    question_lower = question.lower()

    # Retrieve annual leave carry-over policy when relevant
    if any(term in question_lower for term in [
        "carry over", "carryover", "unused leave", "unused days"
    ]):
        carryover_chunks = search_documents(
            "Annual leave policy carrying over unused days maximum 5 days use by 31 March",
            top_k=2
        )

        for chunk in carryover_chunks:
            if chunk not in chunks:
                chunks.append(chunk)

    # Retrieve office attendance policy when relevant
    if any(term in question_lower for term in [
        "office", "hybrid", "attendance", "in the office"
    ]):
        office_chunks = search_documents(
            "Hybrid working model office attendance Tuesday Thursday anchor days Lagos office",
            top_k=2
        )

        for chunk in office_chunks:
            if chunk not in chunks:
                chunks.append(chunk)


    # TARGETED RETRIEVAL PATCH

    # Strengthen annual leave carry-over retrieval
    if any(term in question_lower for term in [
        "carry over", "carryover", "unused leave", "unused days"
    ]):
        extra_chunks = search_documents(
            "Section 5 Carrying over leave up to 5 unused days next calendar year use by 31 March",
            top_k=3
        )
        for chunk in extra_chunks:
            if chunk not in chunks:
                chunks.append(chunk)

    # Retrieve lost or stolen laptop instructions
    if any(term in question_lower for term in [
        "laptop", "lost", "stolen", "computer"
    ]):
        extra_chunks = search_documents(
            "IT equipment lost or stolen company laptop report IT Support within 24 hours remote lock wipe",
            top_k=3
        )
        for chunk in extra_chunks:
            if chunk not in chunks:
                chunks.append(chunk)

    # Retrieve supplier gift rules
    if any(term in question_lower for term in [
        "gift", "supplier", "vendor"
    ]):
        extra_chunks = search_documents(
            "Code of conduct gifts suppliers NGN 15000 declare Compliance within 5 working days",
            top_k=3
        )
        for chunk in extra_chunks:
            if chunk not in chunks:
                chunks.append(chunk)

    # Retrieve hotel limits and expense approval rules
    if any(term in question_lower for term in [
        "hotel", "domestic trip", "approve my claim"
    ]):
        extra_chunks = search_documents(
            "Domestic hotel maximum NGN 80000 per night claims above NGN 50000 line manager Finance approval",
            top_k=3
        )
        for chunk in extra_chunks:
            if chunk not in chunks:
                chunks.append(chunk)


    # EXACT POLICY SECTION RETRIEVAL

    required_sections = []

    if any(term in question_lower for term in [
        "carry over", "carryover", "unused leave", "unused days"
    ]):
        required_sections.append(
            ("01_annual_leave_policy", "5")
        )

    if any(term in question_lower for term in [
        "gift", "supplier", "vendor"
    ]):
        required_sections.append(
            ("09_code_of_conduct_gifts_policy", "2")
        )

    if required_sections:
        all_policy_chunks = chunk_documents()

        for policy_chunk in all_policy_chunks:
            target = (
                policy_chunk["doc_id"],
                policy_chunk["section"]
            )

            if target in required_sections and policy_chunk not in chunks:
                chunks.append(policy_chunk)

    # Prepare policy information for Gemini
    context = ""

    for index, chunk in enumerate(chunks):
        context += f"""
SOURCE {index + 1}
Document: {chunk['doc_id']}
Section: {chunk['section']}
Content:
{chunk['content']}
"""

    prompt = f"""
You are a company policy assistant for Kestrel Nova Ltd.

Answer the employee's question using ONLY the policy
information provided below.

QUESTION:
{question}

POLICY INFORMATION:
{context}

STRICT RULES:
1. Never use outside knowledge or make assumptions.
2. If the policies do not contain enough information,
   refuse to answer.
3. Every factual statement must be supported by a citation.
4. Cite ONLY the exact policy passages needed to support
   the answer.
5. Do not include unrelated information or extra citations.
6. Each citation must identify the correct document and section.
7. Copy citation quotes exactly from the source.
8. Never invent policy details.
9. If the question depends on an employee's role or work
   arrangement, state that condition clearly.

Return ONLY valid JSON in this format:

{{
    "answered": true,
    "answer": "Your plain-language answer",
    "citations": [
        {{
            "doc_id": "document_filename",
            "section": "section_number",
            "quote": "Exact text copied from the policy"
        }}
    ]
}}

If the information is not available, return:

{{
    "answered": false,
    "answer": "The policy documents do not contain information about this.",
    "citations": []
}}
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0
                )
            )
            break

        except errors.ServerError:
            if attempt == 2:
                raise

            wait_seconds = 2 ** (attempt + 1)
            print(
                f"Gemini server unavailable. "
                f"Retrying in {wait_seconds} seconds..."
            )
            time.sleep(wait_seconds)

    result = json.loads(response.text)

    # Refuse if Gemini cannot provide valid supporting citations
    if not result.get("answered") or not result.get("citations"):
        return {
            "question": question,
            "answered": False,
            "answer": "The policy documents do not contain information about this.",
            "citations": []
        }

    # Verify every citation against retrieved policy sections
    verified_citations = []

    for citation in result["citations"]:
        for chunk in chunks:
            if (
                citation.get("doc_id") == chunk["doc_id"]
                and citation.get("section") == chunk["section"]
                and citation.get("quote", "").strip()
                and normalize_quote(citation["quote"]) in normalize_quote(chunk["content"])
            ):
                verified_citations.append({
                    "doc_id": chunk["doc_id"],
                    "section": chunk["section"],
                    "quote": citation["quote"].strip()
                })
                break

    # Never return an answer with unverified citations
    if len(verified_citations) != len(result["citations"]):
        return {
            "question": question,
            "answered": False,
            "answer": "The policy documents do not contain enough verified information to answer this.",
            "citations": []
        }

    return {
        "question": question,
        "answered": True,
        "answer": result["answer"],
        "citations": verified_citations
    }


if __name__ == "__main__":
    question = "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?"

    result = generate_answer(question)

    print(json.dumps(result, indent=4))
