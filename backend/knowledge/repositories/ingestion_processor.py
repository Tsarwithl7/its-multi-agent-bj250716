from repositories.vector_store_repository import VectorStoreRepository
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores.utils import filter_complex_metadata
import logging
logger = logging.getLogger(__name__)

class IngestionProcessor:

    def __init__(self) -> None:
        self.vector_store = VectorStoreRepository()
        self.document_splitter = RecursiveCharacterTextSplitter(
               chunk_size = 1000,
               chunk_overlap = 200,
               separators=[
            "\n##",
            "\n**",
            "\n\n",
            "\n",
            ".",
            "。",
            ""
        ]
        )


    def ingest_file(self, md_path:str) -> int:
        """
文档完整操作

包含阶段：文件的加载 -> 文档的切割 -> 文档的存储

Args:
    md_path: 文件的路径

Returns:
    int: 被存成功的文档数
"""
        try:
    # 1. 获取文件的路径加载到文档的列表
            text_loader = TextLoader(file_path = md_path)

    # 2.切分文档得到文档块列表
            documents = text_loader.load()
        except Exception as e:
            raise Exception(f"文档{md_path}没有找到，原因：{str(e)}")  
# 3.存储文档快到
        documents_chunk_list = self.document_splitter.split_documents(documents)
        
        clean_documents_chunks = filter_complex_metadata(documents_chunk_list)


        # 4. 无效性检查（校验 page_content 是否合法，不能为空）
        valid_documents_chunks = [
            document
            for document in clean_documents_chunks
            if document.page_content.strip()
        ]

        if not valid_documents_chunks:
            logger.error("切分后的文档块没有任何内容")
            return 0

        # 5. 存储文档块到向量数据库
        self.vector_store.add_documents(valid_documents_chunks)

        # 6. 返回保存成功的文档数
        return len(valid_documents_chunks)
                
        


    