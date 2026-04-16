#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR转JSON工具

将拍照识别的题目转换为结构化的JSON格式，确保数据完全正确
"""

import json
import re
import time
from ocr_helper import extract_text_from_image, parse_question_from_text

def ocr_to_json(image_file):
    """
    将图片中的题目识别并转换为JSON格式
    
    Args:
        image_file: 图片文件对象
        
    Returns:
        dict: 结构化的题目数据
    """
    # 提取文本
    extracted_text = extract_text_from_image(image_file)
    
    if not extracted_text or "⚠️" in extracted_text:
        return None
    
    # 解析题目
    parsed_data = parse_question_from_text(extracted_text)
    
    # 构建结构化JSON
    question_json = {
        "id": f"ocr_{int(time.time())}",
        "article_summary": parsed_data.get("article", "")[:100] + "..." if parsed_data.get("article", "") else "",
        "full_article": parsed_data.get("article", ""),
        "question": parsed_data.get("question", ""),
        "options": parsed_data.get("options", {"A": "", "B": "", "C": "", "D": ""}),
        "correct_answer": "",
        "student_answer": "",
        "analysis": {
            "textual_evidence": "",
            "distractor_analysis": "",
            "cognitive_diagnosis": "",
            "remedial_plan": ""
        },
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "difficulty": "medium",
        "ability_dimensions": {
            "vocabulary": 0.5,
            "grammar": 0.5,
            "inference": 0.5,
            "main_idea": 0.5,
            "details": 0.5,
            "vocabulary_in_context": 0.5
        }
    }
    
    return question_json

def validate_json_structure(data):
    """
    验证JSON结构的有效性
    
    Args:
        data: 要验证的数据
        
    Returns:
        bool: 是否有效
    """
    required_fields = ["question", "options"]
    for field in required_fields:
        if field not in data:
            return False
    
    # 验证选项格式
    if not isinstance(data.get("options"), dict):
        return False
    
    for opt in ["A", "B", "C", "D"]:
        if opt not in data["options"]:
            data["options"][opt] = ""
    
    return True

def save_to_json(data, output_file="ocr_result.json"):
    """
    保存数据到JSON文件
    
    Args:
        data: 要保存的数据
        output_file: 输出文件路径
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"数据已保存到 {output_file}")

def load_from_json(input_file="ocr_result.json"):
    """
    从JSON文件加载数据
    
    Args:
        input_file: 输入文件路径
        
    Returns:
        dict: 加载的数据
    """
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"加载JSON文件失败: {e}")
        return None

if __name__ == "__main__":
    import time
    import sys
    
    if len(sys.argv) != 2:
        print("用法: python ocr_to_json.py <image_file>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # 模拟文件对象
    class MockFile:
        def __init__(self, path):
            self.path = path
        def read(self):
            with open(self.path, 'rb') as f:
                return f.read()
    
    mock_file = MockFile(image_path)
    result = ocr_to_json(mock_file)
    
    if result:
        print("识别成功！")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        save_to_json(result)
    else:
        print("识别失败")