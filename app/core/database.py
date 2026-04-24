import os
from app.core.config import settings
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

async def get_checkpointer():
    """Garante que a pasta existe e retorna a instância."""
    os.makedirs("./data", exist_ok=True)
    
    return AsyncSqliteSaver.from_conn_string(settings.DATABASE_URL)