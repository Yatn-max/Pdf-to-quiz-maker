# import json
# import os

# def answer_matcher(answer_path,questions_path,output_path):
#     with open(questions_path,encoding = "utf-8") as file:
#         questions = json.load(file)


#     with open (answer_path,encoding = "utf-8") as file:
#         answer_data = json.load(file)

#     answers = answer_data["answers"]



#     final_ouput = []

#     no = len(questions)

#     for i in range(no):
#         quest = questions[i]
#         ans = answers[i]

#         if quest["question_number"] == ans["question_no"]:
#             if ans["answer_type"] == "MCQ":
#                 quest["correct_answer"] = ans["correct_option"]
#             else:
#                 quest["corect_answer"] = ans["correct_answer"]
#         else:
#             print(f"Questions number not matching {i+1}")

#         final_ouput.append(quest)


#     os.makedirs(
#                 os.path.dirname(output_path) or ".",
#                 exist_ok=True
#             )
    
#     with open(output_path, "w", encoding="utf-8") as file:
#         json.dump(
#             final_ouput,
#             file,
#             indent=4,
#             ensure_ascii=False
#         )

#     print("Question merging successful!")
#     print("Total questions merged:", len(final_ouput))

        
        




import json


def match_answers(questions_path, answers_path, output_path):

    # Step 1: Load questions
    with open(questions_path, "r", encoding="utf-8") as file:
        questions = json.load(file)

    # Step 2: Load answers
    with open(answers_path, "r", encoding="utf-8") as file:
        answer_data = json.load(file)

    answers = answer_data["answers"]

    # Step 3: Create a dictionary for quick answer lookup
    answer_dict = {}

    duplicate_answers = []

    for answer in answers:

        question_no = answer["question_no"]

        if question_no in answer_dict:
            duplicate_answers.append(question_no)

        answer_dict[question_no] = answer

    # Step 4: Match answers with questions
    matched_questions = []
    missing_answers = []

    question_numbers = set()

    for question in questions:

        question_no = question["question_number"]
        question_numbers.add(question_no)

        if question_no in answer_dict:

            question["answer"] = answer_dict[question_no]

        else:

            question["answer"] = None
            missing_answers.append(question_no)

        matched_questions.append(question)

    # Step 5: Find extra answers
    extra_answers = []

    for question_no in answer_dict:

        if question_no not in question_numbers:
            extra_answers.append(question_no)

    # Step 6: Save combined quiz data
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            matched_questions,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Step 7: Print validation report
    print("\n========== MATCHING REPORT ==========")

    print("Total questions:", len(questions))
    print("Total answers:", len(answers))
    print("Missing answers:", missing_answers)
    print("Duplicate answers:", duplicate_answers)
    print("Extra answers:", extra_answers)

    print("\nCombined quiz data saved successfully!")

    return matched_questions
