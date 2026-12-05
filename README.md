# CampusAssist AI – Intelligent College Customer Support Chatbot

**Academic Assignment:** Task 2 – Model or API Integration  
**Target Domain:** College Student, Parent & Visitor Support

---

## 1. Project Description

**CampusAssist AI** is a beginner-friendly, AI-powered college customer support chatbot built with **Python**, **Streamlit**, and the **Google Gemini API** (`google-genai` SDK). It reads a structured JSON knowledge base (`faq_data.json`) and generates clear, polite, natural-language answers to common college inquiries while strictly avoiding fabricated information.

---

## 2. Problem Statement

Students, parents, and campus visitors frequently ask repetitive questions about admissions, available courses, fee structures, scholarships, examination schedules, working hours, hostel facilities, library services, transportation, and placements. Manually answering every routine query takes significant administrative time, while static FAQ pages can be slow to search. An AI-powered FAQ chatbot solves this by providing instant, conversational responses grounded in verified institutional data.

---

## 3. Objectives

- Integrate an existing Large Language Model API (**Google Gemini API**) into a Python web application.
- Ground chatbot responses in a local **JSON FAQ knowledge base** (`faq_data.json`) so the model never invents college policies, fees, dates, or contact details.
- Provide an intuitive, responsive **blue-and-white Streamlit UI** with conversation history, quick question suggestions, college overview details, and searchable FAQs.
- Securely manage API credentials using environment variables (`.env`) and `.gitignore`.
- Handle missing/invalid API keys, rate limits, empty inputs, and network issues gracefully.

---

## 4. Key Features

- **Interactive Conversational Chat:** Ask questions in natural language and receive instant responses with session-level conversation memory.
- **FAQ-Grounded AI Responses:** Uses `gemini-2.5-flash` with strict system instructions to answer only from `faq_data.json`, returning a clear fallback message when information is unavailable.
- **Quick Question Suggestions:** One-click sample prompts for common queries (courses, admissions, working hours, hostel, scholarships).
- **Three Organized Tabs:**
  - **Chatbot:** Conversational interface, quick suggestions, and **Clear Chat** button.
  - **College Information:** Overview of college hours, address, emails, phone placeholder, and supported topics.
  - **FAQs:** Category filter and keyword search across all FAQ entries.
- **Error Handling & Input Validation:** Safely handles empty/whitespace messages, missing or invalid API keys, API rate limits, and connection errors.

---

## 5. Technologies Used

- **Programming Language:** Python 3.10+
- **Frontend Framework:** Streamlit
- **AI Model & SDK:** Google Gemini API (`gemini-2.5-flash` via the official `google-genai` Python SDK)
- **Knowledge Base Storage:** JSON (`faq_data.json`)
- **Environment Management:** `python-dotenv`

---

## 6. Project Folder Structure

```text
CampusAssist-AI/
│
├── app.py               # Streamlit web user interface (tabs, chat UI, theme, quick prompts)
├── chatbot.py           # Backend logic (loads .env & FAQs, calls Gemini API, handles errors)
├── faq_data.json        # Sample college FAQ knowledge base (easy to customize)
├── requirements.txt     # Python package dependencies
├── .env                 # Local secret file holding your GEMINI_API_KEY (ignored by Git)
├── .env.example         # Safe template showing required environment variables for GitHub
├── .gitignore           # Prevents .env, __pycache__, and virtual environments from being committed
└── README.md            # Project documentation and setup guide
```

---

## 7. Installation Instructions

### Step 1: Clone or Open the Project Folder
```bash
cd CampusAssist-AI
```

### Step 2: Create and Activate a Virtual Environment (Recommended)

**On Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**On macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Required Packages
```bash
pip install -r requirements.txt
```

---

## 8. Gemini API Setup (Free Tier)

1. Visit **Google AI Studio**: https://aistudio.google.com/
2. Sign in with your Google account and click **Get API key** -> **Create API key**.
3. Copy your API key.
4. Open the `.env` file in the `CampusAssist-AI` folder (or copy `.env.example` to `.env`):
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```
5. Save `.env`.

> **Security Note:** Never hardcode your API key inside `app.py` or `chatbot.py`, and never commit `.env` to GitHub. `.gitignore` is already configured to exclude `.env`.

---

## 9. How to Run the Application

Inside the `CampusAssist-AI` directory, run:

```bash
streamlit run app.py
```

Streamlit will start a local web server and open the app in your browser (typically at `http://localhost:8501`).

### Customizing the Knowledge Base
All entries in `faq_data.json` are clearly marked as **demonstration data**. To adapt the chatbot to your own college:
1. Open `faq_data.json`.
2. Update `college_name` and `college_overview` (hours, email, phone, address).
3. Edit or add entries inside the `faqs` list with your college's verified `category`, `question`, and `answer`.

---

## 10. Example Inputs and Outputs

Below are representative interactions showing how CampusAssist AI responds using `faq_data.json`:

1. **Course Inquiry (FAQ Match)**
   - **User:** `What courses are available?`
   - **Chatbot:** `Our college offers undergraduate (B.Tech in Information Technology, Computer Science and Engineering, Electronics and Communication Engineering, and Mechanical Engineering) and postgraduate (M.Tech and MBA) programs. Please refer to the College Information section or contact the admissions office for the verified course list.`

2. **Admission Inquiry (FAQ Match)**
   - **User:** `How can I apply for admission?`
   - **Chatbot:** `You can apply through the college admission portal by submitting the online application form, academic mark sheets, transfer certificate, and identity proof, or by visiting the campus admissions office. Please contact the admissions office for the latest verified application procedure and deadlines.`

3. **Hostel Inquiry (FAQ Match)**
   - **User:** `Is hostel accommodation available?`
   - **Chatbot:** `Separate hostel accommodation for boys and girls is available on campus with furnished rooms, dining mess facilities, Wi-Fi, and 24/7 security. Please contact the college administration or hostel warden office for verified seat availability and hostel fees.`

4. **Off-Topic Question (Out-of-Scope Fallback)**
   - **User:** `What is the weather tomorrow?`
   - **Chatbot:** `Sorry, I don't have that information. I can help you with college-related questions.`

5. **Unavailable College Policy / Unlisted Detail (Knowledge-Base Fallback)**
   - **User:** `What is the exact bus fee for Route 7?`
   - **Chatbot:** `Sorry, I don't have that information. Please contact the college administration for further assistance.`

6. **Empty / Whitespace Input**
   - **User:** *(blank spaces)*
   - **Chatbot / UI Warning:** `Please enter a question so I can help you.`

---

## 11. GitHub Submission Instructions

1. **Check that `.env` is ignored before committing:**
   ```bash
   git init
   git status
   ```
   Confirm that `.env` does **not** appear in the tracked/untracked list (only `.env.example` should appear).

2. **Stage and commit your files:**
   ```bash
   git add .
   git commit -m "Initial commit: CampusAssist AI College Support Chatbot"
   ```

3. **Create a new repository on GitHub** (e.g., `CampusAssist-AI`), without initializing a duplicate README if you already have one locally.

4. **Push to GitHub:**
   ```bash
   git branch -M main
   git remote add origin https://github.com/<your-username>/CampusAssist-AI.git
   git push -u origin main
   ```

---

## 12. Future Enhancements

- Add semantic/vector search (RAG) for larger college handbooks and PDF brochures.
- Support multiple languages (English + regional languages) for parents and visitors.
- Add an admin panel to add or edit FAQs directly from the browser.
- Integrate feedback buttons (thumbs up/down) to track helpfulness and unanswered questions.
