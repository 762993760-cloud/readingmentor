from docx import Document
import json
import re

def parse_vocabulary_list(docx_file):
    """
    解析课标3100词汇表
    """
    doc = Document(docx_file)
    
    vocabulary = {
        "初中词汇": [],
        "高中必修词汇": [],
        "高中选择性必修词汇": []
    }
    
    all_text = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text and not text.startswith("高中英语") and not text.startswith("【编写说明】") and not text.startswith("(") and not text.startswith("注：") and not "2025 年" in text and len(text) > 1:
            all_text.append(text)
    
    full_text = "\n".join(all_text)
    
    word_pattern = re.compile(
        r'([a-zA-Z]+(?:\s+\([^)]+\))?(?:\*+)?)\s*[/／]?\s*([^a-zA-Z].*?)(?=\n[a-zA-Z]|$)',
        re.DOTALL
    )
    
    current_letter = None
    
    for text in all_text:
        if len(text) == 1 and text.isupper():
            current_letter = text
            continue
        
        if re.match(r'^[a-zA-Z]', text):
            word_match = re.match(r'^([a-zA-Z]+(?:\s+\([^)]+\))?(?:\*+)?)', text)
            if word_match:
                word_part = word_match.group(1)
                word_clean = word_part.replace('*', '').replace('**', '').strip()
                
                level = "初中词汇"
                if '**' in word_part:
                    level = "高中选择性必修词汇"
                elif '*' in word_part:
                    level = "高中必修词汇"
                
                definition = text[len(word_part):].strip()
                definition = re.sub(r'^[/／]\s*', '', definition)
                
                if word_clean and len(word_clean) > 1:
                    vocab_entry = {
                        "word": word_clean,
                        "level": level,
                        "definition": definition,
                        "letter": current_letter
                    }
                    vocabulary[level].append(vocab_entry)
    
    return vocabulary

def save_vocabulary_to_knowledge_base(vocab_data, output_file="vocabulary_base.json"):
    """
    保存词汇库
    """
    knowledge_base = {
        "课标词汇表": {
            "metadata": {
                "source": "2025版《高中英语课程标准》3100词",
                "total_words": len(vocab_data["初中词汇"]) + len(vocab_data["高中必修词汇"]) + len(vocab_data["高中选择性必修词汇"]),
                "junior_count": len(vocab_data["初中词汇"]),
                "senior_compulsory_count": len(vocab_data["高中必修词汇"]),
                "senior_elective_count": len(vocab_data["高中选择性必修词汇"])
            },
            "初中词汇": vocab_data["初中词汇"],
            "高中必修词汇": vocab_data["高中必修词汇"],
            "高中选择性必修词汇": vocab_data["高中选择性必修词汇"]
        }
    }
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(knowledge_base, f, ensure_ascii=False, indent=2)
    
    print(f"成功提取词汇总数：{knowledge_base['课标词汇表']['metadata']['total_words']}")
    print(f"  - 初中词汇：{knowledge_base['课标词汇表']['metadata']['junior_count']}")
    print(f"  - 高中必修：{knowledge_base['课标词汇表']['metadata']['senior_compulsory_count']}")
    print(f"  - 高中选择性必修：{knowledge_base['课标词汇表']['metadata']['senior_elective_count']}")
    print(f"已保存至：{output_file}")
    
    return knowledge_base

def merge_with_main_knowledge_base(vocab_kb, main_kb_file="knowledge_base.json", output_file="knowledge_base_complete.json"):
    """
    将词汇库合并到主知识库
    """
    try:
        with open(main_kb_file, "r", encoding="utf-8") as f:
            main_kb = json.load(f)
        
        main_kb["课标词汇表"] = vocab_kb["课标词汇表"]
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(main_kb, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 已将词汇表合并到主知识库：{output_file}")
        return main_kb
    except FileNotFoundError:
        print(f"\n⚠️ 未找到主知识库 {main_kb_file}，仅保存词汇库")
        return None

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

if __name__ == "__main__":
    print("=" * 60)
    print("课标3100词汇表解析器")
    print("=" * 60)
    
    input_file = "2025版《高中英语课程标准》3100词++清单-2026届高考英语一轮复习专项.docx"
    
    print("\n正在解析词汇表...")
    vocab_data = parse_vocabulary_list(input_file)
    
    vocab_kb = save_vocabulary_to_knowledge_base(vocab_data)
    
    merge_with_main_knowledge_base(vocab_kb)
    
    print("\n样例词汇（前10个）：")
    for i, word in enumerate(vocab_data["初中词汇"][:10]):
        print(f"  {i+1}. {word['word']} - {word['level']}")
