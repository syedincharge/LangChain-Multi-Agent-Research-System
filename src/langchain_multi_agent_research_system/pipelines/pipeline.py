"""Runs the agents in order and holds the state they share."""

from langchain_multi_agent_research_system.agents.agents import build_search_agent, build_reader_agent, writer_chain, critic_chain


def run_research_pipeline(topic: str, on_step=lambda step, state: None) -> dict:
    """Run all four steps. on_step is called with the step number and the state so far as each one starts."""

    state = {}

    #search agent working
    on_step(1, state)
    print("\n"+" ="*50)
    print("step 1 - search agent is working ...")
    print("="*50)


    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"Find recent, reliable and detailed information about:  {topic}")]
    })
    state["search_results"] = search_result['messages'][-1].content
    print("\n search result  ",state['search_results'])

    # The raw tool output has every title and URL; the agent's summary may not.
    state["sources"] = "\n".join(
        m.content for m in search_result['messages'] if m.type == "tool"
    )


    # step 2 - reader agent
    on_step(2, state)

    print("\n"+" ="*50)
    print("step 2 - Reader agent is scraping top resources ...")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
       "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results: \n{state['sources']}"         
        )]
    })
    state['scraped_content'] = reader_result['messages'][-1].content
    print("\nscraped content: \n", state['scraped_content'])


    # step 3 - writer chain
    on_step(3, state)

    print("\n"+" ="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)

    research_combined = (
        f"SEARCH RESULTS:\n{state['sources']}\n\n"
        f"SCRAPED CONTENT:\n{state['scraped_content']}"
    )

    state["report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    print("\n Final Report\n", state['report'])


    # step 4 - critic chain
    on_step(4, state)

    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ...")
    print("="*50)

    state["feedback"] = critic_chain.invoke({
        "report" : state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state

