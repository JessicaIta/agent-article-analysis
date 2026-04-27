# agent-article-analysis
## Repositório do agente que analisa artigos científicos


Este projeto implementa um sistema multi-agente orquestrado para a análise automatizada de artigos científicos, utilizando o framework LangGraph para gerenciar o fluxo de trabalho. A arquitetura segue um padrão de design modular, onde um Supervisor (Orchestrator) atua como o cérebro central, delegando tarefas específicas para agentes especializados: o rag_agent, focado na recuperação de informações contextuais em documentos técnicos, e o analyst_agent, responsável por sintetizar os dados e gerar insights profundos sobre os papers processados. Além disso cada agente possui um script correspondente com tools relacionadas.

A camada principal de infraestrutura e dados utiliza o ChromaDB para armazenamento vetorial e recuperação de documentos, permitindo que o sistema realize buscas por similaridade sem sobrecarregar a memória RAM. Os scripts de ingestão automatizam a transformação de PDFs brutos em trechos vetorizados, enquanto o main.py expõe uma API via FastAPI para interação externa. Toda a lógica de estado e persistência é gerenciada por checkpointers, garantindo que as threads de conversa sejam mantidas de forma resiliente em uma base SQLite.

O desenvolvimento priorizou a escalabilidade e a eficiência de recursos, separando claramente as definições de agentes, ferramentas e configurações principais no diretório app/core. Esta organização permite que novos agentes ou ferramentas de análise sejam acoplados ao grafo de execução, facilitando a manutenção e a expansão do sistema.


### Limitações:

Foi priorizado um MVP básico da aplicação com as funções obrigatórias, porém muitos problemas ocorreram devido a limitações da API gratuita do Google Studio, desde número de requisições a modelos disponíveis. A máquina na qual foi desenvolvida a aplicação não possuía tanta memória para rodar o docker, o sistema de operacional e processamento de vetorização ao mesmo tempo, por isso o uso de modelos de embedding do HuggingFace foi inviável, porém o modelo do Google de emebedding também não estava disponível na API. Essa limitação física exige a adoção de estratégias rigorosas de otimização, como a transferência de carga para a nuvem e o uso de técnica de sleep entre requisições, para evitar o esgotamento da memória e garantir que a orquestração dos agentes ocorra de forma fluida e resiliente.

Inclusive optou-se pelo modelo Gemma devido a limitações de número de requisições por minuto do modelo Flash na API gratuita. Tentou-se implementar o básico do projeto no tempo estipulado, embora vários ajustes possam ser realizados porém é necessário que se tenha mais recursos computacionais e modelos disponíveis. Todos os arquivos construídos estão disponíveis neste repositório.
