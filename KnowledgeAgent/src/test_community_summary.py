#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试获取社区摘要功能
"""

from rag_engine import RAGEngine
from neo4j_manager import Neo4jManager

if __name__ == "__main__":
    try:
        # 创建Neo4j管理器实例
        neo4j_manager = Neo4jManager()
        print("Neo4j连接成功")
        
        # 创建RAG引擎实例
        rag_engine = RAGEngine(neo4j_manager)
        print("RAG引擎初始化完成")
        
        # 测试获取社区摘要功能
        community_id = 1
        summary = rag_engine.get_community_summary(community_id)
        print(f"社区 {community_id} 的摘要: {summary}")
        
        # 测试不同社区ID
        community_id = 2
        summary = rag_engine.get_community_summary(community_id)
        print(f"社区 {community_id} 的摘要: {summary}")
        
        print("测试完成")
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 关闭资源
        if 'neo4j_manager' in locals():
            neo4j_manager.close()