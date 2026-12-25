# LangChain-Multi-Agent-Research-System

Multi-Agent Research Assistant a fully autonomous AI system that thinks, searches and writes on its own. Instead of a single AI answering your question from tools, we are deploying a team of specialized intelligent agents that collaborate together to produce a professional research report on any topic you give them. The search Agent goes out on the live internet and finds the most relevant and recent sources. The Reader Agent then dives deep into those sources, scrapping and extracting meaningful content. The Writer Agent takes all that contents from gathered sources, collects intelligence and crafts a well-structured, detailed report. And finally the Critic Agent reviews the entire report, scores it and gives feedback just like a senior researcher reviewing a junior's work. Every single agent is powered by a Large Language Model, connected through Langchain's modern LCEL pipline, and orchestrated though a shared memory system that makes them perform a robust work as one unified brain.

## Setup

```bash
uv venv --python 3.14
source .venv/bin/activate
uv add -r requirements.txt
cp .env.example .env   # then add your API key
```

After cloning, `uv sync` is enough to install the locked dependencies.
 