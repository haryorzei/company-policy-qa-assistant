
import csv
import json
from answer_generator import generate_answer

questions = [
    "How many days of annual leave do I get after my probation ends?",
    "How many unused leave days can I carry over into next year, and when do I have to use them?",
    "When do I need a medical certificate for sick leave?",
    "Which days am I expected to be in the office?",
    "How far in advance do I need to request an international trip?",
    "What is the deadline for submitting an expense claim?",
    "I lost my work laptop. What should I do?",
    "What is my yearly budget for training and courses?",
    "How much paternity leave do I get?",
    "A supplier sent me a gift worth NGN 25,000. Can I keep it?",
    "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?",
    "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave?",
    "What percentage of my salary does the company contribute to my pension?",
    "Can I bring my dog to the office?",
    "What is the vesting schedule for employee stock options?"
]

results = []

for number, question in enumerate(questions, start=1):
    print(f"\nEvaluating question {number}/15...")

    try:
        response = generate_answer(question)

        citations = ";".join(
            f"{item['doc_id']}#{item['section']}"
            for item in response.get("citations", [])
        )

        results.append({
            "id": number,
            "question": question,
            "answered": response.get("answered", False),
            "answer": response.get("answer", ""),
            "citations": citations,
            "outcome": "",
            "notes": ""
        })

        print("Completed.")

    except Exception as error:
        results.append({
            "id": number,
            "question": question,
            "answered": "",
            "answer": "",
            "citations": "",
            "outcome": "",
            "notes": f"Execution error: {error}"
        })

        print(f"Failed: {error}")

with open("results.csv", "w", newline="", encoding="utf-8") as file:
    fieldnames = [
        "id",
        "question",
        "answered",
        "answer",
        "citations",
        "outcome",
        "notes"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

print("\nEvaluation completed.")
print("Results saved to results.csv")
