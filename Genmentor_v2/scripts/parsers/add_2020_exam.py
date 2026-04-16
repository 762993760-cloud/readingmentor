import json

def create_2020_exam_data():
    """
    创建2020年全国卷Ⅱ的真题数据
    """
    questions = []
    
    passage_themes = {
        "A篇": "湖区旅游景点指南",
        "B篇": "儿童拼图与数学技能研究",
        "C篇": "海狸鼠毛皮时尚",
        "D篇": "图书馆与个人成长"
    }
    
    answers = {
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
    
    for q_num in range(21, 36):
        passage_idx = (q_num - 21) // 5
        passage_type = chr(65 + passage_idx) + "篇"
        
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
        
        question = {
            "id": f"2020-全国卷Ⅱ-{passage_type}-{q_num}",
            "year": 2020,
            "paper": "全国卷Ⅱ",
            "passage_type": passage_type,
            "question_number": q_num,
            "question_type": q_type,
            "micro_skill": micro_skill,
            "question_text": "",
            "options": {},
            "correct_answer": answers.get(q_num, ""),
            "official_analysis": "",
            "key_pattern": key_pattern,
            "common_errors": common_errors,
            "text_theme": passage_themes.get(passage_type, ""),
            "difficulty": 0.7
        }
        questions.append(question)
    
    return questions

def merge_with_existing_knowledge_base(new_questions, kb_file="knowledge_base.json", output_file="knowledge_base_complete.json"):
    """
    将新真题合并到现有知识库
    """
    try:
        with open(kb_file, "r", encoding="utf-8") as f:
            kb = json.load(f)
        
        if "高考真题库" not in kb:
            kb["高考真题库"] = []
        
        existing_ids = set(q["id"] for q in kb["高考真题库"])
        
        added_count = 0
        for q in new_questions:
            if q["id"] not in existing_ids:
                kb["高考真题库"].append(q)
                added_count += 1
        
        try:
            with open("vocabulary_base.json", "r", encoding="utf-8") as f:
                vocab_kb = json.load(f)
                if "课标词汇表" in vocab_kb:
                    kb["课标词汇表"] = vocab_kb["课标词汇表"]
        except FileNotFoundError:
            pass
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(kb, f, ensure_ascii=False, indent=2)
        
        print(f"成功添加 {added_count} 道新题目")
        print(f"知识库总计 {len(kb['高考真题库'])} 道题目")
        print(f"已保存至 {output_file}")
        
        return kb
    except FileNotFoundError:
        print(f"未找到 {kb_file}")
        return None

if __name__ == "__main__":
    print("=" * 60)
    print("2020年真题添加器")
    print("=" * 60)
    
    questions_2020 = create_2020_exam_data()
    print(f"\n创建了 {len(questions_2020)} 道2020年真题")
    
    merge_with_existing_knowledge_base(questions_2020)
