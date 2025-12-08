# KnowledgeAgent项目完整实施计划

## 项目概述
本项目旨在构建一个基于大语言模型的知识图谱系统，从PDF论文中提取知识，构建知识图谱，并实现智能检索和对话功能。

## 实施步骤

### 1. PDF文献解析与JSON格式化

**目标**：将PDF论文转换为结构化JSON格式

**实施内容**：
- 编写`pdf_parser.py`，使用PyMuPDF(fitz)库
- 设计JSON结构，包含：
  - 文件元数据（文件名、总页数）
  - 文本块（内容、页码、坐标、章节信息）
- 实现批量处理功能
- 输出目录：`data/json_raw`

**技术栈**：Python, PyMuPDF

### 2. LLM驱动的知识三元组抽取

**目标**：从JSON文本中抽取因果关系三元组

**实施内容**：
- 编写`knowledge_extractor.py`
- 配置DeepSeek API，使用环境变量管理密钥
- 基于LlamaIndex框架设计智能体工作流：
  - 从`data/json_raw`随机选择10个JSON文件
  - 遍历文本块，调用LLM API
- 提示词设计：抽取因果关系三元组
- 输出格式：`{"subject": "", "predicate": "", "object": "", "source_text_id": ""}`
- 输出目录：`data/json_triplets`

**技术栈**：Python, LlamaIndex, DeepSeek API

### 3. Neo4j部署与知识图谱构建

**目标**：部署Neo4j并构建知识图谱

**实施内容**：
- 使用现有`docker-compose.yml`部署Neo4j
- 编写`neo4j_manager.py`：
  - 连接Neo4j数据库
  - 设计图谱模式（节点类型、关系类型、属性）
  - 实现批量导入三元组功能
  - 支持分层标签和溯源关系

**技术栈**：Docker, Neo4j, Cypher, Python

### 4. Graph RAG构建

**目标**：实现知识图谱社区化和向量化

**实施内容**：
- 编写`rag_engine.py`
- 社区发现：使用Neo4j GDS库的Louvain算法
- 社区摘要生成：利用LLM生成社区核心主题
- 节点/关系嵌入：使用Embedding模型
- 向量存储：集成向量数据库

**技术栈**：Python, Neo4j GDS, Embedding模型, 向量数据库

### 5. 智能检索工具构建

**目标**：实现基于Graph RAG的智能检索

**实施内容**：
- 扩展`rag_engine.py`
- 实现混合检索策略：
  - 语义相似度检索
  - 图结构路径搜索
  - 社区摘要整合
- 设计`Tool`函数，接收自然语言查询
- 输出结构化检索结果

**技术栈**：Python, LlamaIndex, Neo4j, 向量数据库

### 6. ReAct智能体工作流构建

**目标**：实现基于ReAct范式的智能对话系统

**实施内容**：
- 编写`agent_app.py`
- 基于LlamaIndex构建ReAct Agent
- 集成智能检索工具
- 实现多步思考和工具调用
- 支持多轮对话

**技术栈**：Python, LlamaIndex, ReAct Agent, DeepSeek API

## 预期交付物

1. **代码文件**：
   - `src/pdf_parser.py`
   - `src/knowledge_extractor.py`
   - `src/neo4j_manager.py`
   - `src/rag_engine.py`
   - `src/agent_app.py`
   - `docker-compose.yml`
   - `requirements.txt`

2. **数据文件**：
   - PDF解析后的JSON文件（`data/json_raw`）
   - 三元组JSON文件（`data/json_triplets`）

3. **实践报告**：
   - 包含所有步骤的详细描述、示例和截图
   - 遇到的问题及解决方案
   - 心得体会

## 实施顺序

1. PDF解析与JSON格式化
2. LLM驱动的知识三元组抽取
3. Neo4j部署与知识图谱构建
4. Graph RAG构建
5. 智能检索工具构建
6. ReAct智能体工作流构建

## 依赖管理

所有依赖将记录在`requirements.txt`中，包括：
- PyMuPDF
- LlamaIndex
- Neo4j Python Driver
- DeepSeek SDK
- 向量数据库客户端
- 其他辅助库

## 注意事项

- API密钥将通过环境变量管理，不硬编码
- 代码将遵循Python最佳实践
- 所有步骤将进行充分测试
- 结果将进行可视化展示

现在我已经完成了详细的实施计划，等待用户批准后开始执行。