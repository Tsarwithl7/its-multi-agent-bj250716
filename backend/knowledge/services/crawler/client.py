import os.path
from http.client import HTTPException
from services.crawler.parser import HtmlParser
from config.settings import settings
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class KnowledgeApiClient:
    """主要提供一个方法 获取网络知识"""

    @staticmethod
    def  fetch_knowledge_content(knowledge_no:str)->str:
        """根据知识库编号 获取联想知识库内容(data部分)"""
        try:
            # 1.定义URL

            # https://iknow.lenovo.com.cn/knowledgeapi/api/knowledge/knowledgeDetails?knowledgeNo=9999
            knowledge_base_url=f"{settings.KNOWLEDGE_BASE_URL}/knowledgeapi/api/knowledge/knowledgeDetails"

            # 2.定义param
            params={"knowledgeNo":knowledge_no}

            # 3.发送请求
            session = requests.Session()
            session.headers.update(
                {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KnowledgeCrawler/0.1",
                    "Accept": "application/json, text/plain, */*",
                }
            )
            retry = Retry(
                total=3,
                connect=3,
                read=3,
                backoff_factor=0.6,
                status_forcelist=(429, 500, 502, 503, 504),
                allowed_methods=("GET",),
            )
            session.mount("https://", HTTPAdapter(max_retries=retry))

            # timeout=(connect_timeout, read_timeout)
            response=session.get(url=knowledge_base_url, params=params, timeout=(10, 30))
            response.raise_for_status()

            # 4.得到结果(知识库内容)
            response_dict=response.json()
            # 5.获取data
            return  response_dict['data']
        except HTTPException as  e:
            raise HTTPException(f"发送知识库请求失败:{e}")


if __name__ == '__main__':

    knowledge_content=KnowledgeApiClient.fetch_knowledge_content(knowledge_no=1)

    print(f"知识库1数据内容:\n{knowledge_content}")

    parser=HtmlParser()
    md_content=parser.parse_html_to_markdown(1,knowledge_content)

    file_name_path=os.path.dirname(__file__)

    file_name=os.path.join(file_name_path,"test_01.md")

    with open(file_name, 'w', encoding='utf-8') as f:
        f.write(md_content)






