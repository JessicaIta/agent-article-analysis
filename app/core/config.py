from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Credenciais
    GEMINI_API_KEY: str
    
    # Caminhos de persistência
    DATABASE_URL: str = "./data/threads.db"
    CHROMA_PATH: str = "./data/chroma_db"
    COLLECTION_NAME: str = "papers_collection"
    
    # Configurações do Modelo
    MODEL_NAME: str = "gemma-4-26b-a4b-it"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    # Configurações de diretório 
    PAPERS_DIR: str = "./data/papers"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()