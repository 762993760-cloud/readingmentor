from docx import Document
import json
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def parse_options_from_line(line):
    """
    从一行文本中解析选项
    """
    options = {}
    # 用制表符分割
    parts = re.split(r'\t+', line)
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # 匹配选项格式：A. xxx 或 A xxx 或 A—xxx
        match = re.match(r'^([A-D])[\.\s—]+(.+)', part)
        if match:
            options[match.group(1)] = match.group(2).strip()
    return options

def parse_2020_exam_final():
    """
    最终版2020年真题解析器
    """
    docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"
    doc = Document(docx_file)
    
    paragraphs = [para.text for para in doc.paragraphs]
    
    # 题目位置信息（根据实际分析结果）
    questions_info = [
        # A篇 (21-23题)
        {"num": 21, "q_line": 113, "opt_lines": [114], "passage_start": 92, "passage_end": 113},
        {"num": 22, "q_line": 115, "opt_lines": [116, 117, 118, 119], "passage_start": 92, "passage_end": 113},
        {"num": 23, "q_line": 120, "opt_lines": [121], "passage_start": 92, "passage_end": 113},
        
        # B篇 (24-27题)
        {"num": 24, "q_line": 129, "opt_lines": [130, 131], "passage_start": 122, "passage_end": 129},
        {"num": 25, "q_line": 132, "opt_lines": [133, 134], "passage_start": 122, "passage_end": 129},
        {"num": 26, "q_line": 135, "opt_lines": [136, 137, 138, 139], "passage_start": 122, "passage_end": 129},
        {"num": 27, "q_line": 140, "opt_lines": [141], "passage_start": 122, "passage_end": 129},
        
        # C篇 (28-31题)
        {"num": 28, "q_line": 151, "opt_lines": [152, 153, 154, 155], "passage_start": 143, "passage_end": 151},
        {"num": 29, "q_line": 156, "opt_lines": [157, 158, 159], "passage_start": 143, "passage_end": 151},
        {"num": 30, "q_line": 161, "opt_lines": [162], "passage_start": 143, "passage_end": 151},
        {"num": 31, "q_line": 163, "opt_lines": [164], "passage_start": 143, "passage_end": 151},
        
        # D篇 (32-35题)
        {"num": 32, "q_line": 172, "opt_lines": [173], "passage_start": 165, "passage_end": 172},
        {"num": 33, "q_line": 174, "opt_lines": [175, 176, 177, 178], "passage_start": 165, "passage_end": 172},
        {"num": 34, "q_line": 179, "opt_lines": [180, 181], "passage_start": 165, "passage_end": 172},
        {"num": 35, "q_line": 182, "opt_lines": [183, 184, 185, 186], "passage_start": 165, "passage_end": 172},
    ]
    
    answers_2020 = {
        21: "C", 22: "A", 23: "D",
        24: "B", 25: "C", 26: "D", 27: "B",
        28: "A", 29: "D", 30: "A", 31: "D",
        32: "C", 33: "B", 34: "C", 35: "D"
    }
    
    question_types = {
        21: ("细节理解", "细节定位", "湖区旅游景点指南"),
        22: ("细节理解", "细节定位", "湖区旅游景点指南"),
        23: ("细节理解", "细节定位", "湖区旅游景点指南"),
        24: ("细节理解", "细节定位", "儿童拼图与数学技能研究"),
        25: ("推理判断", "推理判断", "儿童拼图与数学技能研究"),
        26: ("细节理解", "细节定位", "儿童拼图与数学技能研究"),
        27: ("主旨大意", "主旨大意", "儿童拼图与数学技能研究"),
        28: ("推理判断", "推理判断", "海狸鼠毛皮时尚"),
        29: ("细节理解", "细节定位", "海狸鼠毛皮时尚"),
        30: ("词义猜测", "词义猜测", "海狸鼠毛皮时尚"),
        31: ("推理判断", "推理判断", "海狸鼠毛皮时尚"),
        32: ("观点态度", "观点态度", "图书馆与个人成长"),
        33: ("词义猜测", "指代关系", "图书馆与个人成长"),
        34: ("细节理解", "细节定位", "图书馆与个人成长"),
        35: ("主旨大意", "标题归纳", "图书馆与个人成长")
    }
    
    exam_data = []
    passages_cache = {}
    
    for q_info in questions_info:
        q_num = q_info["num"]
        
        # 提取题目文本
        q_text = paragraphs[q_info["q_line"]].strip()
        q_match = re.match(r'^\d{2}\.\s*(.+)', q_text)
        if q_match:
            q_text = q_match.group(1)
        
        # 提取选项
        options = {}
        for opt_line in q_info["opt_lines"]:
            line_opts = parse_options_from_line(paragraphs[opt_line])
            options.update(line_opts)
        
        # 提取文章内容（使用缓存）
        passage_key = (q_info["passage_start"], q_info["passage_end"])
        if passage_key not in passages_cache:
            content_lines = []
            for i in range(q_info["passage_start"], q_info["passage_end"]):
                text = paragraphs[i].strip()
                if text and not re.match(r'^[A-D]$', text):
                    content_lines.append(text)
            passages_cache[passage_key] = "\n".join(content_lines)
        
        passage_content = passages_cache[passage_key]
        
        # 获取题型信息
        q_type, micro_skill, theme = question_types.get(q_num, ("细节理解", "细节定位", ""))
        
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
        
        # 确定篇章类型
        passage_type = chr(65 + (q_num - 21) // 5) + "篇"
        
        question_data = {
            "id": f"2020-全国卷Ⅱ-{passage_type}-{q_num}",
            "year": 2020,
            "paper": "全国卷Ⅱ",
            "passage_type": passage_type,
            "question_number": q_num,
            "question_type": q_type,
            "micro_skill": micro_skill,
            "question_text": q_text,
            "options": options,
            "correct_answer": answers_2020.get(q_num, ""),
            "official_analysis": "",
            "key_pattern": key_pattern,
            "common_errors": common_errors,
            "text_theme": theme,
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
    print("2020年真题最终提取器")
    print("=" * 60)
    
    exam_data = parse_2020_exam_final()
    
    print(f"\n提取了 {len(exam_data)} 道题目")
    
    for q in exam_data:
        print(f"\n题目 {q['question_number']}: {q['question_text'][:60]}...")
        print(f"  选项: {list(q['options'].keys())} ({len(q['options'])}个)")
        print(f"  答案: {q['correct_answer']}")
        print(f"  文章: {len(q['passage_content'])} 字符")
    
    update_knowledge_base(exam_data)
    
    with open("exam_2020_complete.json", "w", encoding="utf-8") as f:
        json.dump(exam_data, f, ensure_ascii=False, indent=2)
    print("\n已保存到 exam_2020_complete.json")
