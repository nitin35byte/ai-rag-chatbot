import streamlit as st
import requests

# ------------------ CONFIG ------------------
st.set_page_config(page_title="AI Chatbot", layout="wide")

API_URL = "http://127.0.0.1:8000/chat"
API_UPLOAD = "http://127.0.0.1:8000/upload"

try:
    # docs = requests.get("http://127.0.0.1:8000/documents", timeout=3).json()
    docs = requests.get("http://127.0.0.1:8000/documents").json()

    clean_docs = []
    for d in docs:
        if d and d not in clean_docs:
            clean_docs.append(d)

    docs = clean_docs
except Exception:
    docs = []
    st.sidebar.error("⚠️ Backend not running. Start FastAPI on port 8000 and refresh.")

if not docs:
    docs = ["No documents available"]

selected_doc = st.sidebar.selectbox("Select Document", docs)

# ------------------ DARK UI ------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0b1220;
    }

    h1 {
        color: #ffffff;
        font-weight: 700;
    }

    [data-testid="stChatMessage"] {
        color: #ffffff !important;
        font-size: 16px;
        font-weight: 600;
    }

    [data-testid="stChatMessage"][aria-label="user"] {
        background-color: #1e3a8a;
        border-radius: 10px;
        padding: 10px;
    }

    [data-testid="stChatMessage"][aria-label="assistant"] {
        background-color: #1f2937;
        border-radius: 10px;
        padding: 10px;
    }

    textarea {
        background-color: #111827 !important;
        color: #ffffff !important;
        border-radius: 8px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)
st.markdown("""
<style>

/* ---------- DROPDOWN FIX ---------- */
div[data-baseweb="select"] > div {
    background-color: #1f2937 !important;
    color: #ffffff !important;
    border-radius: 8px !important;
}

div[data-baseweb="select"] span {
    color: #ffffff !important;
}

ul {
    background-color: #111827 !important;
    color: #ffffff !important;
}

li:hover {
    background-color: #374151 !important;
}

</style>
""", unsafe_allow_html=True)

# ------------------ TITLE ------------------
st.title("🤖 Chat with your Documents")

# ------------------ SESSION STATE ------------------
if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# ------------------ SIDEBAR UPLOAD ------------------
st.sidebar.title("📂 Upload Document")

uploaded_file = st.sidebar.file_uploader(
    "Upload file",
    type=["pdf", "docx", "txt"]
)

if uploaded_file is not None:
    if st.sidebar.button("Upload"):
        with st.spinner("Uploading and processing..."):
            try:
                files = {
                    "file": (uploaded_file.name, uploaded_file, uploaded_file.type)
                }

                response = requests.post(API_UPLOAD, files=files)

                if response.status_code == 200:
                    res = response.json()
                    st.sidebar.success(f"✅ Uploaded: {res['filename']}")
                    st.sidebar.info(f"Chunks created: {res['chunks']}")
                    st.sidebar.balloons()
                else:
                    st.sidebar.error("❌ Upload failed")

            except Exception:
                st.sidebar.error("⚠️ Backend not running")

# ------------------ CHAT HISTORY ------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ------------------ INPUT ------------------
user_input = st.chat_input("Ask something...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    payload = {
        "question": user_input,
        "session_id": st.session_state.session_id,
        "document_name": selected_doc   # 👈 ADD THIS
    }

    # ------------------ API CALL ------------------
    with st.spinner("Thinking..."):
        try:
            response = requests.post(API_URL, json=payload)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"]
                st.session_state.session_id = data["session_id"]
            else:
                answer = "⚠️ API error. Try again."

        except Exception:
            answer = "⚠️ Backend not running. Start FastAPI first."

    # Show assistant message
    st.session_state.messages.append({"role": "assistant", "content": answer})

    with st.chat_message("assistant"):
        st.markdown(answer)