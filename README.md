# AISA - AI Summary Assistant

AISA (AI Summary Assistant) is a Python desktop application that uses Google's Gemini AI models to analyze documents and generate intelligent summaries. The application provides two specialized analysis modes:

- **Educational Mode** for students, researchers, and learners
- **Business Mode** for professionals, managers, and project teams

The program supports TXT, DOCX, and PDF documents and generates structured outputs tailored to the user's needs.

---

## Features

### Document Support
- TXT document processing
- Microsoft Word (DOCX) document processing
- PDF document processing
- Automatic file validation

### Educational Mode
Designed for learning and academic use.

Generates:
- Summary of document content
- Key concepts
- Important definitions
- Optional study guide with 10 questions and answers

### Business Mode
Designed for meetings, reports, and business documentation.

Generates:
- Executive summary
- Key points
- Decisions identified in the document
- Responsibilities and ownership
- Optional action item extraction

### Summary Customization
Users can select the level of detail:
- Short
- Medium
- Detailed

### User Interface Features
- Simple Tkinter graphical interface
- File browser for document selection
- Results viewer with scrolling support
- Save generated summaries to text files
- Clear results functionality
- Status messaging throughout processing
- Settings dialog for Gemini API configuration

---

## Screenshots

### Main Application Window
<img width="781" height="600" alt="image" src="https://github.com/user-attachments/assets/e7228574-9bcc-41c2-a44a-8bf8fe41a91b" />


### Settings Dialog
Soon to update

### Example Generated Output
<img width="774" height="593" alt="image" src="https://github.com/user-attachments/assets/ea2e652e-d922-4a4e-8392-ca356688dc7d" />


---

## Technologies Used

- Python 3.x
- Tkinter
- Google Gemini API
- PyPDF2
- python-docx

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AISA.git
cd AISA
```

### 2. Install Dependencies

```bash
pip install google-genai
pip install PyPDF2
pip install python-docx
```

Alternatively:

```bash
pip install google-genai PyPDF2 python-docx
```

---

## Obtaining a Gemini API Key

AISA uses Google's Gemini models.

1. Visit: https://aistudio.google.com/
2. Create or sign in to your Google account
3. Generate an API key
4. Copy the key for use in AISA

---

## Running the Application

Run:

```bash
python AISA.py
```

When the application launches:

1. Click **Settings**
2. Enter your Gemini API key
3. Select a Gemini model
4. Save settings
5. Select a document
6. Choose analysis options
7. Click **Generate Summary**

---

## How It Works

### Step 1: Document Processing

AISA reads the selected file and extracts text from:

- TXT files using Python file handling
- DOCX files using python-docx
- PDF files using PyPDF2

### Step 2: Prompt Generation

The application creates a custom AI prompt based on:

- Selected analysis mode
- Summary length
- Additional options selected

### Step 3: AI Analysis

The document content is submitted to Google's Gemini model for processing.

### Step 4: Results Display

The generated analysis is displayed in the application window and can be exported as a text file.

---

## Example Educational Output

```
SUMMARY

A concise overview of the document.

KEY CONCEPTS

- Concept 1
- Concept 2
- Concept 3

DEFINITIONS

- Definition 1
- Definition 2

STUDY GUIDE

1. Question?
   Answer

2. Question?
   Answer
```

---

## Example Business Output

```
EXECUTIVE SUMMARY

Overview of the document.

KEY POINTS

- Key point 1
- Key point 2

DECISIONS

- Decision 1
- Decision 2

RESPONSIBILITIES

- Person A: Task
- Person B: Task

ACTION ITEMS

- Follow-up task
- Assigned responsibility
```

---

## Error Handling

The application includes validation and error handling for:

- Missing document selection
- Unsupported file formats
- Missing API credentials
- Invalid file paths
- Document processing failures
- API communication failures
- File save errors

The Gemini connection process also includes automatic retry logic for temporary service availability issues.

---

## Current Limitations

- Requires an internet connection
- Requires a Gemini API key
- Supports only TXT, DOCX, and PDF files
- Very large documents may be truncated before processing
- Outputs are generated entirely by the selected AI model and may require user review

---

## Future Enhancements

Potential improvements include:

- Support for additional file formats
- Batch document processing
- Multiple export formats
- Local AI model support
- Document comparison capabilities
- Enhanced analytics and visualization
- Secure encrypted API key storage
- Dark mode interface

---

## Educational Use Cases

### 1. Lecture Notes Review
Students can upload lecture notes and automatically generate summaries, key concepts, and study questions.

### 2. Research Article Analysis
Researchers can quickly extract important findings and definitions from academic papers.

### 3. Exam Preparation
Students can convert large study materials into condensed review guides.

---

## Business Use Cases

### 1. Meeting Minutes Analysis
Extract decisions, responsibilities, and action items from meeting notes.

### 2. Project Documentation Review
Create executive summaries of project reports and status updates.

### 3. Policy and Procedure Review
Quickly summarize lengthy business documents and identify key responsibilities.

---

## Author

Lisa Evans

Management Information Systems Student  
Central Connecticut State University

---

## Disclaimer

This project was developed as an educational prototype to demonstrate the application of artificial intelligence, natural language processing, document analysis, and desktop application development using Python and Google's Gemini API.

Users should review all generated content before relying on it for academic, business, or professional purposes.
