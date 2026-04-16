from docx import Document
import json
import re

def extract_answers_from_docx(docx_file):
    """
    从纯答案版Word文档提取各题答案
    """
    doc = Document(docx_file)
    
    # 读取所有文本
    full_text = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            full_text.append(text)
    
    # 也读取表格（有些答案可能在表格里）
    for table in doc.tables:
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                row_text.append(cell.text.strip())
            full_text.append(" ".join(row_text))
    
    text_content = "\n".join(full_text)
    
    # 提取阅读答案（21-35题）
    answers = {}
    
    # 匹配模式：数字+点/空格+答案
    # 阅读A 21-23
    reading_a = re.findall(r'2[123][\.\s]+([ABCD])', text_content)
    for i, ans in enumerate(reading_a, start=21):
        answers[i] = ans
    
    # 阅读B 24-27
    reading_b = re.findall(r'2[4567][\.\s]+([ABCD])', text_content)
    for i, ans in enumerate(reading_b, start=24):
        answers[i] = ans
    
    # 阅读C 28-31
    reading_c = re.findall(r'2[89][\.\s]+([ABCD])|30[\.\s]+([ABCD])|31[\.\s]+([ABCD])', text_content)
    # 处理元组结果
    idx = 28
    for match in reading_c:
        # match可能是 ('D', '', '') 或 ('', 'D', '') 这种形式
        ans = next((x for x in match if x), 'A')
        answers[idx] = ans
        idx += 1
    
    # 阅读D 32-35
    reading_d = re.findall(r'3[2345][\.\s]+([ABCD])', text_content)
    for i, ans in enumerate(reading_d, start=32):
        answers[i] = ans
    
    # 如果上述匹配失败，尝试从表格格式提取
    if not answers:
        # 查找 "21.C 22.B" 这种格式
        pattern = r'(\d+)[\.\s]+([ABCD])'
        matches = re.findall(pattern, text_content)
        for num, ans in matches:
            answers[int(num)] = ans
    
    return answers

