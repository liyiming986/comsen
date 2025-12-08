import os
import fitz
import json
from typing import List, Dict, Any

class PDFParser:
    def __init__(self):
        """初始化PDF解析器"""
        pass
    
    def parse_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        解析单个PDF文件，提取文本块及其元数据
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            包含PDF解析结果的字典
        """
        doc = fitz.open(pdf_path)
        pdf_name = os.path.basename(pdf_path)
        
        result = {
            "file_name": pdf_name,
            "total_pages": len(doc),
            "content": []
        }
        
        # 遍历每一页
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # 提取页面文本块
            blocks = page.get_text("blocks")
            
            for block in blocks:
                # 过滤掉空白块
                if block[4].strip():
                    text_block = {
                        "page_number": page_num + 1,  # 页码从1开始
                        "text": block[4].strip(),
                        "bbox": {
                            "x0": block[0],
                            "y0": block[1],
                            "x1": block[2],
                            "y1": block[3]
                        },
                        "block_type": "text",
                        "chapter_title": "",  # 后续可优化为自动识别章节标题
                        "section_level": 0
                    }
                    result["content"].append(text_block)
        
        doc.close()
        return result
    
    def process_pdf(self, pdf_path: str, output_dir: str) -> None:
        """
        处理单个PDF文件，生成对应的JSON文件
        
        Args:
            pdf_path: PDF文件路径
            output_dir: JSON文件输出目录
        """
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 解析PDF
        parsed_data = self.parse_pdf(pdf_path)
        
        # 生成输出文件名
        pdf_name = os.path.basename(pdf_path)
        json_name = os.path.splitext(pdf_name)[0] + ".json"
        output_path = os.path.join(output_dir, json_name)
        
        # 写入JSON文件
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(parsed_data, f, ensure_ascii=False, indent=2)
        
        print(f"已处理: {pdf_name} -> {json_name}")
    
    def batch_process_pdfs(self, pdf_dir: str, output_dir: str) -> None:
        """
        批量处理PDF文件
        
        Args:
            pdf_dir: 包含PDF文件的目录
            output_dir: JSON文件输出目录
        """
        # 获取目录中所有PDF文件
        pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith(".pdf")]
        
        for pdf_file in pdf_files:
            pdf_path = os.path.join(pdf_dir, pdf_file)
            self.process_pdf(pdf_path, output_dir)
        
        print(f"批量处理完成，共处理 {len(pdf_files)} 个PDF文件")

# 主函数，用于测试
if __name__ == "__main__":
    parser = PDFParser()
    
    # 测试单个PDF处理
    # parser.process_pdf("data/pdfs/sample.pdf", "data/json_raw")
    
    # 批量处理PDF
    parser.batch_process_pdfs("data/pdfs", "data/json_raw")
