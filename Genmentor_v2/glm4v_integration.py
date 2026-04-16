#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智谱AI GLM-4V 集成模块

使用智谱AI GLM-4V模型进行视觉识别
"""

import os
import json
import base64
import requests

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

def get_glm4v_response(image_file, prompt, api_key):
    """
    调用智谱AI GLM-4V API
    
    Args:
        image_file: 图片文件对象或文件路径
        prompt: 提示词
        api_key: 智谱AI API Key
        
    Returns:
        dict: 识别结果
    """
    try:
        # 编码图片为base64
        if hasattr(image_file, 'read'):
            image_data = image_file.read()
        else:
            with open(image_file, 'rb') as f:
                image_data = f.read()
        
        base64_image = base64.b64encode(image_data).decode('utf-8')
        
        # 构建请求数据
        payload = {
            "model": "glm-4v",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image",
                            "image": base64_image
                        }
                    ]
                }
            ],
            "temperature": 0.1,
            "max_tokens": 2000
        }
        
        # 发送请求
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        response = requests.post(
            "https://open.bigmodel.cn/api/messages",
            headers=headers,
            json=payload
        )
        
        response.raise_for_status()
        result = response.json()
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        print(f"GLM-4V API调用失败: {e}")
        return {
            "success": False,
            "error": str(e),
            "data": None
        }

def recognize_english_paper_with_glm4v(image_file, api_key):
    """
    使用GLM-4V识别英语试卷图片
    
    Args:
        image_file: 图片文件对象或文件路径
        api_key: 智谱AI API Key
        
    Returns:
        dict: 识别结果
    """
    prompt = """你是一位专业的英语试卷识别专家。请仔细识别这张英语试卷图片，要求**逐字逐句**准确识别，保持原文格式。

【识别要求 - 极其重要】
1. **逐字逐句识别**：不要遗漏任何一个单词、标点符号或空格
2. **保持原文格式**：包括段落、缩进、换行等所有格式
3. **准确识别大小写**：区分大小写字母，保持原文的大小写格式
4. **识别所有标点**：包括逗号、句号、引号、括号等所有标点符号
5. **保持原文顺序**：严格按照图片中的顺序识别内容
6. **不添加不删除**：不要添加或删除任何内容，完全按照原文识别

【特别注意】
- 如果某些文字模糊或难以辨认，请在notes中标注具体位置和可能的正确内容
- 对于专业术语、人名、地名等，请尽量准确识别
- 保持原文的拼写，即使原文可能有拼写错误
- 数字、日期、时间等请准确识别

【输出格式】
请严格按照以下JSON格式输出：

{
    "article": "完整的阅读文章内容，保持原有段落格式，逐字逐句识别",
    "question": "题目内容，完整识别题干",
    "options": {
        "A": "选项A的完整内容",
        "B": "选项B的完整内容",
        "C": "选项C的完整内容",
        "D": "选项D的完整内容"
    },
    "question_type": "题目类型（如：细节理解、主旨大意、推理判断等）",
    "confidence": "识别置信度（高/中/低）",
    "uncertain_parts": [
        {
            "location": "不确定内容的位置（如：文章第2段第3行）",
            "original_text": "图片中识别到的文字",
            "suggested_text": "建议的正确文字",
            "reason": "不确定的原因"
        }
    ],
    "notes": "识别说明（如有需要修正的地方请详细说明）"
}

【识别流程】
1. 先完整浏览图片，了解整体结构
2. 逐段逐句识别文章内容
3. 识别题目和选项
4. 检查是否有遗漏或错误
5. 标注不确定的部分
"""

    result = get_glm4v_response(image_file, prompt, api_key)
    
    if result["success"]:
        try:
            content = result["data"].get("choices", [{}])[0].get("message", {}).get("content", "")
            
            content = content.replace("```json", "").replace("```", "").strip()
            
            parsed_result = json.loads(content)
            
            return {
                "success": True,
                "data": parsed_result
            }
        except Exception as e:
            print(f"解析GLM-4V响应失败: {e}")
            return {
                "success": False,
                "error": f"解析响应失败: {e}",
                "data": None
            }
    
    return result

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 3:
        print("用法: python glm4v_integration.py <image_file> <api_key>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    api_key = sys.argv[2]
    
    if not os.path.exists(image_path):
        print(f"文件不存在: {image_path}")
        sys.exit(1)
    
    print(f"正在使用GLM-4V识别图片: {image_path}")
    result = recognize_english_paper_with_glm4v(image_path, api_key)
    
    if result["success"]:
        print("识别成功！")
        print(json.dumps(result["data"], ensure_ascii=False, indent=2))
    else:
        print(f"识别失败: {result['error']}")
