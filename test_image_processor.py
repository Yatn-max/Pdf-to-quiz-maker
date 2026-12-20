import json
from backend.image_processor import process_question_images

with open("output/quiz_data.json", encoding="utf-8") as file:
    question_data = json.load(file)

question_data = process_question_images(
    question_data,
    "actual_pdf2.pdf"
)

with open("output/quiz_data.json", "w", encoding="utf-8") as file:
    json.dump(question_data, file, indent=4, ensure_ascii=False)

print("Image processing completed!")