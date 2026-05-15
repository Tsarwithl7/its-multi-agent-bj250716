import logging

from langchain_community import Chroma
from langchain_openai import OpenAIEmbeddings

from config.settings import Settings

logger = logging.getLogger(__name__)


class VectorStoreRepository:
    """
    对向量存储库的读写操作
    """
    def __init__(self):
        """
        创建向量存储库的实例
        创建嵌入模型实例
        
        """
        self.embedding = OpenAIEmbeddings(
            model=Settings.EMBEDDING_MODEL,
            openai_api_key=Settings.API_KEY,
            openai_api_base=Settings.BASE_URL,
        )
        self.vector_database = Chroma(
            persist_directory=Settings.VECTOR_STORE_PATH,
            collection_name = 'its-knowledge',
            embedding_function=self.embedding,
        ) 

    def add_documents(self, documents: list, batch_size: int = 16) -> int:
        """
        分批保存文档到向量存储库
        args1:文档列表
        args2:批量插入向量数据库中的阈值大小
        :return:保存成功的文档数量
        """
        documents_chunks_added = 0
        
        try:
            for i in range(0, len(documents), batch_size):
                batch = documents[i:i + batch_size]

                self.vector_database.add_documents(batch)

                documents_chunks_added += len(batch)
                logger.info(f"保存了 {documents_chunks_added} 个文档")  
        except Exception as e:
            logger.error(f"保存文档失败: {e}")
            raise e
            
        return documents_chunks_added    

        
         

