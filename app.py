# app.py
"""
Multimodal AI Agent - Streamlit Web UI

Upload any image, ask any question, and get structured JSON output
powered by Llama 4 Scout via the Groq API.

Usage:
    streamlit run app.py
"""

import json
import streamlit as st
from agent.agent import run_from_bytes
from agent.client import is_client_ready, get_setup_message

# ── Page config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multimodal Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ──────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
    }
    div[data-testid="stSidebar"] {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ──────────────────────────────────────────────────────────
st.title("🧠 Multimodal Agent")
st.caption("Upload any image. Ask anything. Get structured output powered by Llama 4 Scout.")

# ── Check if API key is configured ─────────────────────────────────
if not is_client_ready():
    st.error("⚠️ Groq API Key is not configured!")
    st.markdown("""
    **Follow these steps to fix it:**

    1. Open the `.env` file in the project root folder
    2. Replace `your_groq_api_key_here` with your actual API key
    3. Get a **free** key at [console.groq.com](https://console.groq.com) (no credit card needed)
    4. Save the file and refresh this page

    The `.env` file should look like:
    ```
    GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
    ```
    """)
    st.stop()

st.divider()

# ── Initialize session state for history ────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

# ── Layout: two equal columns ──────────────────────────────────────
left, right = st.columns([1, 1], gap="large")

# ── Left column: inputs ─────────────────────────────────────────────
with left:
    st.subheader("📷 Input")

    uploaded_file = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png", "webp", "gif"],
        help="Receipts, whiteboards, screenshots, product photos - anything works.",
    )

    # Show a preview as soon as the image is uploaded
    if uploaded_file:
        st.image(uploaded_file, caption=uploaded_file.name, width="stretch")

    instruction = st.text_area(
        "What do you want to know?",
        placeholder="e.g. Am I overspending? / Summarize this meeting / Should I buy this?",
        height=100,
    )

    context = st.text_area(
        "Extra context (optional)",
        placeholder="e.g. My monthly budget is Rs.10,000 / I am packing for a 3-day trip",
        height=80,
    )

    # The button is greyed out until both image and instruction are provided.
    run_button = st.button(
        "🚀 Run Agent",
        type="primary",
        disabled=not (uploaded_file and instruction.strip()),
        width="stretch",
    )

    # Quick example prompts
    with st.expander("💡 Example prompts"):
        st.markdown("""
        - **Receipt**: "Am I overspending on food?"
        - **Whiteboard**: "Summarize this meeting"
        - **Product**: "Should I buy this for travel?"
        - **Chart**: "What are the key trends?"
        - **Screenshot**: "Extract all the text and numbers"
        - **Document**: "What are the main points?"
        """)

# ── Right column: output ────────────────────────────────────────────
with right:
    st.subheader("📊 Output")

    if run_button and uploaded_file and instruction.strip():
        with st.spinner("🧠 Llama 4 Scout is thinking..."):
            try:
                image_bytes = uploaded_file.getvalue()

                result = run_from_bytes(
                    image_bytes=image_bytes,
                    filename=uploaded_file.name,
                    instruction=instruction,
                    context=context,
                )

                # Check if the agent returned an error dict
                if "error" in result:
                    st.error(f"❌ Agent error: {result['error']}")
                    if result.get("detail"):
                        with st.expander("🔍 Error details"):
                            st.code(result["detail"], language="text")
                    if result.get("raw_output"):
                        with st.expander("📄 Raw model output"):
                            st.code(result["raw_output"], language="text")

                    # Save to history even on error
                    st.session_state.history.append({
                        "filename": uploaded_file.name,
                        "instruction": instruction,
                        "result": result,
                    })
                else:
                    st.success("✅ Done!")

                    # Interactive collapsible JSON tree
                    st.json(result)

                    # Flat copy-paste version
                    with st.expander("📋 Raw JSON (copy-paste ready)"):
                        st.code(json.dumps(result, indent=2), language="json")

                    # Save to session history
                    st.session_state.history.append({
                        "filename": uploaded_file.name,
                        "instruction": instruction,
                        "result": result,
                    })

            except ValueError as e:
                st.error(f"❌ {str(e)}")
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")

    elif not uploaded_file:
        st.info("📁 Upload an image to get started.")
    elif not instruction.strip():
        st.info("⌨️ Type a question or instruction above.")

# ── Session History ─────────────────────────────────────────────────
if st.session_state.history:
    st.divider()
    st.subheader("📜 Session History")

    for i, entry in enumerate(reversed(st.session_state.history)):
        idx = len(st.session_state.history) - i
        with st.expander(f"#{idx} - {entry['filename']}: {entry['instruction'][:60]}{'...' if len(entry['instruction']) > 60 else ''}"):
            st.json(entry["result"])

# ── Footer ──────────────────────────────────────────────────────────
st.divider()
st.caption("Built with 🧠 Llama 4 Scout • ⚡ Groq API • 🎨 Streamlit")
