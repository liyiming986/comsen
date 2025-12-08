import os
import json
import numpy as np
from typing import List, Dict, Any, Tuple
from dotenv import load_dotenv
from llama_index.core import VectorStoreIndex, Document
from llama_index.core.embeddings import resolve_embed_model
from neo4j import GraphDatabase

# 加载环境变量
load_dotenv()

class RAGEngine:
    def __init__(self, neo4j_manager):
        """初始化RAG引擎"""
        # 保存Neo4j管理器实例
        self.neo4j_manager = neo4j_manager
        
        # 配置嵌入模型
        self.embedding_model = resolve_embed_model("local:BAAI/bge-small-en-v1.5")
        
        print("RAG引擎初始化完成")
    

    
    def community_detection(self, algorithm: str = "louvain", **kwargs):
        """
        执行社区发现算法
        
        Args:
            algorithm: 社区发现算法，支持louvain或label_propagation
            **kwargs: 算法参数
            
        Returns:
            社区发现结果
        """
        with self.neo4j_manager.driver.session() as session:
            if algorithm == "louvain":
                # 使用Louvain算法进行社区发现
                result = session.run(
                    "CALL gds.louvain.stream('myGraph') "
                    "YIELD nodeId, communityId "
                    "RETURN gds.util.asNode(nodeId).name AS name, communityId "
                    "ORDER BY communityId"
                )
            elif algorithm == "label_propagation":
                # 使用Label Propagation算法进行社区发现
                result = session.run(
                    "CALL gds.labelPropagation.stream('myGraph') "
                    "YIELD nodeId, communityId "
                    "RETURN gds.util.asNode(nodeId).name AS name, communityId "
                    "ORDER BY communityId"
                )
            else:
                raise ValueError(f"不支持的社区发现算法: {algorithm}")
            
            # 处理结果
            communities = {}
            for record in result:
                community_id = record["communityId"]
                if community_id not in communities:
                    communities[community_id] = []
                communities[community_id].append(record["name"])
            
            print(f"社区发现完成，共发现 {len(communities)} 个社区")
            return communities
    
    def generate_community_summary(self, community: List[str]) -> str:
        """
        生成社区摘要
        
        Args:
            community: 社区中的实体列表
            
        Returns:
            社区摘要文本
        """
        # 这里可以使用LLM生成社区摘要
        # 简单实现：返回社区实体的连接字符串
        summary = f"这个社区包含以下实体: {', '.join(community)}"
        return summary
    

    

    
    def graph_search(self, user_query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        在知识图谱中执行搜索
        
        Args:
            user_query: 用户查询
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        # 在知识图谱中搜索相关路径
        with self.neo4j_manager.driver.session() as session:
            # 查找与查询相关的实体和关系
            graph_results = session.run(
                "MATCH (s)-[r]->(o) "
                "WHERE toLower(s.name) CONTAINS toLower($search_query) OR "
                "      toLower(o.name) CONTAINS toLower($search_query) OR "
                "      toLower(r.type) CONTAINS toLower($search_query) "
                "RETURN s.name AS subject, r.type AS predicate, o.name AS object, r.source_text_id AS source "
                "LIMIT $limit",
                search_query=user_query,
                limit=top_k
            )
            
            graph_results_list = [record for record in graph_results]
        
        # 处理结果
        results = []
        for result in graph_results_list:
            results.append({
                "type": "graph",
                "score": 1.0,  # 简单起见，给图检索结果一个固定分数
                "payload": {
                    "subject": result["subject"],
                    "predicate": result["predicate"],
                    "object": result["object"],
                    "source": result["source"]
                }
            })
        
        return results
    
    def retrieve(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        执行检索，返回相关结果
        
        Args:
            query: 用户查询
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        return self.graph_search(user_query=query, top_k=top_k)
    
    def get_community_summary(self, community_id: int) -> str:
        """
        获取指定社区的摘要
        
        Args:
            community_id: 社区ID
            
        Returns:
            社区摘要
        """
        # 这里可以从数据库或缓存中获取社区摘要
        # 简单实现：返回社区ID信息
        return f"这是社区 {community_id} 的摘要"

# 主函数，用于测试
if __name__ == "__main__":
    from neo4j_manager import Neo4jManager
    
    # 创建Neo4j管理器实例
    neo4j_manager = Neo4jManager()
    
    try:
        # 创建RAG引擎实例
        rag_engine = RAGEngine(neo4j_manager)
        
        # 测试检索功能
        query = "锂离子电池"
        results = rag_engine.retrieve(query, top_k=5)
        print(f"\n检索结果 for '{query}':")
        for i, result in enumerate(results):
            print(f"\n结果 {i + 1}:")
            print(f"类型: {result['type']}")
            print(f"分数: {result['score']}")
            print(f"内容: {result['payload']}")
    finally:
        # 关闭连接
        neo4j_manager.close()
