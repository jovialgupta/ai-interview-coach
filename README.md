# AI Interview Coach

An AI-powered technical interview platform that turns a candidate's resume into a personalized interview, grounding questions in the candidate's actual projects, skills, and technical background.

## Live Demo

**[Try AI Interview Coach](https://ai-interview-coach-3-d8v7.onrender.com/)**

---

## Why This Project

Most interview preparation platforms rely on predefined question banks. This means candidates with very different technical backgrounds can end up receiving similar questions.

AI Interview Coach explores a different approach:

**Use the candidate's own resume as the foundation for the interview.**

The system extracts projects, technologies, skills, and technical context from the resume and uses this information to generate questions relevant to what the candidate has actually built.

The candidate's responses can then provide additional context for subsequent questions, allowing the interview to explore specific technical decisions and answers in greater depth.

---

## Features

### Resume-Grounded Question Generation

The candidate uploads their resume, and Gemini extracts relevant technical information such as:

- Projects
- Technologies
- Technical skills
- Relevant experience

This information is used to generate personalized interview questions.

### Project-Based Technical Questions

Questions are grounded in the candidate's actual projects and technical background instead of being selected from a static question bank.

### Adaptive Follow-Up Questions

The interview can use the candidate's previous response as additional context when generating the next question.

This allows the system to probe a specific answer in greater depth rather than simply moving through a predetermined sequence.

### Structured Response Evaluation

Candidate responses are evaluated across three dimensions:

- Specificity
- Structure
- Technical depth

The system produces structured evaluation rather than returning only a single score.

### Voice-Based Answers

Candidates can answer questions using voice input.

The voice response is transcribed and cleaned before being evaluated and stored.

### Session-Aware Repetition Prevention

Previously asked questions and interview context are tracked within the session to reduce unnecessary repetition.

### Persistent Interview History

Interview sessions and responses are stored in PostgreSQL, allowing previous sessions to be retrieved and reviewed later.

---

## How to Use

The deployed application can be used directly without any installation.

### 1. Upload Your Resume

Upload your resume to provide the application with your technical background, projects, skills, and experience.

### 2. Resume Processing

The system processes the resume and extracts relevant technical information using Gemini.

### 3. Start the Interview

The extracted information is used to generate questions relevant to your resume and projects.

### 4. Answer the Questions

Answer the generated questions using either:

- Text input
- Voice input

For voice responses, the application transcribes and cleans the response before processing it.

### 5. Continue the Interview

The system evaluates your response and uses the interview context to determine the next question.

If an answer contains an area worth exploring further, the system can generate a follow-up question based on that response.

### 6. Review Interview History

Completed interview sessions and responses are persisted and can be reviewed later.

---

## AI Workflow

Gemini is used at multiple stages of the interview pipeline.

```text
                     Candidate Resume
                            |
                            v
                    Resume Processing
                            |
                            v
                  Technical Context Extracted
                            |
                            v
                    Question Generation
                            |
                            v
                     Interview Question
                            |
                            v
                      Candidate Answer
                       /            \
                      /              \
               Text Input        Voice Input
                    |                 |
                    |                 v
                    |           Speech-to-Text
                    |                 |
                    |                 v
                    |          Transcript Cleaning
                    |                 |
                    +--------+--------+
                             |
                             v
                    Candidate Response
                             |
                             v
                    Response Evaluation
                             |
                             v
                 Specificity / Structure /
                    Technical Depth
                             |
                             v
                  Next Question / Follow-Up
                             |
                             v
                    Interview History
                             |
                             v
                         PostgreSQL
```

---

## How the AI Works

### Resume Processing

Gemini is used to extract relevant technical context from the candidate's resume.

This provides the foundation for generating questions that are relevant to the candidate's actual background.

### Question Generation

The extracted resume information is used to generate technical questions based on the candidate's projects, technologies, and skills.

### Response Evaluation

Candidate responses are evaluated across:

- Specificity
- Structure
- Technical depth

### Follow-Up Generation

When appropriate, the candidate's previous answer and accumulated interview context are provided to the generation process.

This allows the system to explore a candidate's response further instead of treating every question as an isolated interaction.

### Repetition Prevention

Previously asked questions and interview context are tracked within the session so that the system can avoid unnecessarily repeating topics that have already been covered.

---

## Voice Input

The application supports voice-based interview responses.

The voice processing pipeline is:

```text
Candidate speaks
       |
       v
Voice Recording
       |
       v
Speech-to-Text
       |
       v
Transcript
       |
       v
Filler-Word Cleaning
       |
       v
Response Evaluation
       |
       v
PostgreSQL
```

The cleaned transcript is used for evaluation and stored as the candidate's response.

---

## System Architecture

```text
┌──────────────────────────────┐
│             User             │
│     Resume / Text / Voice    │
└──────────────┬───────────────┘
               |
               v
┌──────────────────────────────┐
│          Frontend            │
│       React + TypeScript     │
└──────────────┬───────────────┘
               |
               | REST API
               v
┌──────────────────────────────┐
│           Backend            │
│            FastAPI           │
└──────────────┬───────────────┘
               |
        ┌──────┴───────┐
        v              v
┌──────────────┐ ┌──────────────┐
│  Gemini API  │ │  PostgreSQL  │
│              │ │   Database   │
└──────────────┘ └──────────────┘
```

---

## Technologies Used

| Component | Technology |
| --------- | ---------- |
| Frontend | React, TypeScript |
| Backend | Python, FastAPI |
| AI | Google Gemini API |
| Database | PostgreSQL |
| API | REST |

---

## Database

PostgreSQL is used to persist interview sessions, questions, candidate responses, evaluations, and interview history.

The application uses a **5-table relational database model**.

The database allows interview sessions to remain persistent and retrievable after the live interview has ended.

---

## API Documentation

The backend exposes **15 REST API endpoints** supporting the application's interview workflow.

These endpoints handle functionality including:

- Authentication
- Resume processing
- Interview session management
- Question generation
- Answer submission
- Response evaluation
- Follow-up generation
- Interview history

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| POST | `/api/auth/signup` | Create a new user account |
| POST | `/api/auth/login` | Authenticate a user |
| GET | `/api/me` | Get the current user's information |
| GET | `/api/resume` | Retrieve the user's saved resume |
| POST | `/api/resume/upload` | Upload a resume |
| POST | `/api/resume/paste` | Submit resume content as text |
| GET | `/api/sessions` | List the user's interview sessions |
| POST | `/api/sessions` | Create a new interview session |
| POST | `/api/sessions/{session_id}/next` | Generate the next interview question |
| POST | `/api/sessions/{session_id}/finish` | Finish an interview session |
| GET | `/api/sessions/{session_id}` | Retrieve a specific interview session |
| POST | `/api/attempts` | Submit a candidate response |
| POST | `/api/attempts/{attempt_id}/rescore` | Re-evaluate an existing response |
| GET | `/api/history` | Retrieve interview history |

### Interactive API Documentation

**[Swagger UI](https://ai-interview-coach-2-cmwv.onrender.com/docs)**

---

## Project Structure

```text
ai-interview-coach/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── deps.py
│   │   ├── llm.py
│   │   ├── main.py
│   │   ├── prompts.py
│   │   ├── schemas.py
│   │   └── security.py
│   │
│   ├── migrations/
│   ├── scripts/
│   │   ├── migrate.py
│   │   └── variance.py
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── .gitignore
│   ├── .oxlintrc.json
│   ├── README.md
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── tsconfig.app.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── vite.config.ts
│
└── .gitignore
```

---

## Screenshots

### Resume Upload

![Resume Upload](https://github.com/user-attachments/assets/017ff76a-7398-4a69-a58a-19a2bf0ca373)

### Interview Session

![Interview Session](https://github.com/user-attachments/assets/f9e0d394-6914-4391-8b2b-efe16dd4c9c5)

### Response Evaluation

![Response Evaluation](https://github.com/user-attachments/assets/52d5d8d0-c85d-4321-b992-0ad947f0472d)

### Interview History

![Interview History](https://github.com/user-attachments/assets/6dc3a8ea-5fda-495f-a129-1fa82d99d18b)

---

## Local Development

The application is deployed and can be used directly through the [Live Demo](https://ai-interview-coach-3-d8v7.onrender.com/).

For developers who want to run the project locally, the backend requires a Gemini API key and a PostgreSQL database. These are configured through environment variables and are not included in the repository.

---

## Engineering Challenges

### Resume-to-Interview Context

A key challenge was converting unstructured resume information into useful technical context that could be used for personalized interview generation.

### Maintaining Question Relevance

The generated questions need to remain grounded in the candidate's actual projects and technologies rather than becoming generic interview questions.

### Preventing Repetition

As the interview progresses, previously asked questions and session context are tracked so that the system avoids repeatedly covering the same ground.

### Voice Response Processing

Voice answers introduce transcription noise, including filler words. Cleaning the transcript before evaluation helps ensure that the stored response focuses on the candidate's actual answer.

### Persistent Interview Sessions

Interview information needs to remain available after a session ends. PostgreSQL provides structured persistence for interview sessions, questions, responses, and evaluations.

---

## Project Status

**Completed and Deployed**

The current implementation includes:

- Resume-grounded question generation
- Adaptive interview questioning
- Structured response evaluation
- Voice input and transcript cleaning
- Session-aware repetition prevention
- Persistent interview history
- 15 REST API endpoints
- 5-table PostgreSQL database
