# KnowledgeAgent

## 项目概述

KnowledgeAgent是一个基于大语言模型的知识图谱构建与应用系统，主要用于从学术论文中提取结构化知识，并构建知识图谱用于智能问答和知识检索。

## 目录结构

```
KnowledgeAgent/
├── data/                  # 数据仓库
│   ├── pdfs/              # 原始PDF论文
│   ├── json_raw/          # Day 3-5解析的JSON文本
│   └── json_triplets/     # Day 6-9抽取的三元组数据
├── src/                   # 源代码
│   ├── __init__.py        # Python包标识
│   ├── pdf_parser.py      # PDF处理模块
│   ├── knowledge_extractor.py # LLM知识抽取模块
│   ├── neo4j_manager.py   # 数据库管理模块
│   ├── rag_engine.py      # Graph RAG核心逻辑
│   └── agent_app.py       # 智能体对话主程序
├── test_scripts/          # 测试脚本
│   ├── test_api.py
│   └── test_neo4j_conn.py
├── docker-compose.yml     # 数据库部署配置
├── requirements.txt       # 依赖包列表
└── README.md              # 项目说明书
```

## 功能模块

### 1. PDF处理模块 (pdf_parser.py)
- 负责将PDF论文转换为结构化的JSON格式
- 支持批量处理和单文件处理
- 提取论文的标题、作者、摘要、正文等信息

### 2. 知识抽取模块 (knowledge_extractor.py)
- 利用大语言模型从JSON文本中提取三元组知识
- 支持自定义抽取规则和模板
- 处理复杂的学术文本结构

### 3. 数据库管理模块 (neo4j_manager.py)
- 负责与Neo4j数据库的连接和交互
- 实现知识图谱的创建、更新和查询
- 支持批量导入和事务处理

### 4. Graph RAG核心逻辑 (rag_engine.py)
- 实现基于知识图谱的检索增强生成
- 结合向量检索和图检索
- 优化检索结果的相关性和准确性

### 5. 智能体对话主程序 (agent_app.py)
- 提供用户交互界面
- 处理用户查询并生成响应
- 集成所有功能模块

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动数据库

```bash
docker-compose up -d
```

### 3. 运行示例

```bash
python src/agent_app.py
```

## 使用说明

### PDF处理

```python
from src.pdf_parser import PDFParser

parser = PDFParser()
parser.process_pdf('data/pdfs/sample.pdf', 'data/json_raw/')
```

### 知识抽取

```python
from src.knowledge_extractor import KnowledgeExtractor

extractor = KnowledgeExtractor()
extractor.extract_triplets('data/json_raw/sample.json', 'data/json_triplets/')
```

### 数据库操作

```python
from src.neo4j_manager import Neo4jManager

manager = Neo4jManager()
manager.import_triplets('data/json_triplets/sample_triplets.json')
```

### RAG查询

```python
from src.rag_engine import RAGEngine

rag = RAGEngine()
response = rag.query('什么是知识图谱？')
print(response)
```

## 技术栈

- **Python 3.10+**
- **大语言模型**: OpenAI API
- **数据库**: Neo4j 5.15.0
- **PDF处理**: PyPDF2, PyMuPDF
- **RAG框架**: LangChain
- **向量检索**: FAISS, ChromaDB

## 开发计划

### Day 1-2: 项目初始化和环境搭建
### Day 3-5: PDF解析模块开发
### Day 6-9: 知识抽取模块开发
### Day 10-13: 数据库管理模块开发
### Day 14-16: Graph RAG核心逻辑开发
### Day 17-19: 智能体对话主程序开发
### Day 20-21: 测试和优化

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License
