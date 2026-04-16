#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR + LLM 混合识别模块

结合PaddleOCR的高准确率和LLM的智能修正能力
"""

import json
import time
from openai import OpenAI

API_KEY = "sk-Lc44WoEuPNrhkwHxMtz3bREXKGmES8HuTqsYrauJtC0gojCU"
BASE_URL = "https://api.moonshot.cn/v1"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def hybrid_recognition(image_file):
    """
    OCR + LLM 混合识别
    
    Args:
        image_file: 图片文件对象或文件路径
        
    Returns:
        dict: 识别结果
    """
    # 第一步：使用PaddleOCR识别
    print("第一步：使用PaddleOCR识别图片...")
    ocr_result = ocr_recognition(image_file)
    
    if not ocr_result["success"]:
        return ocr_result
    
    # 第二步：使用LLM修正OCR结果
    print("第二步：使用LLM修正OCR结果...")
    llm_result = llm_correction(ocr_result["data"])
    
    if llm_result["success"]:
        # 合并结果
        final_result = {
            "success": True,
            "data": {
                **llm_result["data"],
                "ocr_original": ocr_result["data"],  # 保留OCR原始结果
                "recognition_method": "OCR+LLM混合"
            }
        }
        return final_result
    
    # LLM修正失败，返回OCR结果
    return {
        "success": True,
        "data": {
            **ocr_result["data"],
            "recognition_method": "OCR",
            "llm_correction_failed": True
        }
    }

def ocr_recognition(image_file):
    """
    使用PaddleOCR识别图片
    
    Args:
        image_file: 图片文件对象或文件路径
        
    Returns:
        dict: OCR识别结果
    """
    try:
        from ocr_helper import extract_text_from_image, parse_question_from_text
        
        extracted_text = extract_text_from_image(image_file)
        
        if not extracted_text or "⚠️" in extracted_text:
            return {
                "success": False,
                "error": "OCR识别失败",
                "data": None
            }
        
        parsed = parse_question_from_text(extracted_text)
        
        return {
            "success": True,
            "data": {
                "article": parsed.get("article", ""),
                "question": parsed.get("question", ""),
                "options": parsed.get("options", {}),
                "raw_text": extracted_text,
                "confidence": "中"
            }
        }
        
    except Exception as e:
        print(f"OCR识别失败: {e}")
        return {
            "success": False,
            "error": str(e),
            "data": None
        }

def llm_correction(ocr_data):
    """
    使用LLM修正OCR结果
    
    Args:
        ocr_data: OCR识别的数据
        
    Returns:
        dict: 修正后的结果
    """
    try:
        prompt = f"""你是一位专业的英语试卷校对专家。请仔细检查以下OCR识别结果，修正其中的错误。

【OCR识别结果】
文章：
{ocr_data.get('article', '')}

题目：
{ocr_data.get('question', '')}

选项：
A. {ocr_data.get('options', {}).get('A', '')}
B. {ocr_data.get('options', {}).get('B', '')}
C. {ocr_data.get('options', {}).get('C', '')}
D. {ocr_data.get('options', {}).get('D', '')}

【原始OCR文本】
{ocr_data.get('raw_text', '')}

【修正要求】
1. **修正OCR错误**：修正拼写错误、标点错误、格式错误
2. **清理乱码**：移除所有乱码字符，特别是中文乱码和特殊符号
3. **保持原文内容**：不要添加或删除内容，只修正错误
4. **完善格式**：调整段落、标点、大小写等格式
5. **提高可读性**：确保修正后的文本流畅可读
6. **标注修正**：在corrections字段中列出所有修正的地方

【特别注意】
- 重点修正乱码字符，如 'Ⅲ'、'5a75'、'Te' 等无意义的字符
- 保持英文文本的完整性和正确性
- 修正常见的OCR错误，如字母混淆（O与0，I与1等）
- 确保修正后的文本符合英语语法和拼写规则

【输出格式】
请严格按照以下JSON格式输出：

{{
    "article": "修正后的完整文章内容",
    "question": "修正后的题目内容",
    "options": {{
        "A": "修正后的选项A内容",
        "B": "修正后的选项B内容",
        "C": "修正后的选项C内容",
        "D": "修正后的选项D内容"
    }},
    "question_type": "题目类型",
    "confidence": "识别置信度（高/中/低）",
    "corrections": [
        {{
            "location": "修正位置（如：文章第2段）",
            "original": "OCR识别的原文",
            "corrected": "修正后的文字",
            "reason": "修正原因"
        }}
    ],
    "notes": "修正说明"
}}
"""

        response = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {"role": "system", "content": "你是一位专业的英语试卷校对专家，擅长修正OCR识别错误。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content
        content = content.replace("```json", "").replace("```", "").strip()
        
        try:
            result = json.loads(content)
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            # 尝试清理JSON格式
            # 移除可能导致问题的特殊字符
            import re
            # 清理不合法的控制字符
            content = re.sub(r'[\x00-\x1f\x7f]', '', content)
            # 清理未转义的引号
            content = re.sub(r'(?<!\\)"', '"', content)
            # 尝试再次解析
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                # 如果还是失败，返回OCR结果
                print("JSON解析仍然失败，返回OCR结果")
                return {
                    "success": True,
                    "data": {
                        "article": ocr_data.get('article', ''),
                        "question": ocr_data.get('question', ''),
                        "options": ocr_data.get('options', {}),
                        "question_type": "未知",
                        "confidence": "中",
                        "corrections": [],
                        "notes": "LLM修正失败，使用OCR原始结果",
                        "recognition_method": "OCR"
                    }
                }
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        print(f"LLM修正失败: {e}")
        # 发生任何异常，返回OCR结果
        return {
            "success": True,
            "data": {
                "article": ocr_data.get('article', ''),
                "question": ocr_data.get('question', ''),
                "options": ocr_data.get('options', {}),
                "question_type": "未知",
                "confidence": "中",
                "corrections": [],
                "notes": f"LLM修正失败: {str(e)}，使用OCR原始结果",
                "recognition_method": "OCR"
            }
        }

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("用法: python hybrid_recognition.py <image_file>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    print(f"正在使用混合识别: {image_path}")
    result = hybrid_recognition(image_path)
    
    if result["success"]:
        print("识别成功！")
        print(json.dumps(result["data"], ensure_ascii=False, indent=2))
    else:
        print(f"识别失败: {result['error']}")
