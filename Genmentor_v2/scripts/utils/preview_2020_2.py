from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2020年真题 - 阅读部分和答案")
print("=" * 60)

print("\n第90-200段（阅读部分）：")
for i, para in enumerate(doc.paragraphs[90:200]):
    if para.text.strip():
        print(f"{i+90:3d}: {para.text[:150]}")

print("\n\n第400-500段（答案部分）：")
for i, para in enumerate(doc.paragraphs[400:500]):
    if para.text.strip():
        print(f"{i+400:3d}: {para.text[:150]}")
