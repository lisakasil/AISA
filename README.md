# AISA
AI Summary Assistant Program created as final project for MIS 310 class with the following instructions.

* Insert your own Gemini API key into the following line for the program to work.
client = genai.Client(api_key="INSERT_API_KEY_HERE")

THIS FINAL ASSIGNMENT IS BROKEN INTO SEVERAL DELIVERABLES. YOU ARE REQUIRED TO WORK WITH A TEAM IN THIS COURSE. YOU WILL MEET WITH YOUR TEAM MEMBERS FOR THE FIRST TIME IN WEEK 6. YOU SHOULD COMMUNICATE WITH YOUR TEAM MEMBERS REGULARLY IN PERSON AND BY USING DIGITAL MEDIA (E.G., MICROSOFT TEAMS, E-MAILS, BLACKBOARD GROUP PAGES, WHATSAPP GROUPS, GOOGLE DOCS, ONE DRIVE, OR OTHER ONLINE OR MOBILE COMMUNICATION TOOLS). MAKE SURE YOU MAKE YOURSELF AVAILABLE TO YOUR TEAM MEMBERS FOR WORK WHEN REQUIRED. Groups WILL BE COMPOSED OF A MAXIMUM OF 5 STUDENTS.

READ ALL THE ITEMS BELOW SO YOU UNDERSTAND THIS PROJECT.

THERE ARE A SET OF INTERIM DELIVERABLES (PROJECT SELECTION, PROJECT UPDATES 1&2. THEN A FINAL PRESENTATION & SUBMISSION

Note:  As part of our final project, you will need to obtain your own APIs to complete certain tasks. To ensure a smooth learning experience, students are required to bring their own API key to class. If you need help finding one, feel free to reach out to the instructor for help.

THIS NOTE APPLIES TO ALL GROUP ASSIGNMENTS: THE PERSON SUBMITTING THE ASSIGNMENT FOR THE GROUP MUST ENTER THE NAMES OF GROUP MEMBERS IN THE COMMENT BOX WHO DID NOT PARTICIPATE IN THE CREATION OF THIS ASSIGNMENT. ANYONE NOT PARTICIPATING WILL RECEIVE A ZERO FOR THAT DELIVERABLE, WHICH WILL HAVE A SEVERE NEGATIVE IMPACT ON THEIR FINAL GRADE.

 THE GROUP PROJECT IS AN OPPORTUNITY FOR YOU TO APPLY THE PROGRAMMING CONCEPTS LEARNED THROUGHOUT THE COURSE TO DEVELOP AN APPLICATION OF YOUR CHOICE USING PYTHON. GROUPS WILL SELECT THEIR PROJECT TOPIC AND SUBMIT IT ON BLACKBOARD FOR APPROVAL BEFORE PROCEEDING WITH THE PROJECT DEVELOPMENT. THE PROJECT SHOULD DEMONSTRATE PROFICIENCY IN USING PROGRAMMING FUNDAMENTALS, PROBLEM-SOLVING SKILLS, AND EFFECTIVE CODING PRACTICES.

You may use generative AI tools to brainstorm and explore project ideas; however, all AI use must comply with the requirements outlined in the AI Use Statement provided in the assignment instructions. A sample python code is below. 

Sample Python Project
You cannot use this exact project, but this will get you started. This has not been debugged.

Concept Coach – AI Flashcards + Mini-Quiz
**What you’ll build:** Paste short course notes (or type a topic) → the app generates study flashcards and a mini-quiz (MCQs) with an answer key. Export to CSV.

**Core skills:** prompt design, structured LLM output (JSON), file export, simple Gradio UI.

**API (docs):** OpenAI Responses API — see links above. (OpenAI Platform)

**Fast path:** Send the text and desired counts to the API; request JSON with fields for flashcards and questions; render tables and allow CSV download.

Project Scaffold
concept-coach/

   - app.py

   - requirements.txt

   - README.md

requirements.txt (version number could need changing)
·        gradio==4.44.0

·        openai==1.40.0

·        python-dotenv==1.0.1

·        pandas==2.2.2

Sample code

import os
import io
import json
import pandas as pd
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
 
# ------------- Setup -------------
load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "Missing OPENAI_API_KEY. Create one at https://platform.openai.com/ "
        "and set it in a .env file or your environment."
    )
 
client = OpenAI(api_key=API_KEY)
 
# System prompt to enforce concise, student-friendly outputs
SYSTEM_PROMPT = """You are Concept Coach, a concise study assistant.
Return JSON with the following structure:
{
  "flashcards": [
    {"term": "...", "definition": "..."},
    ...
  ],
  "quiz": [
    {
      "question": "...",
      "choices": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "answer": "A",
      "explanation": "..."
    },
    ...
  ]
}
 
Rules:
Flashcards: clear terms + one-sentence definitions.
Questions: plain-language, one correct answer, plausible distractors.
Explanations: one sentence (why the answer is correct).
No Markdown, no code blocks; JSON only.
"""
 
 
def make_payload(topic_text: str, n_cards: int, n_questions: int):
    """Build the payload for the OpenAI Responses API"""
    user_prompt = f"""
    Create {n_cards} flashcards and {n_questions} multiple-choice questions
    (4 options each) on the following material:
    \"\"\"{topic_text.strip()[:6000]}\"\"\"  # safety: cap length
    Focus on key concepts, definitions, and practical examples appropriate
    for an introductory MIS/CS class. Avoid jargon unless defined.
    """
    return {
        "model": "gpt-4o-mini",  # small, fast; adjust as needed
        "input": user_prompt,
        "system": SYSTEM_PROMPT,
        "response_format": {"type": "json_object"}
    }
 
 
