# PDF-to-Quiz Maker

An AI-powered application that converts JEE question PDFs into interactive quizzes. It uses Google's Gemini API to extract questions and answer keys, processes mathematical content, extracts question diagrams, and provides an interactive quiz interface with scoring and performance review.

## Project Overview

Preparing for competitive examinations such as JEE requires solving a large number of questions. However, manually converting question papers into online quizzes can be time-consuming.

**PDF-to-Quiz Maker** aims to automate this process.

Users upload:
- A PDF containing questions and options.
- A separate PDF containing the answer key.

The application processes both PDFs and generates an interactive quiz where users can attempt questions, navigate between questions, use a timer, and view their results after submission.

## Features

- **PDF Upload:** Upload question papers and their corresponding answer key PDFs.
- **AI-Based Question Extraction:** Uses Google Gemini to extract questions, options, mathematical expressions, and other relevant information.
- **Answer Key Extraction:** Extracts correct answers from a separate answer key PDF.
- **Automatic Answer Matching:** Matches extracted answers with their corresponding questions.
- **Diagram Extraction:** Extracts relevant diagrams and images from question PDFs using PyMuPDF.
- **Interactive Quiz Interface:** Displays questions and options in an interactive interface.
- **Question Navigation:** Move between previous and next questions.
- **Timer:** Choose a quiz duration or attempt the quiz without a timer.
- **Answer Recording:** Stores the selected or entered answers during the quiz.
- **Automatic Submission:** Submits the quiz when the timer expires.
- **Score Calculation:** Calculates the final score and performance statistics.
- **Answer Review:** Displays the correct answers and compares them with the student's responses after submission.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| AI Model | Google Gemini 3.5 Flash |
| AI Integration | Google Gen AI SDK |
| PDF Processing | PyMuPDF |
| Image Processing | PyMuPDF, Pillow |
| Data Storage | JSON |
| Environment Variables | python-dotenv |
| Quiz Logic | Python |
| Timer and Refresh | Streamlit, streamlit-autorefresh |
| Version Control | Git and GitHub |

## Project Architecture

The project follows a modular structure, separating PDF extraction, image processing, answer matching, quiz logic, and frontend implementation.

```text
PDF-to-Quiz-Maker/
│
├── backend/
│   ├── question_extractor.py
│   ├── answer_extractor.py
│   ├── answer_match.py
│   ├── image_extractor.py
│   ├── image_processor.py
│   ├── pipeline.py
│   └── quiz_engine.py
│
├── output/
│   ├── questions.json
│   ├── answers.json
│   └── quiz_data.json
│
├── images/
│
├── uploads/
│
├── app.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

### Backend Modules

| File | Responsibility |
|---|---|
| `question_extractor.py` | Extracts questions and options from the question PDF using Gemini. |
| `answer_extractor.py` | Extracts answers from the answer key PDF. |
| `answer_match.py` | Matches questions with their corresponding correct answers. |
| `image_extractor.py` | Extracts image regions from PDF pages using bounding boxes. |
| `image_processor.py` | Processes questions that contain diagrams and extracts their images. |
| `pipeline.py` | Coordinates the complete PDF processing pipeline. |
| `quiz_engine.py` | Handles quiz sessions, answer recording, navigation, submission, and scoring. |
| `app.py` | Implements the Streamlit frontend and connects it with the backend. |

## How It Works

The application follows this processing pipeline:

```text
       Question PDF
            |
            v
    Question Extraction
        (Gemini API)
            |
            v
       Questions JSON
            |
            |
       Answer Key PDF
            |
            v
     Answer Extraction
        (Gemini API)
            |
            v
        Answers JSON
            |
            v
      Answer Matching
            |
            v
       Image Processing
          (PyMuPDF)
            |
            v
       Complete Quiz Data
            |
            v
       Interactive Quiz
         (Streamlit)
            |
            v
      Quiz Submission
            |
            v
     Score and Answer Review
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Yatn-max/Pdf-to-quiz-maker.git
```

Navigate to the project directory:

```bash
cd Pdf-to-quiz-maker
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API Key

Create a `.env` file in the root directory.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get an API key from Google AI Studio:

https://aistudio.google.com/

**Important:** Never upload your `.env` file or expose your API key publicly.

### 5. Run the Application

Execute:

```bash
streamlit run app.py
```

The application will open in your browser.

## Usage

1. Open the application.
2. Upload the question paper PDF.
3. Upload the corresponding answer key PDF.
4. Generate the quiz.
5. Select the desired timer duration.
6. Start attempting the questions.
7. Navigate between questions and record your answers.
8. Submit the quiz or allow automatic submission when the timer expires.
9. View your score, performance statistics, and correct answers.

## Libraries and Dependencies

The main dependencies used in this project include:

- `streamlit` – For building the interactive web application.
- `google-genai` – For integrating Google's Gemini API.
- `python-dotenv` – For loading API credentials from environment variables.
- `pymupdf` – For reading PDFs and extracting diagrams.
- `pillow` – For image handling.
- `streamlit-autorefresh` – For automatic page refresh during the quiz timer.

## Future Improvements

Some possible improvements for future versions include:

- Support for more competitive examinations such as NEET and other entrance exams.
- Improved mathematical expression recognition and rendering.
- Better handling of complex PDF layouts and multi-column question papers.
- Question difficulty classification.
- Topic-wise quiz generation.
- Performance analytics and progress tracking.
- User authentication and quiz history.
- Database integration for storing generated quizzes.
- Deployment as an online application.

## Learning Outcomes

This project provides practical experience with:

- Python programming and modular code architecture.
- Generative AI and Large Language Models.
- Prompt engineering and structured JSON extraction.
- API integration.
- PDF processing and image extraction.
- Backend development.
- Interactive frontend development using Streamlit.
- File handling and data processing.
- Debugging and error handling.
- Git and GitHub version control.

## Author

**Yatn**

GitHub: https://github.com/Yatn-max

---

*This project is developed as a learning project to explore the integration of Generative AI, Python, PDF processing, and interactive application development.*
