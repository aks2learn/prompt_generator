import streamlit as st
from prompt_engine import PromptEngine, get_ollama_models, is_ollama_running

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Prompt Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        text-align: center;
        padding: 1.5rem 0 1rem 0;
    }
    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.3rem;
    }
    .main-header p {
        color: #6b7280;
        font-size: 1.05rem;
    }

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s;
    }

    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fc 0%, #eef1f8 100%);
    }

    .copy-hint {
        font-size: 0.8rem;
        color: #9ca3af;
        margin-top: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar — settings
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Settings")

    ollama_ok = is_ollama_running()
    if ollama_ok:
        st.success("Ollama is running", icon="✅")
        models = get_ollama_models()
        if not models:
            models = ["llama3.1:latest"]
    else:
        st.error("Ollama is not running. Start it with `ollama serve`.", icon="🛑")
        models = []

    model = st.selectbox(
        "Model",
        models,
        index=0 if models else None,
        help="These are the models installed in your local Ollama. Pull more with `ollama pull <name>`.",
        disabled=not models,
    )

    st.markdown("---")
    st.caption("Smaller models are faster. `llama3.2:1b` is the fastest.")
    st.code("ollama pull llama3.2:1b", language="bash")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>Prompt Agent</h1>
    <p>Turn plain English into perfectly engineered LLM prompts</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_generate, tab_refine, tab_analyze = st.tabs([
    "Generate Prompt",
    "Refine Prompt",
    "Analyze Prompt",
])

# ---------------------------------------------------------------------------
# Helper: build engine
# ---------------------------------------------------------------------------
def get_engine() -> PromptEngine | None:
    if not ollama_ok:
        st.warning("Ollama is not running. Please start it first.")
        return None
    if not model:
        st.warning("No models available. Pull one with `ollama pull llama3.1`.")
        return None
    return PromptEngine(model=model)

# ---------------------------------------------------------------------------
# Tab 1 — Generate
# ---------------------------------------------------------------------------
with tab_generate:
    st.markdown("#### Describe what you want the LLM to do")

    plain_input = st.text_area(
        "Your request in plain English",
        placeholder="e.g. Write a marketing email for our new product launch targeting tech professionals",
        height=130,
        label_visibility="collapsed",
    )

    col_pref, col_btn = st.columns([3, 1])
    with col_pref:
        extra = st.text_input(
            "Additional preferences (optional)",
            placeholder="e.g. Keep it under 200 words, formal tone, include a CTA",
        )
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        generate_clicked = st.button("Generate", type="primary", use_container_width=True)

    if generate_clicked:
        engine = get_engine()
        if engine and plain_input.strip():
            try:
                result = st.write_stream(engine.generate_stream(plain_input, extra))
                st.session_state["last_generated"] = result
            except Exception as e:
                st.error(f"API error: {e}")

    if "last_generated" in st.session_state:
        st.markdown("---")
        st.markdown("#### Copy-ready prompt")
        st.code(st.session_state["last_generated"], language="markdown")
        st.markdown('<p class="copy-hint">Click the copy icon in the top-right corner to copy.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Tab 2 — Refine
# ---------------------------------------------------------------------------
with tab_refine:
    st.markdown("#### Paste a prompt and tell me how to improve it")

    current_prompt = st.text_area(
        "Current prompt",
        value=st.session_state.get("last_generated", ""),
        height=150,
        key="refine_input",
    )
    feedback = st.text_area(
        "What should change?",
        placeholder="e.g. Make it more concise, add a persona, request JSON output",
        height=80,
    )

    if st.button("Refine", type="primary"):
        engine = get_engine()
        if engine and current_prompt.strip() and feedback.strip():
            try:
                refined = st.write_stream(engine.refine_stream(current_prompt, feedback))
                st.session_state["last_generated"] = refined
                st.session_state["last_refined"] = refined
            except Exception as e:
                st.error(f"API error: {e}")

    if "last_refined" in st.session_state:
        st.markdown("---")
        st.markdown("#### Copy-ready prompt")
        st.code(st.session_state["last_refined"], language="markdown")
        st.markdown('<p class="copy-hint">Click the copy icon in the top-right corner to copy.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Tab 3 — Analyze
# ---------------------------------------------------------------------------
with tab_analyze:
    st.markdown("#### Paste a prompt to get an expert analysis")

    prompt_to_analyze = st.text_area(
        "Prompt to analyze",
        value=st.session_state.get("last_generated", ""),
        height=150,
        key="analyze_input",
    )

    if st.button("Analyze", type="primary", key="analyze_btn"):
        engine = get_engine()
        if engine and prompt_to_analyze.strip():
            try:
                analysis = st.write_stream(engine.analyze_stream(prompt_to_analyze))
                st.session_state["last_analysis"] = analysis
            except Exception as e:
                st.error(f"API error: {e}")

    if "last_analysis" in st.session_state:
        st.markdown("---")
        st.markdown("#### Analysis")
        st.markdown(st.session_state["last_analysis"])
