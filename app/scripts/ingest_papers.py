import asyncio
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.infra.process_papers import download_papers, split_papers
from app.infra.chroma_client import async_add_vector
from app.core.database import get_checkpointer
from app.core.logger import logger

async def main():
    logger.info(" Iniciando o processo de Setup Completo...")

    try:

        logger.info(" Inicializando banco de dados SQLite...")
        await get_checkpointer()

        logger.info(" Baixando papers do ArXiv...")
        paths = download_papers()

        logger.info(" Processando documentos e gerando embeddings...")
        chunks = await split_papers(paths)
        
        if chunks:
            await async_add_vector(chunks)
            logger.info(f" Sucesso! {len(chunks)} chunks salvos no ChromaDB.")
        else:
            logger.error(" Falha: Nenhum chunk gerado para ingestão.")

        logger.info(" Setup finalizado com sucesso. ")

    except Exception as e:
        logger.error(f" Erro crítico durante o setup: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())