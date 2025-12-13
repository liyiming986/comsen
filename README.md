# KnowledgeAgent 项目实施与技术复盘报告

## 1. 开发环境与基础工具配置

为确保项目开发的稳定性与效率，本项目选用了以下标准开发栈：



* **集成开发环境 (IDE)**：采用 Trae 作为主力编辑器，利用其代码补全与调试功能提升开发效率。

* **版本控制**：严格遵循 Git 工作流，通过 `git status` 监控状态，规范执行 `git add` 与 `git commit` 操作，确保代码资产的安全管理。

* **模型接口调试**：使用 CherryStudio 进行 DeepSeek API 的前期测试与调试。在集成前，通过 `curl` 命令验证接口连通性与鉴权机制，确保下游任务调用的稳定性。

## 2. 非结构化数据处理与标准化

针对原始 PDF 文献，建立了从解析到结构化的标准处理流程。

### 2.1 解析逻辑实现

开发了 `pdf_parser.py` 模块，其核心逻辑流如下：



1. 文件读取：调用 PyPDF2 库加载 PDF 文件流。

2. 文本提取与切分：提取全量文本并按自然段落进行切分。

3. 元数据抽取：同步解析标题、作者、页码等元数据。

**核心代码逻辑**：



```
class PDFParser:

&#x20;   def parse\_pdf(self, pdf\_path: str) -> Dict\[str, Any]:

&#x20;       """

&#x20;       解析PDF文档，提取元数据及正文内容。

&#x20;       返回包含 metadata 和 content 的结构化字典。

&#x20;       """

&#x20;       with open(pdf\_path, 'rb') as file:

&#x20;           reader = PdfReader(file)

&#x20;           return {

&#x20;               "metadata": self.\_extract\_metadata(reader),

&#x20;               "content": self.\_extract\_content(reader),

&#x20;               "page\_count": len(reader.pages)

&#x20;           }
```

### 2.2 数据序列化

解析后的数据被格式化为 JSON 对象，包含段落 ID、正文文本及溯源元数据，为后续的知识抽取奠定基础。

**数据样本**：



```
{

&#x20; "source\_text\_id": "paper\_1\_page\_1\_paragraph\_1",

&#x20; "text": "In this work, we demonstrate the improved performance of SnSMWCNT...",

&#x20; "metadata": {

&#x20;   "paper\_id": "paper\_1",

&#x20;   "page": 1,

&#x20;   "paragraph\_index": 1

&#x20; }

}
```

## 3. 基于 LLM 的知识三元组抽取

本项目核心环节是利用大语言模型将非结构化文本转化为结构化知识图谱数据。

### 3.1 提示词工程 (Prompt Engineering)

为保证抽取质量，制定了严格的 Prompt 策略：



* 角色定义：设定模型为特定领域的专家角色。

* 输出约束：强制要求仅依据原文内容抽取，禁止幻觉生成，并严格限制输出格式为 JSON。

* 结构定义：明确三元组规范，即 Subject（实体）- Predicate（关系）- Object（实体）。

### 3.2 抽取工作流与效果

系统流程设计为：**段落读取 -> Prompt 封装 -> DeepSeek API 调用 -> JSON 解析 -> 数据清洗存储**。

实测显示，模型能够准确识别复杂句法结构中的实体关系：



* 材料属性关系：(SnSMWCNT heterostructures) -\[exhibit]-> (high specific capacity)

* 合成工艺关系：(SnS nanoparticles) -\[were synthesized via]-> (hydrothermal method)

## 4. 图数据库部署与图谱构建

解析所得的结构化数据最终持久化至图数据库中。

### 4.1 Neo4j 容器化部署

采用 Docker Compose 进行服务编排，映射 7474 (HTTP) 和 7687 (Bolt) 端口，并配置数据卷挂载以确保持久化存储。

### 4.2 图谱 Schema 设计与数据导入



* **Schema 设计**：采用通用 Entity 节点设计，将具体类型（如 “材料”、“方法”）作为节点属性或标签，关系类型直接映射为边类型。

* **幂等性导入**：在 Cypher 脚本中广泛使用 `MERGE` 语句，避免重复创建节点，确保图谱数据的唯一性。

**导入逻辑示例**：



```
session.run(

&#x20;   "MERGE (s:Entity {id: \$subject\_id, name: \$subject}) "

&#x20;   "MERGE (o:Entity {id: \$object\_id, name: \$object}) "

&#x20;   "MERGE (s)-\[r:RELATION {id: \$rel\_id, type: \$predicate, source\_text\_id: \$source}]->(o)",

&#x20;   \# ... 参数绑定 ...

)
```

构建完成后，图谱包含 **121 个节点** 与 **71 条关系**，形成了初步的知识网络。

## 5. Graph RAG：向量化与社区发现

为增强检索增强生成（RAG）的效果，引入了图算法与向量检索技术的混合架构。

### 5.1 社区发现 (Community Detection)

应用 Louvain 算法对图谱进行聚类分析，自动识别关系紧密的节点群组（Community）。此举有助于聚合特定主题（如 “锂电池性能”）的相关知识，优化后续的摘要生成。

### 5.2 实体向量化

使用 `BAAI/bge-small-en-v1.5` 模型对实体名称进行向量化编码，并存储于 Qdrant 向量数据库中。此策略实现了语义层面的模糊匹配（例如通过 “电池容量” 检索到 “specific capacity”），弥补了传统关键词匹配的局限性。

## 6. 智能检索模块设计

检索工具集成了两种机制，以提升召回率与准确率：



1. **向量检索 (Vector Search)**：基于 Qdrant 进行语义相似度匹配。

2. **图检索 (Graph Search)**：基于 Neo4j 查询实体的邻接节点及所属社区。

**检索成效**：以 “SnS 合成方法” 为例，系统不仅返回了具体的 “水热法”，还同步溯源了对应的论文段落，验证了 “图 + 向量” 混合检索的高精度优势。

## 7. ReAct 智能体工作流实现

基于 LlamaIndex 框架构建了 ReAct (Reasoning + Acting) Agent，赋予系统自主推理能力。

### 思考链 (Chain of Thought) 执行逻辑

当处理用户查询（如 “介绍 SnSMWCNT 异质结构的性能”）时，Agent 执行以下闭环：



1. **Reasoning (推理)**：解析用户意图，决定查询关键词 "SnSMWCNT performance"。

2. **Acting (行动)**：调用 `search_knowledge_graph` 工具。

3. **Observation (观察)**：获取 “比容量”、“循环稳定性” 等结构化数据。

4. **Conclusion (结论)**：整合信息，生成最终回答。

## 8. 技术难点与项目总结

### 8.1 问题排查与解决



| 问题类型   | 具体描述                             | 解决方案                                     |
| ------ | -------------------------------- | ---------------------------------------- |
| 服务连接异常 | Qdrant 连接报错 (Connection refused) | 排查 Docker 容器启动时序问题，重启服务并检查健康状态           |
| 数据质量控制 | LLM 早期存在非相关实体抽取问题                | 引入 Few-shot Learning（少样本提示）及强化 Prompt 约束 |
| 写入性能优化 | Neo4j 单条插入效率低下                   | 重构为批量处理事务，提升数据导入速度                       |

### 8.2 总结与展望

本项目验证了 Graph RAG 架构相较于传统 RAG 的优势。引入知识图谱有效地保留了数据间的显式关联，结合向量检索技术，在保证检索广度的同时大幅提升了精度与上下文连贯性。该架构为处理复杂领域知识问答提供了可行的技术路径。

> （注：文档部分内容可能由 AI 生成）