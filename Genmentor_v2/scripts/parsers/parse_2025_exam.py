from docx import Document
import json
import re
import os

def extract_reading_comprehension(docx_file):
    """
    专门解析2025年全国二卷英语真题的阅读理解部分
    """
    doc = Document(docx_file)
    
    # 读取所有段落文本
    full_text = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            full_text.append(text)
    
    text_content = "\n".join(full_text)
    
    # 提取阅读部分（从"第二部分 阅读"到"第三部分"）
    reading_match = re.search(r'第二部分 阅读.*?第三部分 语言运用', text_content, re.DOTALL)
    if not reading_match:
        print("未找到阅读部分，尝试其他匹配...")
        reading_match = re.search(r'第二部分 阅读.*?第二节\(共5小题', text_content, re.DOTALL)
    
    reading_text = reading_match.group(0) if reading_match else text_content
    
    # 提取各篇文章
    passages = {
        "A": {"title": "English Market Towns", "theme": "英国市镇旅游", "questions": []},
        "B": {"title": "Hospital School", "theme": "医院学校", "questions": []},
        "C": {"title": "Houseplants", "theme": "室内植物", "questions": []},
        "D": {"title": "Food Waste", "theme": "食物浪费", "questions": []}
    }
    
    # 题目范围
    question_ranges = {
        "A": (21, 23),
        "B": (24, 27),
        "C": (28, 31),
        "D": (32, 35)
    }
    
    # 提取答案部分（在文档末尾）
    answers_text = text_content[text_content.find("【21"):text_content.find("第四部分")]
    
    # 解析每道题
    all_questions = []
    
    for passage_type, info in passages.items():
        start_q, end_q = question_ranges[passage_type]
        
        for q_num in range(start_q, end_q + 1):
            # 提取题目文本
            q_pattern = rf'{q_num}\.\s*(.+?)(?=\n[ABCD][\.\．]|\Z)'
            q_match = re.search(q_pattern, reading_text, re.DOTALL)
            
            if not q_match:
                continue
                
            question_text = q_match.group(1).strip().replace('\n', ' ')
            
            # 提取选项（在当前题目到下一题之间）
            options = {}
            option_pattern = rf'{q_num}\..+?([ABCD])[\.\．]\s*(.+?)(?=[ABCD][\.\．]|{q_num+1}\.|【|$)'
            opts_match = re.findall(r'([ABCD])[\.\．]\s*([^\n]+)', reading_text[reading_text.find(f"{q_num}."):])
            
            for i, (opt_label, opt_text) in enumerate(opts_match[:4]):
                options[opt_label] = opt_text.strip()
            
            # 提取答案
            ans_pattern = rf'{q_num}[\.、]?\s*([ABCD])'
            ans_match = re.search(ans_pattern, answers_text)
            correct_answer = ans_match.group(1) if ans_match else "A"
            
            # 构建记录（根据题型判断微技能）
            micro_skill = infer_micro_skill(passage_type, q_num, question_text)
            
            record = {
                "id": f"2025-全国二卷-{passage_type}-{q_num}",
                "year": 2025,
                "paper": "全国二卷",
                "passage_type": f"{passage_type}篇",
                "question_number": q_num,
                "question_type": infer_question_type(question_text),
                "micro_skill": micro_skill,
                "question_text": question_text,
                "options": options,
                "correct_answer": correct_answer,
                "official_analysis": "",  # 原文档没有详细解析，需要手动补充或留空
                "key_pattern": infer_key_pattern(micro_skill),
                "common_errors": infer_common_errors(micro_skill),
                "text_theme": info["theme"],
                "difficulty": 0.6 if passage_type in ["C", "D"] else 0.7
            }
            
            all_questions.append(record)
            passages[passage_type]["questions"].append(record)
    
    return all_questions, passages

def infer_question_type(q_text):
    """根据题干判断题型"""
    q_lower = q_text.lower()
    if 'infer' in q_lower or 'imply' in q_lower or 'suggest' in q_lower:
        return "推理判断"
    elif 'main idea' in q_lower or 'mainly' in q_lower or '主旨' in q_text:
        return "主旨大意"
    elif 'mean' in q_lower or 'refer to' in q_lower:
        return "词义猜测"
    else:
        return "细节理解"

def infer_micro_skill(passage, q_num, q_text):
    """根据篇目和题号推断微技能（基于高考命题规律）"""
    # 2025二卷具体题目的分析
    skill_map = {
        (21, "A"): "细节定位",
        (22, "A"): "细节定位",
        (23, "A"): "细节定位",
        (24, "B"): "细节定位",
        (25, "B"): "推理判断",
        (26, "B"): "指代关系",
        (27, "B"): "推理判断",
        (28, "C"): "细节定位",
        (29, "C"): "细节定位",
        (30, "C"): "推理判断",
        (31, "C"): "主旨大意",
        (32, "D"): "推理判断",
        (33, "D"): "细节定位",
        (34, "D"): "段落大意",
        (35, "D"): "推理判断"
    }
    return skill_map.get((q_num, passage), "综合理解")

