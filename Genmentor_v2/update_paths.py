import os

# 更新 knowledge_retriever.py
knowledge_retriever_code = '''import json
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
    words = re.findall(r'\\b[a-zA-Z]{3,}\\b', text)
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
    
    return "\\n".join(context)
'''

# 写入文件
with open("knowledge_retriever.py", "w", encoding="utf-8") as f:
    f.write(knowledge_retriever_code)

print("已更新 knowledge_retriever.py")

# 更新 ai_analyzer.py 的知识库检查部分
print("ai_analyzer.py 的导入已自动适配，无需修改")

# 更新 error_database.py
error_database_code = '''import json
import os
from datetime import datetime

# 获取项目根目录
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# 文件名常量
ERROR_FILE = os.path.join(ROOT_DIR, "reading_errors.json")
ABILITY_FILE = os.path.join(ROOT_DIR, "ability_map.json")

def init_database():
    """
    初始化数据库（第一次运行时创建空档案）
    """
    if not os.path.exists(ERROR_FILE):
        with open(ERROR_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
    
    # 阅读理解能力图谱（基于高考评价体系+布卢姆认知目标分类）
    ability_map = {
        "词汇解码": ["语境猜词", "一词多义", "学术词汇", "词块识别"],
        "句法分析": ["长难句主干", "从句识别", "非谓语结构", "特殊句式"],
        "微观信息": ["细节定位", "数字信息", "指代关系", "事实辨认"],
        "宏观结构": ["主旨大意", "段落功能", "语篇模式", "结构逻辑"],
        "推理评价": ["隐含意义", "作者态度", "写作目的", "推断词义"],
        "策略运用": ["速读策略", "跳读定位", "主题句识别", "干扰项排除"]
    }
    
    with open(ABILITY_FILE, "w", encoding="utf-8") as f:
        json.dump(ability_map, f, ensure_ascii=False, indent=2)

def save_error(error_data):
    """
    保存一道错题
    """
    with open(ERROR_FILE, "r", encoding="utf-8") as f:
        errors = json.load(f)
    
    error_data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    error_data["error_id"] = len(errors) + 1
    
    errors.append(error_data)
    
    with open(ERROR_FILE, "w", encoding="utf-8") as f:
        json.dump(errors, f, ensure_ascii=False, indent=2)
    
    return error_data["error_id"]

def get_all_errors():
    """获取所有错题"""
    if not os.path.exists(ERROR_FILE):
        return []
    with open(ERROR_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def get_ability_map():
    """获取能力图谱"""
    with open(ABILITY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
'''

with open("error_database.py", "w", encoding="utf-8") as f:
    f.write(error_database_code)

print("已更新 error_database.py")

print("\n所有文件路径已更新完成！")
