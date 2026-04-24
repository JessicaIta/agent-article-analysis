import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock, MagicMock
from app.main import app  

@pytest_asyncio.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.fixture
def mock_graph_response():
    """
    Simula o comportamento do LangGraph para evitar chamadas reais à LLM.
    """
    with patch("app.main.create_graph") as mocked_create:
        mock_graph = AsyncMock()
        
        mock_message = MagicMock()
        mock_message.content = "Resposta simulada do Agente Orquestrador"
        
        mock_graph.ainvoke.return_value = {
            "messages": [mock_message]
        }
        
        mocked_create.return_value = mock_graph
        yield mocked_create

@pytest.mark.asyncio
async def test_create_thread(client):
    """Verifica se a rota /threads gera um UUID válido."""
    response = await client.post("/threads")
    assert response.status_code == 200
    data = response.json()
    assert "thread_id" in data
    assert len(data["thread_id"]) == 36 

@pytest.mark.asyncio
async def test_chat_endpoint(client, mock_graph_response):
    """Verifica o fluxo completo de envio de mensagem."""
  
    thread_res = await client.post("/threads")
    thread_id = thread_res.json()["thread_id"]

    payload = {
        "message": "Qual o mecanismo central do Attention is All You Need?",
        "thread_id": thread_id
    }
    
    response = await client.post(f"/threads/{thread_id}/messages", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["thread_id"] == thread_id
    assert "response" in data
    assert data["response"] == "Resposta simulada do Agente Orquestrador"