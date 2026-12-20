
import streamlit as st
import os
import time
from streamlit_autorefresh import st_autorefresh

from backend.pipeline import run_pipeline

from backend.quiz_engine import (
    start_quiz,
    record_answer,
    get_next_question,
    get_previous_question,
    submit_quiz,
    validate_answer
)


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="JEE Quiz Generator",
    page_icon="📝",
    layout="wide"
)

st.title("📝 JEE Quiz Generator")
st.write("Upload your question paper and answer key to create an interactive quiz.")

st.divider()


# --------------------------------------------------
# 2. INITIALIZE SESSION STATE
# --------------------------------------------------

def initialize_session():

    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = None

    if "quiz_state" not in st.session_state:
        st.session_state.quiz_state = None

    if "current_index" not in st.session_state:
        st.session_state.current_index = 0

    if "marked_questions" not in st.session_state:
        st.session_state.marked_questions = set()

    if "quiz_deadline" not in st.session_state:
        st.session_state.quiz_deadline = None

    if "quiz_results" not in st.session_state:
        st.session_state.quiz_results = None


initialize_session()


# --------------------------------------------------
# 3. HELPER FUNCTION: GET OPTIONS
# --------------------------------------------------

def get_options(question):

    options = question.get("options", {})

    option_mapping = {
        "1": "A",
        "2": "B",
        "3": "C",
        "4": "D"
    }

    if isinstance(options, dict):

        result = {}

        for key, value in options.items():

            key = str(key).strip().upper()
            key = option_mapping.get(key, key)

            result[key] = str(value)

        return result

    elif isinstance(options, list):

        letters = ["A", "B", "C", "D"]

        return {
            letters[i]: str(value)
            for i, value in enumerate(options)
            if i < 4
        }

    return {}


# --------------------------------------------------
# 4. HELPER FUNCTION: FORMAT TIME
# --------------------------------------------------

def format_time(seconds):

    minutes = seconds // 60
    remaining_seconds = seconds % 60

    hours = minutes // 60
    minutes = minutes % 60

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{remaining_seconds:02d}"

    return f"{minutes:02d}:{remaining_seconds:02d}"


# --------------------------------------------------
# 5. RESET QUIZ
# --------------------------------------------------

def reset_quiz():

    for key in list(st.session_state.keys()):

        if key.startswith("answer_widget_") or key.startswith("review_"):
            del st.session_state[key]

    st.session_state.quiz_data = None
    st.session_state.quiz_state = None
    st.session_state.current_index = 0
    st.session_state.marked_questions = set()
    st.session_state.quiz_deadline = None
    st.session_state.quiz_results = None


# --------------------------------------------------
# 6. PDF UPLOAD PAGE
# --------------------------------------------------

def upload_page():

    st.header("Upload your PDFs")

    question_pdf = st.file_uploader(
        "Upload Question Paper",
        type=["pdf"],
        key="question_pdf"
    )

    answer_pdf = st.file_uploader(
        "Upload Answer Key",
        type=["pdf"],
        key="answer_pdf"
    )

    st.write("")

    if st.button("Generate Quiz", type="primary"):

        if question_pdf is None or answer_pdf is None:

            st.error("Please upload both PDF files.")

        else:

            try:

                os.makedirs("uploads", exist_ok=True)

                question_path = "uploads/question_paper.pdf"
                answer_path = "uploads/answer_key.pdf"

                # Save question PDF

                with open(question_path, "wb") as file:
                    file.write(question_pdf.getbuffer())

                # Save answer PDF

                with open(answer_path, "wb") as file:
                    file.write(answer_pdf.getbuffer())

                # Run backend pipeline

                with st.spinner(
                    "Processing PDFs and generating your quiz. Please wait..."
                ):

                    question_data = run_pipeline(
                        question_path,
                        answer_path
                    )

                if not question_data:
                    st.error("No questions were extracted from the PDF.")
                    return

                st.session_state.quiz_data = question_data

                st.success("Quiz generated successfully!")

                st.rerun()

            except Exception as e:

                st.error("Something went wrong while generating the quiz.")
                st.exception(e)


# --------------------------------------------------
# 7. TIMER SETTINGS PAGE
# --------------------------------------------------

