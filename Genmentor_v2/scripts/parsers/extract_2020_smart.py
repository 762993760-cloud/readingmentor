from docx import Document
import json
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def parse_2020_exam_smart():
    """
    智能解析2020年真题
    """
    docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"
    doc = Document(docx_file)
    
    paragraphs = [para.text for para in doc.paragraphs]
    
    # 定义每篇文章的精确范围和题目
    passages_info = {
        "A": {
            "start": 92,
            "end": 113,  # 第21题之前
            "questions": [
                {"num": 21, "line": 113, "theme": "湖区旅游景点指南"},
                {"num": 22, "line": 115, "theme": "湖区旅游景点指南"},
                {"num": 23, "line": 120, "theme": "湖区旅游景点指南"}
            ]
        },
        "B": {
            "start": 122,
            "end": 129,
            "questions": [
                {"num": 24, "line": 129, "theme": "儿童拼图与数学技能研究"},
                {"num": 25, "line": 132, "theme": "儿童拼图与数学技能研究"},
                {"num": 26, "line": 135, "theme": "儿童拼图与数学技能研究"},
                {"num": 27, "line": 140, "theme": "儿童拼图与数学技能研究"}
            ]
        },
        "C": {
            "start": 143,
            "end": 151,
            "questions": [
                {"num": 28, "line": 151, "theme": "海狸鼠毛皮时尚"},
                {"num": 29, "line": 156, "theme": "海狸鼠毛皮时尚"},
                {"num": 30, "line": 160, "theme": "海狸鼠毛皮时尚"},
                {"num": 31, "line": 163, "theme": "海狸鼠毛皮时尚"}
            ]
        },
        "D": {
            "start": 165,
            "end": 172,
            "questions": [
                {"num": 32, "line": 172, "theme": "图书馆与个人成长"},
                {"num": 33, "line": 174, "theme": "图书馆与个人成长"},
                {"num": 34, "line": 179, "theme": "图书馆与个人成长"},
                {"num": 35, "line": 182, "theme": "图书馆与个人成长"}
            ]
        }
    }
    
    answers_2020 = {
        21: "C", 22: "A", 23: "D",
        24: "B", 25: "C", 26: "D", 27: "B",
        28: "A", 29: "D", 30: "A", 31: "D",
        32: "C", 33: "B", 34: "C", 35: "D"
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
    
    exam_data = []
    
    for passage_key, info in passages_info.items():
        # 提取文章内容
        content_lines = []
        for i in range(info["start"], info["end"]):
            text = paragraphs[i].strip()
            if text and not re.match(r'^[A-D]$', text):
                content_lines.append(text)
        
        passage_content = "\n".join(content_lines)
        
        # 提取题目和选项
        for q_info in info["questions"]:
            q_num = q_info["num"]
            q_line = q_info["line"]
            
            # 提取题目
            q_text = paragraphs[q_line].strip()
            q_match = re.match(r'^\d{2}\.\s*(.+)', q_text)
            if q_match:
                q_text = q_match.group(1)
            
            # 提取选项（下一行）
            options_line = q_line + 1
            options_text = paragraphs[options_line].strip()
            
            # 解析选项（用制表符分隔）
            options = {}
            parts = re.split(r'\t+', options_text)
            for part in parts:
                opt_match = re.match(r'^([A-D])[\.\s—]+(.+)', part.strip())
                if opt_match:
                    options[opt_match.group(1)] = opt_match.group(2).strip()
            
            # 如果选项不完整，继续读取下一行
            if len(options) < 4:
                next_line = options_line + 1
                while next_line < len(paragraphs) and len(options) < 4:
                    next_text = paragraphs[next_line].strip()
                    if re.match(r'^\d{2}\.', next_text) or re.match(r'^[A-D]$', next_text):
                        break
                    parts = re.split(r'\t+', next_text)
                    for part in parts:
                        opt_match = re.match(r'^([A-D])[\.\s—]+(.+)', part.strip())
                        if opt_match:
                            options[opt_match.group(1)] = opt_match.group(2).strip()
                    next_line += 1
            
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
                "id": f"2020-全国卷Ⅱ-{passage_key}篇-{q_num}",
                "year": 2020,
                "paper": "全国卷Ⅱ",
                "passage_type": f"{passage_key}篇",
                "question_number": q_num,
                "question_type": q_type,
                "micro_skill": micro_skill,
                "question_text": q_text,
                "options": options,
                "correct_answer": answers_2020.get(q_num, ""),
                "official_analysis": "",
                "key_pattern": key_pattern,
                "common_errors": common_errors,
                "text_theme": q_info["theme"],
                "passage_content": passage_content,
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
    
    exam_map = {q["id"]: q for q in exam_data}
    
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
    print("2020年真题智能提取器")
    print("=" * 60)
    
    exam_data = parse_2020_exam_smart()
    
    print(f"\n提取了 {len(exam_data)} 道题目")
    
    for q in exam_data:
        print(f"\n题目 {q['question_number']}: {q['question_text'][:50]}...")
        print(f"  选项: {list(q['options'].keys())} - {len(q['options'])}个")
        print(f"  文章长度: {len(q['passage_content'])} 字符")
    
    update_knowledge_base(exam_data)
    
    with open("exam_2020_complete.json", "w", encoding="utf-8") as f:
        json.dump(exam_data, f, ensure_ascii=False, indent=2)
    print("\n已保存到 exam_2020_complete.json")
