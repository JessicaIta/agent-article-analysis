from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Credenciais
    GEMINI_API_KEY: str
    
    DATABASE_URL: str = "sqlite+aiosqlite:////app/data/threads.db"
    CHROMA_PATH: str = "/app/data/chroma_db"
    COLLECTION_NAME: str = "papers_collection"
    
    # Configurações do Modelo
    MODEL_NAME: str = "gemma-4-26b-a4b-it"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    PAPERS_DIR: str = "/app/data/papers"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()