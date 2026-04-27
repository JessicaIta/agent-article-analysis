import gc # Importe o garbage collector no topo do arquivo

async def main():
    logger.info(" Iniciando o processo de Setup Completo...")

    try:
        logger.info(" Inicializando banco de dados SQLite...")
        await get_checkpointer()

        logger.info(" Baixando papers do ArXiv...")
        paths = download_papers()

        if not paths:
            logger.error(" Nenhum paper foi baixado.")
            return

        logger.info(f" Processando {len(paths)} documentos sequencialmente...")

        # MUDANÇA CRÍTICA: Processar UM por UM
        for path in paths:
            filename = os.path.basename(path)
            logger.info(f" Processando: {filename}")

            # Passamos apenas uma lista com UM path para o split_papers
            chunks = await split_papers([path])
            
            if chunks:
                await async_add_vector(chunks)
                logger.info(f" {filename} ingerido com sucesso.")
                
                del chunks
                gc.collect() 
            else:
                logger.warning(f" Falha ao processar {filename}")

        logger.info(" Setup finalizado com sucesso!")

    except Exception as e:
        logger.error(f" Erro crítico durante o setup: {str(e)}")
        sys.exit(1)