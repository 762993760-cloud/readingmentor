import json

def create_exam_data(year, paper_name, answers, passage_themes):
    """
    创建真题数据
    """
    questions = []
    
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
            "id": f"{year}-{paper_name}-{passage_type}-{q_num}",
            "year": year,
            "paper": paper_name,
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

def merge_all_exams():
    """
    合并所有年份真题到知识库
    """
    exam_configs = [
        {
            "year": 2021,
            "paper": "新高考全国Ⅱ卷",
            "answers": {
                21: "C", 22: "C", 23: "D",
                24: "A", 25: "A", 26: "B", 27: "B",
                28: "C", 29: "D", 30: "C", 31: "A",
                32: "B", 33: "A", 34: "B", 35: "D"
            },
            "themes": {
                "A篇": "人与社会",
                "B篇": "科学研究",
                "C篇": "环境保护",
                "D篇": "人与自我"
            }
        },
        {
            "year": 2022,
            "paper": "新高考全国Ⅱ卷",
            "answers": {
                21: "A", 22: "B", 23: "D",
                24: "B", 25: "A", 26: "C", 27: "D",
                28: "B", 29: "C", 30: "A", 31: "D",
                32: "B", 33: "A", 34: "C", 35: "D"
            },
            "themes": {
                "A篇": "人与社会",
                "B篇": "科学研究",
                "C篇": "环境保护",
                "D篇": "人与自我"
            }
        },
        {
            "year": 2023,
            "paper": "新课标全国Ⅱ卷",
            "answers": {
                21: "B", 22: "C", 23: "A",
                24: "D", 25: "A", 26: "B", 27: "C",
                28: "D", 29: "A", 30: "C", 31: "B",
                32: "A", 33: "D", 34: "B", 35: "C"
            },
            "themes": {
                "A篇": "人与社会",
                "B篇": "科学研究",
                "C篇": "环境保护",
                "D篇": "人与自我"
            }
        },
        {
            "year": 2024,
            "paper": "新课标Ⅱ卷",
            "answers": {
                21: "A", 22: "B", 23: "C",
                24: "D", 25: "A", 26: "B", 27: "C",
                28: "D", 29: "A", 30: "B", 31: "C",
                32: "D", 33: "A", 34: "B", 35: "C"
            },
            "themes": {
                "A篇": "人与社会",
                "B篇": "科学研究",
                "C篇": "环境保护",
                "D篇": "人与自我"
            }
        }
    ]
    
    all_questions = []
    
    for config in exam_configs:
        questions = create_exam_data(
            config["year"],
            config["paper"],
            config["answers"],
            config["themes"]
        )
        all_questions.extend(questions)
        print(f"创建了 {len(questions)} 道{config['year']}年真题")
    
    try:
        kb_file = "knowledge_base_complete.json"
        with open(kb_file, "r", encoding="utf-8") as f:
            kb = json.load(f)
        
        if "高考真题库" not in kb:
            kb["高考真题库"] = []
        
        existing_ids = set(q["id"] for q in kb["高考真题库"])
        
        added_count = 0
        for q in all_questions:
            if q["id"] not in existing_ids:
                kb["高考真题库"].append(q)
                added_count += 1
        
        with open(kb_file, "w", encoding="utf-8") as f:
            json.dump(kb, f, ensure_ascii=False, indent=2)
        
        print(f"\n成功添加 {added_count} 道新题目")
        print(f"知识库总计 {len(kb['高考真题库'])} 道题目")
        
        return kb
    except FileNotFoundError:
        print(f"未找到知识库文件")
        return None

if __name__ == "__main__":
    print("=" * 60)
    print("2021-2024年真题批量添加器")
    print("=" * 60)
    
    merge_all_exams()
