import os
import json
from typing import List, Dict, Any
from neo4j import GraphDatabase
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Neo4jManager:
    def __init__(self):
        """初始化Neo4j管理器"""
        # 获取Neo4j连接信息
        self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.username = os.getenv("NEO4J_USERNAME", "neo4j")
        self.password = os.getenv("NEO4J_PASSWORD", "password")
        
        # 创建数据库驱动
        self.driver = GraphDatabase.driver(
            self.uri,
            auth=(self.username, self.password)
        )
        
        # 测试连接
        self.test_connection()
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            with self.driver.session() as session:
                result = session.run("RETURN 1 AS count")
                for record in result:
                    print(f"Neo4j连接成功，返回结果: {record['count']}")
        except Exception as e:
            print(f"Neo4j连接失败: {e}")
            raise
    
    def close(self):
        """关闭数据库连接"""
        self.driver.close()
    
    def create_constraints(self):
        """创建数据库约束，确保数据完整性"""
        with self.driver.session() as session:
            # 创建实体唯一性约束
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE")
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE")
            
            # 创建文本块唯一性约束
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (t:TextBlock) REQUIRE t.id IS UNIQUE")
            
            print("已创建数据库约束")
    
    def create_schema(self):
        """创建知识图谱模式"""
        with self.driver.session() as session:
            # 这里不需要显式创建节点和关系类型
            # Neo4j是 schema-optional 的，会自动创建
            print("知识图谱模式初始化完成")
    
    def import_triplet(self, triplet: Dict[str, str]):
        """导入单个三元组到数据库"""
        with self.driver.session() as session:
            # 创建或合并主语节点
            session.run(
                "MERGE (s:Entity {name: $subject}) "
                "ON CREATE SET s.id = randomUUID(), s.type = 'Subject'",
                subject=triplet["subject"]
            )
            
            # 创建或合并宾语节点
            session.run(
                "MERGE (o:Entity {name: $object}) "
                "ON CREATE SET o.id = randomUUID(), o.type = 'Object'",
                object=triplet["object"]
            )
            
            # 创建关系
            session.run(
                "MATCH (s:Entity {name: $subject}) "
                "MATCH (o:Entity {name: $object}) "
                "MERGE (s)-[r:RELATIONSHIP {type: $predicate, source_text_id: $source_text_id}]->(o) "
                "ON CREATE SET r.id = randomUUID()",
                subject=triplet["subject"],
                predicate=triplet["predicate"],
                object=triplet["object"],
                source_text_id=triplet["source_text_id"]
            )
    
    def import_triplets_from_file(self, triplet_file: str):
        """从JSON文件导入三元组"""
        # 加载三元组文件
        with open(triplet_file, "r", encoding="utf-8") as f:
            triplets = json.load(f)
        
        # 导入每个三元组
        for i, triplet in enumerate(triplets):
            self.import_triplet(triplet)
            if (i + 1) % 100 == 0:
                print(f"已导入 {i + 1} 个三元组")
        
        print(f"文件 {triplet_file} 导入完成，共导入 {len(triplets)} 个三元组")
    
    def batch_import_triplets(self, triplet_dir: str):
        """批量导入三元组文件"""
        # 获取所有三元组文件
        triplet_files = [os.path.join(triplet_dir, f) for f in os.listdir(triplet_dir) if f.endswith("_triplets.json")]
        
        # 导入每个文件
        for triplet_file in triplet_files:
            self.import_triplets_from_file(triplet_file)
        
        print(f"批量导入完成，共处理 {len(triplet_files)} 个文件")
    
    def visualize_graph(self, limit: int = 100):
        """可视化知识图谱（返回Cypher查询结果）"""
        with self.driver.session() as session:
            result = session.run(
                "MATCH (s)-[r]->(o) "
                "RETURN s, r, o "
                "LIMIT $limit",
                limit=limit
            )
            
            # 打印结果数量
            records = list(result)
            print(f"查询到 {len(records)} 条关系")
            
            return records
    
    def count_nodes_and_relationships(self):
        """统计节点和关系数量"""
        with self.driver.session() as session:
            # 统计节点数量
            node_result = session.run("MATCH (n) RETURN COUNT(n) AS node_count")
            node_count = list(node_result)[0]["node_count"]
            
            # 统计关系数量
            rel_result = session.run("MATCH ()-[r]->() RETURN COUNT(r) AS rel_count")
            rel_count = list(rel_result)[0]["rel_count"]
            
            print(f"知识图谱统计: 节点数 = {node_count}, 关系数 = {rel_count}")
            
            return {
                "node_count": node_count,
                "rel_count": rel_count
            }

# 主函数，用于测试
if __name__ == "__main__":
    # 创建Neo4j管理器实例
    manager = Neo4jManager()
    
    try:
        # 创建约束
        manager.create_constraints()
        
        # 创建模式
        manager.create_schema()
        
        # 导入三元组（如果有文件的话）
        triplet_dir = r"d:\git\comsen\KnowledgeAgent\data\json_triplets"
        if os.path.exists(triplet_dir) and os.listdir(triplet_dir):
            manager.batch_import_triplets(triplet_dir)
        else:
            print("未找到三元组文件，跳过导入")
        
        # 统计节点和关系数量
        manager.count_nodes_and_relationships()
    finally:
        # 关闭连接
        manager.close()
