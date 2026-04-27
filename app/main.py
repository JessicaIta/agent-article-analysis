from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.agents.orchestrator import create_graph
from app.core.database import get_checkpointer
from app.core.logger import logger 
import uvicorn
import uuid

class ChatRequest(BaseModel):
    message: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    saver = await get_checkpointer()
    
    async with saver as checkpointer:
        await checkpointer.setup() 
        
        app.state.checkpointer = checkpointer
        logger.info("Checkpointer SQLite conectado e pronto.")
        yield

    logger.info("Checkpointer SQLite desconectado.")

app = FastAPI(title="AI Agent Articles", lifespan=lifespan)


@app.post("/threads")
async def create_thread():
    """
    Cria um identificador único para a conversa.
    """
    thread_id = str(uuid.uuid4())
    logger.info(f" Nova thread gerada: {thread_id}")
    return {"thread_id": thread_id}



@app.post("/threads/{thread_id}/messages")
async def chat(thread_id: str, request: ChatRequest, fastapi_req: Request):
    """
    Envia a mensagem para o orquestrador usando o ID da thread da URL.
    """
    try:
        # Recupera o checkpointer do estado global da aplicação
        memory = getattr(app.state, "checkpointer", None)
        
        graph = create_graph(memory)
        
        config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 20}
        
        inputs = {"messages": [("user", request.message)]}

        logger.info(f" Processando mensagem na thread: {thread_id}")

        result = await graph.ainvoke(inputs, config=config)
        
        return {
            "thread_id": thread_id,
            "response": result["messages"][-1].content
        }

    except Exception as e:
        logger.error(f" Erro na thread {thread_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail=f"Falha ao processar mensagem no orquestrador: {str(e)}"
        )
        

@app.get("/health")
async def health():
    status = "ready" if "graph" in app_state else "initializing"
    logger.debug(f"Health check solicitado: {status}")
    return {"status": status}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)