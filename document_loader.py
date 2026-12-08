from pathlib import Path

def load_documents():
    # Locate the policies directory
    policies_dir = Path("policies")

    # Find all Markdown files
    policy_files = policies_dir.glob("*.md")

    # Create an empty list
    documents = []

    # Read each policy document
    for policy_file in policy_files:
        content = policy_file.read_text(encoding="utf-8")

        document = {
            "doc_id": policy_file.stem,
            "content": content
        }

        documents.append(document)

    return documents


# Test the function
if __name__ == "__main__":
    documents = load_documents()
    
    print(f"Total documents loaded: {len(documents)}")