def timer_settings_page():

    st.header("Quiz is ready!")

    total_questions = len(st.session_state.quiz_data)

    st.write(f"Total questions: **{total_questions}**")

    st.divider()

    st.subheader("Choose your quiz duration")

    timer_choice = st.selectbox(
        "Select timer",
        [
            "No timer",
            "30 minutes",
            "60 minutes",
            "90 minutes",
            "120 minutes",
            "Custom duration"
        ]
    )

    duration_seconds = None

    if timer_choice == "No timer":

        duration_seconds = None

    elif timer_choice == "Custom duration":

        col1, col2 = st.columns(2)

        with col1:
            hours = st.number_input(
                "Hours",
                min_value=0,
                max_value=12,
                value=1,
                step=1
            )

        with col2:
            minutes = st.number_input(
                "Minutes",
                min_value=0,
                max_value=59,
                value=0,
                step=1
            )

        duration_seconds = int(hours * 3600 + minutes * 60)

    else:

        duration_minutes = int(timer_choice.split()[0])

        duration_seconds = duration_minutes * 60

    st.divider()

    if st.button("Start Quiz", type="primary"):

        if duration_seconds == 0:

            st.error("Please select a duration greater than zero.")

        else:

            # Create quiz session

            st.session_state.quiz_state = start_quiz(
                st.session_state.quiz_data
            )

            st.session_state.current_index = 0

            st.session_state.marked_questions = set()

            st.session_state.quiz_results = None

            # Set timer deadline

            if duration_seconds is not None:

                st.session_state.quiz_deadline = (
                    time.time() + duration_seconds
                )

            else:

                st.session_state.quiz_deadline = None

            # Initialize answer and review widgets

            for question in st.session_state.quiz_data:

                question_number = question["question_number"]

                answer_key = f"answer_widget_{question_number}"
                review_key = f"review_{question_number}"

                st.session_state[answer_key] = None

                st.session_state[review_key] = False

            st.rerun()


# --------------------------------------------------
# 8. QUIZ PAGE
# --------------------------------------------------

def quiz_page():

    quiz_state = st.session_state.quiz_state

    questions = quiz_state["questions"]

    total_questions = len(questions)

    current_index = st.session_state.current_index

    # Automatically refresh the page every second
    # when a timer is enabled.

    deadline = st.session_state.quiz_deadline

    if deadline is not None:

        st_autorefresh(
            interval=1000,
            key="quiz_timer_refresh"
        )

        remaining_time = max(
            0,
            int(deadline - time.time() + 0.999)
        )

        # Automatically submit when time reaches zero

        if remaining_time <= 0:

            st.session_state.quiz_results = submit_quiz(quiz_state)

            st.rerun()

    st.header("Your Quiz")

    # ----------------------------------------------
    # TIMER DISPLAY
    # ----------------------------------------------

    if deadline is not None:

        remaining_time = max(
            0,
            int(deadline - time.time() + 0.999)
        )

        st.subheader(
            f"⏱️ Time Remaining: {format_time(remaining_time)}"
        )

    else:

        st.info("Timer is disabled for this quiz.")

    # ----------------------------------------------
    # PROGRESS
    # ----------------------------------------------

    answered_count = len([
        answer
        for answer in quiz_state["responses"].values()
        if str(answer).strip() != ""
    ])

    st.progress(
        answered_count / total_questions
    )

    st.write(
        f"Answered: {answered_count} / {total_questions}"
    )

    st.divider()

    # ----------------------------------------------
    # QUESTION NAVIGATION
    # ----------------------------------------------

    st.subheader("Question Navigation")

    for start in range(0, total_questions, 5):

        columns = st.columns(5)

        for offset in range(5):

            question_index = start + offset

            if question_index >= total_questions:
                break

            question = questions[question_index]

            question_number = question["question_number"]

            response = quiz_state["responses"].get(question_number)

            is_marked = question_number in st.session_state.marked_questions

            if response is not None and str(response).strip() != "":
                symbol = "✓"

            elif is_marked:
                symbol = "⚑"

            else:
                symbol = "○"

            with columns[offset]:

                if st.button(
                    f"{question_index + 1} {symbol}",
                    key=f"navigate_{question_index}",
                    use_container_width=True
                ):

                    st.session_state.current_index = question_index
                    st.rerun()

    st.divider()

    # ----------------------------------------------
    # CURRENT QUESTION
    # ----------------------------------------------

    question = questions[current_index]

    question_number = question["question_number"]

    question_type = str(
        question.get("question_type", "")
    ).upper()

    st.subheader(
        f"Question {current_index + 1} of {total_questions}"
    )

    st.caption(
        f"Question Number: {question_number} | Type: {question_type}"
    )

    st.markdown(question.get("question_text", ""))

    # ----------------------------------------------
    # DISPLAY DIAGRAM
    # ----------------------------------------------

    image_path = question.get("image_path")

    if not image_path:
        image_path = question.get("visual_file")

    if image_path:

        if os.path.exists(image_path):

            st.image(
                image_path,
                caption=f"Diagram for Question {question_number}",
                use_container_width=True
            )

        else:

            st.warning(
                f"Diagram file was not found: {image_path}"
            )

    # ----------------------------------------------
    # ANSWER INPUT
    # ----------------------------------------------

    st.divider()

    st.subheader("Your Answer")

    answer_key = f"answer_widget_{question_number}"

    if answer_key not in st.session_state:

        st.session_state[answer_key] = (
            quiz_state["responses"].get(question_number)
        )

    if question_type == "MCQ":

        options = get_options(question)

        option_letters = list(options.keys())

        if option_letters:

            selected_answer = st.radio(
                "Select one option:",
                options=option_letters,
                format_func=lambda letter: (
                    f"{letter}. {options[letter]}"
                ),
                key=answer_key,
                index=None
            )

            if selected_answer is not None:

                record_answer(
                    quiz_state,
                    question_number,
                    selected_answer
                )

            # Clear answer button

            if st.button(
                "Clear Answer",
                key=f"clear_{question_number}"
            ):

                st.session_state[answer_key] = None

                record_answer(
                    quiz_state,
                    question_number,
                    ""
                )

                st.rerun()

        else:

            st.warning("Options were not found for this question.")

    elif question_type == "NUMERICAL":

        student_answer = st.text_input(
            "Enter your numerical answer:",
            key=answer_key,
            placeholder="Enter your answer here"
        )

        if student_answer.strip():

            record_answer(
                quiz_state,
                question_number,
                student_answer
            )

            if not validate_answer(question, student_answer):

                st.warning(
                    "Please enter a valid numerical answer."
                )

        else:

            record_answer(
                quiz_state,
                question_number,
                ""
            )

        if st.button(
            "Clear Answer",
            key=f"clear_{question_number}"
        ):

            st.session_state[answer_key] = ""

            record_answer(
                quiz_state,
                question_number,
                ""
            )

            st.rerun()

    else:

        st.warning(
            f"Unsupported question type: {question_type}"
        )

    st.divider()

    # ----------------------------------------------
    # MARK FOR REVIEW
    # ----------------------------------------------

    review_key = f"review_{question_number}"

    marked = st.checkbox(
        "Mark this question for review",
        key=review_key
    )

    if marked:

        st.session_state.marked_questions.add(question_number)

    else:

        st.session_state.marked_questions.discard(question_number)

    # ----------------------------------------------
    # PREVIOUS AND NEXT BUTTONS
    # ----------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(
            "⬅ Previous",
            disabled=(current_index == 0),
            use_container_width=True
        ):

            st.session_state.current_index = get_previous_question(
                quiz_state,
                current_index
            )

            st.rerun()

    with col2:

        if st.button(
            "Next ➡",
            disabled=(current_index == total_questions - 1),
            use_container_width=True
        ):

            st.session_state.current_index = get_next_question(
                quiz_state,
                current_index
            )

            st.rerun()

    with col3:

        if st.button(
            "Submit Quiz",
            type="primary",
            use_container_width=True
        ):

            st.session_state.quiz_results = submit_quiz(quiz_state)

            st.rerun()


