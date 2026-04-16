#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM图片识别模块

使用大语言模型的视觉能力识别英语试卷图片，提取阅读文章和题目
"""

import os
import base64
import json
from openai import OpenAI

API_KEY = "sk-Lc44WoEuPNrhkwHxMtz3bREXKGmES8HuTqsYrauJtC0gojCU"
BASE_URL = "https://api.moonshot.cn/v1"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def encode_image_to_base64(image_file):
    """
    将图片文件编码为base64
    
    Args:
        image_file: 图片文件对象或文件路径
        
    Returns:
        str: base64编码的图片数据
    """
    if hasattr(image_file, 'read'):
        image_data = image_file.read()
    else:
        with open(image_file, 'rb') as f:
            image_data = f.read()
    
    return base64.b64encode(image_data).decode('utf-8')

def recognize_english_paper_with_llm(image_file):
    """
    使用LLM识别英语试卷图片
    
    Args:
        image_file: 图片文件对象或文件路径
        
    Returns:
        dict: 识别结果，包含文章、题目、选项等
    """
    try:
        base64_image = encode_image_to_base64(image_file)
        
        prompt = """请识别这张英语试卷图片，输出完整的阅读文章和题目，保持原有格式，修正识别错误。

请按照以下JSON格式输出：

{
    "article": "完整的阅读文章内容，保持原有段落格式",
    "question": "题目内容",
    "options": {
        "A": "选项A的内容",
        "B": "选项B的内容",
        "C": "选项C的内容",
        "D": "选项D的内容"
    },
    "question_type": "题目类型（如：细节理解、主旨大意、推理判断等）",
    "confidence": "识别置信度（高/中/低）",
    "notes": "识别说明（如有需要修正的地方请说明）"
}

要求：
1. 保持文章的完整性和原有格式
2. 准确识别所有选项内容
3. 修正OCR可能出现的识别错误
4. 如果图片中有多个题目，请识别第一个题目
5. 如果识别有困难，请在notes中说明
"""

        response = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.1,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content
        
        content = content.replace("```json", "").replace("```", "").strip()
        
        result = json.loads(content)
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        print(f"LLM图片识别失败: {e}")
        return {
            "success": False,
            "error": str(e),
            "data": None
        }

def recognize_english_paper_with_text_only(image_file):
    """
    使用LLM识别英语试卷图片（文本模式，用于不支持视觉的API）
    
    Args:
        image_file: 图片文件对象或文件路径
        
    Returns:
        dict: 识别结果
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
        
        prompt = f"""请分析以下OCR识别的英语试卷文本，提取完整的阅读文章和题目，修正识别错误。

OCR识别的文本：
{extracted_text}

请按照以下JSON格式输出：

{{
    "article": "完整的阅读文章内容，修正OCR错误",
    "question": "题目内容",
    "options": {{
        "A": "选项A的内容",
        "B": "选项B的内容",
        "C": "选项C的内容",
        "D": "选项D的内容"
    }},
    "question_type": "题目类型（如：细节理解、主旨大意、推理判断等）",
    "confidence": "识别置信度（高/中/低）",
    "notes": "识别说明（如有需要修正的地方请说明）"
}}

要求：
1. 修正OCR识别中的错误（如乱码、错字等）
2. 保持文章的完整性和原有格式
3. 准确提取所有选项内容
"""

        response = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {"role": "system", "content": "你是一位专业的英语教师，擅长识别和修正英语试卷内容。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content
        
        content = content.replace("```json", "").replace("```", "").strip()
        
        result = json.loads(content)
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        print(f"LLM文本处理失败: {e}")
        return {
            "success": False,
            "error": str(e),
            "data": None
        }

def recognize_paper_image(image_file, use_vision=False, model="hybrid"):
    """
    识别英语试卷图片（智能选择识别方式）
    
    Args:
        image_file: 图片文件对象或文件路径
        use_vision: 是否使用视觉模型
        model: 使用的模型（"hybrid"、"glm4v"或"default"）
        
    Returns:
        dict: 识别结果
    """
    # 默认使用混合识别（OCR + LLM）
    if model == "hybrid" or model == "default":
        try:
            from hybrid_recognition import hybrid_recognition
            
            result = hybrid_recognition(image_file)
            if result["success"]:
                return result
            
            print("混合识别失败，尝试其他方式...")
        except Exception as e:
            print(f"混合识别失败: {e}")
    
    # 尝试GLM-4V视觉识别
    if model == "glm4v":
        try:
            from glm4v_integration import recognize_english_paper_with_glm4v
            import os
            
            api_key = os.getenv("ZHIPU_API_KEY")
            if not api_key:
                return {
                    "success": False,
                    "error": "未设置智谱AI API Key，请在.env文件中设置 ZHIPU_API_KEY",
                    "data": None
                }
            
            result = recognize_english_paper_with_glm4v(image_file, api_key)
            if result["success"]:
                return result
            
            print("GLM-4V识别失败，尝试文本模式...")
        except Exception as e:
            print(f"GLM-4V集成失败: {e}")
    
    if use_vision:
        print("⚠️ 视觉模型不可用，自动切换到文本模式...")
    
    return recognize_english_paper_with_text_only(image_file)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("用法: python llm_image_recognition.py <image_file>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    if not os.path.exists(image_path):
        print(f"文件不存在: {image_path}")
        sys.exit(1)
    
    print(f"正在识别图片: {image_path}")
    result = recognize_paper_image(image_path)
    
    if result["success"]:
        print("识别成功！")
        print(json.dumps(result["data"], ensure_ascii=False, indent=2))
    else:
        print(f"识别失败: {result['error']}")
