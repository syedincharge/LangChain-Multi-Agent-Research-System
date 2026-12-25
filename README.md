# LangChain-Multi-Agent-Research-System

Multi-Agent Research Assistant is a fully autonomous AI system that thinks, searches and writes on its own. Instead of a single AI answering your question from tools, we are deploying a team of specialized intelligent agents that collaborate together to produce a professional research report on any topic you give them. The search Agent goes out on the live internet and finds the most relevant and recent sources. The Reader Agent then dives deep into those sources, scraping and extracting meaningful content. The Writer Agent takes all the content from the gathered sources, collects intelligence and crafts a well-structured, detailed report. And finally the Critic Agent reviews the entire report, scores it and gives feedback just like a senior researcher reviewing a junior's work. Every single agent is powered by a Large Language Model, connected through Langchain's modern LCEL pipeline, and orchestrated through a shared memory system that makes them perform a robust work as one unified brain.

The models run locally with [Ollama](https://ollama.com) (`qwen3:8b`), so no OpenAI key or credits are needed. Web search uses [Tavily](https://tavily.com).

## How it works

1. **Search agent** searches the web with Tavily (5 results).
2. **Reader agent** picks the most relevant URL and scrapes it. If the site returns an HTTP error, it tries Tavily's extract API.
3. **Writer chain** drafts a report from the search results and the scraped content.
4. **Critic chain** scores the report and suggests improvements.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- Python 3.14 (uv installs it if needed)
- [Ollama](https://ollama.com/download), plus about 5 GB of disk space for the model. It was tested on a Mac with 16 GB of memory.
- A Tavily API key

## Setup

```bash
uv sync                  # creates .venv and installs the locked dependencies
cp .env.example .env     # then set TAVILY_API_KEY
ollama pull qwen3:8b     # download the model (Ollama must be running)
```

## Start Ollama

Ollama must be running before you pull the model or run the project. Use one of:

```bash
ollama serve                 # runs in the current terminal
brew services start ollama   # runs in the background (Homebrew installs)
```

## Run

Web interface:

```bash
uv run streamlit run app.py --server.address localhost
```

Enter a topic and select **Run research**. The report, critic feedback, search results and scraped content appear in separate tabs, and you can download the report. `--server.address localhost` keeps the app reachable only from your computer.

Command line:

```bash
uv run python main.py
```

To research something else, edit `topic` in `main.py`.

A full run took just under 4 minutes on the test Mac.

## Changing the model

Edit the `llm` line in `agents/agents.py`. The model must support tool calling, and you need to `ollama pull` it first.

## Project structure

```
app.py                    Streamlit interface
main.py                   command-line run of the pipeline
src/langchain_multi_agent_research_system/
  agents/agents.py        model, Search and Reader agents, Writer and Critic chains
  pipelines/pipeline.py   runs the four steps and holds their shared state
  tools/tools.py          web_search and scrape_url tools
```

## Troubleshooting

| Problem | What to do |
| --- | --- |
| Connection error when a run starts | Start Ollama. |
| `model 'qwen3:8b' not found` | Run `ollama pull qwen3:8b`. |
| Tavily authentication error | Check `TAVILY_API_KEY` in `.env`. |
| VS Code cannot resolve imports | Select the project's `.venv` with **Python: Select Interpreter**. |

## Limitations

Search results can include weak sources, such as social media pages. Check the report's figures and links before relying on them.
