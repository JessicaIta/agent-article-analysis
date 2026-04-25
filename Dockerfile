# Estágio único para desenvolvimento/execução
FROM python:3.11-slim

# Impede que o Python gere arquivos .pyc e permite log em tempo real
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

ENV PYTHONPATH=/app

WORKDIR /app

# Instala dependências do sistema necessárias para compilar algumas libs (se necessário)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instala dependências do projeto
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código
COPY . .

# Expõe a porta do FastAPI
EXPOSE 8000

# Comando para rodar a aplicação com Uvicorn (worker assíncrono)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]