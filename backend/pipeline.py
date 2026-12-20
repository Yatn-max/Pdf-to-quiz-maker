
import os
import json

from backend.question_extractor import extract_questions
from backend.answer_extractor import extract_answers
from backend.answer_match import match_answers
from backend.image_processor import process_question_images


def run_pipeline(question_pdf_path, answer_pdf_path):

    # Create output folder
    os.makedirs("output", exist_ok=True)

    # Define paths for intermediate and final JSON files
    questions_path = "output/questions.json"
    answers_path = "output/answers.json"
    quiz_path = "output/quiz_data.json"

    # Step 1: Extract questions
    print("\nStep 1: Extracting questions...")

    extract_questions(
        question_pdf_path,
        questions_path
    )

    # Step 2: Extract answers
    print("\nStep 2: Extracting answers...")

    extract_answers(
        answer_pdf_path,
        answers_path
    )

    # Step 3: Match questions and answers
    print("\nStep 3: Matching answers...")

    match_answers(
        questions_path,
        answers_path,
        quiz_path
    )

    # Step 4: Load matched quiz data
    with open(quiz_path, "r", encoding="utf-8") as file:
        question_data = json.load(file)

    # Step 5: Process question images
    print("\nStep 4: Processing question images...")

    question_data = process_question_images(
        question_data,
        question_pdf_path
    )

    # Step 6: Save final quiz data
    with open(quiz_path, "w", encoding="utf-8") as file:
        json.dump(
            question_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n================================")
    print("PDF processing completed!")
    print("Total questions:", len(question_data))
    print("Final quiz data:", quiz_path)
    print("================================")

    return question_data