def update_knowledge_base_with_answers(kb_file="knowledge_base_2025.json", answers=None):
    """
    将答案更新到知识库中
    """
    if answers is None:
        print("没有提取到答案")
        return
    
    try:
        with open(kb_file, "r", encoding="utf-8") as f:
            kb = json.load(f)
        
        update_count = 0
        
        for question in kb.get("高考真题库", []):
            q_num = question.get("question_number")
            if q_num in answers:
                old_answer = question.get("correct_answer", "")
                new_answer = answers[q_num]
                question["correct_answer"] = new_answer
                update_count += 1
                print(f"更新第{q_num}题答案：{old_answer} -> {new_answer}")
        
        # 保存回去
        with open(kb_file, "w", encoding="utf-8") as f:
            json.dump(kb, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 成功更新 {update_count} 道题的答案")
        print(f"💾 已保存至：{kb_file}")
        
    except FileNotFoundError:
        print(f"❌ 找不到知识库文件：{kb_file}")
        print("请先运行之前的脚本生成基础题库，或者创建新的合并脚本")

def merge_question_and_answer(question_file="2025年全国高考二卷英语真题.docx", 
                             answer_file="2025年全国高考二卷英语真题（纯答案版）.docx",
                             output_file="knowledge_base_2025_complete.json"):
    """
    一步合并：从原文档提取题目，从答案文档提取答案，生成完整知识库
    """
    print("=" * 60)
    print("2025年全国二卷英语真题 - 题目+答案合并")
    print("=" * 60)
    
    # 1. 提取答案
    print("\n📖 正在提取答案...")
    answers = extract_answers_from_docx(answer_file)
    print(f"提取到 {len(answers)} 个答案：")
    for k in sorted(answers.keys()):
        if 21 <= k <= 35:  # 只显示阅读部分
            print(f"  第{k}题: {answers[k]}")
    
    # 2. 重新解析原文档（复用之前的逻辑，简化版）
    print("\n📖 正在提取题目文本...")
    from docx import Document
    doc = Document(question_file)
    text_content = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    
    # 简化的题目提取（只提取阅读部分21-35）
    questions = []
    
    # 定义各篇的范围和主题
    passages = {
        "A": {"range": (21, 23), "theme": "英国市镇旅游", "title": "English Market Towns"},
        "B": {"range": (24, 27), "theme": "医院学校", "title": "Hospital School"},
        "C": {"range": (28, 31), "theme": "室内植物", "title": "Houseplants"},
        "D": {"range": (32, 35), "theme": "食物浪费", "title": "Food Waste"}
    }
    
    for passage_type, info in passages.items():
        start, end = info["range"]
        for q_num in range(start, end + 1):
            # 提取题目（简化处理，实际可能需要更精确的提取）
            q_pattern = rf'{q_num}\.\s*(.+?)(?=\n[ABCD][\.\．]|\Z)'
            q_match = re.search(q_pattern, text_content, re.DOTALL)
            
            if q_match:
                question_text = q_match.group(1).strip().replace('\n', ' ')
                
                # 提取选项
                options = {}
                # 在当前题目位置后查找选项
                q_start = text_content.find(f"{q_num}.")
                q_end = text_content.find(f"{q_num+1}.") if q_num < 35 else q_start + 500
                q_section = text_content[q_start:q_end]
                
                for opt in ['A', 'B', 'C', 'D']:
                    opt_match = re.search(rf'{opt}[\.\．]\s*([^\n]+)', q_section)
                    if opt_match:
                        options[opt] = opt_match.group(1).strip()
                
                # 构建记录
                record = {
                    "id": f"2025-全国二卷-{passage_type}-{q_num}",
                    "year": 2025,
                    "paper": "全国二卷",
                    "passage_type": f"{passage_type}篇",
                    "question_number": q_num,
                    "question_type": infer_question_type(question_text),
                    "micro_skill": infer_micro_skill(passage_type, q_num),
                    "question_text": question_text,
                    "options": options,
                    "correct_answer": answers.get(q_num, "A"),  # 使用提取的答案
                    "official_analysis": "",  # 可后续补充
                    "key_pattern": infer_key_pattern(passage_type, q_num),
                    "common_errors": infer_common_errors(passage_type, q_num),
                    "text_theme": info["theme"],
                    "difficulty": 0.65 if passage_type in ['C', 'D'] else 0.75
                }
                questions.append(record)
                print(f"  ✓ 第{q_num}题已合并（答案：{record['correct_answer']}）")
    
    # 3. 构建完整知识库
    kb = {
        "高考真题库": questions,
        "metadata": {
            "source": "2025年全国高考二卷英语真题",
            "total_questions": len(questions),
            "extracted_date": "2025-04-03",
            "version": "1.0"
        },
        "课标能力映射": {
            "细节理解": {
                "curriculum_standard": "《普通高中英语课程标准》学业质量水平二",
                "capability_description": "能识别语篇中的事实性信息，理解具体细节",
                "cefr_level": "B1-B2"
            },
            "推理判断": {
                "curriculum_standard": "同上",
                "capability_description": "能根据上下文推断隐含意义，理解作者意图",
                "cefr_level": "B2-C1"
            }
        },
        "干扰项模式库": {
            "偷换概念": {
                "definition": "将原文关键词替换为近义词但改变语义",
                "example": "原文'reduce usage' → 选项'eliminate completely'",
                "detection_strategy": "逐词比对核心动词"
            }
        }
    }
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(kb, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 合并完成！共 {len(questions)} 道阅读题")
    print(f"💾 完整知识库已保存至：{output_file}")
    return questions

def infer_question_type(text):
    """推断题型"""
    text_lower = text.lower()
    if any(word in text_lower for word in ['infer', 'imply', 'suggest', 'indicate']):
        return "推理判断"
    elif any(word in text_lower for word in ['main idea', 'mainly', 'best title']):
        return "主旨大意"
    elif 'mean' in text_lower or 'refer' in text_lower:
        return "词义猜测"
    else:
        return "细节理解"

def infer_micro_skill(passage, q_num):
    """基于2025二卷命题规律推断微技能"""
    # A篇：应用文，细节题为主
    if passage == "A":
        return "细节定位"
    # B篇：记叙文，兼有细节和推理
    elif passage == "B":
        if q_num in [25, 27]:
            return "推理判断"
        elif q_num == 26:
            return "指代关系"
        else:
            return "细节定位"
    # C篇：说明文，科普类
    elif passage == "C":
        if q_num == 31:
            return "主旨大意"
        elif q_num == 30:
            return "推理判断"
        else:
            return "细节定位"
    # D篇：议论文，环保话题
    elif passage == "D":
        if q_num in [32, 35]:
            return "推理判断"
        elif q_num == 34:
            return "段落大意"
        else:
            return "细节定位"
    return "综合理解"

def infer_key_pattern(passage, q_num):
    """推断关键模式"""
    patterns = {
        ("A", 21): "数字信息定位（1189年份）",
        ("A", 22): "地理特征理解（river环绕）",
        ("A", 23): "建议类细节（suggest定位）",
        ("B", 24): "指代关系（who指代对象）",
        ("B", 25): "人物观点推断（says隐含态度）",
        ("B", 26): "代词指代（it回指）",
        ("B", 27): "段落功能理解（Good的话作用）",
        ("C", 28): "对比关系（started vs opposite）",
        ("C", 29): "研究发现定位（Knuth发现）",
        ("C", 30): "例证理解（doctors/lawyers例子作用）",
        ("C", 31): "标题选择（全文主旨）",
        ("D", 32): "作者背景推断（growing up暗示）",
        ("D", 33): "实验目的理解（why实验）",
        ("D", 34): "段落大意（main idea of para 5）",
        ("D", 35): "事实细节+推断（wastED结局）"
    }
    return patterns.get((passage, q_num), "综合理解")

def infer_common_errors(passage, q_num):
    """推断常见错误"""
    if passage == "D" and q_num == 32:
        return ["主观臆断", "文化背景干扰"]
    elif passage == "C" and q_num == 30:
        return ["例证功能误判", "局部代替整体"]
    elif passage == "B" and q_num == 26:
        return ["指代对象误判", "上下文断裂"]
    else:
        return ["定位偏差", "同义替换识别失败"]

if __name__ == "__main__":
    import os
    
    # 检查文件
    answer_file = "2025年全国高考二卷英语真题（纯答案版）.docx"
    question_file = "2025年全国高考二卷英语真题.docx"
    
    if not os.path.exists(answer_file):
        print(f"❌ 找不到答案文件：{answer_file}")
        exit(1)
    
    # 如果存在原文档，执行完整合并
    if os.path.exists(question_file):
        print("检测到原文档和答案文档，执行完整合并...")
        merge_question_and_answer(question_file, answer_file)
    else:
        # 只提取答案，用于更新已有知识库
        print("只检测到答案文档，提取答案...")
        answers = extract_answers_from_docx(answer_file)
        print(f"\n提取到的阅读部分答案：")
        for k in sorted(answers.keys()):
            if 21 <= k <= 35:
                print(f"  第{k}题: {answers[k]}")
        
        # 如果有现有知识库，更新它
        if os.path.exists("knowledge_base_2025.json"):
            update_knowledge_base_with_answers("knowledge_base_2025.json", answers)
        else:
            print("\n⚠️ 未找到现有知识库，请先提供原文档或运行之前的提取脚本")