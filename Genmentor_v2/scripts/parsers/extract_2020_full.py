from docx import Document
import json
import re
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def parse_2020_exam():
    """
    解析2020年全国卷Ⅱ真题，提取完整的原文、题目和选项
    """
    docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"
    doc = Document(docx_file)
    
    paragraphs = [para.text.strip() for para in doc.paragraphs]
    
    # 找到阅读理解部分
    reading_start = -1
    reading_end = -1
    
    for i, text in enumerate(paragraphs):
        if "阅读理解" in text and "第一节" in text:
            reading_start = i
        if "第二节" in text and "5小题" in text:
            reading_end = i
            break
    
    print(f"阅读理解部分：段落 {reading_start} 到 {reading_end}")
    
    # 提取A、B、C、D四篇文章及其题目
    passages = {}
    current_passage = None
    current_content = []
    current_questions = []
    
    i = reading_start + 1
    while i < reading_end:
        text = paragraphs[i]
        
        # 检测篇章标记
        if re.match(r'^[A-D]$', text) and len(text) == 1:
            # 保存上一篇文章
            if current_passage and current_content:
                passages[current_passage] = {
                    "content": "\n".join(current_content),
                    "questions": current_questions
                }
            
            current_passage = text
            current_content = []
            current_questions = []
            i += 1
            continue
        
        # 检测题目
        question_match = re.match(r'^(\d+)\.\s*(.+)', text)
        if question_match and current_passage:
            q_num = int(question_match.group(1))
            q_text = question_match.group(2)
            
            # 提取选项
            options = {}
            j = i + 1
            while j < reading_end and j < i + 10:
                opt_text = paragraphs[j]
                opt_match = re.match(r'^([A-D])[\.\、\s]+(.+)', opt_text)
                if opt_match:
                    options[opt_match.group(1)] = opt_match.group(2).strip()
                    j += 1
                elif re.match(r'^\d+\.', opt_text):
                    break
                else:
                    j += 1
            
            current_questions.append({
                "number": q_num,
                "question": q_text,
                "options": options
            })
            i = j
            continue
        
        # 文章内容
        if current_passage and text and not re.match(r'^\d+\.', text):
            current_content.append(text)
        
        i += 1
    
    # 保存最后一篇文章
    if current_passage and current_content:
        passages[current_passage] = {
            "content": "\n".join(current_content),
            "questions": current_questions
        }
    
    return passages

def save_passages_to_json(passages, output_file="exam_2020_full.json"):
    """
    保存提取的内容到JSON
    """
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(passages, f, ensure_ascii=False, indent=2)
    print(f"已保存到 {output_file}")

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
    
    save_passages_to_json(passages)
