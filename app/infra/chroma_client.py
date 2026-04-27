import uuid
import asyncio
import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.core.config import settings

from app.core.logger import logger


class ChromaManager:
    def __init__(self):

        self.client = chromadb.PersistentClient(path=settings.CHROMA_PATH)
        self.collection = self.client.get_or_create_collection(name=settings.COLLECTION_NAME)
        self.embeddings_service = GoogleGenerativeAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            task_type="retrieval_document" 
        )

    def add_to_chroma(self, chunked_documents: list):
        """Versão síncrona da ingestão."""
        sentences = [doc.page_content for doc in chunked_documents]
        metadatas = [
            {
                "source": doc.metadata.get("source", "unknown"),
                "section": doc.metadata.get("section", "unknown") 
            } for doc in chunked_documents
        ]


        embeddings = self.embeddings_service.embed_documents(sentences)
        ids = [str(uuid.uuid4()) for _ in sentences]

        self.collection.add(
            ids=ids,
            documents=sentences,
            embeddings=embeddings,
            metadatas=metadatas
        )
        return f"Sucesso: {len(sentences)} chunks ingeridos."


    def chroma_retriever(self, query: str, top_k: int = 5):
        """Busca vetorial síncrona por similaridade"""
    
        logger.info(f" [Retriever] Iniciando busca para: '{query[:50]}...'")
    
        try:

            query_vec = self.embeddings_service.embed_query(query)
       
            result = self.collection.query(
                query_embeddings=[query_vec],
                n_results=top_k
            )

            retrieved_docs = []
        
            # Verificação de segurança para resultados vazios
            if not result.get("documents") or not result["documents"][0]:
                logger.warning(f" [Retriever] Nenhum documento relevante para a query: '{query}'")
                return []

            for doc, meta in zip(result["documents"][0], result["metadatas"][0]):
                source = meta.get("source", "unknown")
                retrieved_docs.append({
                    "text": doc,
                    "source": source,
                    "section": meta.get("section", "unknown")
                })
            
                logger.info(f" [Retriever] Documento recuperado de: {source}")

            logger.info(f" [Retriever] Sucesso: {len(retrieved_docs)} trechos enviados ao Gemma 4.")
            return retrieved_docs

        except Exception as e:
            logger.error(f" [Retriever] Erro na busca vetorial: {str(e)}", exc_info=True)
            return []


    def get_full_context_from_paper(self, paper_id: str):
        """
        Recupera todos os chunks de um paper específico via metadados.
        Síncrono para ser chamado via executor.
        """
        # Busca usando filtro de metadado (ID ou nome do arquivo)
        results = self.collection.get(
            where={"source": {"$contains": paper_id}},
            include=["documents"]
        )

        if not results["documents"]:
            return f"Erro: Nenhum conteúdo encontrado para o paper '{paper_id}'."

        # Junta os documentos em um blocão de texto
        full_text = "\n\n".join(results["documents"])
        return full_text[:10000] 

# Instância Global
chroma_infra = ChromaManager()

embedding_service = chroma_infra.embeddings_service


# --- Wrappers Assíncronos ---

async def async_add_vector(docs):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, chroma_infra.add_to_chroma, docs)

async def async_chroma_retriever(query: str, top_k: int = 8):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, chroma_infra.chroma_retriever, query, top_k)

async def async_get_full_context(paper_id: str):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, chroma_infra.get_full_context_from_paper, paper_id)