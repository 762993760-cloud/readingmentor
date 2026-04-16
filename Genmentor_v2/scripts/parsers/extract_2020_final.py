from docx import Document
import json
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def extract_passage_content(paragraphs, start_idx, end_idx):
    """
    提取一篇文章的内容和题目
    """
    content_lines = []
    questions = []
    
    i = start_idx
    while i < end_idx:
        text = paragraphs[i].strip()
        
        # 检测题目（21-35题）
        q_match = re.match(r'^(\d{2})\.\s*(.+)', text)
        if q_match:
            q_num = int(q_match.group(1))
            q_text = q_match.group(2).strip()
            
            # 提取选项
            options = {}
            j = i + 1
            
            # 检查下一行是否包含多个选项（用制表符分隔）
            if j < end_idx:
                next_text = paragraphs[j].strip()
                # 如果一行包含多个选项
                if re.search(r'[A-D][\.\s].*[A-D][\.\s]', next_text):
                    # 分割选项
                    parts = re.split(r'\t+', next_text)
                    for part in parts:
                        opt_match = re.match(r'^([A-D])[\.\s]+(.+)', part.strip())
                        if opt_match:
                            options[opt_match.group(1)] = opt_match.group(2).strip()
                else:
                    # 每个选项单独一行
                    while j < end_idx and len(options) < 4:
                        opt_text = paragraphs[j].strip()
                        opt_match = re.match(r'^([A-D])[\.\s]+(.+)', opt_text)
                        if opt_match:
                            options[opt_match.group(1)] = opt_match.group(2).strip()
                        elif re.match(r'^\d{2}\.', opt_text):
                            break
                        j += 1
            
            questions.append({
                "number": q_num,
                "question": q_text,
                "options": options
            })
            i = j + 1 if len(options) > 0 else i + 1
            continue
        
        # 文章内容
        if text and not re.match(r'^[A-D]$', text):
            content_lines.append(text)
        
        i += 1
    
    return {
        "content": "\n".join(content_lines),
        "questions": questions
    }

def parse_2020_exam():
    """
    解析2020年全国卷Ⅱ真题
    """
    docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"
    doc = Document(docx_file)
    
    paragraphs = [para.text for para in doc.paragraphs]
    
    passages = {}
    
    passages["A"] = extract_passage_content(paragraphs, 92, 122)
    passages["B"] = extract_passage_content(paragraphs, 122, 143)
    passages["C"] = extract_passage_content(paragraphs, 143, 165)
    passages["D"] = extract_passage_content(paragraphs, 165, 187)
    
    return passages

def create_full_exam_data(passages, answers):
    """
    创建完整的真题数据
    """
    exam_data = []
    
    passage_themes = {
        "A": "湖区旅游景点指南",
        "B": "儿童拼图与数学技能研究",
        "C": "海狸鼠毛皮时尚",
        "D": "图书馆与个人成长"
    }
    
    question_types = {
        21: ("细节理解", "细节定位"),
        22: ("细节理解", "细节定位"),
        23: ("细节理解", "细节定位"),
        24: ("细节理解", "细节定位"),
        25: ("推理判断", "推理判断"),
        26: ("细节理解", "细节定位"),
        27: ("主旨大意", "主旨大意"),
        28: ("推理判断", "推理判断"),
        29: ("细节理解", "细节定位"),
        30: ("词义猜测", "词义猜测"),
        31: ("推理判断", "推理判断"),
        32: ("观点态度", "观点态度"),
        33: ("词义猜测", "指代关系"),
        34: ("细节理解", "细节定位"),
        35: ("主旨大意", "标题归纳")
    }
    
    for passage_key in ["A", "B", "C", "D"]:
        passage = passages[passage_key]
        passage_type = f"{passage_key}篇"
        
        for q in passage["questions"]:
            q_num = q["number"]
            
            q_type, micro_skill = question_types.get(q_num, ("细节理解", "细节定位"))
            
            key_pattern = "关键词定位+同义替换"
            if q_type == "推理判断":
                key_pattern = "文本证据+合理推断"
            elif q_type == "词义猜测":
                key_pattern = "上下文语境+逻辑衔接"
            elif q_type == "主旨大意":
                key_pattern = "段落大意+全文整合"
            
            common_errors = ["定位偏差", "同义替换识别失败"]
            if q_type == "推理判断":
                common_errors = ["过度推断", "主观臆断"]
            elif q_type == "词义猜测":
                common_errors = ["指代对象误判", "忽略上下文"]
            
            question_data = {
                "id": f"2020-全国卷Ⅱ-{passage_type}-{q_num}",
                "year": 2020,
                "paper": "全国卷Ⅱ",
                "passage_type": passage_type,
                "question_number": q_num,
                "question_type": q_type,
                "micro_skill": micro_skill,
                "question_text": q["question"],
                "options": q["options"],
                "correct_answer": answers.get(q_num, ""),
                "official_analysis": "",
                "key_pattern": key_pattern,
                "common_errors": common_errors,
                "text_theme": passage_themes.get(passage_key, ""),
                "passage_content": passage["content"],
                "difficulty": 0.7
            }
            exam_data.append(question_data)
    
    return exam_data

def update_knowledge_base(exam_data, kb_file="knowledge_base_complete.json"):
    """
    更新知识库
    """
    with open(kb_file, "r", encoding="utf-8") as f:
        kb = json.load(f)
    
    # 创建ID到题目的映射
    exam_map = {q["id"]: q for q in exam_data}
    
    # 更新知识库中的题目
    updated_count = 0
    for i, q in enumerate(kb["高考真题库"]):
        if q["id"] in exam_map:
            kb["高考真题库"][i] = exam_map[q["id"]]
            updated_count += 1
    
    with open(kb_file, "w", encoding="utf-8") as f:
        json.dump(kb, f, ensure_ascii=False, indent=2)
    
    print(f"更新了 {updated_count} 道题目")

if __name__ == "__main__":
    print("=" * 60)
    print("2020年真题完整内容提取器")
    print("=" * 60)
    
    passages = parse_2020_exam()
    
    print(f"\n提取到 {len(passages)} 篇文章")
    for p, data in passages.items():
        print(f"\n{p}篇：")
        print(f"  文章长度：{len(data['content'])} 字符")
        print(f"  题目数量：{len(data['questions'])}")
        if data['questions']:
            print(f"  题目编号：{[q['number'] for q in data['questions']]}")
            if data['questions'][0]['options']:
                print(f"  选项示例：{list(data['questions'][0]['options'].keys())}")
    
    answers_2020 = {
        21: "C", 22: "A", 23: "D",
        24: "B", 25: "C", 26: "D", 27: "B",
        28: "A", 29: "D", 30: "A", 31: "D",
        32: "C", 33: "B", 34: "C", 35: "D"
    }
    
    exam_data = create_full_exam_data(passages, answers_2020)
    
    print(f"\n创建了 {len(exam_data)} 道完整题目")
    
    # 更新知识库
    update_knowledge_base(exam_data)
    
    # 保存独立文件
    with open("exam_2020_complete.json", "w", encoding="utf-8") as f:
        json.dump(exam_data, f, ensure_ascii=False, indent=2)
    print("已保存到 exam_2020_complete.json")
