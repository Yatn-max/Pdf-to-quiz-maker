
from backend.answer_match import match_answers

quiz_data = match_answers(
    questions_path="output/questions.json",
    answers_path="output/answers.json",
    output_path="output/quiz_data.json"
)

print("\nFirst matched question:")
print(quiz_data[0])
