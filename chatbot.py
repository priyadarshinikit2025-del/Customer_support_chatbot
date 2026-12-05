"""
chatbot.py
----------
Backend logic for CampusAssist AI – Intelligent College Customer Support Chatbot.

This module:
1. Loads the GEMINI_API_KEY safely from the .env file using python-dotenv.
2. Reads the college FAQ knowledge base from faq_data.json.
3. Sends the user's question, recent conversation context, and FAQ data
   to the Google Gemini API using the official google-genai SDK.
4. Handles empty inputs, missing/invalid API keys, API errors, and network issues.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

# Paths and model configuration
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_FAQ_PATH = BASE_DIR / "faq_data.json"
ENV_PATH = BASE_DIR / ".env"
MODEL_NAME = "gemini-2.5-flash"

# Standard fallback responses required by the project specification
FALLBACK_COLLEGE_MESSAGE = (
    "Sorry, I don't have that information. "
    "Please contact the college administration for further assistance."
)
FALLBACK_OFF_TOPIC_MESSAGE = (
    "Sorry, I don't have that information. "
    "I can help you with college-related questions."
)

PLACEHOLDER_KEY = "your_gemini_api_key_here"


def get_api_key() -> str | None:
    """
    Load the Gemini API key from the .env file or environment variables.
    Returns None if the key is missing or still set to the placeholder value.
    """
    load_dotenv(dotenv_path=ENV_PATH, override=False)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == PLACEHOLDER_KEY:
        return None
    return api_key


def load_faq_data(faq_path: Path = DEFAULT_FAQ_PATH) -> dict:
    """
    Read and parse the JSON file containing college overview and FAQ items.
    """
    if not faq_path.exists():
        raise FileNotFoundError(f"FAQ data file not found at: {faq_path}")

    with open(faq_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or "faqs" not in data:
        raise ValueError("Invalid FAQ JSON format: expected a 'faqs' list.")

    return data


def format_faq_context(faq_data: dict) -> str:
    """
    Convert the structured JSON FAQ data into clean plain text so the
    Gemini model can easily read and reference it.
    """
    lines = []
    college_name = faq_data.get("college_name", "Demo College")
    lines.append(f"College Name: {college_name}")

    overview = faq_data.get("college_overview", {})
    if overview:
        lines.append("\n--- College Overview ---")
        for key, value in overview.items():
            label = key.replace("_", " ").title()
            lines.append(f"{label}: {value}")

    faqs = faq_data.get("faqs", [])
    lines.append("\n--- Frequently Asked Questions (FAQs) ---")
    for item in faqs:
        category = item.get("category", "General")
        question = item.get("question", "")
        answer = item.get("answer", "")
        lines.append(f"[{category}] Q: {question}\nA: {answer}\n")

    return "\n".join(lines)


def build_system_instruction(faq_context: str) -> str:
    """
    Create strict instructions telling Gemini how to behave as CampusAssist AI.
    """
    return f"""You are CampusAssist AI, a polite and helpful college customer support chatbot.

Follow these rules strictly:
1. Answer ONLY using the College Overview and FAQ Knowledge Base provided below.
2. Keep your answers clear, friendly, concise, and easy for students, parents, and visitors to understand.
3. If the user sends a simple greeting (like "hi", "hello", "good morning", "thanks"), respond warmly and let them know you can help with college-related questions.
4. NEVER invent or guess college fees, admission dates, cutoffs, phone numbers, email addresses, or policies that are not written in the knowledge base.
5. If the user asks a college-related question whose answer is NOT in the knowledge base, reply with exactly:
   "{FALLBACK_COLLEGE_MESSAGE}"
6. If the user asks a question completely unrelated to college (such as weather, sports, movies, coding homework, or general trivia), reply with exactly:
   "{FALLBACK_OFF_TOPIC_MESSAGE}"

