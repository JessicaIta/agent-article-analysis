from langchain.agents import create_agent
from app.core.config import settings
from app.core.llm import get_llm
from app.core.state import AgentState
from app.tools.analyst_tools import summarize_paper, compare_papers, rank_papers

analyst_agent = create_agent(
        model= get_llm(),
        tools=[summarize_paper, compare_papers, rank_papers],
        system_prompt=(
            "Você é um analista de artigos que realiza diversas análises. "
            ),
        )   

async def call_analyst_agent(state: AgentState):
    result = await analyst_agent.ainvoke(state)
    return {"messages": [result["messages"][-1]]}
