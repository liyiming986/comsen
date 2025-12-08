import os
import json
from typing import List, Dict, Any
from dotenv import load_dotenv
from llama_index.core.agent import ReActAgent
from llama_index.core.llms import LLM
from llama_index.core.tools import FunctionTool

# 加载环境变量
load_dotenv()

class KnowledgeAgent:
    def __init__(self, rag_engine):
        """初始化知识智能体"""
        # 保存RAG引擎实例
        self.rag_engine = rag_engine
        
        # 配置DeepSeek LLM
        from llama_index.llms.deepseek import DeepSeek
        self.llm = DeepSeek(
            model="deepseek-chat",
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            temperature=0.1,
            max_tokens=2048
        )
        
        # 创建工具列表
        self.tools = self.create_tools()
        
        # 创建ReAct智能体
        self.agent = self.create_agent()
        
        print("知识智能体初始化完成")
    
    def create_tools(self) -> List[FunctionTool]:
        """创建智能体使用的工具列表"""
        # 定义检索工具
        def search_knowledge_graph(query: str, top_k: int = 10) -> str:
            """
            搜索知识图谱，返回相关结果
            
            Args:
                query: 搜索查询
                top_k: 返回结果数量
                
            Returns:
                搜索结果的JSON字符串
            """
            results = self.rag_engine.retrieve(query, top_k)
            return json.dumps(results, ensure_ascii=False, indent=2)
        
        # 定义获取社区摘要工具
        def get_community_summary(community_id: int) -> str:
            """
            获取指定社区的摘要
            
            Args:
                community_id: 社区ID
                
            Returns:
                社区摘要
            """
            return self.rag_engine.get_community_summary(community_id)
        
        # 定义统计工具
        def get_graph_statistics() -> str:
            """
            获取知识图谱统计信息
            
            Returns:
                统计信息的JSON字符串
            """
            stats = self.rag_engine.neo4j_manager.count_nodes_and_relationships()
            return json.dumps(stats, ensure_ascii=False, indent=2)
        
        # 创建工具实例
        tools = [
            FunctionTool.from_defaults(
                fn=search_knowledge_graph,
                name="search_knowledge_graph",
                description="搜索知识图谱，获取与查询相关的实体、关系和社区信息"
            ),
            FunctionTool.from_defaults(
                fn=get_community_summary,
                name="get_community_summary",
                description="获取指定社区的摘要信息"
            ),
            FunctionTool.from_defaults(
                fn=get_graph_statistics,
                name="get_graph_statistics",
                description="获取知识图谱的统计信息，包括节点数和关系数"
            )
        ]
        
        return tools
    
    def create_agent(self) -> ReActAgent:
        """创建ReAct智能体"""
        # 定义系统提示词
        system_prompt = """你是一个基于知识图谱的智能助手，擅长回答关于学术论文的问题。
        
        你可以使用以下工具：
        1. search_knowledge_graph: 搜索知识图谱，获取与查询相关的实体、关系和社区信息
        2. get_community_summary: 获取指定社区的摘要信息
        3. get_graph_statistics: 获取知识图谱的统计信息
        
        请遵循以下步骤回答问题：
        1. 分析用户的问题，确定需要使用的工具
        2. 调用相应的工具获取信息
        3. 根据工具返回的结果，生成最终答案
        4. 确保答案准确、简洁，并提供知识来源（如果有）
        5. 如果工具返回的结果不足以回答问题，可以多次调用工具或向用户提问
        
        请使用中文回答用户的问题。
        """
        
        # 创建ReAct智能体
        agent = ReActAgent(
            llm=self.llm,
            tools=self.tools,
            system_prompt=system_prompt,
            verbose=True
        )
        
        return agent
    
    async def chat(self, query: str) -> str:
        """与智能体对话"""
        response = await self.agent.run(query)
        return str(response)
    
    def run(self):
        """启动交互式对话"""
        import asyncio
        
        print("欢迎使用知识智能体！")
        print("你可以问我关于学术论文的问题，输入'退出'结束对话。")
        
        while True:
            query = input("\n你: ")
            
            if query.strip() == "退出":
                print("再见！")
                break
            
            try:
                response = asyncio.run(self.chat(query))
                print(f"智能体: {response}")
            except Exception as e:
                print(f"发生错误: {e}")
                import traceback
                traceback.print_exc()
                print("请稍后再试。")

# 主函数，用于测试
if __name__ == "__main__":
    from rag_engine import RAGEngine
    from neo4j_manager import Neo4jManager
    
    try:
# 创建Neo4j管理器实例


        neo4j_manager = Neo4jManager()
        
        # 创建RAG引擎实例
        rag_engine = RAGEngine(neo4j_manager)
        
        # 创建知识智能体实例
        agent = KnowledgeAgent(rag_engine)
        
        # 启动交互式对话
        agent.run()
    except Exception as e:
        print(f"启动失败: {e}")
    finally:
        # 关闭资源
        if 'neo4j_manager' in locals():
            neo4j_manager.close()
