
from google import genai
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

try:
    print("Step 1: Uploading PDF...", flush=True)

    uploaded_pdf = client.files.upload(
        file="actual_answer_pdf2.pdf"
    )

    print("Step 2: PDF uploaded!", flush=True)
    # print("Sending extraction prompt")

    prompt = """
    Extract all answers present in this PDF.

    Return the result as valid JSON only.

    Follow this structure:

    {
    "answers" : [
                    {
                    "question_no" : 1,
                    "correct_option" : "a"
                    },
                    {
                    "question_no" : 1,
                    "correct_option" : "a"
                    },
                    {
                    "question_no" : 1,
                    "correct_option" : "a"
                    }
                ]
    }

    IMPORTANT RULES:

    1. Extract every answer visible in the PDF.
    2. Preserve mathematical equations using LaTeX.
    3. Do not omit any answer.
    5. Do not invent missing information.
    6. If a question has no answer, use an empty object.
    7. Return valid JSON without Markdown code fences.
    """

    print("Step 3: sending extraction prompt", flush=True)

    
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=[prompt, uploaded_pdf],
        config={
            "response_mime_type": "application/json"
        }
    )

    print("Step 4: Response received!", flush=True)

    print("Step 5: Converting response to JSON...", flush=True)

    result = json.loads(response.text)

    with open("answer.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    print("Step 6: JSON saved successfully!", flush=True)

except Exception as e:
    print("ERROR:", repr(e), flush=True)

finally:
    client.close()


import json

with open("answer.json", "r", encoding="utf-8") as file:
    result = json.load(file)

answers = result["answers"]

print("\nVerification:")
print("Total answers:", len(answers))

for answer in answers:
    print(
        "Question:", answer["question_no"],
        "| Answer:", answer["correct_option"]
    )