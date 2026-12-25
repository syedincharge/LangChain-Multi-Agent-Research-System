"""Streamlit interface. Run with: uv run streamlit run app.py"""

import re
import time

import requests
import streamlit as st

from langchain_multi_agent_research_system.pipelines.pipeline import run_research_pipeline

# step number -> (icon, name, activity, state key the step fills in)
STEPS = {
    1: ("🔍", "Search", "Searching the web", "search_results"),
    2: ("📖", "Read", "Scraping a source", "scraped_content"),
    3: ("✍️", "Write", "Drafting the report", "report"),
    4: ("🧐", "Critique", "Reviewing the report", "feedback"),
}
EXAMPLES = [
    "The impact of AI on the job market in 2026",
    "AI for climate change mitigation",
    "The current state of solid-state batteries",
]


def as_markdown(text: str) -> str:
    """Stop dollar amounts from being rendered as math."""
    return text.replace("$", "\\$")


def parse_sources(raw: str) -> list[dict]:
    """Turn the web_search tool output into one entry per unique URL."""
    pattern = r"Title: (.*?)\nURL: (\S+)\nSnippet: (.*?)(?=\n----\n|\nTitle: |\Z)"
    found = {url: {"title": title, "url": url, "snippet": snippet.strip()}
             for title, url, snippet in re.findall(pattern, raw, flags=re.S)}
    return list(found.values())


def parse_score(feedback: str) -> str:
    match = re.search(r"Score:\W*(\d+(?:\.\d+)?)\s*/\s*10", feedback)
    return f"{match.group(1)}/10" if match else "n/a"


def ollama_is_running() -> bool:
    try:
        return requests.get("http://localhost:11434/api/tags", timeout=1).ok
    except requests.exceptions.RequestException:
        return False


def use_example() -> None:
    if st.session_state.example:
        st.session_state.topic = st.session_state.example


def run(topic: str) -> None:
    """Run the pipeline, showing each step's output as soon as it is ready."""
    started = time.time()
    progress = st.progress(0, text="Starting...")
    columns = st.columns(len(STEPS))
    cards = {}
    for column, (number, (icon, name, _, _)) in zip(columns, STEPS.items()):
        cards[number] = column.empty()
        cards[number].info(f"{name}: waiting", icon=icon)
    live = st.container()

    def finish(number: int, state: dict) -> None:
        icon, name, _, key = STEPS[number]
        cards[number].success(f"{name}: done", icon=icon)
        with live.expander(f"{icon} {name} output"):
            st.markdown(as_markdown(state[key]))

    def on_step(number: int, state: dict) -> None:
        if number > 1:
            finish(number - 1, state)
        icon, name, activity, _ = STEPS[number]
        cards[number].warning(f"{name}: working", icon=icon)
        progress.progress((number - 1) / len(STEPS), text=f"Step {number} of {len(STEPS)}: {activity}...")

    try:
        with st.spinner("Agents are working. This can take several minutes."):
            state = run_research_pipeline(topic, on_step=on_step)
    except Exception as error:
        progress.empty()
        st.error(f"{type(error).__name__}: {error}")
        st.info("If this is a connection error, check that Ollama is running (`ollama serve`).")
        return

    finish(len(STEPS), state)
    progress.progress(1.0, text="Research complete")
    st.session_state.history.insert(0, {"topic": topic, "seconds": time.time() - started, **state})
    st.session_state.selected = 0
    st.toast("Report ready", icon="✅")
    # Rerun so the sidebar and results show the new report.
    st.rerun()


def show_result(result: dict) -> None:
    sources = parse_sources(result["sources"])
    st.subheader(result["topic"])
    score, count, words, seconds = st.columns(4)
    score.metric("Critic score", parse_score(result["feedback"]), border=True)
    count.metric("Sources found", len(sources), border=True)
    words.metric("Report words", len(result["report"].split()), border=True)
    seconds.metric("Run time", f"{result['seconds']:.0f}s", border=True)

    report, feedback, links, details = st.tabs(["📄 Report", "🧐 Critique", "🔗 Sources", "🛠️ Agent output"])
    with report:
        st.download_button("Download report", result["report"], file_name="report.md",
                           mime="text/markdown", icon="⬇️", on_click="ignore")
        with st.container(border=True):
            st.markdown(as_markdown(result["report"]))
    with feedback:
        with st.container(border=True):
            st.markdown(as_markdown(result["feedback"]))
    with links:
        if not sources:
            st.text(result["sources"] or "No sources were returned.")
        for source in sources:
            with st.container(border=True):
                st.text(source["title"])
                st.caption(as_markdown(source["snippet"]))
                st.link_button("Open source", source["url"], icon="↗️")
    with details:
        st.markdown("**Search agent summary**")
        st.markdown(as_markdown(result["search_results"]))
        st.markdown("**Scraped content**")
        st.markdown(as_markdown(result["scraped_content"]))


st.set_page_config(page_title="Research System", page_icon="🔎", layout="wide")
st.session_state.setdefault("history", [])
st.session_state.setdefault("selected", 0)

with st.sidebar:
    st.header("Status")
    if ollama_is_running():
        st.success("Ollama is running", icon="🟢")
    else:
        st.error("Ollama is not running. Start it with `ollama serve`.", icon="🔴")
    st.header("History")
    history = st.session_state.history
    if not history:
        st.caption("Reports from this session appear here.")
    for index, item in enumerate(history):
        selected = index == st.session_state.selected
        if st.button(item["topic"], key=f"history-{len(history) - index}",
                     type="primary" if selected else "secondary", width="stretch"):
            st.session_state.selected = index
            st.rerun()

st.title("🔎 Multi-Agent Research System")
st.caption("Four agents search, read, write and critique a report on any topic.")

st.pills("Try an example", EXAMPLES, key="example", on_change=use_example)
with st.form("research"):
    topic = st.text_input("Research topic", key="topic", placeholder="What do you want to research?")
    submitted = st.form_submit_button("Run research", type="primary", icon="🚀")

if submitted and not topic.strip():
    st.warning("Enter a topic first.")
elif submitted:
    run(topic.strip())
elif st.session_state.history:
    show_result(st.session_state.history[st.session_state.selected])
