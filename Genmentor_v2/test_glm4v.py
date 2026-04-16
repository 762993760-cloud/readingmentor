#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试智谱AI GLM-4V集成
"""

import os
import json
import argparse
from glm4v_integration import recognize_english_paper_with_glm4v


def test_glm4v(image_path, api_key):
    """
    测试GLM-4V识别
    
    Args:
        image_path: 图片路径
        api_key: 智谱AI API Key
    """
    print(f"开始测试GLM-4V识别: {image_path}")
    
    result = recognize_english_paper_with_glm4v(image_path, api_key)
    
    if result["success"]:
        print("✅ GLM-4V识别成功！")
        print("\n识别结果：")
        print(json.dumps(result["data"], ensure_ascii=False, indent=2))
        
        # 检查结果完整性
        data = result["data"]
        required_fields = ["article", "question", "options"]
        all_fields_present = all(field in data for field in required_fields)
        
        if all_fields_present:
            print("\n✅ 所有必要字段都已识别")
            print(f"文章长度: {len(data.get('article', ''))} 字符")
            print(f"题目: {data.get('question', '')}")
            print(f"选项数量: {len(data.get('options', {}))}")
        else:
            print("\n⚠️ 缺少必要字段")
    else:
        print(f"❌ GLM-4V识别失败: {result.get('error', '未知错误')}")


def main():
    parser = argparse.ArgumentParser(description="测试智谱AI GLM-4V集成")
    parser.add_argument("image_path", help="测试图片路径")
    parser.add_argument("--api-key", help="智谱AI API Key，若不提供则使用环境变量ZHIPU_API_KEY")
    
    args = parser.parse_args()
    
    api_key = args.api_key or os.getenv("ZHIPU_API_KEY")
    
    if not api_key:
        print("错误: 请提供智谱AI API Key或设置ZHIPU_API_KEY环境变量")
        return
    
    if not os.path.exists(args.image_path):
        print(f"错误: 图片文件不存在: {args.image_path}")
        return
    
    test_glm4v(args.image_path, api_key)


if __name__ == "__main__":
    main()
