from src.langchain_multi_agent_research_system.tools.tools import web_search, scrape_url


r = web_search.invoke("What is the latest research on using AI for climate change mitigation?")

print(r)
