from app.infra.chroma_client import async_get_full_context
from langchain_core.tools import tool
from pydantic import BaseModel, Field


@tool("compare_papers")
async def compare_papers(analysis_context: str):
    """
        Compara as abordagens de dois ou mais artigos com base no contexto fornecido.
    """

    return f"Análise Comparativa baseada em: {analysis_context}"


class SummarizeInput(BaseModel):
    paper_id: str = Field(description="Identificador ou nome do paper (ex: 'BERT' ou '1810.04805')")
    focus_area: str = Field(default="geral", description="Área específica para focar o resumo (ex: 'metodologia', 'resultados')")

@tool("summarize", args_schema=SummarizeInput)
async def summarize_paper(paper_id: str, focus_area: str):
    """
        Gera um resumo técnico e estruturado de um artigo específico. 
    """

    context = await async_get_full_context(paper_id)

    return f"Contexto recuperado para o paper {paper_id} sobre {focus_area}: {context[:4000]}"


class RankInput(BaseModel):
    criteria: str = Field(description="O critério de ranqueamento (ex: 'data de publicação', 'complexidade', 'uso de ferramentas')")
    paper_list: list[str] = Field(description="Lista de nomes de papers para comparar")

@tool("rank_papers", args_schema=RankInput)
async def rank_papers(criteria: str, paper_list: list[str]):
    """
        Ordena e avalia os papers com base em um critério específico. 
    """
    
    prompt_ajuda = f"Critério: {criteria}. Papers: {', '.join(paper_list)}."

    return f"Analise o seguinte critério de ranqueamento: {prompt_ajuda}"