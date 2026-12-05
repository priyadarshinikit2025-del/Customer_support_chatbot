"""
app.py
------
Streamlit web interface for CampusAssist AI – Intelligent College Customer Support Chatbot.

Features:
- Clean blue-and-white college theme
- Three organized tabs: Chatbot, College Information, and FAQs
- Quick question suggestion buttons
- Session-based conversation history with Clear Chat option
- Graceful handling of missing FAQ data, empty messages, and API errors
"""

import json
import streamlit as st

from chatbot import get_api_key, get_chatbot_response, load_faq_data

# Page setup (must be the first Streamlit command)
st.set_page_config(
    page_title="CampusAssist AI – College Support Chatbot",
    page_icon="🎓",
    layout="wide",
)

WELCOME_MESSAGE = (
    "Hello! Welcome to **CampusAssist AI**. "
    "I can help students, parents, and visitors with questions about college "
    "admissions, courses, fees, scholarships, exams, timings, library, hostel, "
    "transportation, placements, and campus facilities.\n\n"
    "Type your question below or click one of the **Quick Question Suggestions** to begin!"
)

QUICK_QUESTIONS = [
    "What courses are available?",
    "How can I apply for admission?",
    "What are the college working hours?",
    "Is hostel accommodation available?",
    "What scholarship options are available?",
]