def parse_response_text(txt: str):
    """Parse JSON output from the model into flashcards and quiz lists"""
    try:
        data = json.loads(txt)
        cards = data.get("flashcards", [])
        quiz = data.get("quiz", [])
    except Exception:
        # fallback: try to extract JSON substring
        start = txt.find("{")
        end = txt.rfind("}")
        data = json.loads(txt[start:end + 1]) if start != -1 and end != -1 else {"flashcards": [], "quiz": []}
        cards = data.get("flashcards", [])
        quiz = data.get("quiz", [])
    return cards, quiz
 
 
def generate(topic_text, n_cards, n_questions):
    """Generate flashcards and quiz, return DataFrames + downloadable CSVs"""
    if not topic_text or not topic_text.strip():
        topic_text = "Intro to data, information systems, and AI in business."
 
    payload = make_payload(topic_text, int(n_cards), int(n_questions))
    resp = client.responses.create(**payload)
 
    # The modern SDK returns the text in resp.output_text for JSON type
    out_text = resp.output_text
    flashcards, quiz = parse_response_text(out_text)
 
    # Build DataFrames
    df_cards = pd.DataFrame(flashcards, columns=["term", "definition"])
    df_quiz = pd.DataFrame(quiz, columns=["question", "choices", "answer", "explanation"])
 
    # Prepare downloads
    buf_cards = io.BytesIO()
    df_cards.to_csv(buf_cards, index=False)
    buf_cards.seek(0)
 
    buf_quiz = io.BytesIO()
    df_quiz.to_csv(buf_quiz, index=False)
    buf_quiz.seek(0)
 
    return (
        df_cards,
        df_quiz,
        ("flashcards.csv", buf_cards),
        ("quiz.csv", buf_quiz)
    )
 
 
# ------------- Gradio UI -------------
with gr.Blocks(title="Concept Coach – Flashcards + Mini-Quiz") as demo:
    gr.Markdown("# Concept Coach – AI Flashcards + Mini-Quiz")
    gr.Markdown(
        "Paste short notes or a topic. Choose how many flashcards and questions you want. "
        "The app generates **concise flashcards** and a **mini-quiz** with explanations."
    )
 
    with gr.Row():
        topic = gr.Textbox(
            label="Topic or Notes",
            placeholder="e.g., Basics of APIs and HTTP methods; authentication; rate limits; JSON; "
                        "using Python requests vs vendor SDKs...",
            lines=10
        )
 
    with gr.Row():
        n_cards = gr.Slider(4, 30, value=12, step=1, label="Number of flashcards")
        n_questions = gr.Slider(3, 20, value=8, step=1, label="Number of quiz questions")
 
    go = gr.Button("Generate", variant="primary")
 
    gr.Markdown("### Flashcards")
    out_cards = gr.Dataframe(interactive=False)
 
    gr.Markdown("### Quiz (MCQ)")
    out_quiz = gr.Dataframe(interactive=False)
 
    with gr.Row():
        dl_cards = gr.File(label="Download Flashcards CSV")
        dl_quiz = gr.File(label="Download Quiz CSV")
 
    go.click(
        fn=generate,
        inputs=[topic, n_cards, n_questions],
        outputs=[out_cards, out_quiz, dl_cards, dl_quiz]
    )
 
 
if __name__ == "__main__":
    demo.launch()
 
 




READ.ME

Turn short notes into study flashcards and a mini-quiz (MCQs). Export both as CSV

Why this project?
·        Fast win for beginners: simple UI + one API call.

·        Teaches prompt design and structured outputs (JSON).

·        Great fit for MIS202: practical, lightweight, and reflective.

API Docs (verified)
·        OpenAI Responses API (reference): https://platform.openai.com/docs/api-reference/responses

·        Responses quickstart: https://platform.openai.com/docs/quickstart?api-mode=responses

·        Gradio quickstart: https://www.gradio.app/guides/quickstart

Quick Start
1.      1. Clone & install

2.      2. Add your key

3.      3. Run the app

git clone <your-repo-url>

cd concept-coach

python -m venv .venv

# Windows: .venv\Scripts\activate

source .venv/bin/activate

pip install -r requirements.txt

Create a .env file in the project root:

OPENAI_API_KEY=sk-XXXXXXXXXXXXXXXXXXXXXXXX

You can create/manage keys at https://platform.openai.com/

Run the app

python app.py

Gradio will print a local URL (e.g., http://127.0.0.1:7860).

How to Use
·        Paste a topic or brief notes (2–6 short paragraphs is ideal).

·        Choose how many flashcards and questions you want.

·        Click Generate.

·        Review and download CSVs for flashcards and the quiz.

Output Format
Flashcards CSV: term,definition

Quiz CSV: question,choices,answer,explanation

(choices stored as a list like ["A) ...","B) ...","C) ...","D) ..."])

Tips
·        Keep input concise; focus on key ideas.

·        Use action verbs and concrete examples in your notes.

·        If JSON parsing ever fails, simplify the topic text and re-run.

Reflection Prompts (for your write-up)
·        One benefit and one limitation of LLM-generated study content.

·        An ethical consideration (e.g., risk of errors or over-reliance).

·        What you changed in the prompt to improve output quality.

Troubleshooting
·        Auth errors (401/403): Check OPENAI_API_KEY in .env.

·        Slow output: Reduce counts or shorten the notes.

·        Blocked content: Keep topics academic and appropriate.

License
For educational use in MIS202. Model usage subject to OpenAI terms.
