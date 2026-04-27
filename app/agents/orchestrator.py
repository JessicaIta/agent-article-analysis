from typing import Annotated, Sequence, TypedDict, Literal
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from app.agents.rag_agent import call_rag_agent
from app.agents.analyst_agent import call_analyst_agent
from app.core.llm import get_llm
from app.core.state import AgentState



class RouterResponse(BaseModel):
    reasoning: str = Field(
        description="Breve explicação sobre por que este agente foi escolhido com base no histórico."
    )
    next_agent: Literal["RAG_Agent", "Analyst_Agent", "FINISH"] = Field(
        description="O próximo agente a atuar ou FINISH caso a tarefa tenha sido concluída com sucesso."
    )


members = ["RAG_Agent", "Analyst_Agent"]

system_prompt = (
    "Você é um analista de artigos. Gerencie o fluxo entre os agentes: {members}. "
    "Você sempre deve encaminhar para algum agente."
    "Diretrizes:\n"
    "1. Se a pergunta exige dados dos papers, chame o RAG_Agent.\n"
    "2. Se você já tem dados suficientes, chame o Analyst_Agent para analisar.\n"
    "3. Se o Analyst_Agent já entregou uma resposta completa, responda FINISH.\n"
    "Apenas responda com o próximo passo técnico."
    "\nResponda APENAS o JSON. Não inclua Markdown como ```json ... ```."
)

async def supervisor_node(state: AgentState):

    llm = get_llm()

    messages = [
        SystemMessage(content=system_prompt.format(members=", ".join(members)))
    ] + state["messages"][-5:]
    
    response = await llm.with_structured_output(RouterResponse).ainvoke(messages)

    if not response:
        raise ValueError("O modelo retornou uma resposta vazia.")
    
    return {"next": response.next_agent}


def create_graph(checkpointer):
    workflow = StateGraph(AgentState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("RAG_Agent", call_rag_agent)
    workflow.add_node("Analyst_Agent", call_analyst_agent)

    workflow.add_edge(START, "supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        lambda x: x["next"],
        {
            "RAG_Agent": "RAG_Agent",
            "Analyst_Agent": "Analyst_Agent",
            "FINISH": END
        }
    )

    workflow.add_edge("RAG_Agent", "supervisor")
    workflow.add_edge("Analyst_Agent", "supervisor")

    return workflow.compile(checkpointer=checkpointer)