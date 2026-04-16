from docx import Document
import sys
import io
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2020年真题 - 阅读理解部分详细分析")
print("=" * 60)

# 找到阅读理解开始的位置
reading_start = -1
for i, para in enumerate(doc.paragraphs):
    if "阅读理解" in para.text and "第一节" in para.text:
        reading_start = i
        print(f"\n阅读理解第一节开始位置：段落 {i}")
        break

if reading_start >= 0:
    print(f"\n从段落 {reading_start} 到 {reading_start + 150} 的内容：")
    print("-" * 60)
    
    current_passage = None
    for i in range(reading_start, min(reading_start + 150, len(doc.paragraphs))):
        text = doc.paragraphs[i].text.strip()
        if text:
            # 检测是否是篇章标记（A, B, C, D）
            if re.match(r'^[A-D]$', text) and len(text) == 1:
                current_passage = text
                print(f"\n{'='*60}")
                print(f"【{text}篇开始】段落 {i}")
                print(f"{'='*60}")
            # 检测是否是题目
            elif re.match(r'^\d+\.', text):
                print(f"\n段落 {i}: [题目] {text[:100]}")
            # 检测是否是选项
            elif re.match(r'^[A-D]\.', text) or re.match(r'^[A-D]\s', text):
                print(f"段落 {i}: [选项] {text[:100]}")
            # 检测是否是第二节
            elif "第二节" in text:
                print(f"\n{'='*60}")
                print(f"【第二节开始】段落 {i}")
                print(f"{'='*60}")
            else:
                print(f"段落 {i}: {text[:100]}")
