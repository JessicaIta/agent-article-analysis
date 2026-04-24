import asyncio
import httpx
import time
import logging
import sys
from app.core.logger import logger


# Configurações de ambiente
BASE_URL = "http://localhost:8080"
TIMEOUT = 120.0

QUESTIONS = [
    "Qual é o mecanismo central proposto no paper 'Attention Is All You Need' e como ele se diferencia de RNNs?",
    "Como o RAG combina recuperação e geração? Quais são suas limitações apontadas pelos autores?",
    "Compare a abordagem do ReAct com a do Toolformer para uso de ferramentas em LLMs.",
    "Qual paper você considera mais relevante para construir um agente com uso de ferramentas externas? Justifique com base nos textos.",
    "Faça um resumo executivo dos 5 papers em no máximo 5 bullet points cada."
]

async def run_examples():
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        logger.info(" [Demo] Iniciando bateria de testes do Orquestrador...")

        try:
            logger.info(" [Demo] Solicitando criação de nova thread...")
            thread_resp = await client.post(f"{BASE_URL}/threads")
            thread_resp.raise_for_status()
            thread_id = thread_resp.json()["thread_id"]
            logger.info(f" [Demo] Thread ativa: {thread_id}")
        except Exception as e:
            logger.error(f" [Demo] Falha crítica na conexão com a API: {e}")
            sys.exit(1)

        for i, question in enumerate(QUESTIONS, 1):
            logger.info(f" [Demo] Pergunta {i}/5: {question}")
            
            start_time = time.time()
            try:
                # Endpoint seguindo o padrão REST solicitado
                response = await client.post(
                    f"{BASE_URL}/threads/{thread_id}/messages",
                    json={"message": question}
                )
                response.raise_for_status()
                
                elapsed = time.time() - start_time
                data = response.json()
                
                logger.info(f" [Demo] Resposta recebida em {elapsed:.2f}s")
                # Logamos apenas os primeiros 200 caracteres para não inundar o log, 
                # ou a resposta completa se preferir
                logger.info(f" [Gemma 4]: {data.get('response')}")

            except Exception as e:
                logger.error(f" [Demo] Erro ao processar pergunta {i}: {e}")

        logger.info("🏁 [Demo] Sequência de exemplos finalizada.")

if __name__ == "__main__":
    try:
        asyncio.run(run_examples())
    except KeyboardInterrupt:
        logger.warning(" [Demo] Execução interrompida pelo usuário.")