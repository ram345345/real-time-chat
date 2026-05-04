import streamlit as st
import os
import re
import difflib
import random
import time
import textwrap
from datetime import datetime

st.set_page_config(page_title="Chat Buddy", page_icon="💬", layout="wide")

# Constants
BAD_WORDS_FILE = "bad_words.txt"
DEFAULT_BAD_WORDS = ["stupid", "idiot", "fool", "dumb", "hate", "ugly", "loser"]

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "bad_words" not in st.session_state:
    st.session_state.bad_words = set()
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "last_activity" not in st.session_state:
    st.session_state.last_activity = datetime.now()
if "welcome_shown" not in st.session_state:
    st.session_state.welcome_shown = True
if "typing" not in st.session_state:
    st.session_state.typing = False
if "pending_ai" not in st.session_state:
    st.session_state.pending_ai = ""

# Load bad words
def load_bad_words():
    if os.path.exists(BAD_WORDS_FILE):
        with open(BAD_WORDS_FILE, "r") as f:
            words = [line.strip().lower() for line in f if line.strip()]
            st.session_state.bad_words = set(words)
    else:
        st.session_state.bad_words = set(DEFAULT_BAD_WORDS)
        generate_bad_words_variations()
        save_bad_words()

# Save bad words
def save_bad_words():
    with open(BAD_WORDS_FILE, "w") as f:
        for word in sorted(st.session_state.bad_words):
            f.write(word + "\n")

# Generate variations
def generate_bad_words_variations():
    variations = []
    for word in DEFAULT_BAD_WORDS:
        for i in range(1, 301):
            variations.append(f"{word}{i}")
    st.session_state.bad_words.update(variations)

# Normalize word
def normalize_word(word):
    # Remove repeated characters
    word = re.sub(r'(.)\1+', r'\1', word)
    # Remove numbers
    word = re.sub(r'\d+', '', word)
    return word.lower()

# Detect bad word
def detect_bad_word(message):
    words = re.findall(r'\b\w+\b', message.lower())
    for word in words:
        normalized = normalize_word(word)
        if normalized in st.session_state.bad_words:
            return True
        # Check similarity
        for bad_word in st.session_state.bad_words:
            if difflib.SequenceMatcher(None, normalized, bad_word).ratio() >= 0.75:
                return True
        # Check concatenated
        for bad_word in st.session_state.bad_words:
            if bad_word in word:
                return True
    return False

# Filter message
def filter_message(message):
    words = re.findall(r'\b\w+\b', message)
    filtered_words = []
    for word in words:
        if detect_bad_word(word):
            filtered_words.append("***")
        else:
            filtered_words.append(word)
    return re.sub(r'\b\w+\b', lambda m: filtered_words.pop(0), message)

# AI response
def get_ai_response(user_message):
    bad_word_used = detect_bad_word(user_message)
    if bad_word_used:
        return "Hey! I noticed you used inappropriate language 😅 Please keep the chat respectful."
    else:
        responses = [
            "That's interesting! Tell me more.",
            "I see, how do you feel about that?",
            "Great point! What's your take on it?",
            "Thanks for sharing that with me.",
            "I'm here to chat anytime!",
            "That sounds fun! What else?",
            "I appreciate you opening up.",
            "Let's keep the conversation going!",
        ]
        return random.choice(responses)

# Add message
def add_message(sender, content, timestamp=None):
    if timestamp is None:
        timestamp = datetime.now().strftime("%H:%M")
    st.session_state.messages.append({
        "sender": sender,
        "content": content,
        "timestamp": timestamp,
        "status": "sent" if sender == "user" else "delivered"
    })

# Update status
def update_status():
    for msg in st.session_state.messages:
        if msg["sender"] == "user":
            if msg["status"] == "sent":
                msg["status"] = "delivered"
            elif msg["status"] == "delivered":
                msg["status"] = "read"

# Toggle dark mode
def toggle_dark_mode():
    st.session_state.dark_mode = not st.session_state.dark_mode

