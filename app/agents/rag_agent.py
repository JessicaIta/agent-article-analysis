from langchain.agents import create_agent
from app.core.config import settings
from app.core.llm import get_llm
from app.core.state import AgentState
from app.tools.rag_tools import extract_section, search_documents

rag_agent = create_agent(
    model= get_llm(),
    tools=[search_documents, extract_section],
    system_prompt="Você é um assistente de busca especializado em artigos científicos."
)


async def call_rag_agent(state: AgentState):
    result = await rag_agent.ainvoke(state)
    return {"messages": [result["messages"][-1]]}
