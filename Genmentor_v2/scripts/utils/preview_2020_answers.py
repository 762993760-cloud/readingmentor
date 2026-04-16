from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2020年真题 - 答案部分")
print("=" * 60)

print("\n第500-600段：")
for i, para in enumerate(doc.paragraphs[500:600]):
    if para.text.strip():
        print(f"{i+500:3d}: {para.text}")
