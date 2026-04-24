import arxiv
import os
import asyncio
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.core.logger import logger

# 1. Função de Download
import os
import arxiv

def download_papers():

    paper_ids = ["1706.03762", "1810.04805", "2005.11401", "2210.03629", "2302.04761"]

    client = arxiv.Client()
    download_dir = settings.PAPERS_DIR

    try:
        os.makedirs(download_dir, exist_ok=True)
        logger.info(f" Diretório de papers garantido em: {download_dir}")
    except Exception as e:
        logger.error(f" Erro ao criar diretório {download_dir}: {e}")
        return []

    logger.info(f" Iniciando busca e download de {len(paper_ids)} artigos no ArXiv...")

    try:
   
        search = arxiv.Search(id_list=paper_ids)

        downloaded_paths = []

        for result in client.results(search):
            short_id = result.entry_id.rsplit('/', 1)[-1]
            file_name = f"{short_id}.pdf"

            path = result.download_pdf(
                dirpath=download_dir,
                filename=file_name
            )

            if path:
                downloaded_paths.append(path)
                logger.info(f" Artigo baixado: {result.title} -> {file_name}")
            else:
                logger.warning(f" Falha ao baixar: {result.title}")

        return downloaded_paths

    except Exception as e:
        logger.error(f" Erro durante o download dos papers: {e}", exc_info=True)
        return []

# 2. Função de Split (Otimizada)
async def split_papers(paper_paths: list[str]):
    """
    Lê os PDFs e os divide em chunks menores para a base vetorial.
    """
    logger.info(f" Iniciando processo de split para {len(paper_paths)} arquivos...")
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        add_start_index=True
    )

    all_chunks = [] 

    for path in paper_paths:
        if not os.path.exists(path):
            logger.warning(f" Arquivo não encontrado, pulando: {path}")
            continue
            
        try:
            loader = PyMuPDFLoader(path)
            pages = await loader.aload()
            
            chunks = text_splitter.split_documents(pages)
            
            # Limpeza do nome da fonte para os metadados
            source_name = os.path.basename(path)
            
            for chunk in chunks:
                chunk.metadata["source"] = source_name
                chunk.metadata["paper_id"] = source_name.replace(".pdf", "")
                
            all_chunks.extend(chunks)
            logger.info(f"{source_name} processado: {len(chunks)} chunks gerados.")
            
        except Exception as e:
            logger.error(f" Erro ao processar o arquivo {path}: {e}")
            
    logger.info(f" Processamento concluído. Total acumulado: {len(all_chunks)} chunks.")
    return all_chunks