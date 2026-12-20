
from backend.pipeline import run_pipeline

question_data = run_pipeline(
    "actual_pdf2.pdf",
    "actual_answer_pdf2.pdf"
)

print("\nPipeline executed successfully!")
