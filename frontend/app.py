
import os
import uuid
from pathlib import Path

import requests
import streamlit as st

# ============================================================
# CONFIGURATION
# ============================================================

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent

# Save your original logo at:
# sentinal-ai/assets/sentinal_logo.png

LOGO_PATH = PROJECT_DIR / "assets" / "sentinal_logo.png"

if not LOGO_PATH.exists():
    LOGO_PATH = None

st.set_page_config(
    page_title="SENTINAL AI",
    page_icon=str(LOGO_PATH) if LOGO_PATH else "S",
    layout="wide",
    initial_sidebar_state="expanded",
)

API = os.getenv("API_URL", "http://localhost:8000")

# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "session_id": str(uuid.uuid4()),
    "messages": [],
    "page": "Home",
    "pending_prompt": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# BLACK AND WHITE UI
# ============================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #080808;
    color: #f5f5f5;
}

[data-testid="stHeader"] {
    background: #080808;
}

[data-testid="stToolbar"] {
    visibility: hidden;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #101010;
    border-right: 1px solid #292929;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 25px;
}

/* Main content width */
.block-container {
    max-width: 1250px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

/* Typography */
h1, h2, h3, h4 {
    color: #ffffff !important;
}

p {
    color: #aaaaaa;
}

/* Sidebar brand */
.brand-name {
    text-align: center;
    font-size: 23px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 10px;
    letter-spacing: -0.7px;
}

.brand-tagline {
    text-align: center;
    color: #888888;
    font-size: 12px;
    margin-top: 5px;
}

/* Sidebar navigation buttons */
[data-testid="stSidebar"] .stButton button {
    background: transparent;
    color: #cccccc;
    border: 1px solid transparent;
    text-align: left;
    border-radius: 9px;
    min-height: 43px;
    padding-left: 15px;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #202020;
    color: #ffffff;
    border-color: #383838;
}

/* Main buttons */
.stButton button {
    background: #171717;
    color: #eeeeee;
    border: 1px solid #383838;
    border-radius: 10px;
    min-height: 42px;
    transition: 0.2s ease;
}

.stButton button:hover {
    background: #292929;
    color: #ffffff;
    border-color: #777777;
}

/* Main welcome heading */
.welcome-heading {
    font-size: clamp(30px, 4vw, 43px);
    font-weight: 700;
    color: #f5f5f5;
    text-align: center;
    letter-spacing: -1.5px;
    margin-bottom: 12px;
}

.welcome-subtitle {
    color: #999999;
    font-size: 15px;
    text-align: center;
    margin-bottom: 35px;
}

/* Composer */
[data-testid="stForm"] {
    background: #171717;
    border: 1px solid #414141;
    border-radius: 19px;
    padding: 15px 17px 10px 17px;
}

[data-testid="stForm"] textarea {
    background: transparent !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: none !important;
    font-size: 16px;
}

[data-testid="stForm"] textarea:focus {
    border: none !important;
    box-shadow: none !important;
}

/* Chat */
[data-testid="stChatMessage"] {
    background: #121212;
    border: 1px solid #303030;
    border-radius: 15px;
    padding: 16px;
    margin-bottom: 13px;
}

[data-testid="stChatInput"] {
    background: #171717;
    border: 1px solid #484848;
    border-radius: 14px;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #aaaaaa;
}

/* Upload */
[data-testid="stFileUploader"] {
    background: #151515;
    border: 1px solid #303030;
    border-radius: 12px;
    padding: 10px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #121212;
    border: 1px solid #333333;
    border-radius: 10px;
}

/* Text inputs */
input {
    background: #171717 !important;
    color: white !important;
}

/* Dividers */
hr {
    border-color: #303030;
}

/* Small labels */
.section-label {
    color: #777777;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

/* Footer */
.footer {
    text-align: center;
    color: #555555;
    font-size: 11px;
    padding-top: 30px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# API FUNCTIONS
# ============================================================

def get_documents():
    try:
        response = requests.get(f"{API}/documents", timeout=15)
        response.raise_for_status()
        result = response.json()
        return result if isinstance(result, list) else []
    except requests.RequestException:
        return None


def upload_document(uploaded_file):
    response = requests.post(
        f"{API}/documents/upload",
        files={
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf",
            )
        },
        timeout=240,
    )
    response.raise_for_status()
    return response.json()


def delete_document(document_id):
    response = requests.delete(
        f"{API}/documents/{document_id}",
        timeout=30,
    )
    response.raise_for_status()


def ask_sentinal(prompt):
    response = requests.post(
        f"{API}/chat",
        json={
            "session_id": st.session_state.session_id,
            "message": prompt,
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()


def show_sources(sources):
    if not sources:
        return

    with st.expander("Sources and references"):
        for source in sources:
            st.markdown(
                f"**{source.get('filename', 'Document')} "
                f"— Page {source.get('page', '?')}**"
            )
            st.caption(source.get("excerpt", ""))


def start_chat(prompt=None):
    if prompt:
        st.session_state.pending_prompt = prompt

    st.session_state.page = "Chat"
    st.rerun()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    # Actual logo
    if LOGO_PATH:
        left, center, right = st.columns([1, 2, 1])
        with center:
            st.image(str(LOGO_PATH), width=135)
    else:
        st.markdown(
            "<div style='text-align:center;font-size:65px;'>S</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="brand-name">SENTINAL AI</div>
        <div class="brand-tagline">
            Your Knowledge. Your Intelligence.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br><hr>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-label">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    # Button navigation: no radio circles
    navigation = [
        ("⌂", "Home"),
        ("✳", "Ask SENTINAL"),
        ("▤", "Documents"),
        ("ⓘ", "About"),
    ]

    for symbol, page in navigation:
        label = f"{symbol}    {page}"

        if st.button(
            label,
            key=f"nav_{page}",
            use_container_width=True,
        ):
            st.session_state.page = (
                "Chat" if page == "Ask SENTINAL" else page
            )
            st.rerun()

    st.markdown("<br><hr>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-label">YOUR KNOWLEDGE</div>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
        key="sidebar_upload",
    )

    if st.button(
        "＋  Add PDF",
        use_container_width=True,
        disabled=uploaded_file is None,
    ):
        try:
            with st.spinner("Processing your document..."):
                result = upload_document(uploaded_file)

            st.success(
                f"Added {result['filename']} "
                f"({result['chunks']} chunks)."
            )
            st.rerun()

        except requests.RequestException as error:
            st.error(f"Upload failed: {error}")

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("＋  New chat", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.session_state.page = "Chat"
        st.rerun()

# ============================================================
# HOME: CHATGPT-STYLE OPENING SCREEN
# ============================================================

if st.session_state.page == "Home":

    # Keep the welcome area centred
    left, center, right = st.columns([1, 5, 1])

    with center:

        st.markdown("<br><br><br>", unsafe_allow_html=True)

        st.markdown(
            '<div class="welcome-heading">'
            'What can I help you with?'
            '</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="welcome-subtitle">'
            'Ask SENTINAL anything about your knowledge.'
            '</div>',
            unsafe_allow_html=True,
        )

        # Main prompt composer
        with st.form("home_prompt_form", clear_on_submit=True):

            home_prompt = st.text_area(
                "Message",
                placeholder="Message SENTINAL AI...",
                height=85,
                label_visibility="collapsed",
            )

            col1, col2 = st.columns([5, 1])

            with col2:
                submitted = st.form_submit_button(
                    "→",
                    use_container_width=True,
                    type="secondary",
                )

            if submitted:
                if home_prompt.strip():
                    start_chat(home_prompt.strip())

        st.markdown("<br>", unsafe_allow_html=True)

        # Suggested prompts
        st.markdown(
            '<div class="section-label" '
            'style="text-align:center;">TRY ASKING</div>',
            unsafe_allow_html=True,
        )

        suggestions = [
            "Summarize my documents",
            "What is this PDF about?",
            "Find important information",
            "Calculate 18 * (4 + 2)",
        ]

        col1, col2 = st.columns(2)

        for index, suggestion in enumerate(suggestions):
            target = col1 if index % 2 == 0 else col2

            with target:
                if st.button(
                    suggestion,
                    key=f"home_suggestion_{index}",
                    use_container_width=True,
                ):
                    start_chat(suggestion)

        st.markdown(
            '<div class="footer">'
            'SENTINAL AI · YOUR KNOWLEDGE. YOUR INTELLIGENCE.'
            '</div>',
            unsafe_allow_html=True,
        )

# ============================================================
# CHAT
# ============================================================

elif st.session_state.page == "Chat":

    st.markdown("## Ask SENTINAL")
    st.caption("Your private document assistant.")

    # Display conversation
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            show_sources(message.get("sources", []))

    # Handle a suggested prompt or home-page prompt
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

    # Otherwise show regular chat input
    if not prompt:
        prompt = st.chat_input("Message SENTINAL AI...")

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:
                    data = ask_sentinal(prompt)

                    answer = data.get(
                        "answer",
                        "No answer was returned.",
                    )
                    sources = data.get("sources", [])

                    st.markdown(answer)
                    show_sources(sources)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    })

                except requests.RequestException as error:

                    error_message = (
                        "Unable to connect to SENTINAL. "
                        "Please check that the backend is running."
                    )

                    st.error(error_message)
                    st.caption(str(error))

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message,
                    })

        st.rerun()

    if st.session_state.messages:
        if st.button("Clear conversation"):
            try:
                response = requests.delete(
                    f"{API}/history/{st.session_state.session_id}",
                    timeout=20,
                )
                response.raise_for_status()

                st.session_state.messages = []
                st.session_state.session_id = str(uuid.uuid4())
                st.rerun()

            except requests.RequestException as error:
                st.error(f"Could not clear conversation: {error}")

# ============================================================
# DOCUMENTS
# ============================================================

elif st.session_state.page == "Documents":

    st.markdown("## Your Documents")
    st.caption("Manage the PDFs in your knowledge base.")

    documents = get_documents()

    if documents is None:
        st.error("Could not connect to the document library.")

    elif not documents:
        st.info("No documents yet. Upload a PDF from the sidebar.")

    else:
        st.caption(
            f"{len(documents)} "
            f"{'document' if len(documents) == 1 else 'documents'}"
        )

        for document in documents:

            with st.container(border=True):

                col1, col2 = st.columns([5, 1])

                with col1:
                    st.markdown(
                        f"**{document.get('filename', 'PDF document')}**"
                    )
                    st.caption(
                        f"{document.get('pages', '?')} pages"
                    )

                with col2:
                    if st.button(
                        "Remove",
                        key=f"remove_{document['id']}",
                    ):
                        try:
                            delete_document(document["id"])
                            st.rerun()
                        except requests.RequestException as error:
                            st.error(str(error))

# ============================================================
# ABOUT
# ============================================================

elif st.session_state.page == "About":

    st.markdown("## SENTINAL AI")

    st.markdown(
        """
        Your Knowledge. Your Intelligence.

        SENTINAL AI is a local-first document assistant that helps
        you explore, understand and retrieve information from your
        own PDF knowledge base.

        **Features**
        - PDF document upload and indexing
        - Document question answering
        - Answers with source references
        - Conversational document assistance
        - Supported calculations
        """
    )
