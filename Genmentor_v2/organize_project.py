import os
import shutil
import json

# 项目根目录
ROOT_DIR = r"c:\Users\76299\Desktop\Genmentor_v2"

# 定义文件夹结构
FOLDER_STRUCTURE = {
    "data": {
        "raw_exams": "原始真题文件",
        "processed": "处理后的数据",
        "vocabulary": "词汇数据"
    },
    "scripts": {
        "parsers": "解析脚本",
        "utils": "工具脚本"
    },
    "docs": "文档资料",
    "archive": "归档文件"
}

# 核心文件（保留在根目录）
CORE_FILES = [
    "app.py",
    "ai_analyzer.py", 
    "error_database.py",
    "knowledge_retriever.py",
    "knowledge_base_complete.json",
    "reading_errors.json",
    "ability_map.json"
]

# 文件移动规则
FILE_MOVES = {
    # 原始真题文件 -> data/raw_exams/
    "data/raw_exams": [
        "2023年新课标全国Ⅱ卷英语真题（含听力）.docx",
        "2023年新课标全国Ⅱ卷英语真题（含听力）（纯答案版）.docx",
        "2024年新课标Ⅱ卷英语真题.docx",
        "2024年新课标Ⅱ卷英语真题（纯答案版）.docx",
        "2025年全国高考二卷英语真题.docx",
        "2025年全国高考二卷英语真题（纯答案版）.docx",
        "2025版《高中英语课程标准》3100词++清单-2026届高考英语一轮复习专项.docx",
        "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx",
        "（网络收集版）2021年新高考全国Ⅱ卷英语高考真题文档版（含答案）.docx",
        "（网络收集版）2022年新高考全国Ⅱ卷英语高考真题文档版（原卷）.docx",
        "（网络收集版）2022年新高考全国Ⅱ卷英语高考真题文档版（答案）.docx"
    ],
    
    # 处理后的数据 -> data/processed/
    "data/processed": [
        "exam_2020_complete.json",
        "exam_2020_full.json",
        "exam_2021_2024_complete.json",
        "knowledge_base.json",
        "knowledge_base_2025_complete.json"
    ],
    
    # 词汇数据 -> data/vocabulary/
    "data/vocabulary": [
        "vocabulary_base.json"
    ],
    
    # 解析脚本 -> scripts/parsers/
    "scripts/parsers": [
        "parse_2025_exam.py",
        "parse_vocabulary.py",
        "parse_exams_generic.py",
        "extract_2020_complete.py",
        "extract_2020_final.py",
        "extract_2020_full.py",
        "extract_2020_smart.py",
        "extract_2020_v2.py",
        "extract_all_exams.py",
        "extract_answers_2025.py",
        "add_2020_exam.py",
        "add_2021_2024_exams.py"
    ],
    
    # 工具脚本 -> scripts/utils/
    "scripts/utils": [
        "analyze_reading_structure.py",
        "find_answers_2020.py",
        "find_reading_section.py",
        "preview_2020.py",
        "preview_2020_2.py",
        "preview_2020_answers.py",
        "preview_2021.py",
        "preview_2021_2.py",
        "preview_vocab.py",
        "preview_vocab2.py",
        "show_questions.py"
    ],
    
    # 文档资料 -> docs/
    "docs": [
        "2501.15749v1.pdf",
        "知识库结构.txt"
    ]
}

def create_folders():
    """创建文件夹结构"""
    print("=" * 60)
    print("创建文件夹结构")
    print("=" * 60)
    
    for folder, description in FOLDER_STRUCTURE.items():
        if isinstance(description, dict):
            # 子文件夹
            for subfolder, desc in description.items():
                path = os.path.join(ROOT_DIR, folder, subfolder)
                os.makedirs(path, exist_ok=True)
                print(f"创建: {folder}/{subfolder}/ - {desc}")
        else:
            path = os.path.join(ROOT_DIR, folder)
            os.makedirs(path, exist_ok=True)
            print(f"创建: {folder}/ - {description}")

def move_files():
    """移动文件到相应文件夹"""
    print("\n" + "=" * 60)
    print("移动文件")
    print("=" * 60)
    
    moved_count = 0
    
    for target_folder, files in FILE_MOVES.items():
        target_path = os.path.join(ROOT_DIR, target_folder)
        
        for filename in files:
            src = os.path.join(ROOT_DIR, filename)
            dst = os.path.join(target_path, filename)
            
            if os.path.exists(src):
                shutil.move(src, dst)
                print(f"移动: {filename} -> {target_folder}/")
                moved_count += 1
            else:
                print(f"跳过: {filename} (不存在)")
    
    print(f"\n共移动 {moved_count} 个文件")

def create_readme():
    """创建项目说明文件"""
    readme_content = """# ReadingMentor - 错题驱动型英语阅读导师

## 项目结构

```
Genmentor_v2/
├── app.py                    # 主应用入口
├── ai_analyzer.py            # AI诊断分析器
├── error_database.py         # 错题数据库管理
├── knowledge_retriever.py    # 知识检索器
├── knowledge_base_complete.json  # 完整知识库
├── reading_errors.json       # 错题记录
├── ability_map.json          # 能力图谱
│
├── data/                     # 数据文件夹
│   ├── raw_exams/           # 原始真题文件
│   ├── processed/           # 处理后的数据
│   └── vocabulary/          # 词汇数据
│
├── scripts/                  # 脚本文件夹
│   ├── parsers/             # 解析脚本
│   └── utils/               # 工具脚本
│
├── docs/                     # 文档资料
│
└── archive/                  # 归档文件
```

## 核心功能

1. **错题录入** - 学生输入错题信息
2. **AI精细化诊断** - 四层分析（文本证据、干扰项机制、认知诊断、补救方案）
3. **能力诊断图谱** - 可视化能力短板
4. **错题档案** - 错题回顾与管理

## 知识库内容

- 高考真题（2020-2025年）
- 课标词汇表（3,106个词汇）
- 课标能力映射
- 干扰项模式库

## 使用方法

```bash
streamlit run app.py
```

## 作者

学科英语研一学生
"""

    readme_path = os.path.join(ROOT_DIR, "README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"\n创建: README.md")

def print_final_structure():
    """打印最终文件结构"""
    print("\n" + "=" * 60)
    print("最终文件结构")
    print("=" * 60)
    
    print("\n根目录核心文件：")
    for f in CORE_FILES:
        if os.path.exists(os.path.join(ROOT_DIR, f)):
            print(f"  - {f}")
    
    print("\n文件夹：")
    for folder in ["data", "scripts", "docs", "archive"]:
        path = os.path.join(ROOT_DIR, folder)
        if os.path.exists(path):
            count = sum([len(files) for r, d, files in os.walk(path)])
            print(f"  - {folder}/ ({count} 个文件)")

if __name__ == "__main__":
    print("项目文件夹整理工具")
    print("=" * 60)
    
    # 1. 创建文件夹结构
    create_folders()
    
    # 2. 移动文件
    move_files()
    
    # 3. 创建README
    create_readme()
    
    # 4. 显示最终结构
    print_final_structure()
    
    print("\n" + "=" * 60)
    print("整理完成！")
    print("=" * 60)
