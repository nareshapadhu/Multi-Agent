import time
import html
import streamlit as st

from src.agents.agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# ---------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

    :root {
        color-scheme: dark;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 5%, rgba(0,191,255,.13), transparent 30%),
            radial-gradient(circle at 95% 90%, rgba(124,58,237,.13), transparent 32%),
            linear-gradient(180deg, #07111f 0%, #0a1729 100%);
        color: #edf3ff;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: #edf3ff;
    }

    .block-container {
        max-width: 1240px;
        padding: 2rem 2.5rem 4rem;
    }

    #MainMenu, footer { visibility: hidden; }

    .hero {
        text-align: center;
        padding: 2.8rem 0 2.2rem;
    }

    .hero-eyebrow {
        color: #38bdf8;
        font: 500 .72rem 'DM Mono', monospace;
        letter-spacing: .25em;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }

    .hero h1 {
        font: 800 clamp(2.8rem, 6vw, 5rem)/1.05 'Syne', sans-serif;
        letter-spacing: -.04em;
        margin: 0 0 1rem;
        color: #f8fbff;
    }

    .hero h1 span {
        background: linear-gradient(135deg, #38bdf8, #8b5cf6);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-sub {
        max-width: 590px;
        margin: auto;
        color: #aebed3;
        font-size: 1.02rem;
        line-height: 1.7;
    }

    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(56,189,248,.35), transparent);
        margin: 1.8rem 0 2rem;
    }

    .section-heading {
        font: 700 1.35rem 'Syne', sans-serif;
        color: #f8fbff;
        margin: .2rem 0 1rem;
    }

    /* Keep the real Streamlit input interactive and visible. */
    div[data-testid="stTextInput"] {
        position: relative;
        z-index: 2;
        pointer-events: auto !important;
        margin-bottom: .7rem;
    }

    div[data-testid="stTextInput"] input {
        background: #142236 !important;
        color: #f8fbff !important;
        border: 1px solid rgba(56,189,248,.38) !important;
        border-radius: 12px !important;
        min-height: 3.1rem;
        font: 400 1rem 'DM Sans', sans-serif !important;
        pointer-events: auto !important;
        caret-color: #38bdf8 !important;
    }

    div[data-testid="stTextInput"] input:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 3px rgba(56,189,248,.15) !important;
    }

    div[data-testid="stTextInput"] label {
        color: #38bdf8 !important;
        font: 500 .72rem 'DM Mono', monospace !important;
        letter-spacing: .14em;
        text-transform: uppercase;
    }

    .stButton > button,
    div[data-testid="stFormSubmitButton"] button {
        width: 100%;
        min-height: 3rem;
        border: 0 !important;
        border-radius: 12px !important;
        color: white !important;
        background: linear-gradient(135deg, #28aeea, #8258ed) !important;
        font: 700 .95rem 'Syne', sans-serif !important;
        box-shadow: 0 8px 28px rgba(56,189,248,.18);
    }

    .stButton > button:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        filter: brightness(1.1);
        border: 0 !important;
    }

    .step-card {
        background: rgba(255,255,255,.035);
        border: 1px solid rgba(255,255,255,.09);
        border-radius: 16px;
        padding: 1.15rem 1.35rem;
        margin: 0 0 .85rem;
        position: relative;
        overflow: hidden;
    }

    .step-card.running {
        background: rgba(56,189,248,.07);
        border-color: rgba(56,189,248,.5);
    }

    .step-card.done {
        background: rgba(34,197,94,.055);
        border-color: rgba(34,197,94,.35);
    }

    .step-card.error {
        background: rgba(239,68,68,.06);
        border-color: rgba(239,68,68,.4);
    }

    .step-row {
        display: flex;
        align-items: center;
        gap: .8rem;
    }

    .step-num {
        color: #38bdf8;
        font: 500 .7rem 'DM Mono', monospace;
    }

    .step-title {
        color: #f8fbff;
        font: 700 1rem 'Syne', sans-serif;
    }

    .step-status {
        margin-left: auto;
        font: 500 .65rem 'DM Mono', monospace;
        letter-spacing: .08em;
        color: #8293aa;
    }

    .step-card.running .step-status { color: #38bdf8; }
    .step-card.done .step-status { color: #22c55e; }
    .step-card.error .step-status { color: #f87171; }

    .step-desc {
        color: #9aabc1;
        font-size: .83rem;
        margin: .45rem 0 0 2rem;
    }

    .panel {
        background: rgba(255,255,255,.035);
        border: 1px solid rgba(56,189,248,.2);
        border-radius: 18px;
        padding: 1.5rem 1.7rem;
        margin: .8rem 0 1.2rem;
    }

    .panel-label {
        color: #38bdf8;
        font: 500 .7rem 'DM Mono', monospace;
        letter-spacing: .17em;
        text-transform: uppercase;
        border-bottom: 1px solid rgba(56,189,248,.16);
        padding-bottom: .7rem;
        margin-bottom: 1rem;
    }

    .footer-note {
        color: #71839c;
        text-align: center;
        font: .68rem 'DM Mono', monospace;
        letter-spacing: .08em;
        margin-top: 3rem;
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 3rem; }
        .hero { padding: 1.5rem 0; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
STEPS = [
    ("search", "01", "Search Agent", "Gathers recent web information"),
    ("reader", "02", "Reader Agent", "Scrapes and extracts detailed content"),
    ("writer", "03", "Writer Chain", "Drafts the research report"),
    ("critic", "04", "Critic Chain", "Reviews and evaluates the report"),
]


def render_step(placeholder, step_key, state):
    """Render one pipeline card into its placeholder."""
    step_info = next(item for item in STEPS if item[0] == step_key)
    _, number, title, description = step_info

    labels = {
        "waiting": "WAITING",
        "running": "● RUNNING",
        "done": "✓ DONE",
        "error": "! ERROR",
    }
    css_state = "" if state == "waiting" else state

    placeholder.markdown(
        f"""
        <div class="step-card {css_state}">
            <div class="step-row">
                <span class="step-num">{number}</span>
                <span class="step-title">{title}</span>
                <span class="step-status">{labels[state]}</span>
            </div>
            <div class="step-desc">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_message_text(result):
    """Extract text from common LangChain/agent result shapes."""
    if isinstance(result, str):
        return result

    if isinstance(result, dict):
        messages = result.get("messages")
        if messages:
            last_message = messages[-1]
            content = getattr(last_message, "content", None)
            if content is None and isinstance(last_message, dict):
                content = last_message.get("content")
            if content is not None:
                return str(content)

        for key in ("output", "text", "content", "answer"):
            if result.get(key) is not None:
                return str(result[key])

    content = getattr(result, "content", None)
    if content is not None:
        return str(content)

    return str(result)


def run_agent(agent, prompt):
    result = agent.invoke({"messages": [("user", prompt)]})
    return get_message_text(result)


def set_topic(value):
    st.session_state.topic_input = value


def display_result(title, content):
    # Use a native Streamlit container instead of opening an HTML div in
    # one markdown call and closing it in another.
    with st.container(border=True):
        st.markdown(
            f'<div class="panel-label">{html.escape(title)}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(content)


# ---------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""

if "results" not in st.session_state:
    st.session_state.results = {}

if "last_error" not in st.session_state:
    st.session_state.last_error = ""

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-eyebrow">Multi-Agent AI System</div>
        <h1>Researcher<span>Agent</span></h1>
        <p class="hero-sub">
            Four specialized AI agents collaborate — searching, scraping,
            writing, and critiquing — to deliver a polished research report.
        </p>
    </div>
    <div class="divider"></div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# Input and pipeline layout
# ---------------------------------------------------------------------
left, right = st.columns([1.05, 1], gap="large")

with left:
    st.markdown('<div class="section-heading">Start your research</div>', unsafe_allow_html=True)

    # The input and submit button are in a native Streamlit form.
    # This avoids malformed HTML wrappers around Streamlit widgets.
    with st.form("research_form", clear_on_submit=False):
        topic = st.text_input(
            "Research Topic",
            key="topic_input",
            placeholder="e.g. Roadmap for AGI development in the next 5 years",
            label_visibility="visible",
        )
        submitted = st.form_submit_button(
            "⚡ Run Research Pipeline",
            use_container_width=True,
        )

    st.caption("Enter a topic and press the button. You can also press Enter.")

    st.markdown("**Try a sample topic**")
    examples = [
        "Future of LLMs in the tech industry",
        "Latest developments in AI agents",
        "Roadmap for AGI development in the next 5 years",
    ]
    example_cols = st.columns(1)
    for index, example in enumerate(examples):
        st.button(
            example,
            key=f"example_{index}",
            use_container_width=True,
            on_click=set_topic,
            args=(example,),
        )

with right:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)
    step_placeholders = {}
    for key, _, _, _ in STEPS:
        step_placeholders[key] = st.empty()
        render_step(step_placeholders[key], key, "waiting")

# ---------------------------------------------------------------------
# Run the pipeline. Each placeholder is updated before and after its
# corresponding agent, so progress is visible while the agent works.
# ---------------------------------------------------------------------
if submitted:
    topic_value = st.session_state.topic_input.strip()

    if not topic_value:
        st.warning("Please enter a research topic before running the pipeline.")
    else:
        st.session_state.results = {}
        st.session_state.last_error = ""
        results = {}

        try:
            # Step 1: Search
            render_step(step_placeholders["search"], "search", "running")
            with st.spinner("Search Agent is gathering sources..."):
                search_agent = build_search_agent()
                results["search"] = run_agent(
                    search_agent,
                    f"Find recent, reliable, and detailed information about: {topic_value}",
                )
            st.session_state.results = dict(results)
            render_step(step_placeholders["search"], "search", "done")

            # Step 2: Reader
            render_step(step_placeholders["reader"], "reader", "running")
            with st.spinner("Reader Agent is extracting detailed content..."):
                reader_agent = build_reader_agent()
                results["reader"] = run_agent(
                    reader_agent,
                    (
                        f"Based on the following search results about '{topic_value}', "
                        "identify the most relevant sources and extract useful, detailed "
                        "content. Do not invent information.\n\n"
                        f"Search Results:\n{results['search'][:10000]}"
                    ),
                )
            st.session_state.results = dict(results)
            render_step(step_placeholders["reader"], "reader", "done")

            # Step 3: Writer
            render_step(step_placeholders["writer"], "writer", "running")
            with st.spinner("Writer Chain is drafting the report..."):
                combined_research = (
                    f"SEARCH RESULTS:\n{results['search']}\n\n"
                    f"DETAILED READER CONTENT:\n{results['reader']}"
                )
                writer_result = writer_chain.invoke(
                    {
                        "topic": topic_value,
                        "research": combined_research,
                    }
                )
                results["writer"] = get_message_text(writer_result)
            st.session_state.results = dict(results)
            render_step(step_placeholders["writer"], "writer", "done")

            # Step 4: Critic
            render_step(step_placeholders["critic"], "critic", "running")
            with st.spinner("Critic Chain is reviewing the report..."):
                critic_result = critic_chain.invoke(
                    {"report": results["writer"]}
                )
                results["critic"] = get_message_text(critic_result)
            st.session_state.results = dict(results)
            render_step(step_placeholders["critic"], "critic", "done")

            st.success("Research pipeline completed successfully.")

        except Exception as error:
            st.session_state.results = dict(results)
            st.session_state.last_error = str(error)

            # Mark the first unfinished stage as failed.
            for key, _, _, _ in STEPS:
                if key not in results:
                    render_step(step_placeholders[key], key, "error")
                    break

            st.error("The pipeline stopped because an agent returned an error.")
            st.exception(error)

# ---------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------
results = st.session_state.results

if results:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Research Results</div>', unsafe_allow_html=True)

    if "search" in results:
        with st.expander("🔍 Search Agent Output", expanded=False):
            st.markdown(results["search"])

    if "reader" in results:
        with st.expander("📄 Reader Agent Output", expanded=False):
            st.markdown(results["reader"])

    if "writer" in results:
        display_result("📝 Final Research Report", results["writer"])
        safe_topic = "".join(
            character if character.isalnum() or character in "-_" else "_"
            for character in st.session_state.topic_input.strip()
        ).strip("_")
        safe_topic = (safe_topic[:50] or "research_report")
        st.download_button(
            "⬇ Download Research Report (.md)",
            data=results["writer"],
            file_name=f"{safe_topic}_{int(time.time())}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    if "critic" in results:
        display_result("🧐 Critic Feedback", results["critic"])

st.markdown(
    """
    <div class="footer-note">
        RESEARCHER AGENT · LANGCHAIN MULTI-AGENT PIPELINE · STREAMLIT
    </div>
    """,
    unsafe_allow_html=True,
)