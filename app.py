import time
import streamlit as st

from src.agents.agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------- Styling --------------------
st.markdown("""
<style>
.stApp {
    background: #07111f;
    color: #edf3ff;
}
.block-container {
    max-width: 1200px;
    padding: 2rem 3rem 4rem;
}
h1, h2, h3 { color: #f8fbff; }
.hero {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
}
.hero small {
    color: #38bdf8;
    letter-spacing: 3px;
    text-transform: uppercase;
}
.hero h1 {
    font-size: 3.5rem;
    font-weight: 800;
    margin: .5rem 0;
}
.hero h1 span { color: #38bdf8; }
.hero p { color: #b5c3d9; font-size: 1.05rem; }
.panel {
    background: #101f33;
    border: 1px solid #243a55;
    border-radius: 16px;
    padding: 1.3rem;
    margin-bottom: 1rem;
}
.stTextInput label {
    color: #38bdf8 !important;
    font-weight: 600 !important;
}
.stTextInput input {
    background: #0c1a2b !important;
    color: #ffffff !important;
    border: 1px solid #3b5878 !important;
    border-radius: 10px !important;
    min-height: 48px;
}
.stTextInput input:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 1px #38bdf8 !important;
}
.stButton button, .stFormSubmitButton button {
    background: #168ac0 !important;
    color: white !important;
    border: 0 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    min-height: 44px;
}
.step {
    background: #101f33;
    border: 1px solid #243a55;
    border-radius: 12px;
    padding: 1rem;
    margin: .6rem 0;
}
.step-running { border-color: #38bdf8; }
.step-done { border-color: #22c55e; }
.step-title { font-weight: 700; color: #f8fbff; }
.step-status { float: right; font-size: .75rem; color: #94a3b8; }
hr { border-color: #243a55; }
</style>
""", unsafe_allow_html=True)

# -------------------- Helpers --------------------
def get_text(value):
    """Convert agent/chain output into displayable text."""
    if hasattr(value, "content"):
        return str(value.content)
    return str(value)


def render_step(slot, number, title, description, status):
    status_text = {
        "waiting": "WAITING",
        "running": "RUNNING",
        "done": "✓ DONE",
        "error": "ERROR",
    }[status]

    css_class = {
        "waiting": "",
        "running": "step-running",
        "done": "step-done",
        "error": "step-running",
    }[status]

    slot.markdown(
        f"""
        <div class="step {css_class}">
            <span class="step-status">{status_text}</span>
            <div class="step-title">{number} · {title}</div>
            <div style="color:#9fb0c5;font-size:.88rem;margin-top:5px">
                {description}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# -------------------- Session state --------------------
if "results" not in st.session_state:
    st.session_state.results = {}

if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""


# -------------------- Header --------------------
st.markdown("""
<div class="hero">
    <small>Multi-Agent AI System</small>
    <h1>Researcher<span>Agent</span></h1>
    <p>Search, read, write and review — using four specialized AI stages.</p>
</div>
<hr>
""", unsafe_allow_html=True)


# -------------------- Topic input --------------------
left, right = st.columns([1.1, 1])

with left:
    st.markdown("### Research topic")
    st.markdown('<div class="panel">', unsafe_allow_html=True)

    # Keep the Streamlit widget OUTSIDE HTML div wrappers.
    # A form also makes Enter submit the topic reliably.
    with st.form("research_form", clear_on_submit=False):
        topic = st.text_input(
            "Enter the topic you want to research",
            key="topic_input",
            placeholder="e.g. Future of AI agents in healthcare",
        )
        run_btn = st.form_submit_button(
            "⚡ Run Research Pipeline",
            use_container_width=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    st.caption("Example topics")
    examples = [
        "Future of LLMs in the tech industry",
        "Latest developments in AI agents",
        "Roadmap for AGI development",
    ]
    for example in examples:
        if st.button(example, key=f"example_{example}"):
            st.session_state.topic_input = example
            st.rerun()

with right:
    st.markdown("### Pipeline")
    step_slots = [st.empty() for _ in range(4)]
    step_info = [
        ("01", "Search Agent", "Finds recent and reliable information"),
        ("02", "Reader Agent", "Reads a relevant source in depth"),
        ("03", "Writer Chain", "Creates the research report"),
        ("04", "Critic Chain", "Reviews the report and gives feedback"),
    ]

    for slot, info in zip(step_slots, step_info):
        render_step(slot, *info, "waiting")


# -------------------- Run research --------------------
if run_btn:
    topic_value = topic.strip()

    if not topic_value:
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results = {}
        results = {}
        progress = st.progress(0)
        status = st.empty()

        try:
            # Step 1: Search
            render_step(step_slots[0], *step_info[0], "running")
            status.info("Search Agent is collecting information...")
            search_agent = build_search_agent()
            search_result = search_agent.invoke({
                "messages": [
                    ("user", f"Find recent, reliable and detailed information about: {topic_value}")
                ]
            })
            results["search"] = get_text(search_result["messages"][-1])
            render_step(step_slots[0], *step_info[0], "done")
            progress.progress(25)

            # Step 2: Reader
            render_step(step_slots[1], *step_info[1], "running")
            status.info("Reader Agent is extracting detailed content...")
            reader_agent = build_reader_agent()
            reader_result = reader_agent.invoke({
                "messages": [
                    (
                        "user",
                        f"Based on the following search results about '{topic_value}', "
                        f"pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n{results['search'][:800]}",
                    )
                ]
            })
            results["reader"] = get_text(reader_result["messages"][-1])
            render_step(step_slots[1], *step_info[1], "done")
            progress.progress(50)

            # Step 3: Writer
            render_step(step_slots[2], *step_info[2], "running")
            status.info("Writer Chain is preparing the report...")
            combined_research = (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            )
            writer_result = writer_chain.invoke({
                "topic": topic_value,
                "research": combined_research,
            })
            results["writer"] = get_text(writer_result)
            render_step(step_slots[2], *step_info[2], "done")
            progress.progress(75)

            # Step 4: Critic
            render_step(step_slots[3], *step_info[3], "running")
            status.info("Critic Chain is reviewing the report...")
            critic_result = critic_chain.invoke({
                "report": results["writer"],
            })
            results["critic"] = get_text(critic_result)
            render_step(step_slots[3], *step_info[3], "done")
            progress.progress(100)

            st.session_state.results = results
            status.success("Research completed successfully.")

        except Exception as error:
            status.error(f"Research failed: {error}")
            st.exception(error)


# -------------------- Results --------------------
if st.session_state.results:
    results = st.session_state.results
    st.markdown("---")
    st.markdown("## Research Results")

    tabs = st.tabs([
        "Search Results",
        "Scraped Content",
        "Final Report",
        "Critic Feedback",
    ])

    with tabs[0]:
        st.markdown(results.get("search", "No search results available."))
    with tabs[1]:
        st.markdown(results.get("reader", "No scraped content available."))
    with tabs[2]:
        report = results.get("writer", "No report available.")
        st.markdown(report)
        st.download_button(
            "⬇ Download Report",
            data=report,
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )
    with tabs[3]:
        st.markdown(results.get("critic", "No critic feedback available."))

st.markdown("---")
st.caption("ResearchAgent · Powered by Streamlit and LangChain")
