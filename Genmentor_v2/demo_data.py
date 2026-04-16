#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示数据生成模块

用于生成示例错题数据，确保项目在首次运行时就能展示完整功能
"""

import json
import os

# 示例错题数据
demo_errors = [
    {
        "id": "demo_1",
        "article_summary": "关于气候变化的科学研究",
        "full_article": "Climate change is one of the most pressing issues facing our planet today. According to scientific research, global temperatures have risen by approximately 1.1°C since the late 19th century. This increase is primarily due to human activities, such as the burning of fossil fuels and deforestation. The consequences of climate change include rising sea levels, more frequent extreme weather events, and changes in ecosystems. Scientists warn that if we do not take immediate action to reduce greenhouse gas emissions, the effects will become even more severe in the coming decades.",
        "question": "What is the main cause of global temperature increase according to the passage?",
        "options": {
            "A": "Natural climate cycles",
            "B": "Human activities",
            "C": "Volcanic eruptions",
            "D": "Solar radiation changes"
        },
        "correct_answer": "B",
        "student_answer": "A",
        "analysis": {
            "textual_evidence": "This increase is primarily due to human activities, such as the burning of fossil fuels and deforestation.",
            "distractor_analysis": "Option A is incorrect because the passage clearly states that human activities are the primary cause, not natural cycles.",
            "cognitive_diagnosis": "The student may have confused natural climate variations with anthropogenic causes.",
            "remedial_plan": "Review the difference between natural and human-caused climate change. Focus on the scientific evidence supporting anthropogenic climate change."
        },
        "timestamp": "2026-04-01 10:00:00",
        "difficulty": "medium",
        "ability_dimensions": {
            "vocabulary": 0.7,
            "grammar": 0.8,
            "inference": 0.6,
            "main_idea": 0.7,
            "details": 0.8,
            "vocabulary_in_context": 0.7
        }
    },
    {
        "id": "demo_2",
        "article_summary": "人工智能在医疗领域的应用",
        "full_article": "Artificial intelligence (AI) is revolutionizing the field of medicine. AI algorithms can analyze medical images with greater accuracy than human radiologists, helping to detect diseases at earlier stages. Machine learning models can predict patient outcomes based on historical data, enabling personalized treatment plans. Additionally, AI-powered chatbots provide 24/7 medical advice, reducing the burden on healthcare providers. However, there are concerns about data privacy and the potential for algorithmic bias. Despite these challenges, the integration of AI into healthcare is expected to improve patient outcomes and reduce healthcare costs.",
        "question": "What is a concern about AI in healthcare?",
        "options": {
            "A": "Improved diagnostic accuracy",
            "B": "Personalized treatment plans",
            "C": "Data privacy issues",
            "D": "Reduced healthcare costs"
        },
        "correct_answer": "C",
        "student_answer": "B",
        "analysis": {
            "textual_evidence": "However, there are concerns about data privacy and the potential for algorithmic bias.",
            "distractor_analysis": "Option B is incorrect because it describes a benefit of AI, not a concern.",
            "cognitive_diagnosis": "The student may have focused on the benefits of AI rather than the concerns mentioned in the passage.",
            "remedial_plan": "Practice identifying both positive and negative aspects of technological innovations. Pay attention to transition words like 'however' that indicate contrasting information."
        },
        "timestamp": "2026-04-02 14:30:00",
        "difficulty": "medium",
        "ability_dimensions": {
            "vocabulary": 0.6,
            "grammar": 0.7,
            "inference": 0.5,
            "main_idea": 0.6,
            "details": 0.7,
            "vocabulary_in_context": 0.6
        }
    },
    {
        "id": "demo_3",
        "article_summary": "可持续发展的重要性",
        "full_article": "Sustainable development is crucial for the future of our planet. It involves meeting the needs of the present without compromising the ability of future generations to meet their own needs. Key principles of sustainable development include environmental protection, social equity, and economic growth. Renewable energy sources, such as solar and wind power, play a vital role in reducing our reliance on fossil fuels. Additionally, sustainable agriculture practices help preserve soil fertility and reduce water pollution. By adopting sustainable practices in all aspects of life, we can ensure a healthier planet for future generations.",
        "question": "What is one key principle of sustainable development?",
        "options": {
            "A": "Unlimited resource consumption",
            "B": "Environmental protection",
            "C": "Short-term economic gain",
            "D": "Disregard for future generations"
        },
        "correct_answer": "B",
        "student_answer": "C",
        "analysis": {
            "textual_evidence": "Key principles of sustainable development include environmental protection, social equity, and economic growth.",
            "distractor_analysis": "Option C is incorrect because sustainable development emphasizes long-term economic growth, not short-term gain.",
            "cognitive_diagnosis": "The student may have confused sustainable economic growth with short-term economic gain.",
            "remedial_plan": "Review the principles of sustainable development. Focus on the balance between economic growth and environmental protection."
        },
        "timestamp": "2026-04-03 09:15:00",
        "difficulty": "easy",
        "ability_dimensions": {
            "vocabulary": 0.8,
            "grammar": 0.9,
            "inference": 0.7,
            "main_idea": 0.8,
            "details": 0.9,
            "vocabulary_in_context": 0.8
        }
    }
]

# 示例能力图谱数据
demo_ability_map = {
    "overall_score": 0.7,
    "dimensions": {
        "vocabulary": 0.7,
        "grammar": 0.8,
        "inference": 0.6,
        "main_idea": 0.7,
        "details": 0.8,
        "vocabulary_in_context": 0.7
    },
    "suggestions": [
        "Focus on improving inference skills",
        "Review vocabulary in context",
        "Practice identifying main ideas"
    ],
    "progress": {
        "current_level": "intermediate",
        "target_level": "advanced",
        "improvement_rate": 0.1
    }
}

def generate_demo_data():
    """生成演示数据"""
    # 生成错题数据
    errors_file = "reading_errors.json"
    if not os.path.exists(errors_file):
        with open(errors_file, 'w', encoding='utf-8') as f:
            json.dump(demo_errors, f, ensure_ascii=False, indent=2)
        print(f"生成演示错题数据到 {errors_file}")
    else:
        print(f"{errors_file} 已存在，跳过生成演示数据")
    
    # 生成能力图谱数据
    ability_file = "ability_map.json"
    if not os.path.exists(ability_file):
        with open(ability_file, 'w', encoding='utf-8') as f:
            json.dump(demo_ability_map, f, ensure_ascii=False, indent=2)
        print(f"生成演示能力图谱数据到 {ability_file}")
    else:
        print(f"{ability_file} 已存在，跳过生成演示数据")

if __name__ == "__main__":
    generate_demo_data()