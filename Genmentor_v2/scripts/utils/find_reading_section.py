from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2020年真题 - 查找阅读理解部分")
print("=" * 60)
print(f"总段落数：{len(doc.paragraphs)}")

# 查找包含"阅读"的段落
print("\n包含'阅读'的段落：")
for i, para in enumerate(doc.paragraphs):
    if "阅读" in para.text:
        print(f"段落 {i}: {para.text[:80]}")

# 查找包含"第一节"的段落
print("\n包含'第一节'的段落：")
for i, para in enumerate(doc.paragraphs):
    if "第一节" in para.text:
        print(f"段落 {i}: {para.text[:80]}")

# 查找包含"A"或"B"或"C"或"D"的单独段落
print("\n单独的A/B/C/D段落：")
for i, para in enumerate(doc.paragraphs):
    text = para.text.strip()
    if text in ["A", "B", "C", "D"]:
        print(f"段落 {i}: '{text}'")
        if i > 0:
            print(f"  前一段落: {doc.paragraphs[i-1].text[:60]}")
        if i < len(doc.paragraphs) - 1:
            print(f"  后一段落: {doc.paragraphs[i+1].text[:60]}")
