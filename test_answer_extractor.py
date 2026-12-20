
from backend.answer_extractor import extract_answers

answers = extract_answers(
    pdf_path="actual_answer_pdf2.pdf",
    output_path="output/answers.json"
)

print("Total answers:", len(answers["answers"]))

print("\nFirst 5 answers:")

for answer in answers["answers"][:5]:
    print(answer)
