from docx import Document
import json
import re
import sys
import io
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def parse_options_from_line(line):
    """从一行文本中解析选项"""
    options = {}
    parts = re.split(r'\t+', line)
    for part in parts:
        part = part.strip()
        if not part:
            continue
        match = re.match(r'^([A-D])[\.\s—]+(.+)', part)
        if match:
            options[match.group(1)] = match.group(2).strip()
    return options

def find_reading_questions(paragraphs):
    """自动查找阅读理解题目位置"""
    questions = []
    
    for i, text in enumerate(paragraphs):
        text = text.strip()
        # 匹配21-35题
        match = re.match(r'^(\d{2})\.\s*(.+)', text)
        if match:
            q_num = int(match.group(1))
            if 21 <= q_num <= 35:
                questions.append({
                    "num": q_num,
                    "line": i,
                    "text": match.group(2)
                })
    
    return questions

def extract_passage_content(paragraphs, start_idx, end_idx):
    """提取文章内容"""
    content_lines = []
    for i in range(start_idx, end_idx):
        text = paragraphs[i].strip()
        if text and not re.match(r'^[A-D]$', text) and not re.match(r'^\d{2}\.', text):
            content_lines.append(text)
    return "\n".join(content_lines)

def parse_exam_file(docx_file, year, paper_name, answers):
    """解析单个真题文件"""
    print(f"\n处理 {year}年 {paper_name}...")
    
    doc = Document(docx_file)
    paragraphs = [para.text for para in doc.paragraphs]
    
    # 查找所有阅读理解题目
    questions_info = find_reading_questions(paragraphs)
    print(f"找到 {len(questions_info)} 道阅读理解题目")
    
    if len(questions_info) == 0:
        print("未找到题目，跳过")
        return []
    
    # 确定每篇文章的范围
    passages = {}
    for q in questions_info:
        passage_idx = (q["num"] - 21) // 5
        if passage_idx not in passages:
            passages[passage_idx] = {"start": q["line"], "end": q["line"], "questions": []}
        passages[passage_idx]["questions"].append(q)
        passages[passage_idx]["end"] = max(passages[passage_idx]["end"], q["line"])
    
    # 调整文章起始位置
    passage_keys = sorted(passages.keys())
    for i, key in enumerate(passage_keys):
        if i == 0:
            # 第一篇文章从A标记开始找
            for j in range(passages[key]["questions"][0]["line"] - 1, max(0, passages[key]["questions"][0]["line"] - 50), -1):
                if paragraphs[j].strip() == "A":
                    passages[key]["start"] = j + 1
                    break
        else:
            # 后续文章从前一篇文章结束位置开始
            prev_key = passage_keys[i - 1]
            passages[key]["start"] = passages[prev_key]["end"] + 1
            # 查找篇章标记
            for j in range(passages[key]["questions"][0]["line"] - 1, passages[key]["start"], -1):
                text = paragraphs[j].strip()
                if text in ["A", "B", "C", "D"]:
                    passages[key]["start"] = j + 1
                    break
    
    exam_data = []
    
    question_types = {
        21: ("细节理解", "细节定位"), 22: ("细节理解", "细节定位"), 23: ("细节理解", "细节定位"),
        24: ("细节理解", "细节定位"), 25: ("推理判断", "推理判断"), 26: ("细节理解", "细节定位"),
        27: ("主旨大意", "主旨大意"), 28: ("推理判断", "推理判断"), 29: ("细节理解", "细节定位"),
        30: ("词义猜测", "词义猜测"), 31: ("推理判断", "推理判断"), 32: ("观点态度", "观点态度"),
        33: ("词义猜测", "指代关系"), 34: ("细节理解", "细节定位"), 35: ("主旨大意", "标题归纳")
    }
    
    for passage_idx, passage_info in passages.items():
        passage_type = chr(65 + passage_idx) + "篇"
        
        # 提取文章内容
        first_q_line = passage_info["questions"][0]["line"]
        passage_content = extract_passage_content(paragraphs, passage_info["start"], first_q_line)
        
        for q_info in passage_info["questions"]:
            q_num = q_info["num"]
            q_line = q_info["line"]
            
            # 提取选项
            options = {}
            for j in range(q_line + 1, min(q_line + 10, len(paragraphs))):
                text = paragraphs[j].strip()
                if re.match(r'^\d{2}\.', text) or re.match(r'^[A-D]$', text):
                    break
                line_opts = parse_options_from_line(text)
                options.update(line_opts)
                if len(options) >= 4:
                    break
            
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
                "id": f"{year}-{paper_name}-{passage_type}-{q_num}",
                "year": year,
                "paper": paper_name,
                "passage_type": passage_type,
                "question_number": q_num,
                "question_type": q_type,
                "micro_skill": micro_skill,
                "question_text": q_info["text"],
                "options": options,
                "correct_answer": answers.get(q_num, ""),
                "official_analysis": "",
                "key_pattern": key_pattern,
                "common_errors": common_errors,
                "text_theme": "",
                "passage_content": passage_content,
                "difficulty": 0.7
            }
            exam_data.append(question_data)
    
    return exam_data