=== KNOWLEDGE BASE START ===
{faq_context}
=== KNOWLEDGE BASE END ==="""


def format_chat_history(chat_history: list[dict] | None, max_messages: int = 6) -> str:
    """
    Format the most recent chat turns as simple text context so follow-up
    questions work naturally within a conversation.
    """
    if not chat_history:
        return ""

    recent_messages = chat_history[-max_messages:]
    formatted = []
    for msg in recent_messages:
        role = "User" if msg.get("role") == "user" else "Chatbot"
        content = str(msg.get("content", "")).strip()
        if content:
            formatted.append(f"{role}: {content}")

    return "\n".join(formatted)


def get_chatbot_response(
    user_message: str,
    chat_history: list[dict] | None = None,
    faq_data: dict | None = None,
) -> tuple[str, bool]:
    """
    Generate a chatbot response for the given user message.

    Returns:
        tuple[str, bool]: (response_text, is_error)
        - is_error is True when configuration, input validation, or API/network
          errors prevented a normal AI response.
    """
    # 1. Validate that the user actually typed something
    if not user_message or not user_message.strip():
        return ("Please enter a question so I can help you.", True)

    cleaned_message = user_message.strip()

    # 2. Load the FAQ knowledge base if it was not passed in
    try:
        if faq_data is None:
            faq_data = load_faq_data()
        faq_context = format_faq_context(faq_data)
    except FileNotFoundError:
        return (
            "The FAQ knowledge base file (faq_data.json) is missing. "
            "Please make sure it exists in the project folder.",
            True,
        )
    except (json.JSONDecodeError, ValueError) as exc:
        return (
            f"Could not read the FAQ knowledge base (faq_data.json): {exc}",
            True,
        )

    # 3. Check for a configured Gemini API key
    api_key = get_api_key()
    if not api_key:
        return (
            "Gemini API key is missing or not configured. "
            "Please add your valid GEMINI_API_KEY to the .env file and restart the app.",
            True,
        )

    # 4. Build the prompt with recent conversation history
    history_text = format_chat_history(chat_history)
    if history_text:
        prompt_contents = (
            f"Recent Conversation:\n{history_text}\n\n"
            f"Current User Question: {cleaned_message}"
        )
    else:
        prompt_contents = f"Current User Question: {cleaned_message}"

    # 5. Call the Google Gemini API and handle possible errors gracefully
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt_contents,
            config=types.GenerateContentConfig(
                system_instruction=build_system_instruction(faq_context),
                temperature=0.2,
                max_output_tokens=400,
            ),
        )

        reply_text = (response.text or "").strip()
        if not reply_text:
            return (FALLBACK_COLLEGE_MESSAGE, False)
        return (reply_text, False)

    except errors.ClientError as exc:
        status_code = getattr(exc, "code", None)
        error_text = str(exc).upper()

        if status_code in (401, 403) or "API_KEY_INVALID" in error_text or "API KEY" in error_text:
            return (
                "Your Gemini API key appears to be invalid or unauthorized. "
                "Please double-check GEMINI_API_KEY in your .env file.",
                True,
            )
        if status_code == 429:
            return (
                "The Gemini API free-tier rate limit was reached. "
                "Please wait a few seconds and try again.",
                True,
            )
        return (
            f"The Gemini API rejected the request (status {status_code}). "
            "Please check your configuration and try again.",
            True,
        )

    except errors.ServerError:
        return (
            "The Gemini AI service is temporarily busy or unavailable. "
            "Please try again in a moment.",
            True,
        )

    except errors.APIError:
        return (
            "An error occurred while communicating with the Gemini API. "
            "Please try again shortly.",
            True,
        )

    except (ConnectionError, TimeoutError, OSError):
        return (
            "Unable to connect to the Gemini API. "
            "Please check your internet connection and try again.",
            True,
        )

    except Exception:
        return (
            "An unexpected error occurred while generating a response. "
            "Please try again.",
            True,
        )
