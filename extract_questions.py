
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
        file="actual_pdf2.pdf"
    )

    print("Step 2: PDF uploaded!", flush=True)
    # print("Sending extraction prompt")

    prompt = """
    Extract all questions present in this PDF.

    Return the result as valid JSON only.

    Follow this structure:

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
                "diagram_present" : true,
                "extraction_status": "incomplete",
                "options_found": false,
                "needs_review": true
            }
        ]
    }

    IMPORTANT RULES:

    1. Extract every question visible in the PDF.
    2. Do not solve the questions.
    3. Preserve mathematical equations using LaTeX.
    4. Do not omit any options.
    5. Do not invent missing information.
    6. If a question has no options, use an empty object.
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

    with open("questions.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    print("Step 6: JSON saved successfully!", flush=True)

except Exception as e:
    print("ERROR:", repr(e), flush=True)

finally:
    client.close()


import json
with open("questions.json","r",encoding = "utf-8") as file:
    result = json.load(file)

print("\nVerification:")
print("Total questions:", len(result))
print(type(result))

for question in result:
    print(
        "Question:", question["question_number"],
        "| Options:", len(question["options"])
    )