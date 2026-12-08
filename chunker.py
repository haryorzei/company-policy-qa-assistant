
import re
from document_loader import load_documents

def chunk_documents():
    documents = load_documents()
    chunks = []

    for document in documents:
        content = document["content"]

        # Find each top-level section heading
        headings = list(re.finditer(r"(?m)^##\s+(\d+)\.\s+.*$", content))

        for index, heading in enumerate(headings):
            start = heading.start()

            if index + 1 < len(headings):
                end = headings[index + 1].start()
            else:
                end = len(content)

            section_content = content[start:end].strip()

            chunk = {
                "doc_id": document["doc_id"],
                "section": heading.group(1),
                "content": section_content
            }

            chunks.append(chunk)

    return chunks

# Test the chunking process
if __name__ == "__main__":
    chunks = chunk_documents()

    print(f"Total chunks created: {len(chunks)}")
    print("\nFirst chunk:")
    print(chunks[0])
