from docx import Document
import json
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def extract_answers_2020():
    """提取2020年答案"""
    return {
        21: "C", 22: "A", 23: "D", 24: "B", 25: "C",
        26: "D", 27: "B", 28: "A", 29: "D", 30: "A",
        31: "D", 32: "C", 33: "B", 34: "C", 35: "D",
        36: "D", 37: "A", 38: "G", 39: "B", 40: "F"
    }

def extract_answers_2021():
    """2021年答案（暂留空，后续补充）"""
    return {}

def extract_answers_2022():
    """2022年答案（暂留空，后续补充）"""
    return {}

def extract_answers_2023():
    """2023年答案（暂留空，后续补充）"""
    return {}

def extract_answers_2024():
    """2024年答案（暂留空，后续补充）"""
    return {}

def parse_generic_exam(docx_file, year, paper_name, answer_func):
    """
    通用真题解析函数
    """
    doc = Document(docx_file)
    
    paragraphs = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)
    
    answers = answer_func()
    
    exam_questions = []
    
    passage_types = ["A篇", "B篇", "C篇", "D篇"]
    current_passage = None
    current_passage_text = []
    question_buffer = []
    
    in_reading_section = False
    in_passage = False
    
    question_type_map = {
        "细节理解": ["细节定位", "事实细节"],
        "推理判断": ["推理判断", "推断", "隐含意义"],
        "词义猜测": ["词义猜测", "指代关系", "词汇猜测"],
        "主旨大意": ["主旨大意", "标题归纳", "段落大意"],
        "观点态度": ["观点态度", "作者意图"]
    }
    
    for i, text in enumerate(paragraphs):
        if "阅读理解" in text or "第一节" in text and "15小题" in text:
            in_reading_section = True
            continue
        
        if "第二节" in text and "5小题" in text:
            in_reading_section = False
            continue
        
        if not in_reading_section:
            continue
        
        if re.match(r'^[A-D]$', text) and len(text) == 1:
            if current_passage and len(current_passage_text) > 0:
                passage_idx = ["A篇", "B篇", "C篇", "D篇"].index(current_passage) if current_passage in ["A篇", "B篇", "C篇", "D篇"] else 0
                question_start = 21 + passage_idx * 5
                
                for q_num in range(question_start, question_start + 5):
                    if q_num in answers:
                        question = {
                            "id": f"{year}-{paper_name}-{current_passage}-{q_num}",
                            "year": year,
                            "paper": paper_name,
                            "passage_type": current_passage,
                            "question_number": q_num,
                            "question_type": "细节理解",
                            "micro_skill": "细节定位",
                            "question_text": "",
                            "options": {},
                            "correct_answer": answers.get(q_num, ""),
                            "official_analysis": "",
                            "key_pattern": "关键词定位+同义替换",
                            "common_errors": ["定位偏差", "同义替换识别失败"],
                            "text_theme": "",
                            "difficulty": 0.7
                        }
                        exam_questions.append(question)
            
            current_passage = f"{text}篇"
            current_passage_text = []
            in_passage = True
            continue
        
        if in_passage and current_passage:
            if re.match(r'^\d+\.', text):
                current_passage_text.append(text)
            else:
                current_passage_text.append(text)
    
    return exam_questions

def save_exam_questions(questions, output_file):
    """保存真题"""
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({"高考真题库": questions}, f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(questions)} 道题目到 {output_file}")

if __name__ == "__main__":
    print("=" * 60)
    print("通用真题解析器")
    print("=" * 60)
    
    exams_to_parse = [
        {
            "file": "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx",
            "year": 2020,
            "paper": "全国卷Ⅱ",
            "answer_func": extract_answers_2020,
            "output": "exam_2020.json"
        }
    ]
    
    all_questions = []
    
    for exam in exams_to_parse:
        print(f"\n正在解析 {exam['year']}年 {exam['paper']}...")
        try:
            questions = parse_generic_exam(
                exam["file"],
                exam["year"],
                exam["paper"],
                exam["answer_func"]
            )
            if questions:
                all_questions.extend(questions)
                save_exam_questions(questions, exam["output"])
                print(f"成功解析 {len(questions)} 道题目")
        except Exception as e:
            print(f"解析失败: {e}")
    
    print(f"\n总计解析 {len(all_questions)} 道题目")
