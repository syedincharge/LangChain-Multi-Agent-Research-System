"""Streamlit interface. Run with: uv run streamlit run app.py"""

import streamlit as st

from langchain_multi_agent_research_system.pipelines.pipeline import run_research_pipeline

STEPS = {
    1: "Search agent is searching the web",
    2: "Reader agent is scraping a source",
    3: "Writer is drafting the report",
    4: "Critic is reviewing the report",
}

st.set_page_config(page_title="Research System", page_icon="🔎", layout="wide")
st.title("🔎 Multi-Agent Research System")
st.caption("Search, read, write and critique. A run with a local model can take several minutes.")

with st.form("research"):
    topic = st.text_input("Research topic", placeholder="The impact of AI on the job market in 2026")
    submitted = st.form_submit_button("Run research", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Enter a topic first.")
    else:
        # Drop the previous result so a failed run does not show a stale report.
        st.session_state.pop("result", None)
        with st.status("Starting research...", expanded=True) as status:

            def show_step(step: int) -> None:
                status.update(label=f"Step {step} of {len(STEPS)}: {STEPS[step]}...")
                st.write(f"Step {step}: {STEPS[step]}")

            try:
                result = run_research_pipeline(topic.strip(), on_step=show_step)
            except Exception as error:
                status.update(label="Research failed", state="error")
                st.error(f"{type(error).__name__}: {error}")
                st.info("If this is a connection error, check that Ollama is running (`ollama serve`).")
            else:
                st.session_state["result"] = {"topic": topic.strip(), **result}
                status.update(label="Research complete", state="complete", expanded=False)

# Kept in session state so the result survives reruns, such as after a download.
if "result" in st.session_state:
    result = st.session_state["result"]
    st.subheader(result["topic"])
    report_tab, feedback_tab, search_tab, scraped_tab = st.tabs(
        ["Report", "Critic feedback", "Search results", "Scraped content"]
    )
    with report_tab:
        st.markdown(result["report"])
        st.download_button("Download report", result["report"], file_name="report.md", mime="text/markdown")
    with feedback_tab:
        st.markdown(result["feedback"])
    with search_tab:
        st.markdown(result["search_results"])
        with st.expander("Raw sources"):
            st.text(result["sources"])
    with scraped_tab:
        st.markdown(result["scraped_content"])
