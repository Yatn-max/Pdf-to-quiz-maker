
import json

from backend.quiz_engine import (
    start_quiz,
    get_question,
    record_answer,
    get_next_question,
    get_previous_question,
    submit_quiz,
    validate_answer
)

# Load quiz data
with open("output/quiz_data.json", "r", encoding="utf-8") as file:
    questions = json.load(file)

# Start quiz
quiz_state = start_quiz(questions)

current_index = 0
total_questions = len(questions)

# Main quiz loop
while True:

    question = get_question(quiz_state, current_index)

    print("\n" + "=" * 50)
    print("Question", question["question_number"])
    print("=" * 50)

    print(question["question_text"])

    if question["question_type"] == "MCQ":
        for option, text in question["options"].items():
            print(option, ":", text)

    previous_answer = quiz_state["responses"].get(
        question["question_number"], ""
    )

    if previous_answer:
        print("\nPreviously selected answer:", previous_answer)

    print("\nCommands:")
    print("Enter your answer (A/B/C/D or numerical value)")
    print("N = Next question")
    print("P = Previous question")
    print("S = Submit quiz")

    user_input = input("\nYour choice: ").strip()

    if user_input.upper() == "N":
        current_index = get_next_question(quiz_state, current_index)

    elif user_input.upper() == "P":
        current_index = get_previous_question(quiz_state, current_index)

    elif user_input.upper() == "S":
        break

    else:
        if validate_answer(question,user_input):
            record_answer(
                quiz_state,
                question["question_number"],
                user_input
            )
            print("Answer saved!")
        else:
            print("\nInvalid answer! Please try again")
        
# Submit quiz
results = submit_quiz(quiz_state)

print("\n" + "=" * 50)
print("QUIZ RESULTS")
print("=" * 50)

print("Total questions:", results["total_questions"])
print("Attempted:", results["attempted"])
print("Correct:", results["correct"])
print("Incorrect:", results["incorrect"])
print("Unanswered:", results["unanswered"])
print("Score:", results["score"])
print("Percentage:", results["percentage"], "%")
