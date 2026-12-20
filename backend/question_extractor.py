import os
import json
import re
from google import genai
from dotenv import load_dotenv

load_dotenv()


def parse_gemini_response(response_text):

    try:
        return json.loads(response_text)

    except json.JSONDecodeError:

        # Escape invalid backslashes in LaTeX expressions
        repaired_text = re.sub(
            r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})',
            r'\\\\',
            response_text
        )

        return json.loads(repaired_text)

def extract_questions(pdf_path, output_path):

    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file")

    client = genai.Client(api_key=api_key)

    try:
        print("Uploading question PDF ...")

        uploaded_pdf = client.files.upload(file=pdf_path)

        prompt = """
        Extract all questions present in this PDF.

        Return valid JSON only, following this structure:

        {
            "questions": [
                {
                    "question_number": 1,
                    "question_text": "Complete question statement",
                    "options": {
                        "A": "Option A",
                        "B": "Option B",
                        "C": "Option C",
                        "D": "Option D"
                    },
                    "page_number": 1,
                    "question_type": "MCQ",
                    "diagram_present": false,
                    "bounding_box": {
                        "x_min": 45,
                        "y_min": 120,
                        "x_max": 550,
                        "y_max": 390
                    },
                    "extraction_status": "complete",
                    "options_found": true,
                    "needs_review": false
                }
            ]
        }

        RULES:

        1. Extract every question in the PDF.
        2. Do not solve any question.
        3. Preserve mathematical expressions using LaTeX.
        4. Preserve all options accurately.
        5. Do not invent missing information.
        6. If a question has no options, use an empty object.
        7. Identify numerical questions correctly.
        8. If questions have options which are images create blank options
        9. IMPORTANT: Since the output is JSON, every LaTeX
            backslash must be escaped with another backslash.

            Example:
            Correct JSON: "\\frac{1}{2}"
            Incorrect JSON: "\frac{1}{2}"

        10. Ensure all strings are properly escaped according
            to JSON standards.

        BOUNDING BOX RULES:

        8. Return a bounding_box for EVERY question.
        9. The bounding box must cover the ENTIRE question region.
        10. Include the question number, complete question text,
            mathematical expressions, diagrams, figures and all options.
        11. Do not include the next question in the bounding box.
        12. Coordinates must use a normalized scale from 0 to 1000.
        13. The origin (0, 0) must be the top-left corner of the page.
        14. x_min and x_max represent horizontal coordinates.
        15. y_min and y_max represent vertical coordinates.
        16. x_min must be smaller than x_max.
        17. y_min must be smaller than y_max.
        18. Coordinates must describe the actual PDF page, not
            an individual question image or cropped region.
        19. If a question continues onto another page, set
            needs_review to true. Do not invent a bounding box
            spanning multiple pages.

        20. Return valid JSON without Markdown code fences.
        """

        print("Extracting questions....")

        response = client.models.generate_content(
            model="gemini-3.7-flash",
            contents=[prompt, uploaded_pdf],
            config={
                "response_mime_type": "application/json"
            }
        )

        result = parse_gemini_response(response.text)

        if isinstance(result, dict):
            questions = result.get("questions")

        elif isinstance(result, list):
            questions = result

        else:
            raise ValueError("Unexpected JSON format")

        if not isinstance(questions, list) or not questions:
            raise ValueError("No questions were extracted")

        # Validate extracted questions.
        for question in questions:

            required_fields = [
                "question_number",
                "question_text",
                "options",
                "page_number",
                "bounding_box"
            ]

            for field in required_fields:
                if field not in question:
                    raise ValueError(
                        f"Missing field '{field}' in question "
                        f"{question.get('question_number', 'unknown')}"
                    )

            # Validate bounding box.
            box = question["bounding_box"]

            coordinate_fields = [
                "x_min",
                "y_min",
                "x_max",
                "y_max"
            ]

            for field in coordinate_fields:

                if field not in box:
                    raise ValueError(
                        f"Missing coordinate '{field}' in question "
                        f"{question['question_number']}"
                    )

                value = box[field]

                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not 0 <= value <= 1000
                ):
                    raise ValueError(
                        f"Invalid coordinate '{field}' in question "
                        f"{question['question_number']}"
                    )

            if (
                box["x_min"] >= box["x_max"]
                or box["y_min"] >= box["y_max"]
            ):
                raise ValueError(
                    f"Invalid bounding box for question "
                    f"{question['question_number']}"
                )

        # Save extracted questions.
        os.makedirs(
            os.path.dirname(output_path) or ".",
            exist_ok=True
        )

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                questions,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("Question extraction successful!")
        print("Total questions:", len(questions))

        return questions

    finally:
        client.close()