# Clear chat
def clear_chat():
    st.session_state.messages = []
    st.session_state.welcome_shown = True

# Add bad word
def add_bad_word(word):
    word = word.strip().lower()
    if word and word not in st.session_state.bad_words:
        st.session_state.bad_words.add(word)
        save_bad_words()

# Main app
def main():
    load_bad_words()

    # Custom CSS
    css = textwrap.dedent("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    * {
        font-family: 'Inter', sans-serif;
        box-sizing: border-box;
    }

    html, body {
        margin: 0;
        padding: 0;
        min-height: 100%;
        background: radial-gradient(circle at 14% 15%, rgba(99, 102, 241, 0.32), transparent 24%),
                    radial-gradient(circle at 78% 12%, rgba(16, 185, 129, 0.18), transparent 20%),
                    radial-gradient(circle at 55% 65%, rgba(59, 130, 246, 0.14), transparent 24%),
                    linear-gradient(140deg, #03060f 0%, #071528 40%, #0c1f36 100%);
        color: #e2e8f0;
        overflow-x: hidden;
        background-attachment: fixed;
    }

    .css-18e3th9, .css-1outpf7 {
        padding-top: 0rem;
    }

    .stApp {
        background: transparent;
    }

    .page-body {
        width: 100%;
        min-height: 100vh;
        padding: 18px 24px 24px 24px;
    }

    .page-shell {
        display: flex;
        gap: 24px;
        align-items: stretch;
        width: 100%;
        min-height: calc(100vh - 48px);
    }

    .sidebar-panel {
        width: 100%;
        max-width: 320px;
        background: rgba(15, 23, 42, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 32px;
        backdrop-filter: blur(24px);
        box-shadow: 0 40px 90px rgba(7, 16, 34, 0.45);
        padding: 28px;
        display: flex;
        flex-direction: column;
        gap: 24px;
    }

    .sidebar-panel h2,
    .sidebar-panel h3 {
        margin: 0;
        font-weight: 650;
        color: #e2e8f0;
    }

    .sidebar-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
    }

    .sidebar-chip {
        padding: 10px 16px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.85);
        color: #0f172a;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 0.02em;
    }

    .status-tag {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 0.95rem;
        color: #111827;
        opacity: 0.88;
    }

    .status-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #25d366;
        box-shadow: 0 0 12px rgba(37, 211, 102, 0.35);
    }

    .sidebar-card {
        background: rgba(255, 255, 255, 0.74);
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-radius: 22px;
        padding: 18px;
        display: grid;
        gap: 12px;
    }

    .sidebar-card strong {
        display: block;
        margin-bottom: 8px;
        color: #111827;
    }

    .sidebar-card p {
        margin: 0;
        color: rgba(17, 24, 39, 0.72);
        font-size: 0.95rem;
        line-height: 1.5;
    }

    .chat-panel {
        flex: 1;
        display: flex;
        flex-direction: column;
        gap: 18px;
    }

    .hero-card {
        background: rgba(15, 23, 42, 0.46);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 32px;
        box-shadow: 0 32px 90px rgba(7, 16, 34, 0.35);
        backdrop-filter: blur(24px);
        padding: 26px;
        display: flex;
        flex-direction: column;
        gap: 22px;
    }

    .hero-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 18px;
    }

    .hero-title {
        font-size: 2rem;
        margin: 0;
        line-height: 1.1;
        color: #f8fafc;
    }

    .hero-top p {
        margin: 10px 0 0 0;
        color: rgba(226, 232, 240, 0.82);
        font-size: 1rem;
        max-width: 640px;
    }

    .hero-status {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 12px 18px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.9);
        color: #111827;
        font-weight: 700;
        font-size: 0.95rem;
        box-shadow: 0 10px 30px rgba(28, 50, 84, 0.06);
    }

    .chat-window {
        flex: 1;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 28px;
        padding: 22px;
        display: flex;
        flex-direction: column;
        gap: 18px;
        min-height: 600px;
    }

    .chat-messages {
        flex: 1;
        display: flex;
        flex-direction: column;
        gap: 14px;
        overflow-y: auto;
        padding-right: 4px;
    }

    .message {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }

    .message.user {
        justify-content: flex-end;
    }

    .message.ai {
        justify-content: flex-start;
    }

    .message-bubble {
        max-width: 40%;
        padding: 12px 14px;
        border-radius: 18px;
        line-height: 1.55;
        word-wrap: break-word;
        overflow-wrap: break-word;
        white-space: pre-wrap;
        box-shadow: 0 12px 30px rgba(12, 30, 80, 0.08);
        font-size: 0.95rem;
    }

    .message.user .message-bubble {
        background: #25d366;
        color: white;
        border-bottom-right-radius: 8px;
    }

    .message.ai .message-bubble {
        background: rgba(255, 255, 255, 0.92);
        color: #111827;
        border-bottom-left-radius: 8px;
    }

    body.dark .message.ai .message-bubble {
        background: #202c33;
        color: white;
    }

    .message-info {
        display: flex;
        justify-content: flex-end;
        gap: 10px;
        font-size: 0.82rem;
        color: rgba(17, 24, 39, 0.65);
        margin-top: 10px;
        flex-wrap: wrap;
    }

    .timestamp {
        font-size: 11px;
        opacity: 0.7;
    }

    .status {
        font-size: 12px;
        margin-left: 0;
    }

    .status.sent::after { content: " ✔"; }
    .status.delivered::after { content: " ✔✔"; }
    .status.read::after { content: " ✔✔"; color: #007aff; }

    .preview {
        background: rgba(255, 250, 205, 0.95);
        border: 1px solid rgba(251, 191, 36, 0.24);
        border-radius: 18px;
        padding: 14px 16px;
        color: #1f2937;
        font-weight: 700;
    }

    .chat-actions {
        display: grid;
        gap: 14px;
    }

    .chat-input-row {
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto;
        gap: 14px;
        align-items: center;
    }

    .chat-input-row .stTextInput>div>div>input,
    .chat-input-row .stTextInput>div>div>textarea {
        width: 100%;
        padding: 14px 18px;
        border-radius: 24px;
        border: 1px solid rgba(15, 23, 42, 0.12);
        background: rgba(255, 255, 255, 0.92);
        color: #111827;
        font-size: 1rem;
    }

    .chat-input-row .stButton>button,
    .chat-secondary-row .stButton>button {
        min-width: 120px;
        padding: 14px 18px;
        border-radius: 24px;
        border: none;
        background: #25d366;
        color: white;
        font-size: 1rem;
        cursor: pointer;
        transition: transform 0.18s ease, background 0.18s ease;
    }

    .chat-input-row .stButton>button:hover,
    .chat-secondary-row .stButton>button:hover {
        transform: translateY(-1px);
        background: #1baa5c;
    }

    .chat-secondary-row {
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto auto;
        gap: 14px;
        align-items: center;
    }

    .chat-secondary-row .stTextInput>div>div>input {
        width: 100%;
        padding: 14px 18px;
        border-radius: 24px;
        border: 1px solid rgba(15, 23, 42, 0.12);
        background: rgba(255, 255, 255, 0.92);
        color: #111827;
        font-size: 1rem;
    }

    .floating-shape {
        position: absolute;
        pointer-events: none;
        opacity: 0.18;
        border-radius: 24px;
        background: #4f46e5;
        filter: blur(15px);
    }

    .shape-1 { width: 240px; height: 240px; top: 40px; right: 72px; }
    .shape-2 { width: 190px; height: 190px; bottom: 40px; left: 120px; }
    .shape-3 { width: 120px; height: 120px; top: 220px; left: 80px; }
    </style>
    """).lstrip()
    st.markdown(css, unsafe_allow_html=True)

    # Dark mode class
    if st.session_state.dark_mode:
        st.markdown('<script>document.body.classList.add("dark");</script>', unsafe_allow_html=True)
    else:
        st.markdown('<script>document.body.classList.remove("dark");</script>', unsafe_allow_html=True)

    # Auto-process pending AI typing state
    if st.session_state.get("pending_ai") and st.session_state.typing:
        time.sleep(1)
        ai_response = get_ai_response(st.session_state.pending_ai)
        add_message("ai", ai_response)
        update_status()
        st.session_state.typing = False
        st.session_state.pending_ai = ""

    now = datetime.now()
    idle_time = (now - st.session_state.last_activity).total_seconds()
    if idle_time > 5:
        last_seen = st.session_state.last_activity.strftime("Last seen today at %H:%M")
    else:
        last_seen = "Online"

    page_html = f'''<div class="page-body">
<div class="page-shell">
<div class="sidebar-panel">
<div class="sidebar-top">
<div>
<h2>Chat Buddy</h2>
<p class="status-tag"><span class="status-dot"></span> Premium AI conversation</p>
</div>
<div class="sidebar-chip">LIVE</div>
</div>
<div>
<p>Experience a sleek, secure chat interface with instant response flow and advanced moderation—all wrapped in a premium glass design.</p>
</div>
</div>
<div class="chat-panel">
<div class="hero-card">
<div class="hero-top">
<div>
<h1 class="hero-title">Premium WhatsApp-style chat</h1>
<p>Engage with Chat Buddy in a modern real-time interface with smooth typing, smart filtering, and polished visuals.</p>
</div>
<div class="hero-status">Online</div>
</div>
<div class="hero-status">Chat Buddy • {last_seen}</div>
<div class="chat-window">
<div class="chat-messages" id="chat-messages">
'''

    for msg in st.session_state.messages:
        sender_class = "user" if msg["sender"] == "user" else "ai"
        status_class = f"status {msg['status']}"
        clean_content = msg["content"]
        page_html += f'''<div class="message {sender_class}">
<div class="message-bubble">
{clean_content}
<div class="message-info"><span class="timestamp">{msg["timestamp"]}</span><span class="{status_class}"></span></div>
</div>
</div>
'''

    if st.session_state.typing:
        page_html += '<div class="message ai"><div class="message-bubble"><span class="typing">Typing...</span></div></div>'

    if st.session_state.welcome_shown and not st.session_state.messages:
        page_html += '<div class="message ai welcome"><div class="message-bubble">👋 Welcome to Chat Buddy</div></div>'

    page_html += '''</div>
</div>
</div>
</div>
<div class="floating-shape shape-1"></div>
<div class="floating-shape shape-2"></div>
<div class="floating-shape shape-3"></div>
</div>
'''
    st.markdown(page_html, unsafe_allow_html=True)

    col1, col2 = st.columns([4, 1], gap="small")
    with col1:
        user_input = st.text_input("Message", placeholder="Type a message...", key="user_input", label_visibility="collapsed")
    with col2:
        send_clicked = st.button("Send", key="send")

    col3, col4, col5 = st.columns([3, 1, 1], gap="small")
    with col3:
        bad_word_input = st.text_input("Bad Word", placeholder="Type a bad word...", key="bad_word_input", label_visibility="collapsed")
    with col4:
        add_clicked = st.button("Add", key="add")
    with col5:
        clear_clicked = st.button("Clear Chat", key="clear")

    if user_input and detect_bad_word(user_input):
        filtered = filter_message(user_input)
        st.markdown(f'<div class="preview">Filtered Message Preview: {filtered}</div>', unsafe_allow_html=True)

    if send_clicked and user_input.strip():
        filtered_msg = filter_message(user_input)
        add_message("user", filtered_msg)
        st.session_state.last_activity = datetime.now()
        st.session_state.welcome_shown = False
        st.session_state.typing = True
        st.session_state.pending_ai = user_input

    if add_clicked and bad_word_input.strip():
        add_bad_word(bad_word_input)
        st.success(f"Added '{bad_word_input}' to bad words list")

    if clear_clicked:
        clear_chat()

if __name__ == "__main__":
    main()