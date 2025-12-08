import os
import json
import random
from typing import List, Dict, Any
from dotenv import load_dotenv
from llama_index.core import Document, VectorStoreIndex
# 引入具体的 OpenAI 连接器（用于连接 DeepSeek）
from llama_index.llms.openai_like import OpenAILike

from llama_index.core.prompts import PromptTemplate

# 加载环境变量
load_dotenv()

class KnowledgeExtractor:
    def __init__(self):
        """初始化知识抽取器"""
        # 配置DeepSeek LLM
                # 配置DeepSeek LLM（通过 OpenAI 协议连接）
        self.llm = OpenAILike(
            model="deepseek-chat",
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            api_base="https://api.deepseek.com",  # 【关键】这里指定 DeepSeek 的 API 地址
            temperature=0.1,
            max_tokens=2048,
            is_chat_model=True 
        )

        
        # 设计提示词模板
        self.triplet_extraction_prompt = PromptTemplate(
            """你是一个专业的知识抽取专家，擅长从学术论文中提取因果关系三元组。
            
            请从以下文本中提取所有的因果关系三元组，格式为JSON数组，每个三元组包含subject（主语）、predicate（谓语）、object（宾语）和source_text_id（源文本ID）。
            
            要求：
            1. 只提取明确的因果关系
            2. 确保三元组的准确性和完整性
            3. 每个三元组必须包含source_text_id字段，值为输入中的source_text_id
            4. 如果没有找到因果关系，请返回空数组
            
            文本：
            {text}
            
            source_text_id：
            {source_text_id}
            
            输出格式示例：
            [{"subject": "锂离子电池", "predicate": "具有", "object": "高安全性", "source_text_id": "text_1"}]
            
            请严格按照上述格式输出，不要添加任何额外的解释或说明。
            """
        )
    
    def load_json_files(self, json_dir: str, sample_size: int = 10) -> List[str]:
        """
        加载JSON文件，随机选择指定数量的文件
        
        Args:
            json_dir: JSON文件目录
            sample_size: 要选择的文件数量
            
        Returns:
            选中的JSON文件路径列表
        """
        # 获取所有JSON文件
        json_files = [os.path.join(json_dir, f) for f in os.listdir(json_dir) if f.endswith(".json")]
        
        # 随机选择指定数量的文件
        if len(json_files) > sample_size:
            selected_files = random.sample(json_files, sample_size)
        else:
            selected_files = json_files
        
        return selected_files
    
    def extract_triplets_from_text(self, text: str, source_text_id: str) -> List[Dict[str, str]]:
        """
        从单个文本块中提取三元组
        
        Args:
            text: 文本内容
            source_text_id: 源文本ID
            
        Returns:
            提取的三元组列表
        """
        # 构建提示词
        prompt = self.triplet_extraction_prompt.format(
            text=text,
            source_text_id=source_text_id
        )
        
        # 调用LLM API
        response = self.llm.complete(prompt)
        
        # 解析响应
        try:
            triplets = json.loads(str(response))
            if isinstance(triplets, list):
                return triplets
            else:
                return []
        except json.JSONDecodeError:
            print(f"解析LLM响应失败: {response}")
            return []
    
    def process_json_file(self, json_path: str, output_dir: str) -> None:
        """
        处理单个JSON文件，提取三元组
        
        Args:
            json_path: JSON文件路径
            output_dir: 输出目录
        """
        # 加载JSON文件
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # 提取三元组
        all_triplets = []
        for i, text_block in enumerate(data["content"]):
            # 生成唯一的source_text_id
            source_text_id = f"{os.path.basename(json_path)}_{i}"
            
            # 提取三元组
            triplets = self.extract_triplets_from_text(
                text_block["text"],
                source_text_id
            )
            
            all_triplets.extend(triplets)
        
        # 生成输出文件名
        json_name = os.path.basename(json_path)
        triplet_name = os.path.splitext(json_name)[0] + "_triplets.json"
        output_path = os.path.join(output_dir, triplet_name)
        
        # 写入输出文件
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(all_triplets, f, ensure_ascii=False, indent=2)
        
        print(f"已处理: {json_name} -> {triplet_name}, 提取了 {len(all_triplets)} 个三元组")
    
    def batch_extract_triplets(self, json_dir: str, output_dir: str, sample_size: int = 10) -> None:
        """
        批量处理JSON文件，提取三元组
        
        Args:
            json_dir: JSON文件目录
            output_dir: 输出目录
            sample_size: 要处理的文件数量
        """
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 加载JSON文件
        selected_files = self.load_json_files(json_dir, sample_size)
        
        # 处理每个文件
        for json_file in selected_files:
            self.process_json_file(json_file, output_dir)
        
        print(f"批量处理完成，共处理 {len(selected_files)} 个JSON文件")

# 主函数，用于测试
if __name__ == "__main__":
    extractor = KnowledgeExtractor()
    
    # 批量提取三元组
    extractor.batch_extract_triplets(
        "data/json_raw",
        "data/json_triplets",
        sample_size=10
    )
