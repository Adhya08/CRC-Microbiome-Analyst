"""Interactive Clinical AI Assistant Page with Stitch Design (3_Assistant.py)."""

import streamlit as st

from app.utils.styling import apply_custom_styling, render_disclaimer_banner
from crc_analyst.assistant.router import AssistantRouter, ResponseType

st.set_page_config(page_title="AI Assistant | CRC Microbiome Analyst", page_icon="💬", layout="wide")
apply_custom_styling()

st.caption("Home / AI assistant")
st.markdown('<div class="stitch-eyebrow">Research information assistant</div>', unsafe_allow_html=True)
st.title("Project Clinical Assistant")
st.markdown("<p>Ask questions regarding your assessment report, microbiome science, or official screening guidelines.</p>", unsafe_allow_html=True)

render_disclaimer_banner()

# Initialize router and history
if "assistant_router" not in st.session_state:
    st.session_state.assistant_router = AssistantRouter()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hello! I am your clinical inquiry assistant. How can I help you interpret your assessment findings or understand screening guidelines?"}
    ]

# Display Contextual Suggested Questions if report is active
current_report = st.session_state.get("current_report")
if current_report and current_report.suggested_questions:
    st.markdown("#### 💡 Suggested Questions for Your Active Assessment:")
    q_cols = st.columns(len(current_report.suggested_questions))
    for idx, q_text in enumerate(current_report.suggested_questions):
        with q_cols[idx]:
            if st.button(q_text, key=f"sq_{idx}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q_text})
                resp = st.session_state.assistant_router.route(q_text, report=current_report)
                st.session_state.chat_history.append({"role": "assistant", "content": resp.content, "type": resp.response_type.value})
                st.rerun()

st.markdown("---")

# Display Chat History with Stitch bubble styling
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        msg_type = msg.get("type")
        if msg_type == ResponseType.EMERGENCY.value:
            st.markdown(f'<div class="stitch-notice bad"><strong>EMERGENCY ALERT:</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(msg["content"])

# User Chat Input
user_query = st.chat_input("Type your question here (e.g. 'What does my score mean?', 'Why do I need a colonoscopy?')...")
if user_query:
    st.session_state.chat_history.append({"role": "user", "content": user_query})
    resp = st.session_state.assistant_router.route(user_query, report=current_report)
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": resp.content,
        "type": resp.response_type.value,
        "sources": resp.source_refs,
    })
    st.rerun()