# --------------------------------------------------
# 9. RESULTS PAGE
# --------------------------------------------------

def results_page():

    results = st.session_state.quiz_results

    questions = st.session_state.quiz_state["questions"]

    st.header("🎉 Quiz Completed!")

    st.subheader("Your Results")

    # ----------------------------------------------
    # SCORE SUMMARY
    # ----------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Score",
        f"{results['score']} / {results['total_questions']}"
    )

    col2.metric(
        "Correct",
        results["correct"]
    )

    col3.metric(
        "Incorrect",
        results["incorrect"]
    )

    col4.metric(
        "Unanswered",
        results["unanswered"]
    )

    st.divider()

    st.metric(
        "Percentage",
        f"{results['percentage']}%"
    )

    st.progress(
        results["percentage"] / 100
    )

    st.divider()

    # ----------------------------------------------
    # ANSWER REVIEW
    # ----------------------------------------------

    st.header("Answer Review")

    question_lookup = {
        question["question_number"]: question
        for question in questions
    }

    for review in results["answer_review"]:

        question_number = review["question_number"]

        question = question_lookup[question_number]

        student_answer = review["student_answer"]

        correct_answer = review["correct_answer"]

        status = review["status"]

        if status == "Correct":
            icon = "✅"

        elif status == "Incorrect":
            icon = "❌"

        else:
            icon = "⚪"

        with st.expander(
            f"{icon} Question {question_number} — {status}"
        ):

            st.markdown(
                question.get("question_text", "")
            )

            # Show diagram in answer review

            image_path = question.get("image_path")

            if not image_path:
                image_path = question.get("visual_file")

            if image_path and os.path.exists(image_path):

                st.image(
                    image_path,
                    use_container_width=True
                )

            # Show student's answer

            if student_answer is None or str(student_answer).strip() == "":

                st.write("**Your Answer:** Not attempted")

            else:

                st.write(
                    f"**Your Answer:** {student_answer}"
                )

            # Show correct answer

            if str(question.get("question_type", "")).upper() == "MCQ":

                options = get_options(question)

                correct_option_text = options.get(
                    correct_answer,
                    ""
                )

                st.write(
                    f"**Correct Answer:** {correct_answer}. {correct_option_text}"
                )

            else:

                st.write(
                    f"**Correct Answer:** {correct_answer}"
                )

    st.divider()

    if st.button(
        "Generate Another Quiz",
        type="primary"
    ):

        reset_quiz()

        st.rerun()


# --------------------------------------------------
# 10. MAIN APPLICATION FLOW
# --------------------------------------------------

if st.session_state.quiz_state is not None:

    if st.session_state.quiz_results is not None:

        results_page()

    else:

        quiz_page()

elif st.session_state.quiz_data is not None:

    timer_settings_page()

else:

    upload_page()
