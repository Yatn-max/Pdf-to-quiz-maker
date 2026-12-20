
import os
import json

from dotenv import load_dotenv
from google import genai


def extract_answers(pdf_path, output_path):

    # Step 1: Load API key
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file")

    # Step 2: Create Gemini client
    client = genai.Client(api_key=api_key)

    try:

        # Step 3: Upload answer PDF
        print("Uploading answer PDF...")

        uploaded_pdf = client.files.upload(
            file=pdf_path
        )

        print("PDF uploaded successfully!")

        # Step 4: Create extraction prompt
        prompt = """
        Extract all answers from this JEE answer-key PDF.

        Return the result in valid JSON format.

        Required structure:

        {
            "answers": [
                {
                    "question_no": 1,
                    "answer_type": "MCQ",
                    "correct_option": "A",
                    "correct_answer": null
                }
            ]
        }

        Instructions:

        1. Extract every question number and its corresponding answer.
        2. For MCQ questions, write the correct option in correct_option.
        3. For numerical questions, write the numerical value in correct_answer.
        4. Set the field that does not apply to null.
        5. Do not solve questions yourself.
        6. Do not guess missing or unclear answers.
        7. Do not skip any answer that is clearly visible.
        8. Preserve negative signs, decimal values and fractions.
        9. Use answer_type "MCQ" or "NUMERICAL".
        10. Return only valid JSON. Do not include Markdown code fences.
        """

        # Step 5: Send PDF to Gemini
        print("Extracting answers...")

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=[prompt, uploaded_pdf],
            config={
                "response_mime_type": "application/json"
            }
        )

        # Step 6: Convert response into Python dictionary
        result = json.loads(response.text)

        # Step 7: Save extracted answers
        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4, ensure_ascii=False)

        print("Answers saved successfully!")

        return result

    finally:
        client.close()