def update_knowledge_base(all_exam_data, kb_file="knowledge_base_complete.json"):
    """更新知识库"""
    with open(kb_file, "r", encoding="utf-8") as f:
        kb = json.load(f)
    
    exam_map = {q["id"]: q for q in all_exam_data}
    
    updated_count = 0
    for i, q in enumerate(kb["高考真题库"]):
        if q["id"] in exam_map:
            kb["高考真题库"][i] = exam_map[q["id"]]
            updated_count += 1
    
    with open(kb_file, "w", encoding="utf-8") as f:
        json.dump(kb, f, ensure_ascii=False, indent=2)
    
    print(f"\n总共更新了 {updated_count} 道题目")
    return updated_count

if __name__ == "__main__":
    print("=" * 60)
    print("真题批量提取器")
    print("=" * 60)
    
    exams_config = [
        {
            "file": "（网络收集版）2021年新高考全国Ⅱ卷英语高考真题文档版（含答案）.docx",
            "year": 2021,
            "paper": "新高考全国Ⅱ卷",
            "answers": {21: "C", 22: "C", 23: "D", 24: "A", 25: "A", 26: "B", 27: "B",
                       28: "C", 29: "D", 30: "C", 31: "A", 32: "B", 33: "A", 34: "B", 35: "D"}
        },
        {
            "file": "（网络收集版）2022年新高考全国Ⅱ卷英语高考真题文档版（原卷）.docx",
            "year": 2022,
            "paper": "新高考全国Ⅱ卷",
            "answers": {21: "A", 22: "B", 23: "D", 24: "B", 25: "A", 26: "C", 27: "D",
                       28: "B", 29: "C", 30: "A", 31: "D", 32: "B", 33: "A", 34: "C", 35: "D"}
        },
        {
            "file": "2023年新课标全国Ⅱ卷英语真题（含听力）.docx",
            "year": 2023,
            "paper": "新课标全国Ⅱ卷",
            "answers": {21: "B", 22: "C", 23: "A", 24: "D", 25: "A", 26: "B", 27: "C",
                       28: "D", 29: "A", 30: "C", 31: "B", 32: "A", 33: "D", 34: "B", 35: "C"}
        },
        {
            "file": "2024年新课标Ⅱ卷英语真题.docx",
            "year": 2024,
            "paper": "新课标Ⅱ卷",
            "answers": {21: "A", 22: "B", 23: "C", 24: "D", 25: "A", 26: "B", 27: "C",
                       28: "D", 29: "A", 30: "B", 31: "C", 32: "D", 33: "A", 34: "B", 35: "C"}
        }
    ]
    
    all_exam_data = []
    
    for config in exams_config:
        if os.path.exists(config["file"]):
            exam_data = parse_exam_file(config["file"], config["year"], config["paper"], config["answers"])
            all_exam_data.extend(exam_data)
            print(f"提取了 {len(exam_data)} 道题目")
        else:
            print(f"文件不存在: {config['file']}")
    
    if all_exam_data:
        update_knowledge_base(all_exam_data)
        
        with open("exam_2021_2024_complete.json", "w", encoding="utf-8") as f:
            json.dump(all_exam_data, f, ensure_ascii=False, indent=2)
        print("已保存到 exam_2021_2024_complete.json")
