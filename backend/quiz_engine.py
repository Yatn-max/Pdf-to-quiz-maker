
from fractions import Fraction


def start_quiz(questions):
    """
    Creates a new quiz session.
    """

    quiz_state = {
        "questions": questions,
        "responses": {},
        "submitted": False
    }

    return quiz_state


def get_question(quiz_state, question_index):
    """
    Returns one question without revealing its correct answer.
    """

    questions = quiz_state["questions"]

    if question_index < 0 or question_index >= len(questions):
        raise IndexError("Invalid question number")

    question = questions[question_index]

    return {
        "question_number": question["question_number"],
        "question_text": question["question_text"],
        "options": question["options"],
        "question_type": question["question_type"],
        "diagram_present": question.get("diagram_present", False),
        "visual_file": question.get("visual_file")
    }



def get_next_question(quiz_state, current_index):
    """
    Returns the index of the next question.
    """

    total_questions = len(quiz_state["questions"])

    if current_index < total_questions - 1:
        return current_index + 1

    return current_index


def get_previous_question(quiz_state, current_index):
    """
    Returns the index of the previous question.
    """

    if current_index > 0:
        return current_index - 1

    return current_index



def record_answer(quiz_state, question_number, student_answer):
    """
    Stores the student's answer for a question.
    """

    if quiz_state["submitted"]:
        raise ValueError("Quiz has already been submitted")

    quiz_state["responses"][question_number] = student_answer








    
def validate_answer(question, student_answer):
    """
    Checks whether the student's answer is valid.
    """

    student_answer = str(student_answer).strip()

    if question["question_type"] == "MCQ":

        valid_options = ["A", "B", "C", "D"]

        if student_answer.upper() not in valid_options:
            return False

    elif question["question_type"] == "NUMERICAL":

        if student_answer == "":
            return False

        try:
            Fraction(student_answer)
        except (ValueError, ZeroDivisionError):
            return False

    return True










def check_numerical_answer(student_answer, correct_answer):
    """
    Compares numerical answers.
    """

    student_answer = str(student_answer).strip()
    correct_answer = str(correct_answer).strip()

    try:
        return Fraction(student_answer) == Fraction(correct_answer)

    except (ValueError, ZeroDivisionError):
        return student_answer.casefold() == correct_answer.casefold()


def get_correct_mcq_answer(answer):
    """
    Converts option numbers into option letters.

    1 -> A
    2 -> B
    3 -> C
    4 -> D
    """

    correct_option = str(answer["correct_option"]).strip().upper()

    option_mapping = {
        "1": "A",
        "2": "B",
        "3": "C",
        "4": "D"
    }

    return option_mapping.get(correct_option, correct_option)


def submit_quiz(quiz_state):
    """
    Calculates the score and prepares the answer review.
    """

    if quiz_state["submitted"]:
        raise ValueError("Quiz has already been submitted")

    questions = quiz_state["questions"]
    responses = quiz_state["responses"]

    score = 0
    attempted = 0
    correct = 0
    incorrect = 0
    unanswered = 0

    answer_review = []

    for question in questions:

        question_number = question["question_number"]
        question_type = question["question_type"]

        student_answer = responses.get(question_number)
        correct_answer_data = question["answer"]

        if student_answer is None or str(student_answer).strip() == "":
            unanswered += 1
            status = "Unanswered"

        else:
            attempted += 1

            if question_type == "MCQ":
                correct_answer = get_correct_mcq_answer(
                    correct_answer_data
                )

                is_correct = (
                    str(student_answer).strip().upper()
                    == correct_answer
                )

            else:
                correct_answer = correct_answer_data["correct_answer"]

                is_correct = check_numerical_answer(
                    student_answer,
                    correct_answer
                )

            if is_correct:
                correct += 1
                score += 1
                status = "Correct"

            else:
                incorrect += 1
                status = "Incorrect"

        if question_type == "MCQ":
            correct_answer = get_correct_mcq_answer(
                correct_answer_data
            )
        else:
            correct_answer = correct_answer_data["correct_answer"]

        answer_review.append({
            "question_number": question_number,
            "student_answer": student_answer,
            "correct_answer": correct_answer,
            "status": status
        })

    quiz_state["submitted"] = True

    total_questions = len(questions)

    results = {
        "total_questions": total_questions,
        "score": score,
        "attempted": attempted,
        "correct": correct,
        "incorrect": incorrect,
        "unanswered": unanswered,
        "percentage": round((score / total_questions) * 100, 2),
        "answer_review": answer_review
    }

    return results