def apply_custom_theme() -> None:
    """Apply a clean blue-and-white college theme using lightweight CSS."""
    st.markdown(
        """
        <style>
            .stApp {
                background-color: #FFFFFF;
                color: #1E293B;
            }
            .college-header {
                background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
                color: #FFFFFF;
                padding: 1.5rem 2rem;
                border-radius: 12px;
                margin-bottom: 1.25rem;
                box-shadow: 0 4px 12px rgba(30, 58, 138, 0.15);
            }
            .college-header h1 {
                margin: 0;
                font-size: 1.85rem;
                font-weight: 700;
                color: #FFFFFF;
            }
            .college-header p {
                margin: 0.45rem 0 0 0;
                font-size: 1rem;
                color: #DBEAFE;
            }
            .info-card {
                background-color: #F8FAFC;
                border: 1px solid #BFDBFE;
                border-left: 4px solid #2563EB;
                border-radius: 8px;
                padding: 1rem 1.25rem;
                margin-bottom: 0.85rem;
            }
            .info-card h4 {
                margin: 0 0 0.35rem 0;
                color: #1E3A8A;
                font-size: 1rem;
            }
            .info-card p {
                margin: 0;
                color: #334155;
                font-size: 0.95rem;
            }
            div.stButton > button {
                border-radius: 8px;
                border: 1px solid #BFDBFE;
                background-color: #EFF6FF;
                color: #1E3A8A;
                font-weight: 500;
            }
            div.stButton > button:hover {
                background-color: #2563EB;
                color: #FFFFFF;
                border-color: #2563EB;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_session_state() -> None:
    """Initialize chat history and helper state variables once per session."""
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": WELCOME_MESSAGE, "is_error": False}
        ]
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None


def clear_chat_history() -> None:
    """Reset the conversation back to the welcome message."""
    st.session_state.messages = [
        {"role": "assistant", "content": WELCOME_MESSAGE, "is_error": False}
    ]
    st.session_state.pending_prompt = None


def handle_user_question(user_text: str, faq_data: dict | None) -> bool:
    """
    Validate input, call the chatbot backend, and append messages to history.
    Returns True if chat history was updated and the UI should rerun.
    """
    if not user_text or not user_text.strip():
        st.warning("Please enter a question so I can help you.")
        return False

    cleaned_question = user_text.strip()

    # Pass prior messages (excluding error banners) as short conversation context
    prior_history = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in st.session_state.messages
        if not msg.get("is_error", False)
    ]

    st.session_state.messages.append(
        {"role": "user", "content": cleaned_question, "is_error": False}
    )

    with st.spinner("Thinking..."):
        reply_text, is_error = get_chatbot_response(
            user_message=cleaned_question,
            chat_history=prior_history,
            faq_data=faq_data,
        )

    st.session_state.messages.append(
        {"role": "assistant", "content": reply_text, "is_error": is_error}
    )
    return True


def render_sidebar(faq_data: dict | None) -> None:
    """Render sidebar with safe API status, project details, and Clear Chat."""
    with st.sidebar:
        st.markdown("### 🎓 CampusAssist AI")
        st.caption("Task 2 – Model or API Integration")

        # Show safe configuration status without ever displaying the key
        if get_api_key():
            st.success("Gemini API Key: Configured")
        else:
            st.warning(
                "Gemini API Key: Not configured. "
                "Add your key to `.env` to enable live AI responses."
            )

        if faq_data:
            faq_count = len(faq_data.get("faqs", []))
            st.info(f"Knowledge Base: {faq_count} FAQs loaded")
        else:
            st.error("Knowledge Base: Could not load `faq_data.json`")

        st.divider()
        st.markdown(
            "**How to use:**\n"
            "1. Type a college question in the chat box.\n"
            "2. Or click a Quick Question Suggestion.\n"
            "3. Explore **College Information** and **FAQs** tabs anytime."
        )

        st.divider()
        if st.button("🗑️ Clear Chat", use_container_width=True, key="sidebar_clear"):
            clear_chat_history()
            st.rerun()


def render_chatbot_tab(faq_data: dict | None) -> None:
    """Render the interactive chat section, quick suggestions, and Clear button."""
    col_title, col_clear = st.columns([4, 1])
    with col_title:
        st.subheader("💬 Ask CampusAssist AI")
    with col_clear:
        if st.button("🗑️ Clear Chat", use_container_width=True, key="main_clear"):
            clear_chat_history()
            st.rerun()

    st.markdown("**Quick Question Suggestions:**")
    suggestion_cols = st.columns(len(QUICK_QUESTIONS))
    for index, question in enumerate(QUICK_QUESTIONS):
        with suggestion_cols[index]:
            if st.button(question, key=f"quick_{index}", use_container_width=True):
                st.session_state.pending_prompt = question

    st.divider()

    # Display conversation history
    chat_container = st.container(height=420, border=True)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                if msg.get("is_error"):
                    st.warning(msg["content"])
                else:
                    st.markdown(msg["content"])

    # Handle either a clicked suggestion or typed chat input
    typed_prompt = st.chat_input("Ask a question about admissions, courses, hostel, fees...")

    if st.session_state.pending_prompt is not None:
        selected_question = st.session_state.pending_prompt
        st.session_state.pending_prompt = None
        if handle_user_question(selected_question, faq_data):
            st.rerun()
    elif typed_prompt is not None:
        if handle_user_question(typed_prompt, faq_data):
            st.rerun()


def render_college_info_tab(faq_data: dict | None) -> None:
    """Render structured college overview information from faq_data.json."""
    st.subheader("🏫 College Information")

    if not faq_data:
        st.error("Unable to load college information from `faq_data.json`.")
        return

    demo_notice = faq_data.get("demo_notice")
    if demo_notice:
        st.info(f"ℹ️ **Demo Notice:** {demo_notice}")

    college_name = faq_data.get("college_name", "Demo College")
    overview = faq_data.get("college_overview", {})

    st.markdown(f"### {college_name}")
    if overview.get("about"):
        st.write(overview["about"])

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="info-card">
                <h4>🕒 Working Hours</h4>
                <p>{overview.get("working_hours", "Not specified")}</p>
            </div>
            <div class="info-card">
                <h4>📍 Campus Address</h4>
                <p>{overview.get("campus_address", "Not specified")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="info-card">
                <h4>📧 Contact Emails</h4>
                <p>General: {overview.get("contact_email", "Not specified")}<br>
                   Admissions: {overview.get("admissions_email", "Not specified")}</p>
            </div>
            <div class="info-card">
                <h4>📞 Helpline Phone</h4>
                <p>{overview.get("contact_phone", "Not specified")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### 📌 Covered Support Topics")
    categories = sorted({item.get("category", "General") for item in faq_data.get("faqs", [])})
    st.write(", ".join(categories))


def render_faqs_tab(faq_data: dict | None) -> None:
    """Render searchable and category-filterable college FAQs."""
    st.subheader("📚 Frequently Asked Questions (Knowledge Base)")

    if not faq_data:
        st.error("Unable to load FAQs from `faq_data.json`.")
        return

    faqs = faq_data.get("faqs", [])
    categories = ["All"] + sorted({item.get("category", "General") for item in faqs})

    col_filter, col_search = st.columns([1, 2])
    with col_filter:
        selected_category = st.selectbox("Filter by Category", categories)
    with col_search:
        search_keyword = st.text_input("Search FAQs", placeholder="Type a keyword like hostel, library, fee...")

    filtered_faqs = []
    for item in faqs:
        matches_category = (
            selected_category == "All" or item.get("category") == selected_category
        )
        keyword = search_keyword.strip().lower()
        matches_search = (
            not keyword
            or keyword in item.get("question", "").lower()
            or keyword in item.get("answer", "").lower()
        )
        if matches_category and matches_search:
            filtered_faqs.append(item)

    st.caption(f"Showing {len(filtered_faqs)} of {len(faqs)} FAQs")

    if not filtered_faqs:
        st.info("No matching FAQs found. Try another category or keyword.")
        return

    for item in filtered_faqs:
        category = item.get("category", "General")
        question = item.get("question", "")
        answer = item.get("answer", "")
        with st.expander(f"[{category}] {question}"):
            st.write(answer)


def main() -> None:
    """Main entry point for the Streamlit application."""
    apply_custom_theme()
    initialize_session_state()

    # Load FAQ knowledge base once per rerun with safe error handling
    faq_data = None
    faq_load_error = None
    try:
        faq_data = load_faq_data()
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        faq_load_error = str(exc)

    # Header banner
    st.markdown(
        """
        <div class="college-header">
            <h1>🎓 CampusAssist AI – Intelligent College Customer Support Chatbot</h1>
            <p>Instant, FAQ-grounded answers for students, parents, and visitors powered by Google Gemini &amp; Streamlit.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if faq_load_error:
        st.error(f"Knowledge Base Error: {faq_load_error}")

    render_sidebar(faq_data)

    tab_chat, tab_info, tab_faqs = st.tabs(
        ["💬 Chatbot", "🏫 College Information", "📚 FAQs"]
    )
    with tab_chat:
        render_chatbot_tab(faq_data)
    with tab_info:
        render_college_info_tab(faq_data)
    with tab_faqs:
        render_faqs_tab(faq_data)


if __name__ == "__main__":
    main()
