from backend.question_extractor import extract_questions

questions = extract_questions(
    "actual_pdf2.pdf",
    "output/questions.json"
)

print("\nVerification:")
print("Total questions:", len(questions))

for question in questions[:5]:
    print(
        "Question:", question["question_number"],
        "| Options:", len(question["options"])
    )    