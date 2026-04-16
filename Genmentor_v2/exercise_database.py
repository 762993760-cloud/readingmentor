# 习题数据库

EXERCISES_DATABASE = {
    "词汇理解": [
        {
            "id": "vocab_1",
            "question": "The word 'substantial' in the passage is closest in meaning to:",
            "options": [
                "A. small",
                "B. significant",
                "C. unimportant",
                "D. temporary"
            ],
            "answer": "B",
            "explanation": "'Substantial' means something that is of considerable importance, size, or worth. 'Significant' has a similar meaning."
        },
        {
            "id": "vocab_2",
            "question": "Which of the following is a synonym for 'persistent'?",
            "options": [
                "A. temporary",
                "B. consistent",
                "C. occasional",
                "D. weak"
            ],
            "answer": "B",
            "explanation": "'Persistent' means continuing firmly or obstinately in a course of action despite difficulty or opposition. 'Consistent' means acting or done in the same way over time."
        }
    ],
    "语法运用": [
        {
            "id": "grammar_1",
            "question": "Choose the correct form of the verb: By the time we arrive, they ______ dinner.",
            "options": [
                "A. will have finished",
                "B. will finish",
                "C. have finished",
                "D. finish"
            ],
            "answer": "A",
            "explanation": "'By the time' indicates a future perfect tense, so we use 'will have finished'."
        },
        {
            "id": "grammar_2",
            "question": "Which sentence is grammatically correct?",
            "options": [
                "A. Neither the teacher nor the students is happy.",
                "B. Neither the teacher nor the students are happy.",
                "C. Neither the teacher nor the students be happy.",
                "D. Neither the teacher nor the students happy."
            ],
            "answer": "B",
            "explanation": "When using 'neither...nor...', the verb agrees with the noun closest to it, which is 'students' (plural), so we use 'are'."
        }
    ],
    "阅读理解-主旨大意": [
        {
            "id": "main_idea_1",
            "question": "What is the main idea of the passage?",
            "passage": "Climate change is one of the most pressing issues of our time. It affects every aspect of our lives, from the food we eat to the air we breathe. Scientists warn that if we don't take action now, the consequences will be catastrophic.",
            "options": [
                "A. Climate change is a minor issue.",
                "B. Climate change affects our daily lives.",
                "C. Scientists are studying climate change.",
                "D. We should take action on climate change."
            ],
            "answer": "D",
            "explanation": "The passage emphasizes the urgency of climate change and the need for action."
        }
    ],
    "阅读理解-细节理解": [
        {
            "id": "detail_1",
            "question": "According to the passage, when was the first smartphone released?",
            "passage": "The first smartphone was released in 1992 by IBM. It was called the Simon Personal Communicator and had features like a touchscreen and email capability.",
            "options": [
                "A. 1982",
                "B. 1992",
                "C. 2002",
                "D. 2012"
            ],
            "answer": "B",
            "explanation": "The passage clearly states that the first smartphone was released in 1992."
        }
    ],
    "阅读理解-推理判断": [
        {
            "id": "inference_1",
            "question": "What can be inferred from the passage?",
            "passage": "Most students prefer to study in quiet environments. Libraries are often quiet places with resources for studying.",
            "options": [
                "A. All students study in libraries.",
                "B. Libraries are not good for studying.",
                "C. Students might like studying in libraries.",
                "D. Libraries are always crowded."
            ],
            "answer": "C",
            "explanation": "Since students prefer quiet environments and libraries are quiet, it can be inferred that students might like studying in libraries."
        }
    ],
    "阅读理解-语境词汇": [
        {
            "id": "context_1",
            "question": "What does 'it' refer to in the sentence: 'The cat chased the mouse until it was tired'?",
            "options": [
                "A. The cat",
                "B. The mouse",
                "C. The chase",
                "D. The tiredness"
            ],
            "answer": "A",
            "explanation": "In the context, 'it' refers to the subject of the sentence, which is 'the cat'."
        }
    ],
    "阅读理解-文本结构": [
        {
            "id": "structure_1",
            "question": "What type of text structure is used in the passage?",
            "passage": "First, preheat the oven to 350°F. Then, mix the flour and sugar. Next, add the eggs and milk. Finally, bake for 30 minutes.",
            "options": [
                "A. Cause and effect",
                "B. Chronological order",
                "C. Compare and contrast",
                "D. Problem and solution"
            ],
            "answer": "B",
            "explanation": "The passage uses words like 'first', 'then', 'next', 'finally' to show chronological order."
        }
    ],
    "阅读理解-作者意图": [
        {
            "id": "purpose_1",
            "question": "What is the author's purpose in writing this passage?",
            "passage": "Recycling is important for the environment. It reduces waste and conserves natural resources. Everyone should make an effort to recycle more.",
            "options": [
                "A. To inform",
                "B. To persuade",
                "C. To entertain",
                "D. To describe"
            ],
            "answer": "B",
            "explanation": "The author is trying to persuade readers to recycle more."
        }
    ]
}

# 获取指定能力类型的习题
def get_exercises_by_skill(skill_type, limit=2):
    """根据能力类型获取习题"""
    if skill_type in EXERCISES_DATABASE:
        return EXERCISES_DATABASE[skill_type][:limit]
    return []

# 获取所有能力类型
def get_all_skill_types():
    """获取所有能力类型"""
    return list(EXERCISES_DATABASE.keys())
