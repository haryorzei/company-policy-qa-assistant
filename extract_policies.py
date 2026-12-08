from pathlib import Path
from zipfile import ZipFile

# Locate the policy archive
archive_path = Path("Policies.zip")

# Open the archive
with ZipFile(archive_path, "r") as archive:

    # Extract the policy documents
    archive.extractall(".")

    # Identify Markdown documents
    policy_files = [
        name for name in archive.namelist()
        if name.startswith("policies/") and name.endswith(".md")
    ]

# Display the extracted documents
print("Policy documents extracted:")

for policy in policy_files:
    print(policy)

print(f"\nTotal documents: {len(policy_files)}")
