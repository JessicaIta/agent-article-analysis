import asyncio
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.infra.chroma_client import async_chroma_retriever, embedding_model 


class SearchInput(BaseModel):
    query: str = Field(description="A pergunta ou termo de busca para encontrar nos artigos.")

@tool("search_documents", args_schema=SearchInput)
async def search_documents(query: str):
    """
    Procura informações nos 5 artigos científicos sobre IA (Attention, BERT, RAG, etc). 
    """

    docs = await async_chroma_retriever(query) 
    
    if not docs:
        return "Nenhuma informação relevante encontrada nos documentos."
        
    return "\n\n".join([f"Fonte: {d['source']}\nConteúdo: {d['text']}" for d in docs])



class SectionInput(BaseModel):
    paper_name: str = Field(description="Nome do paper ou identificador (ex: 'Attention' ou '1706.03762')")
    section_keywords: str = Field(description="Palavras-chave da seção (ex: 'Abstract', 'Conclusion', 'Methodology')")

@tool("extract_section", args_schema=SectionInput)
async def extract_section(paper_name: str, section_keywords: str):
    """
    Extrai uma seção específica de um artigo científico usando filtros de metadados.
    """
  
    query_vec = embedding_model.encode(section_keywords).tolist()
    

    loop = asyncio.get_running_loop()
    
    results = await loop.run_in_executor(
        None, 
        lambda: chroma_infra.collection.query(
            query_embeddings=[query_vec],
            where={"source": {"$contains": paper_name}}, 
            n_results=3
        )
    )
    
    if not results["documents"] or not results["documents"][0]:
        return f"Não foi possível encontrar a seção '{section_keywords}' no paper '{paper_name}'."

    return "\n\n".join(results["documents"][0])