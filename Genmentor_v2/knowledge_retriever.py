import json
import os
from difflib import SequenceMatcher
import re

# 获取项目根目录
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT_DIR, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
VOCAB_DIR = os.path.join(DATA_DIR, "vocabulary")

def load_knowledge_base():
    """加载知识库（优先使用完整版）"""
    kb_files = [
        os.path.join(ROOT_DIR, "knowledge_base_complete.json"),
        os.path.join(PROCESSED_DIR, "knowledge_base_complete.json"),
        os.path.join(PROCESSED_DIR, "knowledge_base.json"),
        "knowledge_base_complete.json",
        "knowledge_base.json"
    ]
    
    for kb_file in kb_files:
        if os.path.exists(kb_file):
            with open(kb_file, "r", encoding="utf-8") as f:
                return json.load(f)
    
    raise FileNotFoundError("未找到知识库文件")

def similarity_score(a, b):
    """计算两个字符串的相似度"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def extract_words_from_text(text):
    """从文本中提取英文单词"""
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text)
    return set(word.lower() for word in words)

def retrieve_relevant_knowledge(question_text, error_type="", micro_skill=""):
    """
    根据题目内容检索相关知识
    返回最相关的真题、课标依据和干扰项分析
    """
    kb = load_knowledge_base()
    retrieved = {
        "similar_exams": [],
        "curriculum_ref": {},
        "distractor_pattern": {},
        "vocabulary_hints": []
    }
    
    # 1. 检索相似真题（基于题型和主题）
    if "高考真题库" in kb:
        best_match = None
        best_score = 0
        
        for exam in kb["高考真题库"]:
            skill_match = 1.0 if exam["micro_skill"] == micro_skill else 0.0
            text_sim = similarity_score(question_text, exam.get("text_theme", ""))
            score = skill_match * 0.6 + text_sim * 0.4
            
            if score > best_score and score > 0.3:
                best_score = score
                best_match = exam
        
        if best_match:
            retrieved["similar_exams"] = [best_match]
    
    # 2. 检索课标依据
    if "课标能力映射" in kb and micro_skill in kb["课标能力映射"]:
        retrieved["curriculum_ref"] = kb["课标能力映射"][micro_skill]
    
    # 3. 检索干扰项模式（基于错因类型）
    if "干扰项模式库" in kb and error_type in kb["干扰项模式库"]:
        retrieved["distractor_pattern"] = kb["干扰项模式库"][error_type]
    
    # 4. 检索词汇（优先从课标词汇表）
    question_words = extract_words_from_text(question_text)
    
    if "课标词汇表" in kb:
        vocab_categories = ["高中选择性必修词汇", "高中必修词汇", "初中词汇"]
        found_words = set()
        
        for category in vocab_categories:
            if category in kb["课标词汇表"]:
                for vocab_entry in kb["课标词汇表"][category]:
                    word = vocab_entry["word"].lower()
                    if word in question_words and word not in found_words:
                        retrieved["vocabulary_hints"].append({
                            "word": vocab_entry["word"],
                            "level": vocab_entry["level"],
                            "definition": vocab_entry["definition"]
                        })
                        found_words.add(word)
    
    # 5. 补充学术词汇表（如果还有）
    if "学术词汇表" in kb and len(retrieved["vocabulary_hints"]) < 5:
        for word, info in kb["学术词汇表"].items():
            if word.lower() in question_words:
                already_found = any(h.get("word", "").lower() == word.lower() for h in retrieved["vocabulary_hints"])
                if not already_found:
                    retrieved["vocabulary_hints"].append({word: info})
    
    return retrieved

def format_knowledge_for_prompt(retrieved_data):
    """
    将检索到的知识格式化为Prompt文本
    """
    context = []
    
    if retrieved_data["similar_exams"]:
        exam = retrieved_data["similar_exams"][0]
        context.append(f"""
【参考真题】{exam['year']}年{exam['paper']}{exam['passage_type']}
- 同类微技能：{exam['micro_skill']}
- 命题规律：{exam['key_pattern']}
- 官方解析思路：{exam['official_analysis']}
- 常见错误：{', '.join(exam['common_errors'])}
""")
    
    if retrieved_data["curriculum_ref"]:
        ref = retrieved_data["curriculum_ref"]
        context.append(f"""
【课标依据】{ref.get('curriculum_standard', '')}
- 能力描述：{ref.get('capability_description', '')}
- 认知层次：{ref.get('cognitive_level', '')}（CEFR {ref.get('cefr_level', '')}）
""")
    
    if retrieved_data["distractor_pattern"]:
        pat = retrieved_data["distractor_pattern"]
        context.append(f"""
【干扰项设计原理】{pat.get('definition', '')}
- 典型案例：{pat.get('example', '')}
- 破解策略：{pat.get('detection_strategy', '')}
""")
    
    if retrieved_data["vocabulary_hints"]:
        vocab_list = []
        for hint in retrieved_data["vocabulary_hints"]:
            if isinstance(hint, dict) and "word" in hint:
                vocab_list.append(f"{hint['word']} ({hint['level']}): {hint['definition']}")
            elif isinstance(hint, dict):
                for word, info in hint.items():
                    vocab_list.append(f"{word}: {info.get('meaning', '')}")
        if vocab_list:
            context.append(f"""
【课标词汇提示】
{chr(10).join(f'- {v}' for v in vocab_list[:8])}
""")
    
    return "\n".join(context)
