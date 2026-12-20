
import json

from backend.quiz_engine import (
    start_quiz,
    get_question,
    record_answer,
    submit_quiz,
    get_next_question,
    get_previous_question
)


# Load the combined question and answer data
with open("output/quiz_data.json", "r", encoding="utf-8") as file:
    questions = json.load(file)


# Start the quiz
quiz_state = start_quiz(questions)




current_index = 0

print("Current index:", current_index)

current_index = get_next_question(quiz_state, current_index)
print("After next:", current_index)

current_index = get_previous_question(quiz_state, current_index)
print("After previous:", current_index)




# Display the first question
question = get_question(quiz_state, 0)

print("\nQuestion:", question["question_number"])
print(question["question_text"])

if question["question_type"] == "MCQ":
    for option, text in question["options"].items():
        print(option, ":", text)

    student_answer = input("\nEnter your option (A/B/C/D): ")

else:
    student_answer = input("\nEnter your numerical answer: ")


# Store the student's answer
record_answer(
    quiz_state,
    question["question_number"],
    student_answer
)


# Submit the quiz
results = submit_quiz(quiz_state)


# Display results
print("\n========== QUIZ RESULTS ==========")

print("Total questions:", results["total_questions"])
print("Score:", results["score"])
print("Attempted:", results["attempted"])
print("Correct:", results["correct"])
print("Incorrect:", results["incorrect"])
print("Unanswered:", results["unanswered"])
print("Percentage:", results["percentage"], "%")


# Display correct answers
print("\n========== ANSWER REVIEW ==========")

for item in results["answer_review"]:
    print("\nQuestion:", item["question_number"])
    print("Your answer:", item["student_answer"])
    print("Correct answer:", item["correct_answer"])
    print("Status:", item["status"])
