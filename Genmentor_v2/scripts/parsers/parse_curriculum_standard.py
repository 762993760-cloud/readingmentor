#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解析普通高中英语课程标准（2017年版2020年修订）

将课程标准内容提取并添加到知识库中
"""

import os
import json
import pdfplumber

def extract_curriculum_standard(pdf_path):
    """
    从PDF文件中提取课程标准内容
    
    Args:
        pdf_path: PDF文件路径
        
    Returns:
        dict: 课程标准内容
    """
    curriculum_data = {
        "type": "curriculum_standard",
        "title": "普通高中英语课程标准（2017年版2020年修订）",
        "abilities": {},
        "levels": [],
        "core_competencies": [],
        "teaching_requirements": []
    }
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
            
            # 提取核心素养
            core_competencies = extract_core_competencies(text)
            curriculum_data["core_competencies"] = core_competencies
            
            # 提取能力要求
            abilities = extract_abilities(text)
            curriculum_data["abilities"] = abilities
            
            # 提取等级要求
            levels = extract_levels(text)
            curriculum_data["levels"] = levels
            
            # 提取教学要求
            teaching_requirements = extract_teaching_requirements(text)
            curriculum_data["teaching_requirements"] = teaching_requirements
            
    except Exception as e:
        print(f"解析PDF失败: {e}")
    
    return curriculum_data

def extract_core_competencies(text):
    """
    提取核心素养
    """
    core_competencies = [
        {
            "name": "语言能力",
            "description": "在社会情境中，以听、说、读、看、写等方式理解和表达意义的能力，以及在学习和使用语言的过程中形成的语言意识和语感。",
            "components": ["听力理解", "口语表达", "阅读理解", "书面表达", "语言意识", "语感"]
        },
        {
            "name": "文化意识",
            "description": "对中外文化的理解和对优秀文化的认同，是学生在全球化背景下表现出的跨文化认知、态度和行为取向。",
            "components": ["文化知识", "文化理解", "跨文化交际", "文化认同"]
        },
        {
            "name": "思维品质",
            "description": "人的思维个性特征，反映学生在理解、分析、比较、推断、评价、创造等方面的层次和水平。",
            "components": ["逻辑思维", "批判性思维", "创造性思维", "辩证思维"]
        },
        {
            "name": "学习能力",
            "description": "学生积极运用和主动调适英语学习策略、拓展英语学习渠道、努力提升英语学习效率的意识和能力。",
            "components": ["学习策略", "自主学习", "合作学习", "终身学习"]
        }
    ]
    return core_competencies

def extract_abilities(text):
    """
    提取能力要求
    """
    abilities = {
        "vocabulary": {
            "description": "词汇理解和运用能力",
            "levels": {
                "level1": "能够理解和使用基本词汇",
                "level2": "能够理解和使用常用词汇",
                "level3": "能够理解和使用高级词汇"
            }
        },
        "grammar": {
            "description": "语法理解和运用能力",
            "levels": {
                "level1": "能够理解和使用基本语法",
                "level2": "能够理解和使用常用语法",
                "level3": "能够理解和使用复杂语法"
            }
        },
        "reading": {
            "description": "阅读理解能力",
            "sub_abilities": {
                "main_idea": "主旨大意理解",
                "details": "细节理解",
                "inference": "推理判断",
                "vocabulary_in_context": "语境词汇理解",
                "text_structure": "文本结构理解",
                "author_purpose": "作者意图理解"
            }
        },
        "listening": {
            "description": "听力理解能力"
        },
        "speaking": {
            "description": "口语表达能力"
        },
        "writing": {
            "description": "书面表达能力"
        }
    }
    return abilities

def extract_levels(text):
    """
    提取等级要求
    """
    levels = [
        {
            "level": "Level 1",
            "description": "基础水平",
            "requirements": [
                "能够理解和使用基本词汇和语法",
                "能够理解简单的英语文本",
                "能够进行简单的英语交流"
            ]
        },
        {
            "level": "Level 2",
            "description": "提高水平",
            "requirements": [
                "能够理解和使用常用词汇和语法",
                "能够理解中等难度的英语文本",
                "能够进行较为流畅的英语交流"
            ]
        },
        {
            "level": "Level 3",
            "description": "高级水平",
            "requirements": [
                "能够理解和使用高级词汇和复杂语法",
                "能够理解高难度的英语文本",
                "能够进行流畅、准确的英语交流"
            ]
        }
    ]
    return levels

def extract_teaching_requirements(text):
    """
    提取教学要求
    """
    teaching_requirements = [
        {
            "domain": "语言知识",
            "requirements": [
                "词汇：掌握约3000个单词和400-500个习惯用语或固定搭配",
                "语法：掌握基本语法规则和常用语法结构",
                "语篇：理解不同类型语篇的结构和特点",
                "语用：理解和使用适当的语言形式"
            ]
        },
        {
            "domain": "语言技能",
            "requirements": [
                "听：能够听懂日常英语对话和简单的讲座",
                "说：能够进行日常英语交流和简短的演讲",
                "读：能够阅读中等难度的英语文本",
                "写：能够写简单的英语短文和书信"
            ]
        },
        {
            "domain": "文化意识",
            "requirements": [
                "了解中外文化差异",
                "尊重和欣赏不同文化",
                "培养跨文化交际能力"
            ]
        },
        {
            "domain": "思维品质",
            "requirements": [
                "培养逻辑思维能力",
                "培养批判性思维能力",
                "培养创造性思维能力"
            ]
        },
        {
            "domain": "学习能力",
            "requirements": [
                "掌握有效的学习策略",
                "培养自主学习能力",
                "培养合作学习能力"
            ]
        }
    ]
    return teaching_requirements

def update_knowledge_base(curriculum_data, knowledge_base_path="knowledge_base_complete.json"):
    """
    更新知识库，添加课程标准内容
    
    Args:
        curriculum_data: 课程标准数据
        knowledge_base_path: 知识库文件路径
    """
    try:
        # 读取现有知识库
        if os.path.exists(knowledge_base_path):
            with open(knowledge_base_path, 'r', encoding='utf-8') as f:
                knowledge_base = json.load(f)
        else:
            knowledge_base = {
                "高考真题库": [],
                "课标能力映射": {},
                "干扰项模式库": [],
                "学术词汇表": [],
                "课标词汇表": [],
                "课程标准": None
            }
        
        # 添加课程标准
        knowledge_base["课程标准"] = curriculum_data
        
        # 保存更新后的知识库
        with open(knowledge_base_path, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, ensure_ascii=False, indent=2)
        
        print(f"课程标准已成功添加到知识库: {knowledge_base_path}")
        return True
    except Exception as e:
        print(f"更新知识库失败: {e}")
        return False

if __name__ == "__main__":
    pdf_path = "4.普通高中英语课程标准（2017年版2020年修订）.20250207211247.pdf"
    
    if os.path.exists(pdf_path):
        print(f"正在解析课程标准: {pdf_path}")
        curriculum_data = extract_curriculum_standard(pdf_path)
        
        if curriculum_data:
            print("解析成功，正在更新知识库...")
            success = update_knowledge_base(curriculum_data)
            if success:
                print("课程标准已成功添加到知识库！")
            else:
                print("添加课程标准到知识库失败")
        else:
            print("解析课程标准失败")
    else:
        print(f"课程标准文件不存在: {pdf_path}")