def infer_key_pattern(micro_skill):
    """推断关键模式"""
    patterns = {
        "细节定位": "关键词定位+同义替换",
        "推理判断": "文本证据+合理推断",
        "主旨大意": "首尾段+高频词",
        "指代关系": "上下文语境+逻辑衔接",
        "段落大意": "主题句识别"
    }
    return patterns.get(micro_skill, "综合理解")

def infer_common_errors(micro_skill):
    """推断常见错误"""
    errors = {
        "细节定位": ["定位偏差", "同义替换识别失败"],
        "推理判断": ["过度推断", "主观臆断"],
        "主旨大意": ["以偏概全", "混淆细节与主旨"],
        "指代关系": ["指代对象误判", "忽略上下文"],
        "段落大意": ["混淆例证与观点", "主题句识别错误"]
    }
    return errors.get(micro_skill, ["概念混淆"])

def save_to_knowledge_base(questions, output_file="knowledge_base_2025.json"):
    """保存为标准知识库格式"""
    
    knowledge_base = {
        "高考真题库": questions,
        "课标能力映射": {
            "细节理解": {
                "curriculum_standard": "《普通高中英语课程标准》学业质量水平二",
                "capability_description": "能识别语篇中的事实性信息，理解具体细节与主旨的关系",
                "cefr_level": "B1-B2",
                "cognitive_level": "理解"
            },
            "推理判断": {
                "curriculum_standard": "同上",
                "capability_description": "能根据上下文推断隐含意义，理解作者意图和态度",
                "cefr_level": "B2-C1",
                "cognitive_level": "分析"
            },
            "主旨大意": {
                "curriculum_standard": "同上",
                "capability_description": "能概括语篇的主旨要义，识别段落主题句",
                "cefr_level": "B2",
                "cognitive_level": "综合"
            },
            "指代关系": {
                "curriculum_standard": "同上",
                "capability_description": "能理解语篇中代词的指代关系，把握信息连贯性",
                "cefr_level": "B1-B2",
                "cognitive_level": "理解"
            }
        },
        "干扰项模式库": {
            "偷换概念": {
                "definition": "将原文关键词替换为近义词但改变语义",
                "example": "原文'reduce usage' → 选项'eliminate completely'",
                "detection_strategy": "逐词比对核心动词和程度副词"
            },
            "过度推断": {
                "definition": "从原文事实推出未支持的结论",
                "example": "原文说'有助于' → 选项'必然导致'",
                "detection_strategy": "检查程度词和绝对化表述"
            },
            "张冠李戴": {
                "definition": "混淆不同主体的观点/行为",
                "example": "把研究者的发现说成作者的观点",
                "detection_strategy": "关注观点归属词"
            }
        },
        "学术词汇表": {
            "sustainability": {"meaning": "可持续性", "context": "环保类阅读高频词"},
            "cortisol": {"meaning": "皮质醇（压力激素）", "context": "健康科普类"},
            "houseplant": {"meaning": "室内植物", "context": "生活方式类"}
        }
    }
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(knowledge_base, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 成功提取 {len(questions)} 道阅读理解题")
    print(f"💾 已保存至：{output_file}")
    print("\n📊 题目分布：")
    for passage in ["A", "B", "C", "D"]:
        count = len([q for q in questions if q["passage_type"] == f"{passage}篇"])
        print(f"  {passage}篇：{count}题")

if __name__ == "__main__":
    # 使用说明
    print("=" * 50)
    print("2025年全国二卷英语真题解析器")
    print("=" * 50)
    
    # 默认文件名（用户需要把docx文件放在同一文件夹）
    input_file = "2025年全国高考二卷英语真题.docx"
    
    if not os.path.exists(input_file):
        print(f"❌ 错误：找不到文件 '{input_file}'")
        print("请确保Word文件和本脚本在同一文件夹")
        print("注意：需要安装 python-docx (pip install python-docx)")
        exit(1)
    
    print(f"📖 正在解析 {input_file}...")
    questions, passages = extract_reading_comprehension(input_file)
    
    if questions:
        save_to_knowledge_base(questions)
        
        # 显示样例
        print("\n📋 样例题目（第1题）：")
        sample = questions[0]
        print(json.dumps(sample, ensure_ascii=False, indent=2)[:800])
    else:
        print("❌ 未提取到题目，请检查文档格式")